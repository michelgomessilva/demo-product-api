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
# O fluxo de uma requisição neste arquivo segue 3 etapas:
#   1. O FastAPI recebe a requisição HTTP e identifica a rota correspondente.
#   2. O Pydantic valida automaticamente os dados de entrada (body, path params).
#   3. A função de rota delega a lógica de negócio para a camada de serviço.
#
# RESPONSABILIDADE DESTA CAMADA:
#   - Receber e validar a requisição HTTP
#   - Chamar o serviço correto
#   - Retornar a resposta com o formato e status code adequados
#   - NÃO implementar lógica de negócio (isso é papel do service)
# =============================================================================

from fastapi import APIRouter

from app.schemas.product import ProductCreate, ProductResponse
from app.services import product_services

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
def list_products():
    """
    Retorna uma lista com todos os produtos cadastrados.

    - Se não houver produtos, retorna uma lista vazia `[]`.
    - Não requer nenhum parâmetro.
    - Status code de sucesso: **200 OK**
    """
    # Delega a busca para o serviço. A rota não sabe como os dados são
    # armazenados — ela apenas pede ao serviço e retorna o resultado.
    return product_services.get_all_products()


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
def create_product(body: ProductCreate):
    """
    Cria um novo produto com os dados fornecidos no corpo da requisição.

    O FastAPI automaticamente:
    - Lê o JSON do corpo da requisição
    - Valida os campos usando as regras definidas em `ProductCreate`
    - Converte para um objeto Python antes de chamar esta função
    - Se a validação falhar, retorna HTTP 422 com detalhes do erro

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
    # Passamos ao serviço que criará e retornará o produto com o `id` gerado.
    return product_services.create_product(body)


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
def get_product(product_id: int):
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
    # O serviço lança HTTPException 404 se o produto não existir.
    # O FastAPI captura essa exceção e retorna a resposta de erro automaticamente.
    return product_services.get_product_by_id(product_id)
