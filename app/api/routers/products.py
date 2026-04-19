# =============================================================================
# ROTEADOR DE PRODUTOS
# =============================================================================
# Este módulo define todas as rotas (endpoints) HTTP relacionadas a produtos.
#
# CONCEITO — O que é um Router?
# -----------------------------------------------------------------------------
# Um `APIRouter` é como um "mini-aplicativo" FastAPI que agrupa rotas
# relacionadas. Ele permite organizar a API em módulos independentes, sem
# poluir o arquivo principal (app/main.py) com centenas de endpoints.
#
# O fluxo de uma requisição neste arquivo segue 4 etapas:
#   1. O FastAPI recebe a requisição HTTP e identifica a rota correspondente.
#   2. O FastAPI resolve as dependências (ex: `Depends(get_product_repository)`).
#   3. O Pydantic valida automaticamente os dados de entrada (body, path params).
#   4. A função de rota delega a lógica de negócio para a camada de serviço.
#
# RESPONSABILIDADE DESTA CAMADA:
#   - Receber e validar a requisição HTTP
#   - Injetar dependências (repositório de produtos)
#   - Chamar o serviço correto
#   - Retornar a resposta com o formato e status code adequados
#   - NÃO implementar lógica de negócio (isso é papel do service)
#
# INJEÇÃO DE DEPENDÊNCIAS (Dependency Injection):
# Cada endpoint recebe `repository = Depends(get_product_repository)`.
# O FastAPI automaticamente:
#   1. Resolve `get_db()` → cria sessão do banco
#   2. Passa a sessão para `get_product_repository()` → cria repositório
#   3. Injeta o repositório no parâmetro `repository` do endpoint
#   4. Após a resposta, fecha tudo na ordem inversa (cleanup)
#
# CADEIA DE DEPENDÊNCIAS:
#   get_db() → Session → get_product_repository() → ProductRepositoryImpl
# =============================================================================

from fastapi import APIRouter, Depends

from app.infrastructure.repositories.product_repository_impl import (
    get_product_repository,
)
from app.domain.repositories.product_repository import ProductRepositoryInterface
from app.api.schemas.product import (
    ProductCreate,
    ProductPatch,
    ProductResponse,
    ProductUpdate,
)
from app.application.services import product_services

# -----------------------------------------------------------------------------
# Criação do roteador com prefixo e tag
# -----------------------------------------------------------------------------
router = APIRouter(
    # Todas as rotas deste router serão prefixadas com "/v1/products".
    # O "v1" é uma boa prática de versionamento: se a API mudar de forma
    # incompatível, cria-se um router "/v2/products" sem quebrar clientes antigos.
    prefix="/v1/products",
    # A tag agrupa as rotas na documentação Swagger UI (/docs).
    # Todos os endpoints abaixo aparecerão sob o grupo "Products".
    tags=["Products"],
)


# -----------------------------------------------------------------------------
# GET /v1/products/ — Lista todos os produtos
# -----------------------------------------------------------------------------
@router.get(
    "/",
    # `response_model` instrui o FastAPI a serializar a resposta usando
    # o schema `ProductResponse`. Ele filtra campos extras e valida a saída.
    # `list[ProductResponse]` indica que a resposta é uma lista de produtos.
    response_model=list[ProductResponse],
    # Texto descritivo que aparece na documentação Swagger ao lado da rota.
    summary="Listar todos os produtos",
)
def list_products(
    repository: ProductRepositoryInterface = Depends(get_product_repository),
):
    """
    Retorna uma lista com todos os produtos cadastrados.

    - Se não houver produtos, retorna uma lista vazia `[]`.
    - Não requer nenhum parâmetro (além do repositório injetado automaticamente).
    - Status code de sucesso: **200 OK**
    """
    # Delega a busca para o serviço, passando o repositório.
    # A rota não sabe como os dados são armazenados — ela apenas pede
    # ao serviço e retorna o resultado.
    return product_services.get_all_products(repository)


# -----------------------------------------------------------------------------
# POST /v1/products/ — Cria um novo produto
# -----------------------------------------------------------------------------
@router.post(
    "/",
    response_model=ProductResponse,
    # HTTP 201 Created é o status code semânticamente correto para criação
    # de um novo recurso, diferente do 200 OK usado para leituras.
    status_code=201,
    summary="Criar um novo produto",
)
def create_product(
    body: ProductCreate,
    repository: ProductRepositoryInterface = Depends(get_product_repository),
):
    """
    Cria um novo produto com os dados fornecidos no corpo da requisição.

    O FastAPI automaticamente:
    - Lê o JSON do corpo da requisição
    - Valida os campos usando as regras definidas em `ProductCreate`
    - Converte para um objeto Python antes de chamar esta função
    - Se a validação falhar, retorna HTTP 422 com detalhes do erro

    O `id` e `created_at` são gerados automaticamente pelo banco de dados.

    - Status code de sucesso: **201 Created**

    Exemplo de body:
    ```json
    {
        "name": "Teclado Mecânico",
        "description": "Teclado com switches Cherry MX Red",
        "price": 450.00,
        "stock": 25
    }
    ```
    """
    # `body` já chega aqui como um objeto `ProductCreate` validado pelo Pydantic.
    # Passamos ao serviço junto com o repositório. O serviço criará o produto
    # e retornará o objeto com `id` e `created_at` preenchidos.
    return product_services.create_product(repository, body)


# -----------------------------------------------------------------------------
# GET /v1/products/{product_id} — Busca um produto pelo ID
# -----------------------------------------------------------------------------
@router.get(
    # `{product_id}` é um "path parameter": parte da URL que varia por requisição.
    # Ex: GET /v1/products/3 → product_id = 3
    "/{product_id}",
    response_model=ProductResponse,
    summary="Obter produto pelo ID",
)
def get_product(
    product_id: int,
    repository: ProductRepositoryInterface = Depends(get_product_repository),
):
    """
    Busca e retorna um produto específico pelo seu ID.

    O FastAPI extrai o `product_id` da URL e converte para `int` automaticamente.
    Se o valor não for um inteiro válido (ex: /v1/products/abc), o FastAPI
    retorna HTTP 422 antes mesmo de chamar esta função.

    - Status code de sucesso: **200 OK**
    - Se o produto não existir: **404 Not Found**

    Parâmetros:
    - **product_id**: ID inteiro do produto a ser buscado
    """
    # O serviço lança ProductNotFoundException se o produto não existir.
    # O exception handler (exception_handlers.py) captura e retorna HTTP 404
    # com formato Problem Details (RFC 9457) automaticamente.
    return product_services.get_product_by_id(repository, product_id)


# -----------------------------------------------------------------------------
# PUT /v1/products/{product_id} — Atualiza completamente um produto
# -----------------------------------------------------------------------------
@router.put(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Atualizar produto completamente",
)
def update_product(
    product_id: int,
    body: ProductUpdate,
    repository: ProductRepositoryInterface = Depends(get_product_repository),
):
    """
    Substitui todos os dados de um produto existente.

    O verbo HTTP PUT indica **substituição total** do recurso. O cliente deve
    enviar TODOS os campos, mesmo aqueles que não mudaram. O `id` e `created_at`
    do produto são preservados (não podem ser alterados pelo cliente).

    - Status code de sucesso: **200 OK**
    - Se o produto não existir: **404 Not Found**

    Parâmetros:
    - **product_id**: ID inteiro do produto a ser atualizado

    Exemplo de body:
    ```json
    {
        "name": "Mouse Gamer Pro",
        "description": "Mouse com sensor óptico de altíssima precisão",
        "price": 249.90,
        "stock": 30
    }
    ```
    """
    # Delega a lógica de atualização ao serviço. Ele localiza o produto,
    # sobrescreve todos os campos e delega a persistência ao repositório.
    return product_services.update_product(repository, product_id, body)


# -----------------------------------------------------------------------------
# PATCH /v1/products/{product_id} — Atualiza parcialmente um produto
# -----------------------------------------------------------------------------
@router.patch(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Atualizar produto parcialmente",
)
def patch_product(
    product_id: int,
    body: ProductPatch,
    repository: ProductRepositoryInterface = Depends(get_product_repository),
):
    """
    Atualiza apenas os campos enviados de um produto existente.

    Diferente do PUT, o verbo HTTP PATCH permite **atualização parcial**:
    o cliente envia somente os campos que deseja modificar. Os campos
    omitidos no JSON mantêm seus valores atuais.

    - Status code de sucesso: **200 OK**
    - Se o produto não existir: **404 Not Found**

    Parâmetros:
    - **product_id**: ID inteiro do produto a ser atualizado

    Exemplo de body (alterando apenas preço e estoque):
    ```json
    {
        "price": 199.90,
        "stock": 45
    }
    ```
    """
    # O serviço usa `model_dump(exclude_unset=True)` para identificar quais
    # campos foram realmente enviados e atualizar apenas esses.
    return product_services.patch_product(repository, product_id, body)


# -----------------------------------------------------------------------------
# DELETE /v1/products/{product_id} — Remove um produto
# -----------------------------------------------------------------------------
@router.delete(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Remover um produto",
)
def delete_product(
    product_id: int,
    repository: ProductRepositoryInterface = Depends(get_product_repository),
):
    """
    Remove um produto do sistema pelo seu ID.

    O verbo HTTP DELETE indica a **exclusão** do recurso. A resposta retorna
    o produto que foi removido, permitindo ao cliente confirmar a operação.

    - Status code de sucesso: **200 OK**
    - Se o produto não existir: **404 Not Found**

    Parâmetros:
    - **product_id**: ID inteiro do produto a ser removido
    """
    # O serviço localiza o produto, delega a exclusão ao repositório
    # e retorna o produto removido para confirmação ao cliente.
    return product_services.delete_product(repository, product_id)
