# =============================================================================
# EXCEPTION HANDLERS — Produto
# =============================================================================
# Este módulo registra os exception handlers específicos para erros relacionados
# à entidade Produto. Cada tipo de exceção de produto tem seu próprio handler,
# retornando o código HTTP e mensagem adequados.
#
# PADRÃO APLICADO — SRP (Single Responsibility Principle):
# -----------------------------------------------------------------------------
# Este arquivo é responsável EXCLUSIVAMENTE pelos handlers de Produto.
# Handlers de outras entidades (Category, Order, etc.) ficam em seus próprios
# arquivos, evitando que um único arquivo cresça indefinidamente.
#
# PADRÃO APLICADO — OCP (Open/Closed Principle):
# -----------------------------------------------------------------------------
# Para adicionar um novo handler de produto (ex: DuplicateProductException),
# basta adicionar um novo bloco `@app.exception_handler(...)` aqui, sem
# modificar nenhum outro arquivo de handlers.
# =============================================================================

from fastapi import FastAPI, Request

from app.api.handlers.exceptions.base_handler import ProblemDetailHandler
from app.domain.exceptions import ProductNotFoundException


def register_product_exception_handlers(app: FastAPI) -> None:
    """
    Registra todos os exception handlers relacionados à entidade Produto.

    Converte exceções de domínio de produto em respostas HTTP padronizadas
    no formato Problem Details (RFC 9457).

    Argumentos:
        app (FastAPI): A instância principal da aplicação FastAPI.
    """

    # -------------------------------------------------------------------------
    # Handler: ProductNotFoundException → HTTP 404
    # -------------------------------------------------------------------------
    @app.exception_handler(ProductNotFoundException)
    async def product_not_found_handler(
        request: Request,
        exc: ProductNotFoundException,
    ) -> None:
        """
        Converte ProductNotFoundException em resposta HTTP 404 com Problem Details.

        O FastAPI chama esta função automaticamente quando um
        ProductNotFoundException é lançado em qualquer parte da aplicação.

        Argumentos:
            request (Request): A requisição HTTP que originou o erro.
            exc (ProductNotFoundException): A exceção capturada, contendo
                                            o `detail` com a mensagem descritiva.

        Retorna:
            JSONResponse: Resposta HTTP 404 no formato Problem Details (RFC 9457).
        """
        return ProblemDetailHandler.build_response(
            request=request,
            status_code=404,
            title="Produto não encontrado",
            detail=exc.detail,
        )
