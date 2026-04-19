# =============================================================================
# REGISTRO CENTRAL DOS EXCEPTION HANDLERS
# =============================================================================
# Este módulo é o ponto de entrada único para registrar TODOS os exception
# handlers da aplicação. Ele agrega os handlers de cada entidade e os registra
# no FastAPI em uma única chamada.
#
# PADRÃO APLICADO — OCP (Open/Closed Principle):
# -----------------------------------------------------------------------------
# Para adicionar handlers de uma nova entidade (ex: Order):
#   1. Crie `exception_order_handler.py` nesta pasta
#   2. Importe e chame `register_order_exception_handlers(app)` abaixo
# Nenhum outro arquivo precisa ser modificado.
#
# ORDEM DE REGISTRO — IMPORTANTE:
# -----------------------------------------------------------------------------
# O FastAPI registra e avalia os handlers na ordem em que foram chamados.
# Handlers ESPECÍFICOS (ex: ProductNotFoundException) devem ser registrados
# ANTES do handler GENÉRICO (DomainException), pois:
#
#   - Se o genérico fosse registrado primeiro, ele capturaria TUDO,
#     incluindo exceções que deveriam ter handlers específicos.
#   - Com os específicos primeiro, o FastAPI encontra o handler exato
#     antes de chegar ao fallback genérico.
#
# ORDEM CORRETA:
#   1. Handlers específicos de produto   (ProductNotFoundException → 404)
#   2. Handlers específicos de categoria (CategoryNotFoundException → 404,
#                                          CategoryInUseException → 409)
#   3. Handler genérico de domínio       (DomainException → 400) ← SEMPRE POR ÚLTIMO
# =============================================================================

from fastapi import FastAPI

from app.api.handlers.exceptions.exception_category_handler import (
    register_category_exception_handlers,
)
from app.api.handlers.exceptions.exception_domain_handler import (
    register_domain_exception_handlers,
)
from app.api.handlers.exceptions.exception_product_handler import (
    register_product_exception_handlers,
)


def register_all_exception_handlers(app: FastAPI) -> None:
    """
    Registra todos os exception handlers da aplicação no FastAPI.

    Esta função é chamada uma única vez durante a inicialização da aplicação
    (em app/main.py) para conectar todas as exceções de domínio aos seus
    respectivos handlers HTTP.

    A ordem de registro importa: handlers específicos devem ser registrados
    ANTES do handler genérico (DomainException) para garantir que exceções
    específicas não sejam capturadas pelo fallback.

    Argumentos:
        app (FastAPI): A instância principal da aplicação FastAPI.
    """
    # Handlers específicos por entidade — registrados antes do genérico
    register_product_exception_handlers(app)
    register_category_exception_handlers(app)

    # Handler genérico de fallback — SEMPRE registrado por último
    register_domain_exception_handlers(app)
