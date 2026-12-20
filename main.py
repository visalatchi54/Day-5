from pypdf import PdfReader
import json
from pathlib import Path
PDF_PATH = "msc_syllabus.pdf"
CHUNK_SIZE = 500
OVERLAP = 100
def extract_pages(pdf_path):
    reader = PdfReader(pdf_path)
    pages = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        text = " ".join(text.split())  # basic whitespace cleanup
        if text:
            pages.append({
                "source": Path(pdf_path).name,
                "page": page_number,
                "text": text
            })
    return pages
def make_chunks(pages, chunk_size=CHUNK_SIZE, overlap=OVERLAP):
    if overlap >= chunk_size:
        raise ValueError("OVERLAP must be smaller than CHUNK_SIZE")
    chunks = []
    step = chunk_size - overlap
    chunk_id = 1
    for item in pages:
        text = item["text"]
        for start in range(0, len(text), step):
            piece = text[start:start + chunk_size].strip()
            if not piece:
                continue
            chunks.append({
                "chunk_id": chunk_id,
                "source": item["source"],
                "page": item["page"],
                "start_char": start,
                "end_char": min(start + chunk_size, len(text)),
                "text": piece
            })
            chunk_id += 1
            if start + chunk_size >= len(text):
                break
    return chunks
if __name__ == "__main__":
    pages = extract_pages(PDF_PATH)
    chunks = make_chunks(pages)
    with open("syllabus_chunks.json", "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)
    print(f"Pages with extractable text: {len(pages)}")
    print(f"Chunks created: {len(chunks)}")
    if chunks:
        print("\nFirst chunk metadata:")
        print({k: v for k, v in chunks[0].items() if k != "text"})
        print("\nFirst chunk preview:")
        print(chunks[0]["text"][:250])