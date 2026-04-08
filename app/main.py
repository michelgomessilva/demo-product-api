# =============================================================================
# FÁBRICA DA APLICAÇÃO FASTAPI
# =============================================================================
# Este módulo é o coração da aplicação. Aqui o objeto principal do FastAPI é
# criado (a "app") e todos os roteadores (grupos de endpoints) são registrados.
#
# O FastAPI usa um padrão chamado "application factory": a instância `app` é
# criada uma única vez e compartilhada por toda a aplicação através de imports.
# =============================================================================

from fastapi import FastAPI

from app.routers import products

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
# Registro dos roteadores (routers)
# -----------------------------------------------------------------------------
# Um "router" é um agrupamento lógico de endpoints relacionados.
# Ao chamar `include_router`, todas as rotas definidas em `products.router`
# passam a fazer parte desta aplicação.
#
# Isso mantém o código organizado: cada domínio (produtos, usuários, pedidos)
# fica em seu próprio arquivo de rotas, e aqui apenas os registramos.
app.include_router(products.router)
