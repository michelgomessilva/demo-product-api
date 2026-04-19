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
#
# ALINHAMENTO COM O BANCO DE DADOS:
# As validações dos schemas devem estar alinhadas com as restrições da tabela
# PostgreSQL para evitar inconsistências. Por exemplo:
#   - `name` é `varchar(200)` no banco → max_length=200 no schema
#   - `description` é `text` no banco (sem limite) → sem max_length no schema
# =============================================================================

from pydantic import BaseModel, ConfigDict, Field

from app.api.schemas.category import CategorySummaryResponse
from app.domain.models.product import Product


class ProductCreate(BaseModel):
    """
    Schema para CRIAÇÃO de um novo produto (corpo do POST /v1/products/).

    O cliente deve enviar um JSON com estes campos. O campo `id` não está aqui
    pois é gerado automaticamente pelo servidor — o cliente não o informa.
    O campo `created_at` também é omitido pois é gerado pelo banco de dados.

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
        # Alinhado com `varchar(200)` da coluna `name` no PostgreSQL.
        # Se o schema permitisse mais que 200, o banco rejeitaria a inserção.
        max_length=200,
        # Descrição que aparece na documentação Swagger UI.
        description="Nome do produto",
    )

    description: str = Field(
        ...,
        # Força o cliente a enviar uma descrição minimamente informativa.
        min_length=10,
        # Sem `max_length` porque a coluna `description` no PostgreSQL é do
        # tipo `text`, que não possui limite fixo de tamanho.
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

    category_id: int = Field(
        ...,
        # `gt=0` garante que o ID seja um inteiro positivo válido.
        gt=0,
        description="ID da categoria à qual o produto pertence",
    )


class ProductUpdate(BaseModel):
    """
    Schema para ATUALIZAÇÃO COMPLETA de um produto (corpo do PUT /v1/products/{id}).

    Funciona de forma similar ao `ProductCreate`: todos os campos são obrigatórios.
    A diferença é semântica — este schema é usado para SUBSTITUIR todos os dados
    de um produto existente, enquanto `ProductCreate` é para criar um novo.

    Em APIs REST, o verbo PUT indica "substitua o recurso inteiro por este novo".
    Isso significa que TODOS os campos devem ser enviados, mesmo aqueles que
    não mudaram.

    Exemplo de payload JSON válido:
        {
            "name": "Mouse Gamer Pro",
            "description": "Mouse com sensor óptico de altíssima precisão",
            "price": 249.90,
            "stock": 30
        }
    """

    name: str = Field(
        # `...` torna o campo obrigatório (sem valor padrão)
        ...,
        # Número mínimo de caracteres aceitos. Abaixo disso, o Pydantic
        # rejeita a requisição com HTTP 422 Unprocessable Entity.
        min_length=3,
        # Alinhado com `varchar(200)` da coluna `name` no PostgreSQL.
        max_length=200,
        # Descrição que aparece na documentação Swagger UI.
        description="Nome do produto",
    )

    description: str = Field(
        ...,
        # Força o cliente a enviar uma descrição minimamente informativa.
        min_length=10,
        # Sem `max_length` porque a coluna `description` é `text` no PostgreSQL.
        description="Descrição do produto",
    )

    price: float = Field(
        ...,
        # `gt=0` significa "greater than 0" (estritamente maior que zero).
        # Isso impede preços zerados ou negativos.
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

    category_id: int = Field(
        ...,
        gt=0,
        description="ID da categoria à qual o produto pertence",
    )


class ProductPatch(BaseModel):
    """
    Schema para ATUALIZAÇÃO PARCIAL de um produto (corpo do PATCH /v1/products/{id}).

    Diferente do PUT, o PATCH permite enviar APENAS os campos que se deseja alterar.
    Os campos não enviados (ou enviados como `null`) serão ignorados, mantendo
    seus valores atuais.

    O `Optional[tipo]` (equivalente a `tipo | None`) indica que o campo pode ser
    `None`. O `default=None` faz com que campos omitidos no JSON recebam `None`
    automaticamente, em vez de causar um erro de validação.

    Exemplo de payload JSON válido (alterando apenas o preço):
        {
            "price": 199.90
        }
    """

    name: str | None = Field(
        # `default=None` torna o campo opcional. Se o cliente não enviá-lo
        # no JSON, o Pydantic atribui `None` automaticamente (sem erro 422).
        default=None,
        # As validações de tamanho só se aplicam quando o campo É enviado.
        # Se o valor for `None` (omitido), essas regras são ignoradas.
        min_length=3,
        # Alinhado com `varchar(200)` da coluna `name` no PostgreSQL.
        max_length=200,
        description="Nome do produto",
    )

    description: str | None = Field(
        default=None,
        # Força uma descrição minimamente informativa, apenas quando enviada.
        min_length=10,
        # Sem `max_length` porque a coluna `description` é `text` no PostgreSQL.
        description="Descrição do produto",
    )

    price: float | None = Field(
        default=None,
        # `gt=0` garante que, se o preço for enviado, ele seja positivo.
        # Omitir o campo é permitido (mantém o valor atual).
        gt=0,
        description="Preço do produto",
    )

    stock: int | None = Field(
        default=None,
        # `ge=0` valida que o estoque não seja negativo, quando enviado.
        ge=0,
        description="Estoque do produto",
    )

    category_id: int | None = Field(
        default=None,
        gt=0,
        description="ID da categoria à qual o produto pertence",
    )


class ProductResponse(Product):
    """
    Schema para a RESPOSTA da API ao retornar um produto.

    Herda todos os campos de `Product` (incluindo `id`, `category_id` e
    `created_at`), e adiciona o objeto `category` aninhado com os dados
    básicos da categoria vinculada.

    Por que herdar de Product e não de ProductCreate?
    - ProductCreate não tem `id` nem `created_at` (o cliente não os envia).
    - ProductResponse precisa incluir esses campos gerados pelo servidor/banco.
    - Herdar de Product nos dá todos os campos automaticamente.

    A configuração `from_attributes=True` permite que o Pydantic construa
    este schema a partir de objetos SQLAlchemy (que usam atributos, não dicts).
    Sem isso, a conversão de `ProductModel` (ORM) para `ProductResponse`
    (Pydantic) falharia com erro de validação.

    O campo `category` é populado automaticamente pelo SQLAlchemy graças ao
    `relationship(..., lazy="joined")` definido no `ProductModel`. Quando o
    produto é carregado do banco, a categoria já vem junto via JOIN.
    """

    # Objeto resumido da categoria vinculada ao produto.
    # Populado pelo SQLAlchemy via `relationship("CategoryModel", lazy="joined")`.
    # O `CategorySummaryResponse` expõe apenas `id`, `name` e `created_at`.
    category: CategorySummaryResponse

    model_config = ConfigDict(
        # Habilita a leitura de atributos de objetos Python (ex: obj.name)
        # além de dicionários. Essencial para converter objetos SQLAlchemy
        # (ProductModel) em respostas Pydantic (ProductResponse), incluindo
        # o atributo `category` que é um objeto relacionado (CategoryModel).
        from_attributes=True
    )
