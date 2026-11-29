from fastapi import FastAPI
from app.routers.documents import router as documents_router
from app.routers.search import router as search_router
from app.routers.conversations import router as conversations_router

app = FastAPI(title="AI Research Assistant")

app.include_router(documents_router)
app.include_router(search_router)
app.include_router(conversations_router)

@app.get("/")
def root():
    return {"message": "AI Research Assistant API is running!"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}