"""Turn every PDF in corpus/ into overlapping text chunks, each tagged with its document and page.

Output: data/chunks.jsonl, one JSON object per line:
  {"id": "osha3170.pdf#p12#c0", "doc": "osha3170.pdf", "page": 12, "chunk": 0,
   "text": "...", "chars": 2310, "approx_tokens": 578}
"""
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "corpus"
OUT = ROOT / "data" / "chunks.jsonl"

# Rough rule for English text: 1 token is about 4 characters.
# So ~600 tokens ≈ 2,400 characters and ~100 tokens of overlap ≈ 400 characters.
CHARS_PER_TOKEN = 4
CHUNK_TOKENS = 600
OVERLAP_TOKENS = 100
CHUNK_CHARS = CHUNK_TOKENS * CHARS_PER_TOKEN
OVERLAP_CHARS = OVERLAP_TOKENS * CHARS_PER_TOKEN
MIN_CHARS = 200  # skip near-empty pages (covers, blank pages)


def clean(text: str) -> str:
    text = text.replace("\u00ad", "")              # soft hyphens
    text = re.sub(r"-\n(\w)", r"\1", text)         # words split across lines: "machin-\nery"
    text = re.sub(r"\s+", " ", text)               # collapse newlines and runs of spaces
    return text.strip()


def split_page(text: str) -> list[str]:
    """Split one page into windows of CHUNK_CHARS that overlap by OVERLAP_CHARS.
    Windows end on a sentence or word boundary where possible, so words are not cut."""
    chunks, start = [], 0
    while start < len(text):
        end = min(start + CHUNK_CHARS, len(text))
        if end < len(text):
            cut = max(text.rfind(". ", start, end), text.rfind(" ", start, end))
            if cut > start + CHUNK_CHARS // 2:     # only if it doesn't make the chunk too short
                end = cut + 1
        chunks.append(text[start:end].strip())
        if end == len(text):
            break
        start = max(end - OVERLAP_CHARS, start + 1)
        space = text.find(" ", start, end)       # begin the overlap on a word boundary
        if space != -1:
            start = space + 1
    return chunks


def main() -> None:
    pdfs = sorted(CORPUS.glob("*.pdf"))
    if not pdfs:
        raise SystemExit("No PDFs in corpus/. Run: python src/download_corpus.py")
    OUT.parent.mkdir(exist_ok=True)

    total_chunks, total_pages, skipped_pages = 0, 0, 0
    with OUT.open("w", encoding="utf-8") as out:
        for pdf in pdfs:
            reader = PdfReader(pdf)
            doc_chunks = 0
            for page_no, page in enumerate(reader.pages, start=1):   # page numbers as a reader sees them
                total_pages += 1
                text = clean(page.extract_text() or "")
                if len(text) < MIN_CHARS:
                    skipped_pages += 1
                    continue
                for i, chunk in enumerate(split_page(text)):
                    record = {
                        "id": f"{pdf.name}#p{page_no}#c{i}",
                        "doc": pdf.name,
                        "page": page_no,
                        "chunk": i,
                        "text": chunk,
                        "chars": len(chunk),
                        "approx_tokens": len(chunk) // CHARS_PER_TOKEN,
                    }
                    out.write(json.dumps(record, ensure_ascii=False) + "\n")
                    doc_chunks += 1
            total_chunks += doc_chunks
            print(f"{pdf.name}: {len(reader.pages)} pages -> {doc_chunks} chunks")

    print(f"\nTotal: {len(pdfs)} documents, {total_pages} pages "
          f"({skipped_pages} near-empty skipped), {total_chunks} chunks -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()