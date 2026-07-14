from fastapi import FastAPI, Depends, HTTPException , Header
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
from app.rag_chain import ask_question
from pydantic import BaseModel
from app.database import Base, engine, get_db
from app.models import news
from app.models.schemas import NewsCreate, NewsResponse
from app.vectorstore import init_collection, get_embedding, qdrant_client, COLLECTION_NAME
from qdrant_client.models import PointStruct
import uuid
import os

Base.metadata.create_all(bind=engine)

app = FastAPI(title="SportPulse API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def verify_api_key(x_api_key: str = Header(...)):
    expected_key = os.getenv("API_SECRET_KEY")
    if x_api_key != expected_key:
        raise HTTPException(status_code=401, detail="Yanlış API key")

@app.on_event("startup")
def startup_event():
    init_collection()


@app.get("/health")
def health_check():
    return {"status": "ok", "message": "SportPulse API is running"}


@app.post("/news", response_model=NewsResponse)
def create_news(item: NewsCreate, db: Session = Depends(get_db)):
    existing = db.query(news.NewsRaw).filter(
        news.NewsRaw.source_url == item.source_url
    ).first()
    if existing:
        return existing
    db_news = news.NewsRaw(
        title=item.title,
        content=item.content,
        source_url=item.source_url,
        topic=item.topic,
        published_at=item.published_at,
    )
    db.add(db_news)
    db.commit()
    db.refresh(db_news)


    text_to_embed = f"{item.title}\n{item.content}"
    embedding = get_embedding(text_to_embed)

    qdrant_client.upsert(
        collection_name=COLLECTION_NAME,
        points=[
            PointStruct(
                id=str(uuid.uuid4()),
                vector=embedding,
                payload={
                    "news_id": db_news.id,
                    "title": item.title,
                    "content": item.content,
                    "topic": item.topic,
                    "source_url": item.source_url,
                }
            )
        ]
    )

    return db_news


@app.get("/news", response_model=List[NewsResponse])
def list_news(topic: str = None, db: Session = Depends(get_db)):
    query = db.query(news.NewsRaw)
    if topic:
        query = query.filter(news.NewsRaw.topic == topic)
    return query.order_by(news.NewsRaw.created_at.desc()).limit(50).all()

@app.post("/admin/backfill-qdrant")
def backfill_qdrant(db: Session = Depends(get_db)):
    all_news = db.query(news.NewsRaw).all()
    count = 0

    for item in all_news:
        text_to_embed = f"{item.title}\n{item.content}"
        embedding = get_embedding(text_to_embed)

        qdrant_client.upsert(
            collection_name=COLLECTION_NAME,
            points=[
                PointStruct(
                    id=str(uuid.uuid4()),
                    vector=embedding,
                    payload={
                        "news_id": item.id,
                        "title": item.title,
                        "content": item.content,
                        "topic": item.topic,
                        "source_url": item.source_url,
                    }
                )
            ]
        )
        count += 1

    return {"message": f"{count} xəbər Qdrant-a yazıldı."}

class AskRequest(BaseModel):
    question: str


@app.post("/ask")
def ask(request: AskRequest, api_key: str = Depends(verify_api_key)):
    result = ask_question(request.question)
    return result