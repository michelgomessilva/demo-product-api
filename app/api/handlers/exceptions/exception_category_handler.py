# =============================================================================
# EXCEPTION HANDLERS — Categoria
# =============================================================================
# Este módulo registra os exception handlers específicos para erros relacionados
# à entidade Categoria. Cada tipo de exceção de categoria tem seu próprio
# handler, retornando o código HTTP e mensagem adequados.
#
# HANDLERS REGISTRADOS:
#   - CategoryNotFoundException   → HTTP 404 Not Found
#   - CategoryInUseException      → HTTP 409 Conflict
#
# CONCEITO — HTTP 409 Conflict:
# -----------------------------------------------------------------------------
# O status 409 Conflict é usado quando a requisição é válida, mas não pode
# ser processada devido ao estado atual do recurso. Aqui, tentar deletar uma
# categoria que possui produtos vinculados é um conflito de integridade:
# a operação é sintaticamente correta, mas semanticamente impossível no
# estado atual dos dados.
#
# Isso é preferível a HTTP 400 Bad Request, pois:
#   - 400 indica que a REQUISIÇÃO está errada (ex: dados inválidos)
#   - 409 indica que o ESTADO DO RECURSO impede a operação
# =============================================================================

from fastapi import FastAPI, Request

from app.api.handlers.exceptions.base_handler import ProblemDetailHandler
from app.domain.exceptions import CategoryInUseException, CategoryNotFoundException


def register_category_exception_handlers(app: FastAPI) -> None:
    """
    Registra todos os exception handlers relacionados à entidade Categoria.

    Converte exceções de domínio de categoria em respostas HTTP padronizadas
    no formato Problem Details (RFC 9457).

    Argumentos:
        app (FastAPI): A instância principal da aplicação FastAPI.
    """

    # -------------------------------------------------------------------------
    # Handler: CategoryNotFoundException → HTTP 404
    # -------------------------------------------------------------------------
    @app.exception_handler(CategoryNotFoundException)
    async def category_not_found_handler(
        request: Request,
        exc: CategoryNotFoundException,
    ) -> None:
        """
        Converte CategoryNotFoundException em resposta HTTP 404 com Problem Details.

        O FastAPI chama esta função automaticamente quando um
        CategoryNotFoundException é lançado em qualquer parte da aplicação.

        Argumentos:
            request (Request): A requisição HTTP que originou o erro.
            exc (CategoryNotFoundException): A exceção capturada.

        Retorna:
            JSONResponse: Resposta HTTP 404 no formato Problem Details (RFC 9457).
        """
        return ProblemDetailHandler.build_response(
            request=request,
            status_code=404,
            title="Categoria não encontrada",
            detail=exc.detail,
        )

    # -------------------------------------------------------------------------
    # Handler: CategoryInUseException → HTTP 409 Conflict
    # -------------------------------------------------------------------------
    @app.exception_handler(CategoryInUseException)
    async def category_in_use_handler(
        request: Request,
        exc: CategoryInUseException,
    ) -> None:
        """
        Converte CategoryInUseException em resposta HTTP 409 Conflict.

        Este handler é acionado quando se tenta deletar uma categoria que ainda
        possui produtos vinculados. O status 409 Conflict comunica ao cliente
        que a operação é impossível no estado atual dos dados — não que a
        requisição seja inválida.

        Para que a deleção seja possível, o cliente deve primeiro desvincular
        ou remover os produtos da categoria (atualizando ou deletando-os).

        Argumentos:
            request (Request): A requisição HTTP que originou o erro.
            exc (CategoryInUseException): A exceção capturada.

        Retorna:
            JSONResponse: Resposta HTTP 409 no formato Problem Details (RFC 9457).
        """
        return ProblemDetailHandler.build_response(
            request=request,
            status_code=409,
            title="Categoria em uso",
            detail=exc.detail,
        )
