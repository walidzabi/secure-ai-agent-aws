"""Builds the search index: read docs, chunk them, embed chunks, save with access labels."""
import json
from pathlib import Path

import numpy as np
from pypdf import PdfReader

from model_client import embed_texts

DOCS_DIR = Path("docs")
INDEX_DIR = Path("index")
CHUNK_SIZE = 800      # characters per chunk
CHUNK_OVERLAP = 100   # characters shared between neighboring chunks
SENSITIVE_COLUMNS = {"Salary"}  # table columns the assistant never needs


def read_text(path):
    """Return the plain text of a PDF or text file."""
    if path.suffix == ".pdf":
        reader = PdfReader(path)
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    return path.read_text(encoding="utf-8")


def remove_columns(text):
    """Drop sensitive table columns before anything is embedded or saved."""
    lines = []
    drop = None  # column positions to remove; None means we're not inside a table
    for line in text.split("\n"):
        if not line.strip().startswith("|"):
            drop = None
            lines.append(line)
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if drop is None:  # first row of a table holds the column names
            drop = {i for i, name in enumerate(cells) if name in SENSITIVE_COLUMNS}
        kept = [c for i, c in enumerate(cells) if i not in drop]
        lines.append("| " + " | ".join(kept) + " |")
    return "\n".join(lines)


def chunk_text(text, size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    """Split text into overlapping chunks."""
    chunks = []
    start = 0
    while start < len(text):
        chunk = text[start:start + size].strip()
        if chunk:
            chunks.append(chunk)
        start += size - overlap
    return chunks


def main():
    labels = json.loads((DOCS_DIR / "manifest.json").read_text())

    records = []
    for filename, access in labels.items():
        path = DOCS_DIR / filename
        if not path.exists():
            print(f"Skipping missing file: {filename}")
            continue
        # Remove sensitive columns first, so they never reach the embedding provider or the index
        for i, chunk in enumerate(chunk_text(remove_columns(read_text(path)))):
            records.append({
                "id": f"{filename}#{i}",
                "source": filename,
                "access": access,
                "text": chunk,
            })
    print(f"Created {len(records)} chunks from {len(labels)} documents")

    vectors = embed_texts([r["text"] for r in records], input_type="document")
    vectors = vectors / np.linalg.norm(vectors, axis=1, keepdims=True)  # unit length, so dot product = cosine similarity

    INDEX_DIR.mkdir(exist_ok=True)
    np.save(INDEX_DIR / "vectors.npy", vectors)
    (INDEX_DIR / "chunks.json").write_text(json.dumps(records, indent=2))
    print(f"Saved {len(vectors)} vectors ({vectors.shape[1]} dimensions) to {INDEX_DIR}/")


if __name__ == "__main__":
    main()