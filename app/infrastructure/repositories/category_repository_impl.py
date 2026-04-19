# =============================================================================
# IMPLEMENTAÇÃO CONCRETA: REPOSITÓRIO DE CATEGORIAS (SQLAlchemy + PostgreSQL)
# =============================================================================
# Este módulo implementa a interface `CategoryRepositoryInterface` usando
# SQLAlchemy como ORM e PostgreSQL como banco de dados.
#
# MÉTODO ESPECIAL — has_linked_products():
# -----------------------------------------------------------------------------
# Este método consulta a tabela `products` para verificar se existem produtos
# vinculados à categoria. Isso pode parecer que "viola" a separação de
# responsabilidades (um repositório de Category consultando dados de Product),
# mas é uma decisão pragmática:
#
#   1. A REGRA DE NEGÓCIO ("categoria não pode ser deletada se tiver produtos")
#      fica no Service (camada de Application), não aqui.
#   2. O repositório apenas responde "tem produtos vinculados?" (sim/não),
#      sem emitir nenhum julgamento sobre o que fazer com isso.
#   3. Em arquiteturas maiores, isso poderia ser resolvido com um UnitOfWork
#      ou com um Service que coordena múltiplos repositórios. Para este demo,
#      a consulta direta é a solução mais simples e legível.
#
# INJEÇÃO DE DEPENDÊNCIAS:
# A função `get_category_repository()` no final deste módulo é o ponto de
# integração com o FastAPI, seguindo o mesmo padrão de `get_product_repository()`.
# =============================================================================

from fastapi import Depends
from sqlalchemy.orm import Session

from app.domain.repositories.category_repository import CategoryRepositoryInterface
from app.infrastructure.database import get_db
from app.infrastructure.models.category_model import CategoryModel
from app.infrastructure.models.product_model import ProductModel


class CategoryRepositoryImpl(CategoryRepositoryInterface):
    """
    Implementação concreta do repositório de categorias usando SQLAlchemy.

    Esta classe herda de `CategoryRepositoryInterface` e implementa todos os
    métodos abstratos usando operações do SQLAlchemy na sessão do PostgreSQL.

    Cada instância recebe uma `Session` do SQLAlchemy no construtor, injetada
    pelo FastAPI via Dependency Injection.
    """

    def __init__(self, db: Session) -> None:
        """
        Inicializa o repositório com uma sessão ativa do SQLAlchemy.

        Argumentos:
            db (Session): Sessão ativa do SQLAlchemy, que será utilizada
                          por todos os métodos deste repositório.
        """
        self._db = db

    def get_all(self) -> list[CategoryModel]:
        """
        Retorna todas as categorias do banco de dados.

        Equivalente ao SQL: SELECT * FROM products.categories

        Retorna:
            list[CategoryModel]: Lista com todas as categorias cadastradas.
        """
        return self._db.query(CategoryModel).all()

    def get_by_id(self, category_id: int) -> CategoryModel | None:
        """
        Busca uma categoria pelo ID no banco de dados.

        Equivalente ao SQL: SELECT * FROM products.categories WHERE id = :id

        Argumentos:
            category_id (int): O ID da categoria a ser encontrada.

        Retorna:
            CategoryModel | None: A categoria encontrada, ou `None` se não existir.
        """
        return (
            self._db.query(CategoryModel)
            .filter(CategoryModel.id == category_id)
            .first()
        )

    def create(self, category: CategoryModel) -> CategoryModel:
        """
        Persiste uma nova categoria no banco de dados PostgreSQL.

        O fluxo de persistência segue 3 etapas do SQLAlchemy:
          1. `add()` — Marca o objeto para inserção na sessão
          2. `commit()` — Envia o INSERT ao banco (transação atômica)
          3. `refresh()` — Recarrega o objeto com campos gerados pelo banco
             (id via SERIAL e created_at via DEFAULT NOW())

        Argumentos:
            category (CategoryModel): O objeto categoria a ser salvo.

        Retorna:
            CategoryModel: A categoria salva, com `id` e `created_at` preenchidos.
        """
        self._db.add(category)
        self._db.commit()
        self._db.refresh(category)
        return category

    def update(self, category: CategoryModel) -> CategoryModel:
        """
        Persiste as alterações de uma categoria existente no banco de dados.

        O SQLAlchemy rastreia automaticamente quais atributos do objeto foram
        alterados (dirty tracking). O `commit()` gera apenas o UPDATE com
        os campos que realmente mudaram.

        Argumentos:
            category (CategoryModel): O objeto categoria já modificado em memória.

        Retorna:
            CategoryModel: A categoria com as alterações persistidas.
        """
        self._db.commit()
        self._db.refresh(category)
        return category

    def delete(self, category: CategoryModel) -> None:
        """
        Remove uma categoria do banco de dados PostgreSQL.

        Equivalente ao SQL: DELETE FROM products.categories WHERE id = :id

        ATENÇÃO: Este método não verifica produtos vinculados. A regra de negócio
        de "deleção restrita" deve ser verificada pelo Service ANTES de chamar
        este método (via `has_linked_products()`).

        Argumentos:
            category (CategoryModel): O objeto categoria a ser removido.
        """
        self._db.delete(category)
        self._db.commit()

    def has_linked_products(self, category_id: int) -> bool:
        """
        Verifica se existem produtos vinculados a uma categoria.

        Consulta a tabela `products` para contar os produtos com o
        `category_id` informado. Retorna `True` se existir ao menos um.

        Esta operação usa `.count()` em vez de `.all()` para eficiência:
        o banco retorna apenas um número inteiro (não carrega objetos em memória).

        Equivalente ao SQL:
            SELECT COUNT(*) FROM products.products WHERE category_id = :id

        Argumentos:
            category_id (int): O ID da categoria a verificar.

        Retorna:
            bool: `True` se existirem produtos vinculados, `False` caso contrário.
        """
        count = (
            self._db.query(ProductModel)
            .filter(ProductModel.category_id == category_id)
            .count()
        )
        return count > 0


# -----------------------------------------------------------------------------
# Função de Injeção de Dependências (Dependency Injection)
# -----------------------------------------------------------------------------
# CADEIA DE DEPENDÊNCIAS:
#   get_db() → Session → get_category_repository() → CategoryRepositoryImpl
def get_category_repository(
    db: Session = Depends(get_db),
) -> CategoryRepositoryImpl:
    """
    Cria e fornece uma instância do repositório de categorias para uso nos endpoints.

    Esta função é usada como dependência do FastAPI via `Depends(get_category_repository)`.
    Ela recebe a sessão do banco de dados automaticamente (via `Depends(get_db)`)
    e cria uma instância do repositório concreto com essa sessão.

    Argumentos:
        db (Session): Sessão do SQLAlchemy, injetada automaticamente pelo FastAPI.

    Retorna:
        CategoryRepositoryImpl: Instância do repositório pronta para uso.
    """
    return CategoryRepositoryImpl(db)
