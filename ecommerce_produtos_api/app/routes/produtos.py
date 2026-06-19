import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import crud
from app.dependencies import get_db
from app.schemas import ProdutoCreate, ProdutoResponse


router = APIRouter(
    prefix="/produtos",
    tags=["Produtos"]
)


@router.get("", response_model=List[ProdutoResponse], status_code=status.HTTP_200_OK)
def listar_produtos(db: Session = Depends(get_db)):
    return crud.listar_produtos(db)


@router.get("/ativos", response_model=List[ProdutoResponse], status_code=status.HTTP_200_OK)
def listar_produtos_ativos(db: Session = Depends(get_db)):
    return crud.listar_produtos_ativos(db)


@router.post("", response_model=ProdutoResponse, status_code=status.HTTP_201_CREATED)
def criar_produto(produto: ProdutoCreate, db: Session = Depends(get_db)):
    novo_produto = crud.criar_produto(db, produto)

    logging.info("Produto criado: id=%s nome=%s", novo_produto.id, novo_produto.nome)

    return novo_produto


@router.get("/{produto_id}", response_model=ProdutoResponse, status_code=status.HTTP_200_OK)
def buscar_produto(produto_id: int, db: Session = Depends(get_db)):
    produto = crud.buscar_produto_por_id(db, produto_id)

    if produto is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produto não encontrado."
        )

    return produto


@router.patch("/{produto_id}/desativar", response_model=ProdutoResponse, status_code=status.HTTP_200_OK)
def desativar_produto(produto_id: int, db: Session = Depends(get_db)):
    produto = crud.buscar_produto_por_id(db, produto_id)

    if produto is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produto não encontrado."
        )

    produto_desativado = crud.desativar_produto(db, produto)

    logging.info("Produto desativado: id=%s nome=%s", produto.id, produto.nome)

    return produto_desativado


@router.delete("/{produto_id}", status_code=status.HTTP_204_NO_CONTENT)
def deletar_produto(produto_id: int, db: Session = Depends(get_db)):
    produto = crud.buscar_produto_por_id(db, produto_id)

    if produto is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produto não encontrado."
        )

    crud.deletar_produto(db, produto)

    logging.info("Produto deletado: id=%s nome=%s", produto.id, produto.nome)

    return None