# =============================================================================
# BASE HANDLER — Problem Details (RFC 9457)
# =============================================================================
# Este módulo fornece o utilitário central para construção de respostas de erro
# padronizadas no formato RFC 9457 (Problem Details for HTTP APIs).
#
# MOTIVAÇÃO — Por que uma classe base?
# -----------------------------------------------------------------------------
# Sem esta classe, cada exception handler precisaria duplicar o mesmo bloco
# de código para construir o dicionário Problem Details e o JSONResponse.
# Isso viola o princípio DRY (Don't Repeat Yourself).
#
# PADRÃO APLICADO — Static Utility Class (utilitário estático):
# -----------------------------------------------------------------------------
# A classe `ProblemDetailHandler` não precisa de estado (atributos de instância).
# Por isso, seus métodos são todos `@staticmethod`, permitindo chamá-los
# diretamente via `ProblemDetailHandler.build_response(...)` sem instanciar
# a classe. É equivalente a um módulo de funções utilitárias, mas organizado
# como classe para agrupar responsabilidades e facilitar extensão futura.
#
# SOLID APLICADO:
#   - SRP (Single Responsibility): Esta classe tem UMA responsabilidade —
#     construir respostas RFC 9457. Não registra handlers, não conhece exceções
#     específicas.
#   - OCP (Open/Closed): Handlers específicos estendem o comportamento usando
#     este utilitário sem modificá-lo.
#   - DRY: A lógica de construção do Problem Details é definida aqui UMA VEZ
#     e reutilizada por todos os handlers.
# =============================================================================

from fastapi import Request
from fastapi.responses import JSONResponse


class ProblemDetailHandler:
    """
    Utilitário estático para construção de respostas no formato RFC 9457.

    Esta classe centraliza a lógica de criação de respostas de erro padronizadas
    (Problem Details), eliminando duplicação de código entre os handlers
    específicos de cada entidade.

    Todos os métodos são estáticos — a classe não precisa ser instanciada.

    Referência:
        RFC 9457 — Problem Details for HTTP APIs
        https://www.rfc-editor.org/rfc/rfc9457
    """

    @staticmethod
    def build_response(
        request: Request,
        status_code: int,
        title: str,
        detail: str,
    ) -> JSONResponse:
        """
        Constrói uma resposta HTTP padronizada no formato Problem Details (RFC 9457).

        Este método é chamado por todos os exception handlers específicos para
        garantir que o formato de resposta de erro seja idêntico em toda a API,
        independentemente do tipo de exceção ou entidade envolvida.

        Argumentos:
            request (Request): A requisição HTTP que originou o erro. Usada
                               para extrair o caminho da URL (campo `instance`).
            status_code (int): O código HTTP da resposta (ex: 404, 409, 400).
            title (str): Resumo curto e genérico do TIPO de erro. Deve ser
                         consistente para todas as ocorrências do mesmo tipo
                         (ex: "Categoria não encontrada").
            detail (str): Explicação específica DESTA ocorrência do erro.
                          Normalmente gerada pela exceção de domínio lançada
                          (ex: "Categoria com id=5 não existe no sistema.").

        Retorna:
            JSONResponse: Resposta HTTP com o corpo no formato Problem Details
                          e Content-Type `application/problem+json`.

        Exemplo de corpo gerado:
            {
                "type": "about:blank",
                "title": "Categoria não encontrada",
                "status": 404,
                "detail": "Categoria com id=5 não existe no sistema.",
                "instance": "/v1/categories/5"
            }
        """
        return JSONResponse(
            status_code=status_code,
            # O corpo da resposta segue rigorosamente o formato Problem Details (RFC 9457).
            content={
                # URI que identifica o tipo de erro.
                # "about:blank" indica que o `title` já descreve o tipo
                # suficientemente. Em APIs maiores, poderia apontar para
                # uma página de documentação do erro específico.
                "type": "about:blank",
                # Resumo curto do TIPO de erro (não desta ocorrência específica).
                # Igual para todas as ocorrências do mesmo tipo de problema.
                "title": title,
                # O status code HTTP repetido no corpo para conveniência de
                # clientes que não têm acesso fácil ao status da resposta HTTP
                # (ex: quando respostas passam por proxies ou gateways).
                "status": status_code,
                # Descrição específica desta ocorrência do erro.
                # Diferente do `title` (genérico), o `detail` explica
                # exatamente o que aconteceu nesta requisição.
                "detail": detail,
                # URI do recurso que causou o erro.
                # `request.url.path` retorna apenas o caminho (ex: "/v1/products/99"),
                # sem o host, porta ou query string.
                "instance": request.url.path,
            },
            # O Content-Type DEVE ser `application/problem+json` segundo a RFC 9457.
            # Permite que clientes e proxies diferenciem uma resposta de erro
            # padronizada de uma resposta JSON normal.
            media_type="application/problem+json",
        )
