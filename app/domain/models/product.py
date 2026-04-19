# =============================================================================
# MODELO DE DOMÍNIO: PRODUTO
# =============================================================================
# Este módulo define a estrutura de dados que representa um Produto no sistema.
#
# CONCEITO — O que é um "Model" neste projeto?
# -----------------------------------------------------------------------------
# Em arquiteturas em camadas, o "Model" representa a entidade de negócio pura,
# ou seja, como um produto existe dentro do sistema (seus campos e tipos).
# Ele NÃO contém regras de validação de entrada do usuário (isso é papel do
# Schema) e NÃO se preocupa com como os dados são salvos (isso seria o ORM).
#
# RELAÇÃO COM PYDANTIC:
# O Pydantic é uma biblioteca de validação de dados. Ao herdar de `BaseModel`,
# a classe `Product` ganha automaticamente:
#   - Validação de tipos ao instanciar o objeto
#   - Serialização/desserialização para JSON
#   - Representação legível (__repr__)
#   - Comparação por valor (__eq__)
#
# RELAÇÃO COM SQLAlchemy:
# Este modelo Pydantic NÃO é o mesmo que o modelo ORM (`ProductModel`).
# O `ProductModel` (em app/infrastructure/models/) mapeia a tabela do banco.
# Este `Product` define o contrato de domínio entre camadas da aplicação.
# A conversão entre os dois é feita automaticamente pelo `from_attributes=True`.
# =============================================================================

from datetime import datetime

from pydantic import BaseModel


class Product(BaseModel):
    """
    Representa um produto no sistema.

    Esta classe é a entidade central da API. Ela define todos os campos que
    um produto possui e seus respectivos tipos. O Pydantic valida os tipos
    automaticamente ao criar uma instância.

    Exemplo de uso:
        produto = Product(id=1, name="Teclado", description="Teclado mecânico",
                          price=299.90, stock=10,
                          created_at=datetime(2026, 4, 15, 22, 0, 0))
    """

    # Identificador único do produto, gerado automaticamente pelo banco de
    # dados (PostgreSQL SERIAL). Nunca deve ser informado pelo cliente na criação.
    id: int

    # Nome comercial do produto. Tipo `str` sem restrições adicionais aqui —
    # as validações de tamanho ficam no Schema (ProductCreate).
    name: str

    # Descrição detalhada do produto.
    description: str

    # Preço de venda. Usa `float` para representar valores monetários na API.
    # No banco de dados, o tipo é `numeric(10, 2)` para precisão exata.
    # O SQLAlchemy converte automaticamente entre `Decimal` (banco) e `float` (API).
    price: float

    # Quantidade de unidades disponíveis em estoque.
    # Um valor 0 significa "sem estoque", nunca negativo.
    stock: int

    # Identificador da categoria à qual este produto pertence.
    # Chave estrangeira que referencia `products.categories.id`.
    # Todo produto deve estar vinculado a uma categoria existente (NOT NULL).
    category_id: int

    # Data e hora em que o produto foi cadastrado no sistema.
    # Gerado automaticamente pelo banco de dados (DEFAULT NOW()).
    # O tipo `datetime` do Python mapeia diretamente para `timestamp` do PostgreSQL.
    created_at: datetime
