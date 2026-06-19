import logging

from fastapi import FastAPI, status

from app.database import Base, engine
from app.routes.produtos import router as produtos_router


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="E-commerce Produtos API",
    description="API REST para gerenciamento de produtos com FastAPI, SQLAlchemy, PostgreSQL, Docker e Pytest.",
    version="1.0.0"
)


@app.get("/health", status_code=status.HTTP_200_OK)
def health_check():
    return {"status": "ok"}


app.include_router(produtos_router)