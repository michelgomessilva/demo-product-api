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
# =============================================================================

from pydantic import BaseModel


class Product(BaseModel):
    """
    Representa um produto no sistema.

    Esta classe é a entidade central da API. Ela define todos os campos que
    um produto possui e seus respectivos tipos. O Pydantic valida os tipos
    automaticamente ao criar uma instância.

    Exemplo de uso:
        produto = Product(id=1, name="Teclado", description="Teclado mecânico",
                          price=299.90, stock=10)
    """

    # Identificador único do produto, gerado automaticamente pela camada de
    # serviço. Nunca deve ser informado pelo cliente na criação.
    id: int

    # Nome comercial do produto. Tipo `str` sem restrições adicionais aqui —
    # as validações de tamanho ficam no Schema (ProductCreate).
    name: str

    # Descrição detalhada do produto.
    description: str

    # Preço de venda. Usa `float` para suportar centavos (ex: 29.99).
    # Em sistemas financeiros reais, considere usar `Decimal` para evitar
    # imprecisões de ponto flutuante (ex: 0.1 + 0.2 != 0.3 em float).
    price: float

    # Quantidade de unidades disponíveis em estoque.
    # Um valor 0 significa "sem estoque", nunca negativo.
    stock: int
