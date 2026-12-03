from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import OperationalError, SQLAlchemyError
from sqlalchemy import case

from app.database import get_db
from app.models import Conversation, Document, DocumentChunk, ChatMessage
from app.schemas import ConversationCreate, ChatMessageRequest
from app.embedding import generate_embedding
from app.retrieval import retrieve_chunks
from app.reranker import rerank_chunks
from app.llm import (
    generate_answer,
    generate_document_summary,
    classify_query_intent,
    LLMUnavailableError,
)
from datetime import datetime, timezone

router = APIRouter(prefix="/conversations", tags=["Conversations"])

@router.post("/")
def create_conversation(
    request: ConversationCreate,
    db: Session = Depends(get_db),
):
    document = (
        db.query(Document)
        .filter(Document.id == request.document_id)
        .first()
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    if document.status != "processed":
        raise HTTPException(
            status_code=400,
            detail="Document is not processed yet",
        )

    conversation = Conversation(
        title=request.title,
        document_id=document.id,
    )

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return {
        "id": str(conversation.id),
        "title": conversation.title,
        "document_id": str(conversation.document_id),
        "created_at": conversation.created_at,
    }

@router.get("/")
def list_conversations(db: Session = Depends(get_db)):
    conversations = (
        db.query(Conversation)
        .order_by(Conversation.updated_at.desc())
        .all()
    )

    return [
        {
            "id": str(conversation.id),
            "title": conversation.title,
            "document_id": (
                str(conversation.document_id)
                if conversation.document_id
                else None
            ),
            "created_at": conversation.created_at,
            "updated_at": conversation.updated_at,
        }
        for conversation in conversations
    ]

@router.get("/{conversation_id}")
def get_conversation(
    conversation_id: UUID,
    db: Session = Depends(get_db),
):
    conversation = (
        db.query(Conversation)
        .filter(Conversation.id == conversation_id)
        .first()
    )

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found",
        )

    return {
        "id": str(conversation.id),
        "title": conversation.title,
        "document_id": (
            str(conversation.document_id)
            if conversation.document_id
            else None
        ),
        "messages": [
            {
                "id": str(message.id),
                "role": message.role,
                "content": message.content,
                "created_at": message.created_at,
            }
            for message in conversation.messages
        ],
    }


@router.post("/{conversation_id}/messages")
def send_message(
    conversation_id: UUID,
    request: ChatMessageRequest,
    db: Session = Depends(get_db),
):
    # 1. Find conversation
    try:
        conversation = (
            db.query(Conversation)
            .filter(Conversation.id == conversation_id)
            .first()
        )

        if not conversation:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found",
            )

        if not conversation.document_id:
            raise HTTPException(
                status_code=400,
                detail="The source document was deleted. This conversation is read-only.",
            )

        document = (
            db.query(Document)
            .filter(Document.id == conversation.document_id)
            .first()
        )

        if not document or document.status != "processed":
            raise HTTPException(
                status_code=400,
                detail="The source document is unavailable or not processed.",
            )

    except OperationalError:
        db.rollback()
        raise HTTPException(
            status_code=503,
            detail="Database service is unavailable.",
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=503,
            detail="Database service is temporarily unavailable.",
        )

    # 2. Load previous conversation history
    try:
        history = (
            db.query(ChatMessage)
            .filter(ChatMessage.conversation_id == conversation.id)
            .order_by(
                ChatMessage.created_at.desc(),
                case(
                    (ChatMessage.role == "assistant", 0),
                    else_=1,
                ),
            )
            .limit(6)
            .all()
        )

        history.reverse()

    except OperationalError:
        db.rollback()
        raise HTTPException(
            status_code=503,
            detail="Database service is unavailable.",
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=503,
            detail="Database service is temporarily unavailable.",
        )

    is_first_message = not any(
        message.role == "user" for message in history
    )

    # 3. Retrieve document summary or normal PDF chunks
    try:
        query_intent = classify_query_intent(request.query)
    except LLMUnavailableError:
        raise HTTPException(
            status_code=503,
            detail="The AI service is temporarily unavailable.",
        )

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Unable to classify the query.",
        )

    if query_intent == "overview":
        try:
            summary_chunk = get_document_summary(
                db,
                conversation.document_id,
            )

            if summary_chunk is None:
                summary_chunk = create_document_summary(
                    db,
                    conversation.document_id,
                )

            results = []

            if summary_chunk:
                results = [
                    (
                        summary_chunk,
                        document.filename,
                        None,
                    )
                ]

        except LLMUnavailableError:
            db.rollback()
            raise HTTPException(
                status_code=503,
                detail="The AI service is temporarily unavailable.",
            )

        except OperationalError:
            db.rollback()
            raise HTTPException(
                status_code=503,
                detail="Database service is unavailable.",
            )

        except SQLAlchemyError:
            db.rollback()
            raise HTTPException(
                status_code=503,
                detail="Database service is temporarily unavailable.",
            )

        except Exception:
            db.rollback()
            raise HTTPException(
                status_code=503,
                detail="Unable to generate document summary.",
            )

    else:
        try:
            query_embedding = generate_embedding(request.query)
            
        except Exception:
            raise HTTPException(
                status_code=503,
                detail="Embedding service is temporarily unavailable.",
            )

        try:
            results = retrieve_chunks(
                db=db,
                query_embedding=query_embedding,
                limit=5,
                threshold=0.75,
                document_id=conversation.document_id,
            )

        except OperationalError:
            db.rollback()
            raise HTTPException(
                status_code=503,
                detail="Database service is unavailable.",
            )

        except SQLAlchemyError:
            db.rollback()
            raise HTTPException(
                status_code=503,
                detail="Database service is temporarily unavailable.",
            )

        except Exception:
            raise HTTPException(
                status_code=503,
                detail="Search service is temporarily unavailable.",
            )

    # 4. Rerank retrieved chunks
    if results and query_intent == "specific":
        try:
            ranked_results = rerank_chunks(request.query, results)

            results = [
                result
                for result, score in ranked_results[:2]
            ]

        except Exception:
            raise HTTPException(
                status_code=503,
                detail="Reranking service is temporarily unavailable.",
            )

    # 5. Prepare citations and PDF context
    citations = []
    context = ""

    for chunk, filename, distance_value in results:
        if chunk.chunk_type == "summary":
            context += f"""
            Source: {filename}
            Source type: AI-generated document summary
            Content: {chunk.content}
            ---
            """
        else:
            context += f"""
            Source: {filename}
            Page: {chunk.page_number}
            Content: {chunk.content}
            ---
            """

        citations.append({
            "page_number": (
                chunk.page_number
                if chunk.chunk_type == "content"
                else None
            ),
            "document_id": str(chunk.document_id),
            "filename": filename,
            "distance_value": distance_value,
            "chunk_index": chunk.chunk_index,
            "chunk_type": chunk.chunk_type,
            "content": chunk.content,
        })

    # 6. Build conversation history
    history_context = "\n".join(
        f"{message.role.capitalize()}: {message.content}"
        for message in history
    )

    # 7. Generate answer using Gemma
    if not results:
        answer = (
            "I couldn't find relevant information "
            "in the linked document."
        )

    else:
        prompt = f"""
        You are an AI research assistant.

        Answer the user's question using only the
        information in the provided document context.

        Use the previous conversation messages to
        understand follow-up questions.

        Do not treat previous assistant responses as
        verified source information.

        If the document context does not contain enough
        information to answer, say so.

        Do not invent facts or citations.

        Previous conversation:
        {history_context}

        Document context:
        {context}

        Current question:
        {request.query}

        Answer:
        """

        try:
            answer = generate_answer(prompt)

        except LLMUnavailableError:
            raise HTTPException(
                status_code=503,
                detail="The AI service is temporarily unavailable.",
            )

        except Exception:
            raise HTTPException(
                status_code=503,
                detail="Unable to generate an answer.",
            )

    # 8. Generate title using Gemma for the first question
    if is_first_message:
        fallback_title = request.query[:50].strip()

        title_prompt = f"""
        Generate a short, meaningful title for a
        conversation based on this question:

        {request.query}

        Return only the title.
        Maximum 6 words.
        Do not include quotation marks.
        """

        try:
            generated_title = generate_answer(title_prompt)
            generated_title = generated_title.strip().strip("\"'")

            conversation.title = (
                generated_title[:255]
                if generated_title
                else fallback_title
            )

        except Exception:
            conversation.title = fallback_title

    # 9. Save both messages in one transaction
    user_message = ChatMessage(
        conversation_id=conversation.id,
        role="user",
        content=request.query,
    )

    assistant_message = ChatMessage(
        conversation_id=conversation.id,
        role="assistant",
        content=answer,
    )

    conversation.updated_at = datetime.now(timezone.utc)

    try:
        db.add_all([user_message, assistant_message])
        db.commit()

        db.refresh(user_message)
        db.refresh(assistant_message)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=503,
            detail="Unable to save conversation messages.",
        )

    # 10. Return response
    return {
        "conversation_id": str(conversation.id),
        "title": conversation.title,
        "user_message": {
            "id": str(user_message.id),
            "role": user_message.role,
            "content": user_message.content,
            "created_at": user_message.created_at,
        },
        "assistant_message": {
            "id": str(assistant_message.id),
            "role": assistant_message.role,
            "content": assistant_message.content,
            "created_at": assistant_message.created_at,
        },
        "citations": citations,
        "total_results": len(results),
    }

def get_document_summary(db, document_id):
    return (
        db.query(DocumentChunk)
        .filter(
            DocumentChunk.document_id == document_id,
            DocumentChunk.chunk_type == "summary",
        )
        .first()
    )

def create_document_summary(db, document_id):
    # Get original document chunks
    chunks = (
        db.query(DocumentChunk)
        .filter(
            DocumentChunk.document_id == document_id,
            DocumentChunk.chunk_type == "content",
        )
        .order_by(DocumentChunk.chunk_index)
        .all()
    )

    if not chunks:
        return None

    # Combine original content
    document_text = "\n\n".join(
        chunk.content for chunk in chunks
    )

    # Generate summary using Gemma
    summary = generate_document_summary(document_text).strip()

    if not summary:
        raise ValueError("Generated summary is empty.")

    # Generate summary embedding
    embedding = generate_embedding(summary)

    # Assign the next available chunk index
    last_chunk = (
        db.query(DocumentChunk)
        .filter(DocumentChunk.document_id == document_id)
        .order_by(DocumentChunk.chunk_index.desc())
        .first()
    )

    next_index = last_chunk.chunk_index + 1 if last_chunk else 0

    # Save summary as a special chunk
    summary_chunk = DocumentChunk(
        document_id=document_id,
        content=summary,
        page_number=0,
        chunk_index=next_index,
        embedding=embedding,
        chunk_type="summary",
    )

    db.add(summary_chunk)
    db.commit()
    db.refresh(summary_chunk)

    return summary_chunk