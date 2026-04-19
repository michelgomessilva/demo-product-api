# =============================================================================
# MODELO DE DOMÍNIO: CATEGORIA
# =============================================================================
# Este módulo define a estrutura de dados que representa uma Categoria no
# sistema.
#
# CONCEITO — O que é "Categoria" neste domínio?
# -----------------------------------------------------------------------------
# Uma Categoria é um agrupamento lógico de produtos. Ela permite organizar
# o catálogo em seções como "Eletrônicos", "Roupas", "Alimentos", etc.
# Cada produto obrigatoriamente pertence a uma categoria.
#
# RELAÇÃO COM O PRODUTO:
#   - Um Produto pertence a UMA Categoria (FK category_id NOT NULL)
#   - Uma Categoria pode ter MUITOS Produtos (relação 1:N)
#   - Deletar uma Categoria com produtos vinculados é proibido (RESTRICT)
#
# RELAÇÃO COM PYDANTIC:
# Este modelo Pydantic NÃO é o mesmo que o modelo ORM (`CategoryModel`).
# O `CategoryModel` (em app/infrastructure/models/) mapeia a tabela do banco.
# Este `Category` define o contrato de domínio entre camadas da aplicação.
# A conversão entre os dois é feita automaticamente pelo `from_attributes=True`.
# =============================================================================

from datetime import datetime

from pydantic import BaseModel


class Category(BaseModel):
    """
    Representa uma categoria de produtos no sistema.

    Uma categoria agrupa produtos relacionados, facilitando a navegação
    e organização do catálogo. Todo produto deve estar vinculado a uma
    categoria existente.

    Exemplo de uso:
        categoria = Category(id=1, name="Eletrônicos",
                             description="Computadores, smartphones e acessórios",
                             created_at=datetime(2026, 4, 19, 10, 0, 0))
    """

    # Identificador único da categoria, gerado automaticamente pelo banco de
    # dados (PostgreSQL SERIAL). Nunca deve ser informado pelo cliente na criação.
    id: int

    # Nome da categoria. Tipo `str` sem restrições adicionais aqui —
    # as validações de tamanho ficam no Schema (CategoryCreate).
    name: str

    # Descrição da categoria, explicando que tipo de produtos ela contém.
    description: str

    # Data e hora em que a categoria foi cadastrada no sistema.
    # Gerado automaticamente pelo banco de dados (DEFAULT NOW()).
    # O tipo `datetime` do Python mapeia diretamente para `timestamp` do PostgreSQL.
    created_at: datetime
