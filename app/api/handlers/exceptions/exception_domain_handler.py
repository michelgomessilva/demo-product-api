# =============================================================================
# EXCEPTION HANDLER GENÉRICO — DomainException → HTTP 400
# =============================================================================
# Este módulo registra o handler de fallback para qualquer exceção de domínio
# que não tenha um handler específico registrado.
#
# CONCEITO — Handler de fallback:
# -----------------------------------------------------------------------------
# Os handlers são avaliados pelo FastAPI na ordem em que foram registrados.
# Handlers específicos (ProductNotFoundException, CategoryNotFoundException)
# têm prioridade sobre o handler genérico (DomainException).
#
# Por isso, este handler DEVE ser registrado por último (no __init__.py),
# garantindo que ele só capture exceções que nenhum handler específico tratou.
#
# EXEMPLO DE FLUXO:
#   Service lança InsufficientStockException (herda de DomainException)
#       ↓ (não existe handler específico para InsufficientStockException)
#   FastAPI verifica a hierarquia de herança
#       ↓ (InsufficientStockException herda de DomainException)
#   Este handler captura e retorna HTTP 400 com Problem Details
# =============================================================================

from fastapi import FastAPI, Request

from app.api.handlers.exceptions.base_handler import ProblemDetailHandler
from app.domain.exceptions import DomainException


def register_domain_exception_handlers(app: FastAPI) -> None:
    """
    Registra o handler genérico de fallback para exceções de domínio.

    Este handler captura qualquer DomainException sem handler específico
    e retorna HTTP 400 Bad Request no formato Problem Details (RFC 9457).

    IMPORTANTE: Esta função deve ser chamada por ÚLTIMO no registro de handlers
    (em app/api/handlers/exceptions/__init__.py) para garantir que handlers
    específicos tenham prioridade sobre este fallback genérico.

    Argumentos:
        app (FastAPI): A instância principal da aplicação FastAPI.
    """

    @app.exception_handler(DomainException)
    async def domain_exception_handler(
        request: Request,
        exc: DomainException,
    ) -> None:
        """
        Handler genérico para exceções de domínio sem handler específico.

        Converte qualquer DomainException não tratada em HTTP 400 Bad Request
        com formato Problem Details. Serve como "rede de segurança" para garantir
        que nenhuma exceção de negócio retorne um erro 500 genérico ao cliente.

        Argumentos:
            request (Request): O objeto da requisição HTTP.
            exc (DomainException): A exceção de domínio capturada.

        Retorna:
            JSONResponse: Resposta HTTP 400 no formato Problem Details.
        """
        return ProblemDetailHandler.build_response(
            request=request,
            status_code=400,
            title="Erro de negócio",
            detail=exc.detail,
        )
