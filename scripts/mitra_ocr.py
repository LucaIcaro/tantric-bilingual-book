#!/usr/bin/env python3
import argparse
import sys
import tempfile
import time
from pathlib import Path

try:
    import requests
    from pypdf import PdfReader, PdfWriter
except ImportError:
    requests = None
    PdfReader = PdfWriter = None


def need_deps():
    if requests is None or PdfReader is None:
        raise SystemExit(
            "Missing OCR dependencies. Install with: "
            "pip install -r scripts/requirements-ocr.txt"
        )

BASE_URL = "https://dharmamitra.org/api-search"
OCR_SUBMIT_URL = f"{BASE_URL}/ocr/"
OCR_STATUS_URL = f"{BASE_URL}/ocr/status/"
DEFAULT_CHUNK_SIZE = 20
DEFAULT_MODEL = "gemini-mitra"


def split_pdf(input_path: Path, chunk_size: int, temp_dir: str, page_start: int = 0, page_end: int = None) -> list[Path]:
    need_deps()
    reader = PdfReader(str(input_path))
    total_pages = len(reader.pages)
    if page_end is None:
        page_end = total_pages
    chunks = []

    for start in range(page_start, page_end, chunk_size):
        end = min(start + chunk_size, page_end)
        writer = PdfWriter()
        for i in range(start, end):
            writer.add_page(reader.pages[i])

        chunk_path = Path(temp_dir) / f"chunk_{start + 1:04d}_to_{end:04d}.pdf"
        with open(chunk_path, "wb") as f:
            writer.write(f)
        chunks.append(chunk_path)
        print(f"  [split] pages {start + 1}-{end} -> {chunk_path.name}")

    return chunks


def submit_ocr(chunk_path: Path, model: str, devanagari: bool, tibetan: bool, instruction: str) -> dict:
    need_deps()
    params = {"model": model}
    if devanagari:
        params["transliterate_devanagari_to_iast"] = "true"
    if tibetan:
        params["transliterate_tibetan_to_wylie"] = "true"
    if instruction:
        params["instruction"] = instruction

    with open(chunk_path, "rb") as f:
        resp = requests.post(
            OCR_SUBMIT_URL,
            params=params,
            files={"file": (chunk_path.name, f, "application/pdf")},
            timeout=60,
        )

    if resp.status_code == 429:
        raise RuntimeError("Rate limited. Wait and retry.")

    if resp.status_code == 422:
        detail = resp.json().get("detail", "unknown validation error")
        raise RuntimeError(f"Validation error (422): {detail}")

    if resp.status_code != 202:
        raise RuntimeError(f"Unexpected status {resp.status_code}: {resp.text}")

    data = resp.json()
    return {"job_id": data["job_id"], "chunk": chunk_path.name}


def poll_job(job: dict, poll_interval: float = 60.0) -> dict:
    need_deps()
    job_id = job["job_id"]
    chunk_name = job["chunk"]
    attempt_start = time.monotonic()

    while True:
        try:
            resp = requests.get(f"{OCR_STATUS_URL}{job_id}", timeout=30)
            resp.raise_for_status()
            status_data = resp.json()
        except requests.RequestException as e:
            raise RuntimeError(f"Failed to poll {chunk_name}: {e}")

        status = status_data.get("status")
        pages_done = status_data.get("pages_processed", 0)
        total_pages = status_data.get("total_pages", 0)

        if status == "completed":
            result = status_data.get("result")
            if not result or not result.get("extracted_text"):
                raise RuntimeError(f"Job {chunk_name} completed but no extracted_text in result")
            return {
                "chunk": chunk_name,
                "text": result["extracted_text"],
                "pages": result.get("pages", total_pages),
                "time": result.get("processing_time_seconds", 0),
            }

        if status == "failed":
            error_msg = status_data.get("error", "Unknown error")
            error_code = status_data.get("error_code")
            raise RuntimeError(f"Job {chunk_name} failed: {error_msg} (code: {error_code})")

        if status == "cancelled":
            raise RuntimeError(f"Job {chunk_name} was cancelled")

        elapsed = time.monotonic() - attempt_start
        print(f"  [poll] {chunk_name}: {status} ({pages_done}/{total_pages} pages) [{elapsed:.0f}s]")
        time.sleep(poll_interval)


def process_chunks(
    chunks: list[Path],
    model: str,
    devanagari: bool,
    tibetan: bool,
    instruction: str,
    poll_interval: int,
    retries: int,
    skip_failed: bool,
) -> list[dict]:
    results = []
    for i, path in enumerate(chunks):
        label = f"chunk {i+1}/{len(chunks)}"
        last_error = None

        for attempt in range(retries):
            if attempt > 0:
                print(f"\n  [retry] {label}: attempt {attempt+1}/{retries}")
                print(f"  [retry] last error: {last_error}")
                print(f"  [retry] waiting 3s before re-upload...")
                time.sleep(3)

            print(f"\n{label}: submitting...")
            try:
                job = submit_ocr(path, model, devanagari, tibetan, instruction)
            except RuntimeError as e:
                last_error = str(e)
                print(f"  [retry] submit failed: {last_error}")
                continue

            curl_cmd = f"curl -s '{OCR_STATUS_URL}{job['job_id']}' | python3 -m json.tool"
            print(f"  [submit] {job['chunk']} -> job_id={job['job_id']}")
            print(f"  [curl] {curl_cmd}")
            print(f"  {label}: polling every {poll_interval}s...")

            try:
                result = poll_job(job, poll_interval)
                print(f"  [done] {result['chunk']}: {result['pages']} pages in {result['time']:.1f}s")
                results.append(result)
                break
            except RuntimeError as e:
                last_error = str(e)
                print(f"  [retry] poll failed: {last_error}")
                continue
        else:
            if not skip_failed:
                raise RuntimeError(f"{label}: exhausted {retries} retries. Last error: {last_error}")

            need_deps()
            num_pages = len(PdfReader(str(path)).pages)
            placeholder = "\n".join(
                f"OCR FAILED IN THIS PAGE\nEND_OF_PAGE_{j+1:03d}"
                for j in range(num_pages)
            )
            results.append({
                "chunk": path.name,
                "text": placeholder + "\n",
                "pages": num_pages,
                "time": 0,
                "placeholder": True,
            })
            print(f"  [skip] {label}: OCR failed after {retries} retries, continuing")

    return results


def combine_ocr_files(input_files: list[Path], output_path: Path):
    parts = []
    for f in input_files:
        text = f.read_text(encoding="utf-8")
        lines = text.split("\n")
        lines = [l for l in lines if not l.strip().startswith("OCR done with")]
        parts.append("\n".join(lines).rstrip("\n"))
    output_path.write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    print(f"Combined {len(input_files)} files into {output_path}")


def combine_results(results: list[dict], output_path: Path, total_pages_original: int, page_offset: int = 0):
    with open(output_path, "w", encoding="utf-8") as out:
        for r in results:
            text = r["text"]
            if not text.endswith("\n"):
                text += "\n"

            if page_offset > 0:
                text = renumber_page_markers(text, page_offset)

            out.write(text)
            page_offset += r["pages"]

    print(f"\nOutput: {output_path}")


def renumber_page_markers(text: str, offset: int) -> str:
    import re

    def replacer(match):
        original_num = int(match.group(1))
        new_num = original_num + offset
        return f"END_OF_PAGE_{new_num:03d}"

    return re.sub(r"END_OF_PAGE_(\d+)", replacer, text)


def main():
    parser = argparse.ArgumentParser(
        description="OCR a PDF via the DharmaMitra API, splitting into chunks if needed."
    )
    parser.add_argument("input", nargs="?", type=Path, default=None, help="Input PDF file")
    parser.add_argument("-o", "--output", type=Path, default=None, help="Output text file (default: <input>-ocr.txt)")
    parser.add_argument("--combine", nargs="+", type=Path, metavar="FILE", help="Combine multiple OCR text files into one")
    parser.add_argument("--chunk-size", type=int, default=DEFAULT_CHUNK_SIZE, help=f"Pages per chunk (default: {DEFAULT_CHUNK_SIZE}, max: 20)")
    parser.add_argument("--model", default=DEFAULT_MODEL, choices=["gemini-mitra", "bdrc-mitra", "surya-mitra", "auto"], help=f"OCR model (default: {DEFAULT_MODEL})")
    parser.add_argument("--devanagari", action="store_true", help="Transliterate Devanagari to IAST")
    parser.add_argument("--tibetan", action="store_true", help="Transliterate Tibetan to Wylie")
    parser.add_argument("--instruction", default="", help="Custom instruction for the OCR model")
    parser.add_argument("--poll-interval", type=int, default=60, help="Seconds between status polls (default: 60)")
    parser.add_argument("--range", type=str, default=None, help="Page range to OCR, e.g. 15-80, 15-last, or -80")
    parser.add_argument("--retries", type=int, default=3, help="Max retry attempts per chunk (default: 3)")
    parser.add_argument("--skip-failed", action="store_true", help="Skip failed chunks and continue with placeholders")
    parser.add_argument("--dry-run", action="store_true", help="Split PDF only, do not upload")

    args = parser.parse_args()

    if args.combine is not None:
        if args.output is None:
            print("Error: --output is required when using --combine", file=sys.stderr)
            sys.exit(1)
        combine_ocr_files(args.combine, args.output)
        return

    if args.input is None:
        print("Error: input PDF file is required (or use --combine to merge text files)", file=sys.stderr)
        sys.exit(1)

    if not args.input.exists():
        print(f"Error: input file not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    if args.chunk_size < 1 or args.chunk_size > 20:
        print("Error: chunk-size must be between 1 and 20", file=sys.stderr)
        sys.exit(1)

    if args.output is None:
        args.output = args.input.with_suffix("").with_name(args.input.stem + "-ocr.txt")

    need_deps()
    reader = PdfReader(str(args.input))
    total_pages = len(reader.pages)

    if total_pages == 0:
        print("Error: PDF has no pages", file=sys.stderr)
        sys.exit(1)

    if args.range is not None:
        if "-" not in args.range:
            print("Error: --range must be in format START-END, e.g. 15-80 or 15-last", file=sys.stderr)
            sys.exit(1)
        parts = args.range.split("-")
        if parts[0] == "":
            page_start_1idx = 1
            page_end_str = parts[1]
        else:
            page_start_1idx = int(parts[0])
            page_end_str = parts[1]
        if page_start_1idx < 1:
            print("Error: --range start must be >= 1", file=sys.stderr)
            sys.exit(1)
        if page_end_str == "last":
            page_end_1idx = total_pages
        else:
            page_end_1idx = int(page_end_str)
            if page_end_1idx > total_pages:
                print(f"Error: --range end ({page_end_1idx}) exceeds PDF page count ({total_pages})", file=sys.stderr)
                sys.exit(1)
        if page_start_1idx > page_end_1idx:
            print(f"Error: --range start ({page_start_1idx}) > end ({page_end_1idx})", file=sys.stderr)
            sys.exit(1)
        page_start = page_start_1idx - 1
        page_end = page_end_1idx
        range_pages = page_end - page_start
        num_chunks = (range_pages + args.chunk_size - 1) // args.chunk_size
        print(f"PDF: {args.input} ({total_pages} pages, range {args.range}, {range_pages} pages, {num_chunks} chunk(s) of up to {args.chunk_size} pages)")
    else:
        page_start = 0
        page_end = total_pages
        num_chunks = (total_pages + args.chunk_size - 1) // args.chunk_size
        print(f"PDF: {args.input} ({total_pages} pages, {num_chunks} chunk(s) of up to {args.chunk_size} pages)")

    with tempfile.TemporaryDirectory(prefix="mitra_ocr_") as temp_dir:
        print(f"\nSplitting PDF...")
        chunks = split_pdf(args.input, args.chunk_size, temp_dir, page_start, page_end)

        if args.dry_run:
            print(f"\nDry run complete. {len(chunks)} chunk(s) created in {temp_dir}")
            return

        try:
            results = process_chunks(
                chunks, args.model, args.devanagari, args.tibetan, args.instruction,
                args.poll_interval, args.retries, args.skip_failed
            )
        except RuntimeError as e:
            print(f"\nError: {e}", file=sys.stderr)
            sys.exit(1)

        combine_results(results, args.output, total_pages, page_offset=page_start)

        failed_results = [r for r in results if r.get("placeholder")]
        if failed_results:
            page = 1
            print(f"\n[summary] {len(failed_results)} chunk(s) failed:")
            for r in results:
                if r.get("placeholder"):
                    end_page = page + r["pages"] - 1
                    if r["pages"] == 1:
                        print(f"  {r['chunk']}: page {page}")
                    else:
                        print(f"  {r['chunk']}: pages {page}-{end_page}")
                page += r["pages"]

    print("Done.")


if __name__ == "__main__":
    main()
