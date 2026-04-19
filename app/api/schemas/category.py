# =============================================================================
# SCHEMAS DE ENTRADA E SAÍDA: CATEGORIA
# =============================================================================
# Este módulo define os contratos de dados que a API expõe para a entidade
# Categoria: o que o cliente precisa enviar (CategoryCreate) e o que
# ele receberá de volta (CategoryResponse).
#
# SCHEMAS DEFINIDOS:
#   - CategoryCreate   → corpo do POST /v1/categories/
#   - CategoryUpdate   → corpo do PUT /v1/categories/{id}
#   - CategoryPatch    → corpo do PATCH /v1/categories/{id}
#   - CategoryResponse → resposta de todos os endpoints de categoria
#
# ALINHAMENTO COM O BANCO DE DADOS:
# As validações dos schemas devem estar alinhadas com as restrições da tabela
# `products.categories` no PostgreSQL:
#   - `name` é `varchar(200)` no banco → max_length=200 no schema
#   - `description` é `text` no banco (sem limite) → sem max_length no schema
# =============================================================================

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.domain.models.category import Category


class CategoryCreate(BaseModel):
    """
    Schema para CRIAÇÃO de uma nova categoria (corpo do POST /v1/categories/).

    O cliente deve enviar um JSON com estes campos. O campo `id` não está aqui
    pois é gerado automaticamente pelo servidor. O campo `created_at` também é
    omitido pois é gerado pelo banco de dados.

    Exemplo de payload JSON válido:
        {
            "name": "Eletrônicos",
            "description": "Computadores, smartphones e acessórios tecnológicos"
        }
    """

    name: str = Field(
        # `...` torna o campo obrigatório (sem valor padrão)
        ...,
        # Mínimo de 3 caracteres para garantir nomes com significado.
        min_length=3,
        # Alinhado com `varchar(200)` da coluna `name` no PostgreSQL.
        max_length=200,
        # Descrição que aparece na documentação Swagger UI.
        description="Nome da categoria",
    )

    description: str = Field(
        ...,
        # Força o cliente a enviar uma descrição minimamente informativa.
        min_length=10,
        # Sem `max_length` porque a coluna `description` no PostgreSQL é do
        # tipo `text`, que não possui limite fixo de tamanho.
        description="Descrição da categoria",
    )


class CategoryUpdate(BaseModel):
    """
    Schema para ATUALIZAÇÃO COMPLETA de uma categoria (corpo do PUT /v1/categories/{id}).

    Em APIs REST, o verbo PUT indica "substitua o recurso inteiro por este novo".
    Isso significa que TODOS os campos devem ser enviados, mesmo os não alterados.

    Exemplo de payload JSON válido:
        {
            "name": "Eletrônicos & Gadgets",
            "description": "Computadores, smartphones, tablets e acessórios"
        }
    """

    name: str = Field(
        ...,
        min_length=3,
        max_length=200,
        description="Nome da categoria",
    )

    description: str = Field(
        ...,
        min_length=10,
        description="Descrição da categoria",
    )


class CategoryPatch(BaseModel):
    """
    Schema para ATUALIZAÇÃO PARCIAL de uma categoria (corpo do PATCH /v1/categories/{id}).

    Diferente do PUT, o PATCH permite enviar APENAS os campos que se deseja alterar.
    Os campos não enviados serão ignorados, mantendo seus valores atuais.

    Exemplo de payload JSON válido (alterando apenas o nome):
        {
            "name": "Informática"
        }
    """

    name: str | None = Field(
        # `default=None` torna o campo opcional. Se omitido no JSON,
        # o Pydantic atribui `None` automaticamente (sem erro 422).
        default=None,
        min_length=3,
        max_length=200,
        description="Nome da categoria",
    )

    description: str | None = Field(
        default=None,
        min_length=10,
        description="Descrição da categoria",
    )


class CategoryResponse(Category):
    """
    Schema para a RESPOSTA da API ao retornar uma categoria.

    Herda todos os campos de `Category` (incluindo `id` e `created_at`),
    garantindo que o cliente receba a categoria completa após criar ou buscar uma.

    A configuração `from_attributes=True` permite que o Pydantic construa
    este schema a partir de objetos SQLAlchemy (que usam atributos, não dicts).
    Sem isso, a conversão de `CategoryModel` (ORM) para `CategoryResponse`
    (Pydantic) falharia com erro de validação.
    """

    model_config = ConfigDict(
        # Habilita a leitura de atributos de objetos Python (ex: obj.name)
        # além de dicionários. Essencial para converter objetos SQLAlchemy
        # (CategoryModel) em respostas Pydantic (CategoryResponse).
        from_attributes=True
    )


class CategorySummaryResponse(BaseModel):
    """
    Schema resumido de categoria para uso em respostas de outras entidades.

    Utilizado dentro de `ProductResponse` para exibir os dados básicos da
    categoria vinculada ao produto, sem retornar todos os campos da categoria.

    Inclui apenas `id` e `name` — suficiente para o cliente identificar
    e exibir a categoria. Para detalhes completos, use GET /v1/categories/{id}.

    Exemplo de uso em ProductResponse:
        {
            "id": 1,
            "name": "Notebook Dell",
            ...,
            "category_id": 3,
            "category": {
                "id": 3,
                "name": "Eletrônicos"
            }
        }
    """

    id: int
    name: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
