# =============================================================================
# FÁBRICA DA APLICAÇÃO FASTAPI
# =============================================================================
# Este módulo é o coração da aplicação. Aqui o objeto principal do FastAPI é
# criado (a "app") e todos os roteadores (grupos de endpoints) são registrados.
#
# O FastAPI usa um padrão chamado "application factory": a instância `app` é
# criada uma única vez e compartilhada por toda a aplicação através de imports.
#
# INICIALIZAÇÃO DO BANCO DE DADOS:
# Ao importar este módulo, o SQLAlchemy verifica se as tabelas definidas nos
# modelos ORM existem no banco de dados. Se não existirem, elas são criadas
# automaticamente via `Base.metadata.create_all()`. Isso garante que a
# aplicação funcione mesmo em um banco de dados vazio (primeiro deploy).
# =============================================================================

from fastapi import FastAPI

from app.infrastructure.database import Base, engine

# Importar os modelos ORM é OBRIGATÓRIO antes de chamar `create_all()`.
# O SQLAlchemy só conhece as tabelas cujos modelos foram importados e
# registrados na `Base`. Sem estes imports, o `create_all()` não criaria
# as tabelas porque não saberia que elas existem.
#
# ORDEM IMPORTA: CategoryModel deve ser importado antes de ProductModel,
# pois a tabela `products.products` referencia `products.categories.id`
# via FK. O SQLAlchemy resolve a ordem de criação automaticamente ao
# analisar as dependências de ForeignKey declaradas nos modelos.
from app.infrastructure.models.category_model import CategoryModel  # noqa: F401
from app.infrastructure.models.product_model import ProductModel  # noqa: F401
from app.api.routers import categories, products
from app.api.handlers.exceptions import register_all_exception_handlers

# -----------------------------------------------------------------------------
# Criação automática das tabelas no banco de dados
# -----------------------------------------------------------------------------
# `Base.metadata.create_all()` verifica quais tabelas definidas nos modelos
# ORM já existem no banco e cria APENAS as que faltam (IF NOT EXISTS implícito).
#
# Em produção, esta abordagem é substituída por ferramentas de migration como
# Alembic, que permitem evoluir o schema do banco de forma controlada e
# reversível (com histórico de versões).
#
# O parâmetro `bind=engine` indica qual conexão usar para executar os
# comandos CREATE TABLE.
Base.metadata.create_all(bind=engine)

# -----------------------------------------------------------------------------
# Criação da instância principal do FastAPI
# -----------------------------------------------------------------------------
# O objeto `app` representa toda a aplicação HTTP. Ele gerencia:
#   - O ciclo de vida das requisições (receber, processar, responder)
#   - A documentação automática (Swagger UI e ReDoc)
#   - O registro de rotas e middlewares
#
# Os parâmetros abaixo alimentam a documentação interativa gerada em /docs:
app = FastAPI(
    # Título exibido no topo da documentação Swagger UI
    title="Demo Product API",
    # Descrição longa que aparece abaixo do título no Swagger UI.
    # Aceita Markdown.
    description="API de demonstração para gerenciamento de produtos",
    # Versão semântica da API (aparece na UI e no schema OpenAPI exportado).
    # Siga o padrão: MAJOR.MINOR.PATCH
    version="1.0.0",
)

# -----------------------------------------------------------------------------
# Registro dos Exception Handlers (Problem Details — RFC 9457)
# -----------------------------------------------------------------------------
# Os exception handlers convertem exceções de DOMÍNIO (lançadas pelo Service)
# em respostas HTTP padronizadas no formato Problem Details.
#
# Isso mantém a camada Application desacoplada de HTTP: o Service lança
# ProductNotFoundException, e o handler converte em HTTP 404 com JSON:
#   {"type": "about:blank", "title": "...", "status": 404, "detail": "..."}
#
# O Content-Type da resposta é `application/problem+json` (RFC 9457).
register_all_exception_handlers(app)

# -----------------------------------------------------------------------------
# Registro dos roteadores (routers)
# -----------------------------------------------------------------------------
# Um "router" é um agrupamento lógico de endpoints relacionados.
# Ao chamar `include_router`, todas as rotas definidas em cada router
# passam a fazer parte desta aplicação.
#
# Isso mantém o código organizado: cada domínio (produtos, categorias, etc.)
# fica em seu próprio arquivo de rotas, e aqui apenas os registramos.
app.include_router(products.router)
app.include_router(categories.router)
