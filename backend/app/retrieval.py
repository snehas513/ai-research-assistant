from app.models import DocumentChunk, Document

def retrieve_chunks(
    db,
    query_embedding,
    limit=5,
    threshold=0.75,
    document_id=None
):    
    distance = DocumentChunk.embedding.cosine_distance(query_embedding)

    query = (
        db.query(
            DocumentChunk,
            Document.filename,
            distance.label("distance")
        )
        .join(Document)
        .filter(Document.status == "processed")
        .filter(DocumentChunk.chunk_type == "content")
        .filter(distance < threshold)
    )

    if document_id:
        query = query.filter(
            DocumentChunk.document_id == document_id
        )
      
    results = (
        query
        .order_by(distance)
        .limit(limit)
        .all()
    )

    return results

    