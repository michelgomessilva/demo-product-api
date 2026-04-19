# =============================================================================
# ROTEADOR DE CATEGORIAS
# =============================================================================
# Este módulo define todas as rotas (endpoints) HTTP relacionadas a categorias.
#
# RESPONSABILIDADE DESTA CAMADA:
#   - Receber e validar a requisição HTTP
#   - Injetar dependências (repositório de categorias)
#   - Chamar o serviço correto
#   - Retornar a resposta com o formato e status code adequados
#   - NÃO implementar lógica de negócio (isso é papel do service)
#
# CADEIA DE DEPENDÊNCIAS:
#   get_db() → Session → get_category_repository() → CategoryRepositoryImpl
#
# ENDPOINTS DISPONÍVEIS:
#   GET    /v1/categories/          → Lista todas as categorias
#   POST   /v1/categories/          → Cria uma nova categoria (201 Created)
#   GET    /v1/categories/{id}      → Busca uma categoria pelo ID
#   PUT    /v1/categories/{id}      → Atualiza completamente uma categoria
#   PATCH  /v1/categories/{id}      → Atualiza parcialmente uma categoria
#   DELETE /v1/categories/{id}      → Remove uma categoria (409 se tiver produtos)
# =============================================================================

from fastapi import APIRouter, Depends

from app.api.schemas.category import (
    CategoryCreate,
    CategoryPatch,
    CategoryResponse,
    CategoryUpdate,
)
from app.application.services import category_services
from app.domain.repositories.category_repository import CategoryRepositoryInterface
from app.infrastructure.repositories.category_repository_impl import (
    get_category_repository,
)

# -----------------------------------------------------------------------------
# Criação do roteador com prefixo e tag
# -----------------------------------------------------------------------------
router = APIRouter(
    # Todas as rotas deste router serão prefixadas com "/v1/categories".
    prefix="/v1/categories",
    # A tag agrupa as rotas na documentação Swagger UI (/docs).
    tags=["Categories"],
)


# -----------------------------------------------------------------------------
# GET /v1/categories/ — Lista todas as categorias
# -----------------------------------------------------------------------------
@router.get(
    "/",
    response_model=list[CategoryResponse],
    summary="Listar todas as categorias",
)
def list_categories(
    repository: CategoryRepositoryInterface = Depends(get_category_repository),
):
    """
    Retorna uma lista com todas as categorias cadastradas.

    - Se não houver categorias, retorna uma lista vazia `[]`.
    - Status code de sucesso: **200 OK**
    """
    return category_services.get_all_categories(repository)


# -----------------------------------------------------------------------------
# POST /v1/categories/ — Cria uma nova categoria
# -----------------------------------------------------------------------------
@router.post(
    "/",
    response_model=CategoryResponse,
    # HTTP 201 Created é o status code semanticamente correto para criação
    # de um novo recurso.
    status_code=201,
    summary="Criar uma nova categoria",
)
def create_category(
    body: CategoryCreate,
    repository: CategoryRepositoryInterface = Depends(get_category_repository),
):
    """
    Cria uma nova categoria com os dados fornecidos no corpo da requisição.

    O `id` e `created_at` são gerados automaticamente pelo banco de dados.

    - Status code de sucesso: **201 Created**

    Exemplo de body:
    ```json
    {
        "name": "Eletrônicos",
        "description": "Computadores, smartphones e acessórios tecnológicos"
    }
    ```
    """
    return category_services.create_category(repository, body)


# -----------------------------------------------------------------------------
# GET /v1/categories/{category_id} — Busca uma categoria pelo ID
# -----------------------------------------------------------------------------
@router.get(
    "/{category_id}",
    response_model=CategoryResponse,
    summary="Obter categoria pelo ID",
)
def get_category(
    category_id: int,
    repository: CategoryRepositoryInterface = Depends(get_category_repository),
):
    """
    Busca e retorna uma categoria específica pelo seu ID.

    - Status code de sucesso: **200 OK**
    - Se a categoria não existir: **404 Not Found**

    Parâmetros:
    - **category_id**: ID inteiro da categoria a ser buscada
    """
    return category_services.get_category_by_id(repository, category_id)


# -----------------------------------------------------------------------------
# PUT /v1/categories/{category_id} — Atualiza completamente uma categoria
# -----------------------------------------------------------------------------
@router.put(
    "/{category_id}",
    response_model=CategoryResponse,
    summary="Atualizar categoria completamente",
)
def update_category(
    category_id: int,
    body: CategoryUpdate,
    repository: CategoryRepositoryInterface = Depends(get_category_repository),
):
    """
    Substitui todos os dados de uma categoria existente.

    O verbo HTTP PUT indica **substituição total** do recurso. O cliente deve
    enviar TODOS os campos, mesmo aqueles que não mudaram.

    - Status code de sucesso: **200 OK**
    - Se a categoria não existir: **404 Not Found**

    Parâmetros:
    - **category_id**: ID inteiro da categoria a ser atualizada

    Exemplo de body:
    ```json
    {
        "name": "Eletrônicos & Gadgets",
        "description": "Computadores, smartphones, tablets e acessórios"
    }
    ```
    """
    return category_services.update_category(repository, category_id, body)


# -----------------------------------------------------------------------------
# PATCH /v1/categories/{category_id} — Atualiza parcialmente uma categoria
# -----------------------------------------------------------------------------
@router.patch(
    "/{category_id}",
    response_model=CategoryResponse,
    summary="Atualizar categoria parcialmente",
)
def patch_category(
    category_id: int,
    body: CategoryPatch,
    repository: CategoryRepositoryInterface = Depends(get_category_repository),
):
    """
    Atualiza apenas os campos enviados de uma categoria existente.

    Diferente do PUT, o PATCH permite **atualização parcial**:
    o cliente envia somente os campos que deseja modificar.

    - Status code de sucesso: **200 OK**
    - Se a categoria não existir: **404 Not Found**

    Parâmetros:
    - **category_id**: ID inteiro da categoria a ser atualizada

    Exemplo de body (alterando apenas o nome):
    ```json
    {
        "name": "Informática"
    }
    ```
    """
    return category_services.patch_category(repository, category_id, body)


# -----------------------------------------------------------------------------
# DELETE /v1/categories/{category_id} — Remove uma categoria
# -----------------------------------------------------------------------------
@router.delete(
    "/{category_id}",
    response_model=CategoryResponse,
    summary="Remover uma categoria",
)
def delete_category(
    category_id: int,
    repository: CategoryRepositoryInterface = Depends(get_category_repository),
):
    """
    Remove uma categoria do sistema pelo seu ID.

    **Regra de negócio — Deleção Restrita:**
    Uma categoria não pode ser removida se existirem produtos vinculados a ela.
    Neste caso, a API retorna **409 Conflict** com uma mensagem explicativa.
    Para deletar a categoria, primeiro remova ou desvincule os produtos associados.

    - Status code de sucesso: **200 OK**
    - Se a categoria não existir: **404 Not Found**
    - Se existirem produtos vinculados: **409 Conflict**

    Parâmetros:
    - **category_id**: ID inteiro da categoria a ser removida
    """
    return category_services.delete_category(repository, category_id)
