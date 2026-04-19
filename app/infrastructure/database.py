# =============================================================================
# CONFIGURAÇÃO DO BANCO DE DADOS (DATABASE)
# =============================================================================
# Este módulo centraliza toda a configuração de conexão com o banco de dados
# PostgreSQL usando SQLAlchemy como ORM (Object-Relational Mapper).
#
# CONCEITO — O que é um ORM?
# -----------------------------------------------------------------------------
# Um ORM (Mapeamento Objeto-Relacional) permite interagir com o banco de dados
# usando objetos Python em vez de SQL puro. Em vez de escrever:
#   cursor.execute("SELECT * FROM products WHERE id = 1")
# Escrevemos:
#   db.query(ProductModel).filter(ProductModel.id == 1).first()
#
# Vantagens do ORM:
#   - Código mais legível e Pythonic
#   - Proteção automática contra SQL Injection
#   - Independência de banco (trocar PostgreSQL por MySQL é trivial)
#   - Migrations e controle de schema facilitados
#
# COMPONENTES PRINCIPAIS DESTE MÓDULO:
#   1. Engine    → o "motor" que gerencia a conexão física com o banco
#   2. Session   → uma "conversa" com o banco (abre, opera, fecha)
#   3. Base      → classe mãe de todos os modelos ORM
#   4. get_db()  → função que fornece sessões aos endpoints via DI
# =============================================================================

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.infrastructure.settings import DATABASE_URL

# -----------------------------------------------------------------------------
# 1. Engine — Motor de conexão com o banco de dados
# -----------------------------------------------------------------------------
# O `engine` é o componente de mais baixo nível do SQLAlchemy. Ele:
#   - Gerencia um pool de conexões TCP com o PostgreSQL
#   - Traduz chamadas Python em comandos SQL específicos do PostgreSQL
#   - Reutiliza conexões para evitar o overhead de abrir/fechar a cada query
#
# O pool padrão mantém 5 conexões abertas e permite até 10 simultâneas.
# Em produção, esses valores podem ser ajustados via parâmetros do engine.
engine = create_engine(DATABASE_URL)

# -----------------------------------------------------------------------------
# 2. SessionLocal — Fábrica de sessões do banco de dados
# -----------------------------------------------------------------------------
# Uma "Session" no SQLAlchemy é como uma transação do banco de dados:
#   - Acumula operações (INSERT, UPDATE, DELETE) em memória
#   - Persiste tudo de uma vez com `commit()`
#   - Desfaz tudo com `rollback()` em caso de erro
#
# `sessionmaker` cria uma FÁBRICA (não uma sessão em si). Cada vez que
# chamarmos `SessionLocal()`, uma nova sessão independente é criada.
#
# Parâmetros:
#   - `autocommit=False`: Não grava no banco automaticamente. Precisamos
#     chamar `commit()` explicitamente — isso dá controle total sobre quando
#     as alterações são persistidas.
#   - `autoflush=False`: Não sincroniza objetos em memória com o banco
#     automaticamente antes de cada query. Preferimos controlar quando isso
#     acontece para evitar comportamentos inesperados.
#   - `bind=engine`: Associa esta fábrica ao engine criado acima, para que
#     cada sessão saiba qual banco de dados usar.
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# -----------------------------------------------------------------------------
# 3. Base — Classe base declarativa para modelos ORM
# -----------------------------------------------------------------------------
# Todos os modelos SQLAlchemy (como `ProductModel`) devem herdar desta classe.
# A `Base` fornece:
#   - Um registro interno de todos os modelos (usado pelo `create_all`)
#   - O atributo `metadata` que contém informações sobre todas as tabelas
#   - A mágica que transforma atributos de classe em colunas do banco
#
# Exemplo: class ProductModel(Base): ...
Base = declarative_base()


# -----------------------------------------------------------------------------
# 4. get_db() — Injeção de dependência da sessão do banco
# -----------------------------------------------------------------------------
# Esta função é um GENERATOR que segue o padrão de Dependency Injection (DI)
# do FastAPI. Ela é usada com `Depends(get_db)` nos endpoints.
#
# CONCEITO — O que é Dependency Injection?
# O FastAPI resolve automaticamente as dependências dos endpoints. Quando
# um endpoint declara `db: Session = Depends(get_db)`, o FastAPI:
#   1. Chama `get_db()` antes de processar a requisição
#   2. O `yield` entrega a sessão para o endpoint usar
#   3. Após a requisição (com ou sem erro), o `finally` fecha a sessão
#
# O `yield` transforma a função em um generator, permitindo que o FastAPI
# execute código ANTES (criar sessão) e DEPOIS (fechar sessão) do endpoint.
# Isso garante que a sessão SEMPRE seja fechada, mesmo se ocorrer uma exceção
# — similar ao padrão `with open(...) as f:` para arquivos.
#
# FLUXO COMPLETO:
#   Requisição HTTP chega → get_db() cria sessão → yield entrega ao endpoint
#   → endpoint usa a sessão → resposta enviada → finally fecha a sessão
def get_db():
    """
    Gera uma sessão do banco de dados e garante seu fechamento após o uso.

    Esta função deve ser usada exclusivamente como dependência do FastAPI
    via `Depends(get_db)`. Nunca a chame diretamente.

    Yields:
        Session: Uma sessão ativa do SQLAlchemy conectada ao PostgreSQL.
    """
    # Cria uma nova sessão a partir da fábrica.
    # Cada requisição HTTP recebe sua própria sessão isolada.
    db = SessionLocal()

    try:
        # `yield` pausa a execução e entrega a sessão ao endpoint.
        # O código do endpoint executa aqui, usando `db` normalmente.
        yield db
    finally:
        # Este bloco SEMPRE executa, mesmo se o endpoint lançar uma exceção.
        # Fechar a sessão libera a conexão de volta para o pool do engine,
        # evitando vazamento de conexões (connection leak).
        db.close()
