import os

os.environ["DATABASE_URL"] = "postgresql+psycopg2://postgres:postgres@localhost:5433/ecommerce_test"
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.dependencies import get_db
from app.main import app

TEST_DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://postgres:postgres@localhost:5433/ecommerce_test"
)

engine_test = create_engine(TEST_DATABASE_URL)

TestingSessionLocal = sessionmaker(
    bind=engine_test,
    autocommit=False,
    autoflush=False
)


@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine_test)
    Base.metadata.create_all(bind=engine_test)

    def override_get_db():
        db = TestingSessionLocal()

        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine_test)


@pytest.fixture()
def produto_existente(client):
    payload = {
        "nome": "Mouse Gamer",
        "preco": 150.0,
        "estoque": 10,
        "ativo": True
    }

    resposta = client.post("/produtos", json=payload)

    return resposta.json()