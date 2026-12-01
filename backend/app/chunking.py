def chunk_text(
    text: str,
    page_number: int,
    chunk_size: int = 150,
    overlap: int = 30
) -> list[dict]:

    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid chunk_size or overlap")

    words = text.split()
    chunks = []

    start = 0

    while start < len(words):
        end = start + chunk_size

        chunks.append({
            "content": " ".join(words[start:end]),
            "page_number": page_number,
            "chunk_index": len(chunks)
        })

        start += chunk_size - overlap

    return chunks