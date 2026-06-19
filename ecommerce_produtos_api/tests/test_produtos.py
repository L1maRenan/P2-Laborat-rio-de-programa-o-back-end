import pytest


def test_health_check(client):
    resposta = client.get("/health")

    assert resposta.status_code == 200
    assert resposta.json() == {"status": "ok"}


def test_listar_produtos_banco_vazio(client):
    resposta = client.get("/produtos")

    assert resposta.status_code == 200
    assert resposta.json() == []


def test_criar_produto(client):
    payload = {
        "nome": "Teclado Mecânico",
        "preco": 250.0,
        "estoque": 5,
        "ativo": True
    }

    resposta = client.post("/produtos", json=payload)
    dados = resposta.json()

    assert resposta.status_code == 201
    assert dados["id"] is not None
    assert dados["nome"] == "Teclado Mecânico"
    assert dados["preco"] == 250.0
    assert dados["estoque"] == 5
    assert dados["ativo"] is True


def test_criar_produto_verifica_persistencia(client):
    payload = {
        "nome": "Monitor",
        "preco": 900.0,
        "estoque": 3
    }

    resposta_criacao = client.post("/produtos", json=payload)
    produto_id = resposta_criacao.json()["id"]

    resposta_busca = client.get(f"/produtos/{produto_id}")

    assert resposta_busca.status_code == 200
    assert resposta_busca.json()["nome"] == "Monitor"


def test_criar_produto_aparece_na_listagem(client):
    payload = {
        "nome": "Webcam",
        "preco": 180.0,
        "estoque": 8
    }

    client.post("/produtos", json=payload)

    resposta = client.get("/produtos")
    dados = resposta.json()

    assert resposta.status_code == 200
    assert len(dados) == 1
    assert dados[0]["nome"] == "Webcam"


def test_buscar_produto_por_id_sucesso(client, produto_existente):
    produto_id = produto_existente["id"]

    resposta = client.get(f"/produtos/{produto_id}")

    assert resposta.status_code == 200
    assert resposta.json()["id"] == produto_id
    assert resposta.json()["nome"] == "Mouse Gamer"


def test_buscar_produto_id_inexistente(client):
    resposta = client.get("/produtos/999")

    assert resposta.status_code == 404
    assert resposta.json()["detail"] == "Produto não encontrado."


def test_deletar_produto(client, produto_existente):
    produto_id = produto_existente["id"]

    resposta = client.delete(f"/produtos/{produto_id}")

    assert resposta.status_code == 204
    assert resposta.content == b""


def test_deletar_produto_confirma_remocao(client, produto_existente):
    produto_id = produto_existente["id"]

    resposta_delete = client.delete(f"/produtos/{produto_id}")
    resposta_get = client.get(f"/produtos/{produto_id}")

    assert resposta_delete.status_code == 204
    assert resposta_get.status_code == 404


def test_deletar_produto_inexistente(client):
    resposta = client.delete("/produtos/999")

    assert resposta.status_code == 404
    assert resposta.json()["detail"] == "Produto não encontrado."


@pytest.mark.parametrize(
    "payload",
    [
        {"nome": "", "preco": 100.0, "estoque": 1},
        {"nome": "   ", "preco": 100.0, "estoque": 1},
        {"nome": "Produto inválido", "preco": 0, "estoque": 1},
        {"nome": "Produto inválido", "preco": -10, "estoque": 1},
        {"nome": "Produto inválido", "preco": 100.0, "estoque": -1},
        {"preco": 100.0, "estoque": 1},
        {"nome": "Produto sem preço", "estoque": 1},
    ]
)
def test_criar_produto_payloads_invalidos(client, payload):
    resposta = client.post("/produtos", json=payload)

    assert resposta.status_code == 422


def test_banco_isolado_entre_testes(client):
    resposta = client.get("/produtos")

    assert resposta.status_code == 200
    assert resposta.json() == []


def test_listar_produtos_ativos(client):
    client.post(
        "/produtos",
        json={
            "nome": "Produto Ativo",
            "preco": 100.0,
            "estoque": 5,
            "ativo": True
        }
    )

    client.post(
        "/produtos",
        json={
            "nome": "Produto Inativo",
            "preco": 80.0,
            "estoque": 2,
            "ativo": False
        }
    )

    resposta = client.get("/produtos/ativos")
    dados = resposta.json()

    assert resposta.status_code == 200
    assert len(dados) == 1
    assert dados[0]["nome"] == "Produto Ativo"
    assert dados[0]["ativo"] is True


def test_desativar_produto(client, produto_existente):
    produto_id = produto_existente["id"]

    resposta = client.patch(f"/produtos/{produto_id}/desativar")

    assert resposta.status_code == 200
    assert resposta.json()["ativo"] is False


def test_desativar_produto_inexistente(client):
    resposta = client.patch("/produtos/999/desativar")

    assert resposta.status_code == 404
    assert resposta.json()["detail"] == "Produto não encontrado."