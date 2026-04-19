# =============================================================================
# IMPLEMENTAÇÃO CONCRETA: REPOSITÓRIO DE PRODUTOS (SQLAlchemy + PostgreSQL)
# =============================================================================
# Este módulo implementa a interface `ProductRepositoryInterface` usando
# SQLAlchemy como ORM e PostgreSQL como banco de dados.
#
# CONCEITO — Interface vs Implementação
# -----------------------------------------------------------------------------
# | Interface (app/repositories/)           | Implementação (aqui)           |
# |----------------------------------------|--------------------------------|
# | Define O QUE fazer (contrato)          | Define COMO fazer (detalhes)   |
# | Não conhece SQLAlchemy nem PostgreSQL  | Usa Session, query, commit     |
# | Pode ter múltiplas implementações      | É UMA das possíveis            |
# | O Service depende APENAS dela          | Injetada no Service via DI     |
# |----------------------------------------|--------------------------------|
#
# ANALOGIA:
# A interface é como um contrato de aluguel: define as regras (pagar aluguel,
# manter o imóvel). A implementação é o inquilino real que cumpre o contrato.
# O proprietário (Service) não se importa QUEM é o inquilino, desde que
# ele cumpra o contrato (interface).
#
# INJEÇÃO DE DEPENDÊNCIAS:
# A função `get_product_repository()` no final deste módulo é o ponto de
# integração com o FastAPI. Ela:
#   1. Recebe a sessão do banco via `Depends(get_db)`
#   2. Cria uma instância de `ProductRepositoryImpl` com essa sessão
#   3. Entrega ao endpoint via `yield` (garantindo cleanup)
# =============================================================================

from fastapi import Depends
from sqlalchemy.orm import Session

from app.infrastructure.database import get_db
from app.infrastructure.models.product_model import ProductModel
from app.domain.repositories.product_repository import ProductRepositoryInterface


class ProductRepositoryImpl(ProductRepositoryInterface):
    """
    Implementação concreta do repositório de produtos usando SQLAlchemy.

    Esta classe herda de `ProductRepositoryInterface` e implementa todos os
    métodos abstratos usando operações do SQLAlchemy na sessão do PostgreSQL.

    Cada instância recebe uma `Session` do SQLAlchemy no construtor, injetada
    pelo FastAPI via Dependency Injection. A sessão é o canal de comunicação
    com o banco de dados.

    Por que receber a Session no construtor?
    - Permite que o ciclo de vida da sessão seja gerenciado EXTERNAMENTE
      (pelo FastAPI, via get_db()). O repositório não cria nem fecha sessões.
    - Facilita testes: podemos injetar uma sessão de teste com banco in-memory.
    """

    def __init__(self, db: Session) -> None:
        """
        Inicializa o repositório com uma sessão ativa do SQLAlchemy.

        Argumentos:
            db (Session): Sessão ativa do SQLAlchemy, que será utilizada
                          por todos os métodos deste repositório para
                          comunicar-se com o banco de dados PostgreSQL.
        """
        # Armazena a sessão como atributo privado da instância.
        # O prefixo `_` indica que este atributo é interno ao repositório
        # e não deve ser acessado diretamente de fora da classe.
        self._db = db

    def get_all(self) -> list[ProductModel]:
        """
        Retorna todos os produtos do banco de dados.

        Equivalente ao SQL: SELECT * FROM products.products

        Retorna:
            list[ProductModel]: Lista com todos os produtos cadastrados.
        """
        # `self._db.query(ProductModel)` cria um objeto Query do SQLAlchemy.
        # `.all()` executa a query e retorna uma lista Python com os resultados.
        return self._db.query(ProductModel).all()

    def get_by_id(self, product_id: int) -> ProductModel | None:
        """
        Busca um produto pelo ID no banco de dados.

        Equivalente ao SQL: SELECT * FROM products.products WHERE id = :id

        Argumentos:
            product_id (int): O ID do produto a ser encontrado.

        Retorna:
            ProductModel | None: O produto encontrado, ou `None` se não existir.
        """
        # `.filter()` adiciona a cláusula WHERE à query.
        # `.first()` retorna o primeiro resultado ou `None` se não encontrar.
        # Note: retornamos `None` em vez de lançar exceção — a decisão de
        # lançar HTTP 404 é responsabilidade do Service, não do Repository.
        return (
            self._db.query(ProductModel).filter(ProductModel.id == product_id).first()
        )

    def create(self, product: ProductModel) -> ProductModel:
        """
        Persiste um novo produto no banco de dados PostgreSQL.

        O fluxo de persistência segue 3 etapas do SQLAlchemy:
          1. `add()` — Marca o objeto para inserção na sessão
          2. `commit()` — Envia o INSERT ao banco (transação atômica)
          3. `refresh()` — Recarrega o objeto com campos gerados pelo banco
             (id via SERIAL e created_at via DEFAULT NOW())

        Argumentos:
            product (ProductModel): O objeto produto a ser salvo.

        Retorna:
            ProductModel: O produto salvo, com `id` e `created_at` preenchidos.
        """
        # Marca o produto para inserção. Nenhum SQL é enviado ainda.
        self._db.add(product)

        # Persiste todas as operações pendentes como uma transação atômica.
        self._db.commit()

        # Recarrega o objeto com os campos gerados pelo PostgreSQL.
        self._db.refresh(product)

        return product

    def update(self, product: ProductModel) -> ProductModel:
        """
        Persiste as alterações de um produto existente no banco de dados.

        O SQLAlchemy rastreia automaticamente quais atributos do objeto foram
        alterados (dirty tracking). O `commit()` gera apenas o UPDATE com
        os campos que realmente mudaram, otimizando a operação.

        Argumentos:
            product (ProductModel): O objeto produto já modificado em memória.

        Retorna:
            ProductModel: O produto com as alterações persistidas.
        """
        # O SQLAlchemy já rastreou as alterações feitas nos atributos do objeto.
        # O `commit()` gera o UPDATE SQL apenas para os campos que mudaram.
        self._db.commit()

        # Recarrega o objeto para garantir consistência com o banco.
        self._db.refresh(product)

        return product

    def delete(self, product: ProductModel) -> None:
        """
        Remove um produto do banco de dados PostgreSQL.

        Equivalente ao SQL: DELETE FROM products.products WHERE id = :id

        Argumentos:
            product (ProductModel): O objeto produto a ser removido.
        """
        # Marca o produto para exclusão na sessão.
        self._db.delete(product)

        # Persiste a exclusão no banco de dados.
        self._db.commit()


# -----------------------------------------------------------------------------
# Função de Injeção de Dependências (Dependency Injection)
# -----------------------------------------------------------------------------
# Esta função é o "ponto de conexão" entre o FastAPI e o repositório.
# Ela segue o mesmo padrão do `get_db()`: é um generator que cria o recurso,
# entrega via `yield`, e garante cleanup no `finally`.
#
# FLUXO COMPLETO DE INJEÇÃO:
#   1. O endpoint declara: `repo = Depends(get_product_repository)`
#   2. O FastAPI vê que `get_product_repository` depende de `Depends(get_db)`
#   3. O FastAPI resolve `get_db()` primeiro → cria sessão
#   4. A sessão é passada para `get_product_repository()` → cria repositório
#   5. O repositório é injetado no endpoint → endpoint chama o service
#   6. Após a resposta, o FastAPI fecha tudo na ordem inversa
#
# CADEIA DE DEPENDÊNCIAS:
#   get_db() → Session → get_product_repository() → ProductRepositoryImpl
def get_product_repository(
    db: Session = Depends(get_db),
) -> ProductRepositoryImpl:
    """
    Cria e fornece uma instância do repositório de produtos para uso nos endpoints.

    Esta função é usada como dependência do FastAPI via `Depends(get_product_repository)`.
    Ela recebe a sessão do banco de dados automaticamente (via `Depends(get_db)`)
    e cria uma instância do repositório concreto com essa sessão.

    Argumentos:
        db (Session): Sessão do SQLAlchemy, injetada automaticamente pelo FastAPI.

    Retorna:
        ProductRepositoryImpl: Instância do repositório pronta para uso.
    """
    # Instancia o repositório concreto passando a sessão do banco.
    # O repositório usará essa sessão em todas as suas operações CRUD.
    return ProductRepositoryImpl(db)
