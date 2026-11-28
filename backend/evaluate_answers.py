from app.database import SessionLocal
from app.embedding import generate_embedding
from app.retrieval import retrieve_chunks
from app.reranker import rerank_chunks
from app.llm import generate_answer
from evaluation_cases import evaluation_cases

db = SessionLocal()

top_k = 2

try:
    for case in evaluation_cases:
      query = case["query"]

      print(f"\nQuestion: {query}")
      print(f"Expected answer: {case['expected_answer']}")

      query_embedding = generate_embedding(query)

      results = retrieve_chunks(
          db=db,
          query_embedding=query_embedding,
          limit=10,
          threshold=0.75,
          # document_id="08750849-9164-4654-8af8-2b97873e3cb7"
          # document_id="bfd749bb-40d8-4ad2-ba61-1d5dab005f27"
          document_id=case.get("document_id")
      )

      if results:
        print("Retrieved candidates:")

        for chunk, filename, distance in results:
            print(
                f"Chunk: {chunk.chunk_index}, "
                f"Cosine distance: {distance:.4f}"
            )
        ranked_results = rerank_chunks(query, results)

        results = [
            result
            for result, score in ranked_results[:top_k]
        ]

      if not results:
          answer = "I couldn't find relevant information in the uploaded documents."

      else:
          context = ""

          for chunk, filename, distance_value in results:
              context += f"""
              Source: {filename}
              Page: {chunk.page_number}
              Content: {chunk.content}
              ---
              """

          print("Context sent to Gemma:")
          print(context)

          prompt = f"""
          You are an AI research assistant.

          Answer the user's question using only the provided context.

          Before answering, verify that the context contains
          enough information to answer the specific question.

          A mention of a topic alone is not sufficient evidence.

          If the context only mentions the topics but does not
          provide the information needed to answer the question,
          abstain and say that you cannot find the answer in
          the uploaded documents.

          Do not invent facts or citations.

          Cover all relevant aspects of the question.
          Do not omit important details from the provided context.
          When comparing multiple approaches, explain the key differences,
          advantages, and disadvantages of each approach where available.

          Context:
          {context}

          Question:
          {query}

          Answer:
          """

          answer = generate_answer(prompt)

      print(f"Generated answer: {answer}")
      
      print("-" * 60)


finally:
    db.close()