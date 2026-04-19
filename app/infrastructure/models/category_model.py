# =============================================================================
# MODELO ORM: CATEGORIA (SQLAlchemy)
# =============================================================================
# Este módulo define como a tabela `categories` do banco de dados PostgreSQL
# é mapeada para uma classe Python usando SQLAlchemy.
#
# TABELA MAPEADA:
#   Schema: products
#   Tabela: categories
#   Colunas: id, name, description, created_at
#
# RELACIONAMENTO COM PRODUTOS:
#   - Uma Categoria pode ter MUITOS Produtos (relação 1:N)
#   - O lado "um" (Category) declara a `relationship("ProductModel", ...)`
#   - O lado "muitos" (Product) possui a coluna `category_id` como FK
#   - O `back_populates` sincroniza os dois lados do relacionamento:
#     `categoria.products` retorna a lista de produtos
#     `produto.category` retorna o objeto de categoria
#
# ORDEM DE CRIAÇÃO NO BANCO:
#   A tabela `categories` deve ser criada ANTES da tabela `products`,
#   pois `products` possui uma FK referenciando `categories.id`.
#   O SQLAlchemy resolve essa ordem automaticamente ao analisar as
#   dependências declaradas via `ForeignKey(...)`.
#
# IMPORTANTE: Esta classe NÃO é a mesma `Category` de `app/domain/models/`.
# Aquela é Pydantic (contrato de domínio). Esta é SQLAlchemy (acesso ao banco).
# =============================================================================

from sqlalchemy import Column, DateTime, Integer, String, Text, func
from sqlalchemy.orm import relationship

from app.infrastructure.database import Base


class CategoryModel(Base):
    """
    Modelo ORM que mapeia a tabela `products.categories` no PostgreSQL.

    Cada instância desta classe representa uma LINHA da tabela no banco.
    O SQLAlchemy traduz operações Python em comandos SQL automaticamente:
      - `db.add(categoria)` → INSERT INTO products.categories ...
      - `db.query(CategoryModel).all()` → SELECT * FROM products.categories
      - `db.delete(categoria)` → DELETE FROM products.categories WHERE id = ...

    A conversão entre `CategoryModel` (SQLAlchemy) e `CategoryResponse` (Pydantic)
    é feita automaticamente pelo FastAPI graças ao `from_attributes=True` no schema.
    """

    # -------------------------------------------------------------------------
    # Configuração da tabela
    # -------------------------------------------------------------------------

    # Nome da tabela no banco de dados.
    __tablename__ = "categories"

    # Define que a tabela está no schema `products` do PostgreSQL,
    # e não no schema padrão `public`.
    __table_args__ = {"schema": "products"}

    # -------------------------------------------------------------------------
    # Colunas da tabela
    # -------------------------------------------------------------------------

    # Chave primária com auto-incremento. No PostgreSQL, o `autoincrement=True`
    # instrui o SQLAlchemy a delegar a geração do ID ao banco (via SERIAL/SEQUENCE).
    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    # Nome da categoria. `varchar(200)` no PostgreSQL limita a 200 caracteres.
    # `nullable=False` → coluna NOT NULL no banco de dados.
    name = Column(
        String(200),
        nullable=False,
    )

    # Descrição da categoria. `text` no PostgreSQL não tem limite de tamanho,
    # ideal para descrições de tamanho variável.
    description = Column(
        Text,
        nullable=False,
    )

    # Data e hora de criação do registro, gerada pelo servidor do banco
    # via `DEFAULT NOW()`. Mais confiável do que gerar na aplicação quando
    # múltiplas instâncias da API estão rodando.
    created_at = Column(
        DateTime,
        server_default=func.now(),
    )

    # -------------------------------------------------------------------------
    # Relacionamentos ORM
    # -------------------------------------------------------------------------

    # Relacionamento 1:N com ProductModel (o lado "um" do relacionamento).
    # `back_populates="category"` sincroniza com o atributo `category` do
    # ProductModel, criando uma navegação bidirecional:
    #   - `categoria.products` → lista de produtos desta categoria
    #   - `produto.category`   → objeto da categoria deste produto
    #
    # O argumento é uma string ("ProductModel") para evitar importação circular.
    # O SQLAlchemy resolve a referência em tempo de execução.
    products = relationship(
        "ProductModel",
        back_populates="category",
    )
