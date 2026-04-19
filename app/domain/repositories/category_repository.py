# =============================================================================
# INTERFACE DO REPOSITÓRIO DE CATEGORIAS
# =============================================================================
# Este módulo define o CONTRATO (interface) que qualquer repositório de
# categorias deve seguir. Ele usa ABC (Abstract Base Class) do Python para
# garantir que todas as implementações concretas possuam os métodos necessários.
#
# OPERAÇÕES DISPONÍVEIS:
#   - get_all()                         → lista todas as categorias
#   - get_by_id(category_id)            → busca por ID (retorna None se não existe)
#   - create(category)                  → persiste uma nova categoria
#   - update(category)                  → persiste alterações em categoria existente
#   - delete(category)                  → remove uma categoria
#   - has_linked_products(category_id)  → verifica se existem produtos vinculados
#
# MÉTODO ESPECIAL — has_linked_products:
# -----------------------------------------------------------------------------
# Este método suporta a regra de negócio de "deleção restrita" (RESTRICT):
# uma categoria não pode ser removida enquanto existirem produtos vinculados.
# Ao invés de depender de um erro de integridade do banco de dados (IntegrityError),
# o Service verifica explicitamente ANTES de tentar deletar, podendo retornar
# uma resposta HTTP 409 Conflict estruturada com Problem Details.
#
# PADRÃO REPOSITORY — Responsabilidade dos métodos:
# -----------------------------------------------------------------------------
# Os métodos NUNCA lançam exceções HTTP (HTTPException).
# Eles retornam `None` quando um item não é encontrado.
# A responsabilidade de lançar exceções de domínio é do Service (Application layer).
# =============================================================================

from abc import ABC, abstractmethod

from app.infrastructure.models.category_model import CategoryModel


class CategoryRepositoryInterface(ABC):
    """
    Interface abstrata que define o contrato para repositórios de categorias.

    Qualquer classe que herde desta interface DEVE implementar todos os
    métodos abstratos listados abaixo. Se algum método não for implementado,
    o Python lançará um TypeError ao tentar instanciar a classe.

    Esta interface NÃO sabe como os dados são armazenados. Ela apenas define
    QUAIS operações estão disponíveis para a camada de Application (services).
    """

    @abstractmethod
    def get_all(self) -> list[CategoryModel]:
        """
        Retorna todas as categorias armazenadas.

        Retorna:
            list[CategoryModel]: Lista com todas as categorias. Retorna lista
                                 vazia se não houver categorias cadastradas.
        """
        ...

    @abstractmethod
    def get_by_id(self, category_id: int) -> CategoryModel | None:
        """
        Busca uma categoria pelo seu ID.

        Argumentos:
            category_id (int): O ID da categoria a ser encontrada.

        Retorna:
            CategoryModel | None: A categoria encontrada, ou `None` se não existir.
                                   Nota: retorna `None` em vez de lançar exceção.
                                   A decisão de lançar exceção de domínio é do
                                   Service, não do Repository.
        """
        ...

    @abstractmethod
    def create(self, category: CategoryModel) -> CategoryModel:
        """
        Persiste uma nova categoria no armazenamento.

        Argumentos:
            category (CategoryModel): O objeto categoria a ser salvo. Os campos
                                       `id` e `created_at` serão gerados pelo
                                       armazenamento (ex: auto-incremento do banco).

        Retorna:
            CategoryModel: A categoria salva, agora com `id` e `created_at`
                            preenchidos pelo armazenamento.
        """
        ...

    @abstractmethod
    def update(self, category: CategoryModel) -> CategoryModel:
        """
        Atualiza uma categoria existente no armazenamento.

        Este método assume que a categoria já foi modificada em memória pelo
        Service. O repositório apenas persiste as alterações.

        Argumentos:
            category (CategoryModel): O objeto categoria com os dados atualizados.

        Retorna:
            CategoryModel: A categoria com os dados atualizados e persistidos.
        """
        ...

    @abstractmethod
    def delete(self, category: CategoryModel) -> None:
        """
        Remove uma categoria do armazenamento.

        Argumentos:
            category (CategoryModel): O objeto categoria a ser removido.

        Retorna:
            None: Este método não retorna nada. A confirmação de exclusão
                  é responsabilidade do Service.
        """
        ...

    @abstractmethod
    def has_linked_products(self, category_id: int) -> bool:
        """
        Verifica se existem produtos vinculados a uma categoria.

        Utilizado pelo Service antes de tentar deletar uma categoria,
        para aplicar a regra de negócio de "deleção restrita" (RESTRICT):
        uma categoria não pode ser removida enquanto tiver produtos.

        Em vez de depender de um IntegrityError do banco (que geraria HTTP 500),
        esta verificação prévia permite retornar HTTP 409 Conflict estruturado.

        Argumentos:
            category_id (int): O ID da categoria a verificar.

        Retorna:
            bool: `True` se existirem produtos vinculados, `False` caso contrário.
        """
        ...
