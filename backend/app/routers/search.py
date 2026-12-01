from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import OperationalError, SQLAlchemyError
from app.database import get_db
from app.schemas import SearchRequest
from app.embedding import generate_embedding
from app.llm import generate_answer, LLMUnavailableError
from app.retrieval import retrieve_chunks
from app.reranker import rerank_chunks

router = APIRouter(prefix="/search", tags=["Search"])

@router.post("/")
def search_documents(
    request: SearchRequest,
    db: Session = Depends(get_db)
):
    try:
        query_embedding = generate_embedding(request.query)

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Embedding service is temporarily unavailable. Please try again later."
        )

    try:
        results = retrieve_chunks(
            db=db,
            query_embedding=query_embedding,
            limit=request.limit,
            threshold=0.75,
            document_id=request.document_id
        )

    except OperationalError:
        db.rollback()
        raise HTTPException(
            status_code=503,
            detail="Database service is unavailable. Please try again later."
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=503,
            detail="Database service is temporarily unavailable."
        )

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Search service is temporarily unavailable. Please try again later."
        )

    if results:
        try:
            ranked_results = rerank_chunks(request.query, results)

            results = [
                result
                for result, score in ranked_results[:request.top_k]
            ]
            
        except Exception:
            raise HTTPException(
                status_code=503,
                detail="Reranking service is temporarily unavailable. Please try again later."
            )

    if not results:
        return {
            "query": request.query,
            "limit": request.limit,
            "top_k": request.top_k,
            "answer": "I couldn't find relevant information in the uploaded documents.",
            "citations": [],
            "total_results": 0
        }

    context = ""

    for chunk, filename, distance_value in results:
        context += f"""
        Source: {filename}
        Page: {chunk.page_number}
        Content: {chunk.content}
        ---
        """

    prompt = f"""
        You are an AI research assistant.

        Answer the user's question using only the provided context.

        If the context does not contain enough information,
        say that you cannot find the answer in the uploaded documents.

        Do not invent facts or citations.

        Context:
        {context}

        Question:
        {request.query}

        Answer:
        """
    
    try:
        answer = generate_answer(prompt)
    except LLMUnavailableError:
        raise HTTPException(
            status_code=503,
            detail="The AI service is temporarily unavailable. Please try again later."
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to generate an answer."
        )

    return {
        "query": request.query,
        "limit": request.limit,
        "top_k": request.top_k,
        "answer": answer,
        "citations": [
            {
                "page_number": chunk.page_number,
                "document_id": str(chunk.document_id),
                "filename": filename,
                "distance_value": distance_value,
                "chunk_index": chunk.chunk_index,
                "content": chunk.content
            }
            for chunk, filename, distance_value in results
        ],
        "total_results": len(results)
    }