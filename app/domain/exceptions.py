# =============================================================================
# EXCEÇÕES DE DOMÍNIO
# =============================================================================
# Este módulo define as exceções de NEGÓCIO da aplicação — erros que fazem
# sentido no contexto do domínio, independentemente de como a aplicação é
# exposta (HTTP, CLI, fila de mensagens, etc.).
#
# CONCEITO — Por que NÃO usar HTTPException no Service?
# -----------------------------------------------------------------------------
# A camada de Application (services) não deveria conhecer conceitos HTTP como
# status codes, headers ou formatos de resposta. Se amanhã usarmos o mesmo
# service em um script de linha de comando, lançar "HTTPException 404" não
# faria sentido algum.
#
# A solução é criar exceções de DOMÍNIO:
#   - O Service lança exceções que fazem sentido no NEGÓCIO
#     (ex: "produto não encontrado", "estoque insuficiente")
#   - A camada API captura essas exceções e converte em respostas HTTP
#     (ex: ProductNotFoundException → HTTP 404 com Problem Details)
#
# ANALOGIA:
# Imagine um funcionário de estoque (Service) que não encontra um produto.
# Ele diz ao gerente: "Produto não encontrado" (exceção de domínio).
# O gerente (API) decide COMO comunicar isso ao cliente: pode ser um e-mail,
# uma ligação telefônica, ou uma resposta HTTP 404. O funcionário de estoque
# não se importa com o COMO — ele apenas relata o fato.
#
# HIERARQUIA DE EXCEÇÕES:
#   DomainException (base)
#       └── ProductNotFoundException   (produto não encontrado)
#       └── CategoryNotFoundException  (categoria não encontrada)
#       └── CategoryInUseException     (categoria possui produtos vinculados)
#       └── (futuras: InsufficientStockException, DuplicateProductException, etc.)
# =============================================================================


class DomainException(Exception):
    """
    Classe base para todas as exceções de domínio da aplicação.

    Todas as exceções de negócio devem herdar desta classe. Isso permite:
      - Capturar TODAS as exceções de domínio com um único handler genérico
      - Diferenciar exceções de domínio de exceções técnicas (ex: ConnectionError)
      - Adicionar comportamento comum a todas as exceções de negócio

    Atributos:
        detail (str): Mensagem descritiva do erro, legível por humanos.
    """

    def __init__(self, detail: str) -> None:
        # Armazena a mensagem descritiva do erro.
        # Exemplo: "Produto com id=99 não existe no sistema."
        self.detail = detail

        # Chama o construtor da classe pai (Exception) para que a exceção
        # funcione corretamente com try/except e exiba a mensagem no traceback.
        super().__init__(detail)


class ProductNotFoundException(DomainException):
    """
    Exceção lançada quando um produto não é encontrado no sistema.

    Esta exceção é usada pela camada de Application (services) quando uma
    busca por ID não retorna resultados. A camada API a captura e converte
    em uma resposta HTTP 404 com formato Problem Details (RFC 9457).

    Atributos:
        product_id (int): O ID do produto que não foi encontrado.
        detail (str): Mensagem descritiva gerada automaticamente.

    Exemplo:
        raise ProductNotFoundException(product_id=99)
        # → detail: "Produto com id=99 não existe no sistema."
    """

    def __init__(self, product_id: int) -> None:
        # Armazena o ID do produto para uso no exception handler.
        # O handler pode usar este valor para construir a URI do `instance`
        # no Problem Details (ex: "/v1/products/99").
        self.product_id = product_id

        # Chama o construtor da classe pai (DomainException) com uma
        # mensagem descritiva padrão. Isso garante que `self.detail`
        # seja preenchido automaticamente.
        super().__init__(f"Produto com id={product_id} não existe no sistema.")


class CategoryNotFoundException(DomainException):
    """
    Exceção lançada quando uma categoria não é encontrada no sistema.

    Esta exceção é usada pela camada de Application (services) quando uma
    busca por ID não retorna resultados. A camada API a captura e converte
    em uma resposta HTTP 404 com formato Problem Details (RFC 9457).

    Atributos:
        category_id (int): O ID da categoria que não foi encontrada.
        detail (str): Mensagem descritiva gerada automaticamente.

    Exemplo:
        raise CategoryNotFoundException(category_id=5)
        # → detail: "Categoria com id=5 não existe no sistema."
    """

    def __init__(self, category_id: int) -> None:
        # Armazena o ID da categoria para eventual uso no exception handler.
        self.category_id = category_id

        # Chama o construtor da classe pai (DomainException) com uma
        # mensagem descritiva padrão.
        super().__init__(f"Categoria com id={category_id} não existe no sistema.")


class CategoryInUseException(DomainException):
    """
    Exceção lançada ao tentar deletar uma categoria que possui produtos vinculados.

    Esta exceção aplica a regra de negócio de "deleção restrita" (RESTRICT):
    enquanto existirem produtos associados a uma categoria, ela não pode ser
    removida. O cliente deve primeiro desvincular ou remover os produtos.

    A camada API converte esta exceção em HTTP 409 Conflict (não 400 Bad Request),
    pois o problema não é a requisição em si, mas o estado atual dos dados.

    Atributos:
        category_id (int): O ID da categoria que está em uso.
        detail (str): Mensagem descritiva gerada automaticamente.

    Exemplo:
        raise CategoryInUseException(category_id=3)
        # → detail: "Categoria com id=3 possui produtos vinculados..."
    """

    def __init__(self, category_id: int) -> None:
        # Armazena o ID da categoria para eventual uso no exception handler.
        self.category_id = category_id

        # Chama o construtor da classe pai (DomainException) com uma
        # mensagem descritiva padrão.
        super().__init__(
            f"Categoria com id={category_id} possui produtos vinculados "
            "e não pode ser removida. Remova ou desvincule os produtos antes."
        )
