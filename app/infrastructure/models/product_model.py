# =============================================================================
# MODELO ORM: PRODUTO (SQLAlchemy)
# =============================================================================
# Este módulo define como a tabela `products` do banco de dados PostgreSQL
# é mapeada para uma classe Python usando SQLAlchemy.
#
# CONCEITO — Modelo ORM vs Modelo de Domínio (Pydantic)
# -----------------------------------------------------------------------------
# | Modelo ORM (SQLAlchemy)           | Modelo de Domínio (Pydantic)          |
# |-----------------------------------|---------------------------------------|
# | Mapeia colunas do banco de dados  | Define a estrutura de negócio         |
# | Herda de `Base` (declarative)     | Herda de `BaseModel` (Pydantic)       |
# | Usado pela camada de serviço      | Usado como contrato entre camadas     |
# | para persistir/ler dados do banco | (schemas de entrada/saída da API)     |
# |-----------------------------------|---------------------------------------|
#
# TABELA MAPEADA:
#   Schema: products
#   Tabela: products
#   Colunas: id, name, description, price, stock, created_at
#
# IMPORTANTE: Esta classe NÃO é a mesma `Product` de `app/models/product.py`.
# Aquela é Pydantic (validação de dados). Esta é SQLAlchemy (acesso ao banco).
# =============================================================================

from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import relationship

from app.infrastructure.database import Base


class ProductModel(Base):
    """
    Modelo ORM que mapeia a tabela `products.products` no PostgreSQL.

    Cada instância desta classe representa uma LINHA da tabela no banco.
    O SQLAlchemy traduz operações Python em comandos SQL automaticamente:
      - `db.add(produto)` → INSERT INTO products.products ...
      - `db.query(ProductModel).all()` → SELECT * FROM products.products
      - `db.delete(produto)` → DELETE FROM products.products WHERE id = ...

    A conversão entre `ProductModel` (SQLAlchemy) e `ProductResponse` (Pydantic)
    é feita automaticamente pelo FastAPI graças ao `from_attributes=True` no schema.
    """

    # -------------------------------------------------------------------------
    # Configuração da tabela
    # -------------------------------------------------------------------------

    # Nome da tabela no banco de dados. O SQLAlchemy usa este valor para
    # gerar os comandos SQL corretos (ex: SELECT * FROM products).
    __tablename__ = "products"

    # `__table_args__` permite configurar metadados extras da tabela.
    # Aqui definimos que a tabela está no schema `products` do PostgreSQL,
    # e não no schema padrão `public`. Sem isso, o SQLAlchemy procuraria
    # a tabela em `public.products` e falharia com erro de tabela não encontrada.
    __table_args__ = {"schema": "products"}

    # -------------------------------------------------------------------------
    # Colunas da tabela
    # -------------------------------------------------------------------------

    # Chave primária com auto-incremento. No PostgreSQL, `serial4` cria
    # automaticamente uma sequência (SEQUENCE) que gera IDs únicos.
    # O `autoincrement=True` instrui o SQLAlchemy a delegar a geração do ID
    # ao banco, ou seja, não precisamos definir o `id` ao criar um produto.
    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    # Nome do produto. `varchar(200)` no PostgreSQL limita a 200 caracteres.
    # `nullable=False` significa que a coluna NOT NULL — o banco rejeita
    # inserções sem este campo, mesmo que a validação Pydantic falhe.
    name = Column(
        String(200),
        nullable=False,
    )

    # Descrição detalhada do produto. `text` no PostgreSQL não tem limite
    # de tamanho fixo (diferente de `varchar`), ideal para textos longos.
    # No SQLAlchemy, `Text` mapeia diretamente para o tipo `text` do Postgres.
    description = Column(
        Text,
        nullable=False,
    )

    # Preço do produto. `numeric(10, 2)` no PostgreSQL armazena valores
    # decimais com precisão EXATA: até 10 dígitos, sendo 2 casas decimais.
    # Isso evita os problemas de imprecisão do `float` (ex: 0.1 + 0.2 != 0.3).
    # No Python, o SQLAlchemy converte `Numeric` para `Decimal` automaticamente.
    price = Column(
        Numeric(10, 2),
        nullable=False,
    )

    # Quantidade em estoque. `int4` no PostgreSQL é um inteiro de 32 bits,
    # suportando valores de -2.147.483.648 a 2.147.483.647.
    stock = Column(
        Integer,
        nullable=False,
    )

    # Data e hora de criação do registro. `timestamp` no PostgreSQL armazena
    # data + hora sem fuso horário. O `server_default=func.now()` define o
    # valor padrão diretamente no banco (via SQL `DEFAULT NOW()`), garantindo
    # que o timestamp seja gerado pelo servidor do banco, não pela aplicação.
    # Isso é mais confiável quando há múltiplas instâncias da API rodando.
    created_at = Column(
        DateTime,
        server_default=func.now(),
    )

    # Chave estrangeira para a tabela `products.categories`.
    # `nullable=False` → todo produto DEVE pertencer a uma categoria (NOT NULL).
    # `ondelete="RESTRICT"` instrui o PostgreSQL a BLOQUEAR a deleção de uma
    # categoria enquanto existirem produtos vinculados, evitando registros órfãos.
    # Nota: a verificação prévia no Service (has_linked_products) garante uma
    # resposta HTTP 409 estruturada antes que o banco precise rejeitar.
    category_id = Column(
        Integer,
        ForeignKey("products.categories.id", ondelete="RESTRICT"),
        nullable=False,
    )

    # -------------------------------------------------------------------------
    # Relacionamentos ORM
    # -------------------------------------------------------------------------

    # Relacionamento N:1 com CategoryModel (o lado "muitos" do relacionamento).
    # `back_populates="products"` sincroniza com o atributo `products` do
    # CategoryModel, criando uma navegação bidirecional:
    #   - `produto.category` → objeto da categoria deste produto
    #   - `categoria.products` → lista de produtos desta categoria
    #
    # `lazy="joined"` instrui o SQLAlchemy a carregar a categoria usando um
    # JOIN SQL na mesma query do produto, evitando o problema N+1:
    # sem isso, acessar `produto.category` geraria uma nova query ao banco
    # para CADA produto retornado numa listagem.
    category = relationship(
        "CategoryModel",
        back_populates="products",
        lazy="joined",
    )
