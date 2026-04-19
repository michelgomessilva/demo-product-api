# =============================================================================
# INTERFACE DO REPOSITÓRIO DE PRODUTOS
# =============================================================================
# Este módulo define o CONTRATO (interface) que qualquer repositório de
# produtos deve seguir. Ele usa ABC (Abstract Base Class) do Python para
# garantir que todas as implementações concretas possuam os métodos necessários.
#
# CONCEITO — O que é uma ABC (Abstract Base Class)?
# -----------------------------------------------------------------------------
# Uma classe abstrata é uma classe que:
#   - NÃO pode ser instanciada diretamente (não se pode criar um objeto dela)
#   - Define métodos ABSTRATOS: assinaturas (nome, parâmetros, retorno) que
#     as subclasses OBRIGATORIAMENTE devem implementar
#   - Serve como CONTRATO: se uma classe herda de uma ABC mas não implementa
#     todos os métodos abstratos, o Python lança TypeError ao instanciá-la
#
# No Python, usamos o módulo `abc` para criar classes abstratas:
#   - `ABC` → classe base para criar ABCs
#   - `@abstractmethod` → decorador que marca um método como abstrato
#
# CONCEITO — O que é o Repository Pattern?
# -----------------------------------------------------------------------------
# O Repository Pattern é um padrão de projeto que ISOLA a lógica de acesso
# a dados (queries, inserções, deleções) do restante da aplicação.
#
# Sem Repository:
#   Service → conhece SQLAlchemy, Session, queries SQL
#   (acoplado ao banco de dados)
#
# Com Repository:
#   Service → conhece apenas a INTERFACE do Repository
#   Repository → implementa o acesso ao banco internamente
#   (desacoplado — o Service funciona com qualquer implementação)
#
# Benefícios:
#   1. TESTABILIDADE: Para testar o Service, injetamos um repositório "fake"
#      em memória, sem precisar de banco de dados real.
#   2. FLEXIBILIDADE: Trocar PostgreSQL por MongoDB exige mudar apenas a
#      implementação do repositório — o Service não é afetado.
#   3. SEPARAÇÃO DE RESPONSABILIDADES: O Service cuida de regras de negócio;
#      o Repository cuida de como os dados são persistidos.
# =============================================================================

from abc import ABC, abstractmethod

from app.infrastructure.models.product_model import ProductModel


class ProductRepositoryInterface(ABC):
    """
    Interface abstrata que define o contrato para repositórios de produtos.

    Qualquer classe que herde desta interface DEVE implementar todos os
    métodos abstratos listados abaixo. Se algum método não for implementado,
    o Python lançará um TypeError ao tentar instanciar a classe.

    Esta interface NÃO sabe como os dados são armazenados (PostgreSQL, MongoDB,
    arquivo, memória). Ela apenas define QUAIS operações estão disponíveis.

    Os métodos foram projetados para serem "puros" em relação ao acesso a dados:
    eles NÃO lançam HTTPException (isso é responsabilidade do Service). O método
    `get_by_id`, por exemplo, retorna `None` se não encontrar, em vez de lançar
    um erro HTTP 404.
    """

    @abstractmethod
    def get_all(self) -> list[ProductModel]:
        """
        Retorna todos os produtos armazenados.

        Retorna:
            list[ProductModel]: Lista com todos os produtos. Retorna lista
                                vazia se não houver produtos cadastrados.
        """
        ...

    @abstractmethod
    def get_by_id(self, product_id: int) -> ProductModel | None:
        """
        Busca um produto pelo seu ID.

        Argumentos:
            product_id (int): O ID do produto a ser encontrado.

        Retorna:
            ProductModel | None: O produto encontrado, ou `None` se não existir.
                                 Nota: retorna `None` em vez de lançar exceção.
                                 A decisão de lançar HTTP 404 é do Service,
                                 não do Repository.
        """
        ...

    @abstractmethod
    def create(self, product: ProductModel) -> ProductModel:
        """
        Persiste um novo produto no armazenamento.

        Argumentos:
            product (ProductModel): O objeto produto a ser salvo. Os campos
                                    `id` e `created_at` serão gerados pelo
                                    armazenamento (ex: auto-incremento do banco).

        Retorna:
            ProductModel: O produto salvo, agora com `id` e `created_at`
                          preenchidos pelo armazenamento.
        """
        ...

    @abstractmethod
    def update(self, product: ProductModel) -> ProductModel:
        """
        Atualiza um produto existente no armazenamento.

        Este método assume que o produto já foi modificado em memória pelo
        Service. O repositório apenas persiste as alterações.

        Argumentos:
            product (ProductModel): O objeto produto com os dados atualizados.

        Retorna:
            ProductModel: O produto com os dados atualizados e persistidos.
        """
        ...

    @abstractmethod
    def delete(self, product: ProductModel) -> None:
        """
        Remove um produto do armazenamento.

        Argumentos:
            product (ProductModel): O objeto produto a ser removido.

        Retorna:
            None: Este método não retorna nada. A confirmação de exclusão
                  é responsabilidade do Service.
        """
        ...
