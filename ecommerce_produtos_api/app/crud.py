from sqlalchemy.orm import Session

from app.models import Produto
from app.schemas import ProdutoCreate


def listar_produtos(db: Session):
    return db.query(Produto).order_by(Produto.id).all()


def listar_produtos_ativos(db: Session):
    return (
        db.query(Produto)
        .filter(Produto.ativo.is_(True))
        .order_by(Produto.id)
        .all()
    )


def criar_produto(db: Session, produto: ProdutoCreate):
    novo_produto = Produto(
        nome=produto.nome,
        preco=produto.preco,
        estoque=produto.estoque,
        ativo=produto.ativo
    )

    db.add(novo_produto)
    db.commit()
    db.refresh(novo_produto)

    return novo_produto


def buscar_produto_por_id(db: Session, produto_id: int):
    return db.query(Produto).filter(Produto.id == produto_id).first()


def deletar_produto(db: Session, produto: Produto):
    db.delete(produto)
    db.commit()


def desativar_produto(db: Session, produto: Produto):
    produto.ativo = False
    db.commit()
    db.refresh(produto)

    return produto