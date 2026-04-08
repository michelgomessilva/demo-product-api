# =============================================================================
# SCHEMAS DE ENTRADA E SAÍDA: PRODUTO
# =============================================================================
# Este módulo define os contratos de dados que a API expõe ao mundo externo:
# o que o cliente precisa enviar (ProductCreate) e o que ele receberá de volta
# (ProductResponse).
#
# CONCEITO — Model vs Schema
# -----------------------------------------------------------------------------
# | Model (app/models/)  | Define como o dado existe INTERNAMENTE no sistema. |
# |                      | Inclui campos internos como `id`.                   |
# |----------------------|----------------------------------------------------|
# | Schema (app/schemas/)| Define como o dado é EXPOSTO na API.               |
# |                      | Contém validações de entrada e controla o que       |
# |                      | o cliente vê na resposta.                           |
# -----------------------------------------------------------------------------
#
# Essa separação evita que campos internos (como `id` gerado pelo servidor)
# sejam aceitos ou expostos de forma incorreta pelo cliente.
# =============================================================================

from pydantic import BaseModel, Field

from app.models.product import Product


class ProductCreate(BaseModel):
    """
    Schema para CRIAÇÃO de um novo produto (corpo do POST /v1/products/).

    O cliente deve enviar um JSON com estes campos. O campo `id` não está aqui
    pois é gerado automaticamente pelo servidor — o cliente não o informa.

    O `Field(...)` é a forma do Pydantic de declarar validações e metadados
    em cada campo. O `...` (Ellipsis) significa que o campo é obrigatório.

    Exemplo de payload JSON válido:
        {
            "name": "Mouse Gamer",
            "description": "Mouse com sensor óptico de alta precisão",
            "price": 189.90,
            "stock": 50
        }
    """

    name: str = Field(
        # `...` torna o campo obrigatório (sem valor padrão)
        ...,
        # Número mínimo de caracteres aceitos. Abaixo disso, o Pydantic
        # rejeita a requisição com HTTP 422 Unprocessable Entity.
        min_length=3,
        # Número máximo de caracteres. Evita nomes absurdamente longos.
        max_length=100,
        # Descrição que aparece na documentação Swagger UI.
        description="Nome do produto",
    )

    description: str = Field(
        ...,
        # Força o cliente a enviar uma descrição minimamente informativa.
        min_length=10,
        max_length=500,
        description="Descrição do produto",
    )

    price: float = Field(
        ...,
        # `gt=0` significa "greater than 0" (estritamente maior que zero).
        # Isso impede preços zerados ou negativos.
        # Se quisesse permitir zero, usaria `ge=0` (greater than or equal).
        gt=0,
        description="Preço do produto",
    )

    stock: int = Field(
        ...,
        # `ge=0` significa "greater than or equal to 0".
        # Estoque pode ser zero (sem estoque), mas não negativo.
        ge=0,
        description="Estoque do produto",
    )


class ProductResponse(Product):
    """
    Schema para a RESPOSTA da API ao retornar um produto.

    Herda todos os campos de `Product` (incluindo `id`), garantindo que o
    cliente receba o produto completo após criar ou buscar um.

    Por que herdar de Product e não de ProductCreate?
    - ProductCreate não tem `id` (o cliente não o envia).
    - ProductResponse precisa incluir o `id` gerado pelo servidor.
    - Herdar de Product nos dá todos os campos, inclusive o `id`.

    A configuração `from_attributes=True` permite que o Pydantic construa
    este schema a partir de objetos que usam atributos (ao invés de dicts).
    Isso é essencial ao trabalhar com ORMs como SQLAlchemy, onde os dados
    vêm de objetos Python, não de dicionários.
    """

    model_config = {
        # Habilita a leitura de atributos de objetos Python (ex: obj.name)
        # além de dicionários (ex: {"name": "..."}). Necessário ao integrar
        # com ORMs no futuro sem precisar alterar este schema.
        "from_attributes": True
    }
