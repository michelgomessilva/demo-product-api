# 📚 EXPLANATION — Conceitos e Fundamentos do Projeto

Este documento explica em profundidade **todos os conceitos** de engenharia de software, programação orientada a objetos, padrões de projeto e tecnologias utilizados nesta API. O objetivo é que você consiga ler este material e compreender o **porquê** de cada decisão técnica, não apenas o **como**.

---

## Índice

1. [Clean Architecture](#1-clean-architecture)
2. [Programação Orientada a Objetos (OO)](#2-programação-orientada-a-objetos-oo)
3. [Princípios SOLID](#3-princípios-solid)
4. [Padrões de Projeto (Design Patterns)](#4-padrões-de-projeto-design-patterns)
5. [API REST — Conceitos e Verbos HTTP](#5-api-rest--conceitos-e-verbos-http)
6. [Bibliotecas e Frameworks Utilizados](#6-bibliotecas-e-frameworks-utilizados)
7. [Conceitos Avançados de Python](#7-conceitos-avançados-de-python)
8. [Boas Práticas Aplicadas](#8-boas-práticas-aplicadas)
9. [Problem Details — RFC 9457](#9-problem-details--rfc-9457)
10. [Exception Handlers no FastAPI](#10-exception-handlers-no-fastapi)
11. [Relacionamentos ORM — Category e Product](#11-relacionamentos-orm--category-e-product)
12. [Exception Handlers Modulares — SOLID na Prática](#12-exception-handlers-modulares--solid-na-prática)
13. [Glossário Rápido](#13-glossário-rápido)

---

## 1. Clean Architecture

### O que é?

A Clean Architecture foi proposta por Robert C. Martin ("Uncle Bob") e organiza o código em **camadas concêntricas**, onde as dependências sempre apontam **de fora para dentro**. Isso garante que o núcleo do sistema (regras de negócio) nunca dependa de detalhes externos (frameworks, bancos de dados, APIs).

### A Dependency Rule (Regra de Dependência)

> **"Dependências de código-fonte devem apontar apenas para DENTRO, em direção às políticas de alto nível."**

Isso significa:
- O **Domain** (centro) não importa nada de fora
- A **Application** pode importar do Domain, mas não da API ou Infrastructure
- A **API** pode importar do Application e Domain
- A **Infrastructure** pode importar de todas (é a camada mais externa)

### As 4 Camadas neste Projeto

```
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│   ┌───────────────────────────────────────────────────┐     │
│   │                                                   │     │
│   │   ┌───────────────────────────────────────┐       │     │
│   │   │                                       │       │     │
│   │   │   ┌───────────────────────────┐       │       │     │
│   │   │   │                           │       │       │     │
│   │   │   │     DOMAIN (centro)       │       │       │     │
│   │   │   │     models/               │       │       │     │
│   │   │   │     repositories/ (ABC)   │       │       │     │
│   │   │   │                           │       │       │     │
│   │   │   └───────────────────────────┘       │       │     │
│   │   │                                       │       │     │
│   │   │         APPLICATION                   │       │     │
│   │   │         services/                     │       │     │
│   │   │                                       │       │     │
│   │   └───────────────────────────────────────┘       │     │
│   │                                                   │     │
│   │             API                                   │     │
│   │             routers/ + schemas/                   │     │
│   │                                                   │     │
│   └───────────────────────────────────────────────────┘     │
│                                                             │
│               INFRASTRUCTURE                                │
│               database/ + ORM models/ + repository impl/    │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### Camada 1: Domain (app/domain/) — O Centro

A camada mais interna, que contém:

| Pasta | Conteúdo | Responsabilidade |
|-------|----------|-----------------|
| `models/` | `Product` (Pydantic) | Entidades de negócio — como um produto EXISTE no sistema |
| `repositories/` | `ProductRepositoryInterface` (ABC) | Contratos — O QUE o sistema precisa para acessar dados |

**Regra:** O Domain NÃO importa nada de `api/`, `application/` ou `infrastructure/`.

**Por que os repositórios ficam no Domain?**

```python
# O Domain define O QUE ele PRECISA (contrato), não COMO fazer.
# É como um departamento de compras que diz: "preciso de 100 canetas"
# sem se importar se o fornecedor é a Bic, a Faber-Castell, ou uma fábrica local.

class ProductRepositoryInterface(ABC):
    @abstractmethod
    def get_all(self) -> list[ProductModel]: ...      # "Preciso listar produtos"
    @abstractmethod
    def get_by_id(self, id: int) -> ProductModel | None: ...  # "Preciso buscar por ID"
    @abstractmethod
    def create(self, product: ProductModel) -> ProductModel: ...  # "Preciso criar"
```

### Camada 2: Application (app/application/) — Casos de Uso

Contém a lógica de negócio, que orquestra operações usando as interfaces do Domain:

| Pasta | Conteúdo | Responsabilidade |
|-------|----------|-----------------|
| `services/` | `product_services.py` | Regras de negócio: coordenar CRUD, lançar exceções de domínio, validar regras |

**Regra:** A Application importa do Domain (interfaces e exceções), mas NÃO sabe nada de HTTP, SQL ou frameworks.

```python
# app/application/services/product_services.py
# Note: NENHUM import de SQLAlchemy, FastAPI ou banco.
from app.domain.repositories.product_repository import ProductRepositoryInterface
from app.domain.exceptions import ProductNotFoundException

def get_all_products(repository: ProductRepositoryInterface):
    return repository.get_all()  # Não sabe se é PostgreSQL, MongoDB ou memória

def get_product_by_id(repository: ProductRepositoryInterface, product_id: int):
    product = repository.get_by_id(product_id)
    if product is None:
        raise ProductNotFoundException(product_id=product_id)  # Exceção de DOMÍNIO, não HTTP
    return product
```

### Camada 3: API (app/api/) — Interface HTTP

A interface de comunicação com o mundo externo via HTTP:

| Pasta | Conteúdo | Responsabilidade |
|-------|----------|-----------------|
| `routers/` | `products.py` | Endpoints HTTP — recebem requisições, injetam dependências, retornam respostas |
| `schemas/` | `product.py` | Contratos de entrada/saída — validação Pydantic (o que o cliente envia e recebe) |

**Regra:** A API importa do Application (services) e Domain (interfaces), mas NÃO acessa o banco diretamente.

```python
# app/api/routers/products.py
from app.application.services import product_services           # Application
from app.domain.repositories.product_repository import ProductRepositoryInterface  # Domain

@router.get("/")
def list_products(
    repository: ProductRepositoryInterface = Depends(get_product_repository),
):
    return product_services.get_all_products(repository)
```

### Camada 4: Infrastructure (app/infrastructure/) — Detalhes Técnicos

A camada mais externa, com detalhes que podem mudar sem afetar o resto:

| Pasta | Conteúdo | Responsabilidade |
|-------|----------|-----------------|
| `database.py` | Engine, SessionLocal, get_db() | Configuração de conexão com PostgreSQL |
| `settings.py` | DATABASE_URL | Variáveis de ambiente |
| `models/` | `ProductModel` (SQLAlchemy) | Mapeamento ORM da tabela do banco |
| `repositories/` | `ProductRepositoryImpl` | Implementação CONCRETA do repositório |

**Regra:** A Infrastructure implementa os contratos definidos pelo Domain.

```python
# app/infrastructure/repositories/product_repository_impl.py
from app.domain.repositories.product_repository import ProductRepositoryInterface

class ProductRepositoryImpl(ProductRepositoryInterface):
    def __init__(self, db: Session):
        self._db = db

    def get_all(self) -> list[ProductModel]:
        return self._db.query(ProductModel).all()  # AQUI sim, conhece SQLAlchemy
```

### Benefícios da Clean Architecture

| Benefício | Explicação |
|-----------|-----------|
| **Independência de framework** | Se trocar FastAPI por Flask, só a camada API muda |
| **Independência de banco** | Se trocar PostgreSQL por MongoDB, só a Infrastructure muda |
| **Testabilidade** | Para testar o Service, injeta um repositório fake (sem banco real) |
| **Manutenibilidade** | Cada camada muda por um motivo diferente |
| **Clareza** | Qualquer dev novo sabe exatamente onde colocar cada tipo de código |

---

## 2. Programação Orientada a Objetos (OO)

### Os 4 Pilares da OO

#### 2.1 Encapsulamento

**Conceito**: Esconder os detalhes internos e expor apenas uma interface pública.

```python
# app/infrastructure/repositories/product_repository_impl.py
class ProductRepositoryImpl(ProductRepositoryInterface):
    def __init__(self, db: Session) -> None:
        self._db = db  # Privado — ninguém de fora acessa

    def get_all(self) -> list[ProductModel]:
        return self._db.query(ProductModel).all()  # Detalhe interno encapsulado
# O Service chama repository.get_all() sem saber da existência do self._db
```

#### 2.2 Herança

**Conceito**: Uma classe herda atributos e comportamentos de outra.

```python
# Cadeia de herança do repositório:
ABC (Python)
    └── ProductRepositoryInterface (contrato)
            └── ProductRepositoryImpl (implementação SQLAlchemy)

# Cadeia de herança dos schemas:
BaseModel (Pydantic)
    └── Product (domínio)
            └── ProductResponse (resposta da API)
```

#### 2.3 Polimorfismo

**Conceito**: Objetos de tipos diferentes usados de forma intercambiável.

```python
def get_all_products(repository: ProductRepositoryInterface):
    return repository.get_all()
    # Aceita QUALQUER implementação que respeite a interface:
    # - ProductRepositoryImpl (PostgreSQL)
    # - ProductRepositoryMemory (lista em memória — para testes)
    # - ProductRepositoryMongo (MongoDB — futuro)
```

#### 2.4 Abstração

**Conceito**: Representar conceitos complexos de forma simplificada.

```python
# A interface ABSTRAI a complexidade do acesso a dados.
class ProductRepositoryInterface(ABC):
    @abstractmethod
    def get_all(self) -> list[ProductModel]: ...
# O Service não precisa saber de SQL, conexões, pools, etc.
```

---

## 3. Princípios SOLID

### 3.1 S — Single Responsibility (Responsabilidade Única)

> **"Um módulo deve ter um, e apenas um, motivo para mudar."**

| Módulo | Camada | Responsabilidade ÚNICA |
|--------|--------|----------------------|
| `api/routers/products.py` | API | Receber HTTP e retornar respostas |
| `api/schemas/product.py` | API | Validar dados de entrada/saída |
| `application/services/product_services.py` | Application | Lógica de negócio |
| `domain/repositories/product_repository.py` | Domain | Contrato de acesso a dados |
| `domain/models/product.py` | Domain | Entidade de negócio |
| `infrastructure/repositories/product_repository_impl.py` | Infrastructure | Acesso ao banco (SQL) |
| `infrastructure/database.py` | Infrastructure | Conexão com o banco |
| `infrastructure/settings.py` | Infrastructure | Configuração do ambiente |

### 3.2 O — Open/Closed (Aberto/Fechado)

> **"Aberto para extensão, fechado para modificação."**

```python
# Para suportar MongoDB, basta CRIAR uma nova implementação:
# app/infrastructure/repositories/product_repository_mongo.py
# class ProductRepositoryMongo(ProductRepositoryInterface):
#     def get_all(self): return self._collection.find(...)
#
# NENHUM arquivo existente é modificado — apenas estendido.
```

### 3.3 L — Liskov Substitution (Substituição de Liskov)

> **"Subclasses devem poder substituir suas superclasses."**

```python
# ProductRepositoryImpl pode substituir ProductRepositoryInterface
# em qualquer contexto sem quebrar o programa.
def get_all_products(repository: ProductRepositoryInterface):
    return repository.get_all()  # Funciona com qualquer implementação
```

### 3.4 I — Interface Segregation (Segregação de Interfaces)

> **"Nenhum cliente deve ser forçado a depender de métodos que não utiliza."**

```python
# Schemas ESPECÍFICOS para cada operação:
# ProductCreate  → campos para criar (sem id/created_at)
# ProductUpdate  → campos para PUT (todos obrigatórios)
# ProductPatch   → campos para PATCH (todos opcionais)
# ProductResponse → todos os campos (para respostas)
```

### 3.5 D — Dependency Inversion (Inversão de Dependências)

> **"Dependa de abstrações, não de implementações concretas."**

```
ANTES: Service ──→ SQLAlchemy Session (implementação)
DEPOIS: Service ──→ Interface (abstração) ←── Implementação SQLAlchemy
```

```python
# O Service depende da INTERFACE (app/domain/repositories/)
from app.domain.repositories.product_repository import ProductRepositoryInterface

def get_all_products(repository: ProductRepositoryInterface):
    return repository.get_all()  # Desacoplado de SQLAlchemy
```

---

## 4. Padrões de Projeto (Design Patterns)

Padrões de projeto são **soluções reutilizáveis para problemas recorrentes** no design de software. Não são código pronto para copiar — são receitas que descrevem como organizar classes e responsabilidades para resolver problemas que surgem repetidamente em sistemas diferentes. Os três padrões usados neste projeto foram identificados e catalogados pelo livro "Design Patterns" (Gang of Four, 1994), mas continuam sendo aplicados diariamente em sistemas modernos.

---

### 4.1 Repository Pattern

#### O problema que ele resolve

Imagine que você tem este código no seu service:

```python
# SEM Repository Pattern — Service acoplado ao banco diretamente
from sqlalchemy.orm import Session

def get_product_by_id(db: Session, product_id: int):
    return db.query(ProductModel).filter(ProductModel.id == product_id).first()
```

Isso parece simples, mas cria problemas sérios:

- **O service conhece SQLAlchemy.** Se você quiser trocar PostgreSQL por MongoDB amanhã, precisa modificar o service — um código de regras de negócio que não deveria saber nada sobre banco de dados.
- **Testar é difícil.** Para testar a lógica de negócio, você precisa de um banco real (ou de mocks complexos do SQLAlchemy).
- **O service mistura responsabilidades:** ele deveria orquestrar regras de negócio, não escrever queries SQL.

#### A solução: uma parede entre "o que" e "como"

O Repository Pattern coloca uma **interface** (um contrato, uma promessa) entre o service e o banco de dados:

```
Service  →  Interface (contrato)  ←  Implementação (SQLAlchemy)
```

O service faz um pedido ("me dê o produto de id=99") através da interface, sem saber como esse pedido será atendido. A implementação concreta é quem sabe falar SQL.

#### Analogia do dia a dia

Pense em um restaurante:

- O **garçom** (service) anota o pedido e leva para a cozinha. Ele não sabe cozinhar.
- O **balcão de pedidos** (interface) é onde o garçom entrega o pedido. O balcão define o contrato: "todo pedido vem num papel com nome do prato e número da mesa".
- A **cozinha** (implementação) recebe o papel e executa. Pode ter fogão a gás ou elétrico — o garçom não se importa.

Se a cozinha mudar de fogão a gás para fogão elétrico, o garçom nem percebe. A interface (balcão) continuou igual.

#### Os 3 componentes no projeto

```
1. INTERFACE  ─────  app/domain/repositories/product_repository.py
   Define O QUE pode ser feito com produtos (get_all, get_by_id, create, update, delete).
   É uma classe abstrata (ABC) — não tem implementação, só a "promessa" dos métodos.

2. IMPLEMENTAÇÃO  ─  app/infrastructure/repositories/product_repository_impl.py
   Define COMO é feito: queries SQL via SQLAlchemy, transações, commits.
   Cumpre a promessa da interface.

3. FÁBRICA  ────────  get_product_repository() (no mesmo arquivo da implementação)
   Cria e entrega uma instância da implementação quando um endpoint precisa.
```

```python
# 1. INTERFACE — app/domain/repositories/product_repository.py
class ProductRepositoryInterface(ABC):
    @abstractmethod
    def get_all(self) -> list[ProductModel]: ...       # promessa: lista produtos

    @abstractmethod
    def get_by_id(self, product_id: int) -> ProductModel | None: ...  # promessa: busca por ID

    @abstractmethod
    def create(self, product: ProductModel) -> ProductModel: ...      # promessa: cria

    @abstractmethod
    def update(self, product: ProductModel) -> ProductModel: ...      # promessa: atualiza

    @abstractmethod
    def delete(self, product: ProductModel) -> None: ...              # promessa: remove
```

```python
# 2. IMPLEMENTAÇÃO — app/infrastructure/repositories/product_repository_impl.py
class ProductRepositoryImpl(ProductRepositoryInterface):
    def __init__(self, db: Session) -> None:
        self._db = db  # A sessão do banco fica AQUI — o service nunca a vê

    def get_all(self) -> list[ProductModel]:
        return self._db.query(ProductModel).all()  # SQL real

    def get_by_id(self, product_id: int) -> ProductModel | None:
        return self._db.query(ProductModel).filter(ProductModel.id == product_id).first()

    def create(self, product: ProductModel) -> ProductModel:
        self._db.add(product)
        self._db.commit()
        self._db.refresh(product)
        return product
    # ... update, delete
```

```python
# O Service usa APENAS a interface — não sabe nada de SQLAlchemy
def get_product_by_id(repository: ProductRepositoryInterface, product_id: int):
    product = repository.get_by_id(product_id)  # chama a "promessa"
    if product is None:
        raise ProductNotFoundException(product_id=product_id)
    return product
```

#### O que isso permite na prática

```python
# Para testes, você pode criar um repositório falso em memória
# sem tocar no banco de dados real:
class ProductRepositoryInMemory(ProductRepositoryInterface):
    def __init__(self):
        self._store: dict[int, ProductModel] = {}

    def get_by_id(self, product_id: int) -> ProductModel | None:
        return self._store.get(product_id)  # nenhum banco, nenhum SQL

# O service funciona identicamente — ele só conhece a interface:
fake_repo = ProductRepositoryInMemory()
result = get_product_by_id(fake_repo, 99)  # testa a lógica, não o banco
```

#### Decisão de design — Quem lança a exceção "não encontrado"?

Uma dúvida comum: por que o repositório retorna `None` em vez de já lançar a exceção?

```python
# Repository → retorna None
# Motivo: o repositório é GENÉRICO. Retornar None é neutro — não assume
# que "não encontrar" é sempre um erro. Em alguns contextos, não encontrar
# é esperado (ex: "verificar se existe antes de criar").
def get_by_id(self, product_id: int) -> ProductModel | None:
    return self._db.query(...).filter(...).first()

# Service → lança exceção de DOMÍNIO
# Motivo: o service conhece a REGRA DE NEGÓCIO. Aqui, "não encontrar"
# é definitivamente um erro — o cliente pediu algo que não existe.
def get_product_by_id(repository, product_id):
    product = repository.get_by_id(product_id)
    if product is None:
        raise ProductNotFoundException(product_id=product_id)
        # ↑ exceção de domínio — sem status code, sem headers HTTP

# Exception Handler (API) → converte para HTTP 404 com Problem Details
# O service não sabe COMO o erro será comunicado — só que ele OCORREU.
```

Essa separação garante que cada camada faz exatamente o que é sua responsabilidade.

---

### 4.2 Dependency Injection (Injeção de Dependências)

#### O problema que ele resolve

Sem injeção de dependências, o código cria suas próprias dependências internamente:

```python
# SEM Dependency Injection — acoplamento rígido
def list_products():
    db = SessionLocal()          # cria a conexão aqui dentro
    repo = ProductRepositoryImpl(db)  # cria o repositório aqui dentro
    return repo.get_all()
    # ← impossível testar sem um banco real
    # ← impossível trocar a implementação sem editar esta função
```

O problema: a função **decide** como se conectar ao banco. Ela está acoplada a `SessionLocal` e `ProductRepositoryImpl`. Para testá-la, você precisa de um banco de dados real rodando.

#### A solução: não crie, receba

Em vez de criar suas dependências, a função as **recebe como parâmetro**:

```python
# COM Dependency Injection — dependência recebida de fora
def list_products(repository: ProductRepositoryInterface):
    return repository.get_all()
    # ← para testar, passe um repositório falso (sem banco)
    # ← para produção, passe o repositório real (com SQLAlchemy)
```

Quem decide qual repositório usar é **quem chama a função**, não a própria função. Isso inverte o controle — daí o termo alternativo "Inversion of Control (IoC)".

#### Analogia do dia a dia

Imagine uma lâmpada e uma tomada:

- **Sem DI:** a lâmpada vem com um cabo fixo que só encaixa numa tomada específica. Se a tomada mudar de padrão, a lâmpada para de funcionar — e você precisa trocar a lâmpada.
- **Com DI:** a lâmpada tem um conector padrão. Qualquer tomada que siga o padrão funciona. A lâmpada não sabe nem se importa com os detalhes da tomada.

A `ProductRepositoryInterface` é o "conector padrão". O service só precisa de algo que encaixe nesse padrão.

#### Como o FastAPI automatiza isso com `Depends`

No FastAPI, declarar `= Depends(alguma_funcao)` diz: "antes de chamar este endpoint, execute `alguma_funcao` e injete o resultado aqui".

```python
@router.get("/")
def list_products(
    repository: ProductRepositoryInterface = Depends(get_product_repository),
    #                                         ↑ FastAPI chama isso automaticamente
    #                                           e passa o resultado como `repository`
):
    return product_services.get_all_products(repository)
```

O FastAPI resolve toda a cadeia automaticamente, de dentro para fora:

```
Requisição chega
      │
      ▼
FastAPI vê Depends(get_product_repository)
      │
      ▼
get_product_repository precisa de Depends(get_db)
      │
      ▼
get_db() abre uma conexão → yield db (entrega a sessão)
      │
      ▼
get_product_repository(db) → cria ProductRepositoryImpl(db) → entrega o repositório
      │
      ▼
list_products(repository=...) é chamado com o repositório já pronto
      │
      ▼
Resposta retornada → get_db() fecha a conexão (bloco finally)
```

O endpoint não sabe de nada disso. Ele simplesmente recebe um `repository` pronto para usar.

#### A cadeia completa de injeção no projeto

```python
# PASSO 1: get_db() — abre e fecha a sessão do banco
# app/infrastructure/database.py
def get_db():
    db = SessionLocal()   # abre a conexão
    try:
        yield db          # entrega a sessão para quem precisar
    finally:
        db.close()        # sempre fecha, mesmo se houver erro

# PASSO 2: get_product_repository() — cria o repositório com a sessão
# app/infrastructure/repositories/product_repository_impl.py
def get_product_repository(db: Session = Depends(get_db)):
    return ProductRepositoryImpl(db)  # injeta a sessão na implementação

# PASSO 3: endpoint — recebe o repositório pronto
# app/api/routers/products.py
@router.get("/")
def list_products(
    repository: ProductRepositoryInterface = Depends(get_product_repository),
):
    return product_services.get_all_products(repository)
```

#### Benefícios concretos

| Situação | Sem DI | Com DI |
|----------|--------|--------|
| Testar lógica de negócio | Precisa de banco real | Passa repositório falso |
| Trocar PostgreSQL por MongoDB | Edita o service | Cria nova implementação, service não muda |
| Adicionar cache no repositório | Modifica código existente | Cria `ProductRepositoryCached` que decora o original |
| Múltiplos endpoints com mesmo repositório | Duplica configuração | Todos usam o mesmo `Depends` |

---

### 4.3 Factory Pattern

#### O que é uma fábrica?

Uma fábrica é um **objeto ou função cuja única responsabilidade é criar outros objetos**. Em vez de espalhar a lógica de criação pelo código, você centraliza em um único lugar.

Analogia: uma fábrica de carros não vende carros já montados — ela recebe pedidos e **produz** um carro novo para cada pedido, sempre seguindo o mesmo processo.

#### O problema que ele resolve

Quando criar um objeto envolve múltiplos passos ou dependências, repetir essa lógica em vários lugares é arriscado:

```python
# SEM Factory Pattern — criação espalhada e duplicada
# No endpoint A:
db = SessionLocal()
repo = ProductRepositoryImpl(db)

# No endpoint B:
db = SessionLocal()
repo = ProductRepositoryImpl(db)

# No endpoint C:
db = SessionLocal()
repo = ProductRepositoryImpl(db)
# ← se a criação mudar (ex: adicionar parâmetro de cache),
#   você precisa editar todos os lugares
```

#### As duas fábricas neste projeto

**Fábrica 1: `sessionmaker` — fábrica de sessões de banco**

```python
# app/infrastructure/database.py
SessionLocal = sessionmaker(bind=engine)
# `sessionmaker` é ele mesmo uma fábrica: ao chamar SessionLocal(),
# ela produz uma nova sessão do SQLAlchemy configurada corretamente.
# Cada chamada cria uma sessão independente (uma "conversa" separada com o banco).

db1 = SessionLocal()  # sessão 1 — para a requisição do usuário A
db2 = SessionLocal()  # sessão 2 — para a requisição do usuário B
# db1 e db2 são independentes — transações de A não interferem em B
```

**Fábrica 2: `get_product_repository()` — fábrica de repositórios**

```python
# app/infrastructure/repositories/product_repository_impl.py
def get_product_repository(db: Session = Depends(get_db)) -> ProductRepositoryInterface:
    return ProductRepositoryImpl(db)
    # Toda vez que um endpoint precisa de um repositório, esta fábrica
    # cria um novo ProductRepositoryImpl com a sessão certa.
```

```
Requisição 1 → get_product_repository() → ProductRepositoryImpl(db1)
Requisição 2 → get_product_repository() → ProductRepositoryImpl(db2)
Requisição 3 → get_product_repository() → ProductRepositoryImpl(db3)
```

Cada requisição recebe seu próprio repositório com sua própria sessão — sem compartilhamento entre requisições paralelas.

#### Por que isso é importante em APIs?

Uma API web atende **múltiplas requisições simultâneas**. Se todas compartilhassem a mesma sessão do banco, as transações se misturariam — a requisição do usuário A veria dados incompletos da transação do usuário B. A fábrica garante **isolamento**: cada requisição tem sua própria sessão, do início ao fim.

#### O padrão completo

```
sessionmaker (fábrica de sessões)
      │
      ▼ produz
    Session (sessão específica desta requisição)
      │
      ▼ é usada por
get_product_repository() (fábrica de repositórios)
      │
      ▼ produz
ProductRepositoryImpl (repositório específico desta requisição)
      │
      ▼ é injetado em
Endpoint → Service → lógica de negócio
```

Cada camada da fábrica isola um nível de responsabilidade: a sessão isola a transação, o repositório isola o acesso aos dados, e o service isola a lógica de negócio.

---

## 5. API REST — Conceitos e Verbos HTTP

### Verbos HTTP e semântica:

| Verbo | Rota | Operação | Status Code |
|-------|------|----------|-------------|
| `GET` | `/v1/products/` | Listar todos | 200 OK |
| `GET` | `/v1/products/{id}` | Buscar por ID | 200 OK |
| `POST` | `/v1/products/` | Criar novo | 201 Created |
| `PUT` | `/v1/products/{id}` | Atualizar total | 200 OK |
| `PATCH` | `/v1/products/{id}` | Atualizar parcial | 200 OK |
| `DELETE` | `/v1/products/{id}` | Remover | 200 OK |

### PUT vs PATCH

```
PUT   = Substitui o recurso INTEIRO. Cliente envia TODOS os campos.
PATCH = Altera APENAS os campos enviados. Campos omitidos não mudam.
```

### Status Codes

| Código | Significado | Quando |
|--------|-------------|--------|
| **200** | OK | GET, PUT, PATCH, DELETE com sucesso |
| **201** | Created | POST com sucesso |
| **404** | Not Found | ID inexistente |
| **422** | Unprocessable Entity | Validação Pydantic falhou |

---

## 6. Bibliotecas e Frameworks Utilizados

### 6.1 FastAPI

Framework web moderno para APIs Python. Gera documentação automática (Swagger UI).

### 6.2 Pydantic

Validação de dados via Type Hints. Usa `Field()` para regras declarativas.

### 6.3 SQLAlchemy

ORM que traduz operações Python em SQL. Usado **exclusivamente** dentro da Infrastructure.

**Hierarquia de abstração:**

```
Service (Application)
    └── Repository Interface (Domain)
            └── Repository Impl (Infrastructure — usa SQLAlchemy)
                    └── SQLAlchemy (ORM)
                            └── psycopg2 (Driver PostgreSQL)
                                    └── PostgreSQL (Banco)
```

### 6.4 Uvicorn

Servidor ASGI que roda o FastAPI.

### 6.5 psycopg2-binary

Driver de conexão Python - PostgreSQL.

### 6.6 python-dotenv

Carrega variáveis de ambiente do `.env`, seguindo a metodologia 12-Factor App.

---

## 7. Conceitos Avançados de Python

### 7.1 ABC — Abstract Base Classes

Uma ABC (Abstract Base Class) é uma classe que existe apenas para ser herdada — ela nunca pode ser instanciada diretamente. O seu propósito é definir um **contrato**: se uma subclasse não implementar todos os métodos marcados com `@abstractmethod`, o Python lança um `TypeError` na hora de instanciar. Neste projeto, `ProductRepositoryInterface` usa esse mecanismo para garantir que qualquer implementação de repositório — seja PostgreSQL, MongoDB ou memória — sempre forneça os mesmos métodos (`get_all`, `get_by_id`, etc.). O interpretador passa a ser o guardião do contrato: esquecer de implementar um método deixa de ser um bug silencioso para se tornar um erro em tempo de execução.

```python
from abc import ABC, abstractmethod

class ProductRepositoryInterface(ABC):
    @abstractmethod
    def get_all(self) -> list[ProductModel]: ...

# ❌ ProductRepositoryInterface() → TypeError (não pode instanciar ABC)
# ✅ ProductRepositoryImpl(db) → OK (implementou todos os métodos)
# ❌ IncompleteImpl() → TypeError (faltou implementar algum método)
```

### 7.2 Type Hints

Type hints são anotações que declaram o **tipo esperado** de cada parâmetro e do valor de retorno de uma função. O Python não as impõe em tempo de execução — elas servem como documentação embutida no código e são lidas por editores de texto (para autocompletar e detectar erros) e por ferramentas de análise estática (como `mypy`). Neste projeto elas têm um papel extra: o FastAPI usa os type hints para validar automaticamente os dados que chegam nas requisições HTTP e para gerar a documentação Swagger, sem precisar de nenhuma configuração adicional.

```python
def get_product_by_id(
    repository: ProductRepositoryInterface,  # Tipo do parâmetro
    product_id: int,
) -> ProductModel:                            # Tipo do retorno
```

### 7.3 Generators e `yield`

Um generator é uma função que pode **pausar a sua execução e retomar depois** de onde parou. Ao usar `yield`, a função entrega um valor ao chamador e suspende — quando o chamador sinaliza que terminou, a execução continua a partir da linha seguinte ao `yield`. Em `get_db()`, isso é usado para gerir o ciclo de vida da sessão de banco: a função abre a sessão, a entrega ao endpoint via `yield`, e — independentemente de a requisição ter tido sucesso ou lançado uma exceção — o bloco `finally` garante que a sessão seja fechada. Sem generators, seria preciso lembrar de fechar a sessão manualmente em cada endpoint.

```python
def get_db():
    db = SessionLocal()     # Setup
    try:
        yield db            # Entrega ao endpoint
    finally:
        db.close()          # Cleanup (sempre executa)
```

### 7.4 `setattr()` — Atributos Dinâmicos

`setattr(obj, nome, valor)` é o equivalente dinâmico de `obj.nome = valor`, com a diferença de que o nome do atributo pode ser uma **string calculada em tempo de execução**, não um identificador fixo no código. Isso é fundamental para o `PATCH`: o cliente pode enviar qualquer subconjunto de campos (`{"price": 99}`, `{"name": "Novo Nome", "stock": 5}`, etc.) e o código itera sobre esses campos para actualizar apenas os que chegaram, sem precisar de um `if` para cada campo possível.

```python
for field, value in update_data.items():
    setattr(product, field, value)  # product.field = value (dinâmico)
```

### 7.5 `model_dump(exclude_unset=True)`

O Pydantic inicializa campos opcionais com o seu valor padrão (`None` ou outro) mesmo quando o cliente não os enviou. Chamar `model_dump()` sem opções devolveria todos os campos — incluindo os que o cliente não tocou —, tornando impossível distinguir "o cliente enviou `None`" de "o cliente não enviou este campo". O parâmetro `exclude_unset=True` resolve isso: devolve apenas os campos que foram **explicitamente fornecidos** na requisição. É essa distinção que torna o `PATCH` correto — apenas os campos presentes no dicionário resultante serão actualizados no banco.

```python
data = ProductPatch(price=199.90)
data.model_dump(exclude_unset=True)  # {"price": 199.90} — só o enviado
```

### 7.6 `self._atributo` — Convenção de Privacidade

Python não tem modificadores de acesso como `private` ou `protected` de Java ou C#. Por convenção, um atributo cujo nome começa com underscore (`_`) sinaliza aos outros programadores que aquele atributo é **interno à classe** e não deve ser acedido diretamente de fora. Não é uma restrição técnica — é um contrato social entre programadores. Em `ProductRepositoryImpl`, `self._db` esconde a sessão do banco: quem usa o repositório chama `repo.get_all()`, não `repo._db.query(...)`. Se a implementação interna mudar, o exterior não precisa saber.

```python
self._db = db  # Prefixo _ = "atributo interno, não acesse de fora"
```

---

## 8. Boas Práticas Aplicadas

### 8.1 Organização por Camada (Clean Architecture)

```
app/domain/         → Regras que NUNCA mudam por causa de framework/banco
app/application/    → Lógica que orquestra as regras de negócio
app/api/            → Tudo relacionado a HTTP (rotas, schemas)
app/infrastructure/ → Tudo relacionado a tecnologia (banco, config)
```

### 8.2 Separação de Configuração

```
.env              → Credenciais (NUNCA no Git)
.env.example      → Modelo de referência
settings.py       → Carrega e valida
```

### 8.3 Versionamento da API

```python
prefix="/v1/products"  # /v2 para breaking changes no futuro
```

### 8.4 Convenções de Nomenclatura

| Padrão | Exemplos | Uso |
|--------|----------|-----|
| **snake_case** | `product_services.py`, `get_all()` | Funções, variáveis, módulos |
| **PascalCase** | `ProductModel`, `ProductRepositoryImpl` | Classes |
| **UPPER_SNAKE** | `DATABASE_URL` | Constantes |
| **Prefixo _** | `self._db` | Atributos privados |
| **Sufixo Interface** | `ProductRepositoryInterface` | Classes abstratas |
| **Sufixo Impl** | `ProductRepositoryImpl` | Implementações concretas |

### 8.5 Fail-Fast

```python
if DATABASE_URL is None:
    raise ValueError("DATABASE_URL não definida...")  # Falha AGORA, não depois
```

### 8.6 Responsabilidade de Erros — Exceções de Domínio

```
Repository       → retorna None (não conhece HTTP nem negócio)
Service          → lança ProductNotFoundException (exceção de DOMÍNIO, sem HTTP)
Exception Handler → converte para HTTP 404 Problem Details (RFC 9457)
Router           → não precisa de try/except — o handler é automático
```

Cada camada faz **apenas o que é sua responsabilidade**:
- O Service diz *o que* aconteceu (produto não encontrado)
- O Handler decide *como* comunicar isso via HTTP (404 + Problem Details)

---

## 9. Problem Details — RFC 9457

### O que é a RFC 9457?

É um padrão IETF que define um formato **único e padronizado** para respostas de erro em APIs HTTP. Em vez de cada API inventar seu próprio formato (`{"error": "..."}`, `{"message": "..."}`, etc.), todas seguem a mesma estrutura.

### Estrutura do Problem Details

```json
{
  "type": "about:blank",
  "title": "Produto não encontrado",
  "status": 404,
  "detail": "Produto com id=99 não existe no sistema.",
  "instance": "/v1/products/99"
}
```

| Campo | Obrigatório | Descrição |
|-------|-------------|-----------|
| `type` | Recomendado | URI que identifica o **tipo** do erro. `"about:blank"` quando não há documentação extra. |
| `title` | Recomendado | Resumo curto do tipo de erro. **Igual** para todas as ocorrências do mesmo tipo. |
| `status` | Recomendado | Código HTTP repetido no corpo (útil quando respostas passam por proxies). |
| `detail` | Opcional | Descrição específica **desta ocorrência** do erro (diferente entre chamadas). |
| `instance` | Opcional | URI do recurso que causou o erro (ex: `/v1/products/99`). |

### Content-Type

A RFC exige que a resposta use:

```
Content-Type: application/problem+json
```

Isso permite que clientes (SDKs, gateways, monitores) diferenciem automaticamente erros de respostas normais.

### `title` vs `detail` — Qual a diferença?

```
title  → "Produto não encontrado"          ← SEMPRE igual para este tipo de erro
detail → "Produto com id=99 não existe..." ← Muda conforme o id da requisição
```

Analogia: `title` é o **nome da doença**, `detail` é o **diagnóstico específico do paciente**.

---

## 10. Exception Handlers no FastAPI

### O que são Exception Handlers?

São funções registradas no FastAPI que são invocadas **automaticamente** quando uma exceção específica é lançada em qualquer parte da aplicação (router, service, repositório). O handler:

1. Captura a exceção
2. Constrói uma resposta HTTP adequada
3. Retorna ao cliente

Sem handlers, exceções não-HTTP causariam um `500 Internal Server Error` genérico. Com handlers, cada tipo de exceção gera uma resposta estruturada e previsível.

### Fluxo completo

```
Cliente HTTP
     │ GET /v1/products/99
     ▼
Router (products.py)
     │ chama product_services.get_product_by_id(repository, 99)
     ▼
Service (product_services.py)
     │ repository.get_by_id(99) retorna None
     │ raise ProductNotFoundException(product_id=99)  ← exceção de domínio
     ↑ (exceção sobe pelo call stack — router NÃO precisa de try/except)
FastAPI intercepta a exceção
     ▼
Exception Handler (exception_handlers.py)
     │ captura ProductNotFoundException
     │ constrói JSONResponse com Problem Details
     ▼
Cliente recebe HTTP 404 + application/problem+json
```

### Registro dos handlers

```python
# app/api/exception_handlers.py
def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(ProductNotFoundException)
    async def product_not_found_handler(request, exc):
        return JSONResponse(
            status_code=404,
            content={"type": "about:blank", "title": "Produto não encontrado",
                     "status": 404, "detail": exc.detail, "instance": request.url.path},
            media_type="application/problem+json",
        )

    @app.exception_handler(DomainException)  # handler genérico (fallback)
    async def domain_exception_handler(request, exc):
        return JSONResponse(status_code=400, ...)
```

```python
# app/main.py
register_exception_handlers(app)  # chamado uma única vez na inicialização
```

### Por que centralizar em `register_exception_handlers`?

Manter todos os handlers em um único módulo evita dispersão e torna o `main.py` limpo. À medida que o projeto cresce e novas exceções são adicionadas (ex: `InsufficientStockException`, `DuplicateProductException`), basta adicionar novos handlers na mesma função.

### Handler genérico como fallback

```
ProductNotFoundException  → handler específico → HTTP 404
DomainException           → handler genérico  → HTTP 400
```

O handler de `DomainException` funciona como **rede de segurança**: qualquer nova exceção de domínio que ainda não tenha um handler específico retornará automaticamente um `400 Bad Request` com Problem Details, nunca um `500`.

---

## 11. Relacionamentos ORM — Category e Product

### O que é um relacionamento ORM?

Um **relacionamento ORM** mapeia associações entre tabelas do banco de dados para atributos Python de um objeto. Em vez de escrever JOINs manuais, o SQLAlchemy permite navegar entre entidades como se fossem propriedades:

```python
produto.category.name   # sem SQL manual — o ORM faz o JOIN
categoria.products      # lista de produtos desta categoria
```

### Relacionamento 1:N (Um para Muitos)

Neste projeto, uma **Categoria** pode ter **muitos Produtos**, mas cada **Produto** pertence a **uma única Categoria**. Isso é chamado de relação **1:N** (one-to-many):

```
products.categories (1) ─────── (N) products.products
     CategoryModel                    ProductModel
```

### FK (Foreign Key) — Chave Estrangeira

A coluna `category_id` na tabela `products.products` é uma **chave estrangeira** que garante integridade referencial: o banco de dados não permite inserir um produto com um `category_id` que não exista na tabela `products.categories`.

```python
# app/infrastructure/models/product_model.py
category_id = Column(
    Integer,
    ForeignKey("products.categories.id", ondelete="RESTRICT"),
    nullable=False,    # todo produto DEVE ter categoria (NOT NULL)
)
```

| Parâmetro | Valor | Significado |
|---|---|---|
| `nullable=False` | `NOT NULL` no banco | Todo produto precisa de uma categoria |
| `ondelete="RESTRICT"` | Bloqueio no banco | Impede deleção de categoria com produtos |

### `relationship()` — Navegação bidirecional

O `relationship()` do SQLAlchemy cria um atributo Python que permite navegar entre os lados do relacionamento sem SQL manual:

```python
# No ProductModel (lado "muitos"):
category = relationship("CategoryModel", back_populates="products", lazy="joined")

# No CategoryModel (lado "um"):
products = relationship("ProductModel", back_populates="category")
```

O `back_populates="..."` sincroniza os dois lados automaticamente:

```python
produto = db.query(ProductModel).filter(...).first()
print(produto.category.name)   # acessa a categoria via relacionamento

categoria = db.query(CategoryModel).filter(...).first()
print(categoria.products)      # lista de produtos desta categoria
```

### `lazy="joined"` — Carregamento automático via JOIN

O parâmetro `lazy` controla **quando** o SQLAlchemy busca os dados relacionados:

| Estratégia | Comportamento | Risco |
|---|---|---|
| `lazy="select"` *(padrão)* | Query separada por acesso | Problema N+1 |
| `lazy="joined"` | JOIN automático na mesma query | Nenhum (recomendado aqui) |
| `lazy="subquery"` | Subquery separada | Intermediário |

**Problema N+1 explicado:**

```python
# SEM lazy="joined" (problema N+1):
produtos = db.query(ProductModel).all()     # 1 query
for p in produtos:
    print(p.category.name)                  # +1 query POR produto = N queries extras!
# 100 produtos = 101 queries ao banco

# COM lazy="joined":
produtos = db.query(ProductModel).all()     # 1 query com JOIN embutido
for p in produtos:
    print(p.category.name)                  # zero queries extras
# 100 produtos = 1 query total
```

### `CategorySummaryResponse` — Exposição controlada na API

A resposta do produto inclui os dados da categoria aninhados. No entanto, não queremos expor todos os campos de `CategoryResponse` dentro do produto — apenas o essencial para identificação:

```python
# app/api/schemas/category.py
class CategorySummaryResponse(BaseModel):
    id: int
    name: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

# app/api/schemas/product.py
class ProductResponse(Product):
    category: CategorySummaryResponse  # apenas id, name e created_at
```

Isso evita que o `ProductResponse` se torne excessivamente verboso enquanto ainda fornece as informações necessárias para o cliente exibir a categoria sem precisar fazer uma segunda requisição.

### Regra de Deleção: RESTRICT vs CASCADE

| Comportamento | O que faz | Quando usar |
|---|---|---|
| `RESTRICT` (escolhido) | Bloqueia deleção se existirem filhos | Quando os filhos têm valor próprio (produtos existem independentemente) |
| `CASCADE` | Deleta filhos junto com o pai | Quando filhos são "partes" do pai (ex: itens de um pedido) |
| `SET NULL` | Define FK dos filhos como NULL | Quando filhos podem existir sem pai |

Neste projeto, um produto tem valor de negócio próprio — não faz sentido deletá-lo silenciosamente ao remover uma categoria. Por isso, optamos por **RESTRICT**: o sistema exige que o usuário resolva a situação explicitamente.

A verificação é feita no **Service** (não apenas no banco) para retornar um HTTP 409 estruturado:

```python
# app/application/services/category_services.py
def delete_category(repository, category_id):
    category = get_category_by_id(repository, category_id)

    # Verifica ANTES de tentar deletar → HTTP 409 com Problem Details
    if repository.has_linked_products(category_id):
        raise CategoryInUseException(category_id=category_id)

    repository.delete(category)
    return category
```

Se deixássemos apenas o banco lançar o erro (via `IntegrityError`), o resultado seria um HTTP 500 genérico e sem mensagem amigável.

---

## 12. Exception Handlers Modulares — SOLID na Prática

### O problema do arquivo monolítico

Na versão original, todos os exception handlers estavam em um único arquivo `exception_handlers.py`. Ao adicionar novas entidades, esse arquivo cresceria indefinidamente, violando dois princípios SOLID:

- **SRP (Single Responsibility):** O arquivo acumulava responsabilidades de várias entidades
- **OCP (Open/Closed):** Adicionar handlers exigia modificar o mesmo arquivo

### A nova estrutura modular

```
app/api/handlers/exceptions/
├── __init__.py                       ← Ponto de entrada único (OCP)
├── base_handler.py                   ← Utilitário compartilhado (DRY)
├── exception_domain_handler.py       ← Handler genérico de fallback
├── exception_product_handler.py      ← Handlers de produto (SRP)
└── exception_category_handler.py     ← Handlers de categoria (SRP)
```

### `ProblemDetailHandler` — Eliminando duplicação (DRY)

Sem a classe base, cada handler precisaria repetir o mesmo bloco `JSONResponse`:

```python
# ANTES — código duplicado em cada handler:
return JSONResponse(
    status_code=404,
    content={"type": "about:blank", "title": "...", "status": 404, ...},
    media_type="application/problem+json",
)
```

Com a classe utilitária, a lógica de construção existe em **um único lugar**:

```python
# DEPOIS — todos os handlers chamam o mesmo método:
return ProblemDetailHandler.build_response(
    request=request,
    status_code=404,
    title="Produto não encontrado",
    detail=exc.detail,
)
```

**Por que `@staticmethod` e não uma função simples?**

A escolha de classe com método estático (em vez de função no módulo) oferece:
- **Agrupamento semântico:** Todos os utilitários de Problem Details ficam sob `ProblemDetailHandler`
- **Extensibilidade:** Futuramente pode-se adicionar `build_validation_error_response()`, `build_auth_error_response()` etc. na mesma classe
- **Sem estado:** `@staticmethod` deixa explícito que não há dependência de instância

### OCP na prática — Adicionando nova entidade

Para adicionar handlers de uma nova entidade `Order`, o processo é:

1. Criar `exception_order_handler.py` com `register_order_exception_handlers(app)`
2. Adicionar **uma linha** ao `__init__.py`:

```python
# __init__.py — APENAS esta linha é adicionada
register_order_exception_handlers(app)
```

Nenhum outro arquivo precisa ser modificado. O sistema está **aberto para extensão, fechado para modificação**.

### Ordem de registro importa

O FastAPI avalia handlers na **ordem em que foram registrados**. Handlers específicos têm prioridade sobre o handler genérico:

```python
def register_all_exception_handlers(app: FastAPI) -> None:
    register_product_exception_handlers(app)    # específico
    register_category_exception_handlers(app)   # específico
    register_domain_exception_handlers(app)     # genérico — SEMPRE POR ÚLTIMO
```

Se o `DomainException` fosse registrado primeiro, ele capturaria **tudo** (inclusive `ProductNotFoundException`, que herda de `DomainException`), e nenhum handler específico seria invocado.

### Hierarquia de exceções e herança

```
Exception (Python)
    └── DomainException (base de negócio)
            ├── ProductNotFoundException → Handler específico → HTTP 404
            ├── CategoryNotFoundException → Handler específico → HTTP 404
            └── CategoryInUseException → Handler específico → HTTP 409
            └── (qualquer futura) → Handler genérico fallback → HTTP 400
```

---

## 13. Glossário Rápido

| Termo | Definição |
|-------|-----------|
| **ABC** | Abstract Base Class — define interfaces em Python |
| **API** | Application Programming Interface — contrato entre sistemas |
| **ASGI** | Asynchronous Server Gateway Interface — protocolo de servidor assíncrono |
| **Clean Architecture** | Arquitetura em camadas concêntricas com dependências apontando para dentro |
| **CRUD** | Create, Read, Update, Delete |
| **Dependency Rule** | Regra: dependências apontam para o centro (Domain) |
| **DI** | Dependency Injection — dependências fornecidas externamente |
| **Domain** | Camada central: entidades e contratos de negócio |
| **Domain Exception** | Exceção de negócio que não conhece HTTP (ex: `ProductNotFoundException`) |
| **Engine** | Motor SQLAlchemy que gerencia conexões |
| **Endpoint** | Ponto de acesso da API (ex: `GET /v1/products/`) |
| **Exception Handler** | Função registrada no FastAPI que captura exceções e retorna respostas HTTP |
| **Generator** | Função com `yield` que produz valores sob demanda |
| **Implementation** | Classe concreta que define COMO fazer |
| **Interface** | Contrato que define O QUE fazer |
| **Migration** | Evolução controlada do schema do banco |
| **ORM** | Object-Relational Mapper |
| **Problem Details** | Formato padronizado para respostas de erro em HTTP APIs (RFC 9457) |
| **Repository** | Padrão que isola acesso a dados atrás de uma interface |
| **REST** | Estilo arquitetural para APIs web |
| **RFC 9457** | Padrão IETF: Problem Details for HTTP APIs |
| **Schema** | Contrato de dados (Pydantic) |
| **Session** | "Conversa" com o banco |
| **SOLID** | 5 princípios de design OO |
| **Transação** | Operações atômicas: tudo persiste ou nada persiste |
| **Type Hints** | Anotações de tipo em Python |
| **Use Case** | Caso de uso: operação de negócio (implementada no Service) |

---

## Mapa Visual do Projeto

```
                              .env
                               │ load_dotenv()
                               ▼
                          settings.py → DATABASE_URL
                               │
                               ▼
                          database.py → Engine + Session + Base + get_db()
                               │
          ┌────────────────────┼────────────────────┐
          ▼                    ▼                     ▼
 category_model.py     product_model.py    *_repository_impl.py
 (ORM CategoryModel)   (ORM ProductModel   (SQLAlchemy implementations)
                        FK → categories)
                                                     │
                                                     │ implements
                                                     ▼
                                          *_repository.py (ABC Interfaces — DOMAIN)
                                                     │
                                                     │ used by
                                                     ▼
                                  exceptions.py ─── *_services.py
                                  (Domain exceptions)  (Business logic — APPLICATION)
                                                     │
                                                     │ called by / exceptions flow up to
                                                     ▼
                         categories.py + products.py (routers)      handlers/exceptions/
                         + category.py + product.py (schemas)   ←── base_handler.py
                         (HTTP layer — API)                          exception_*_handler.py
                                                                     (RFC 9457 Problem Details)
```

---

> **Dica final:** Ao adicionar uma nova funcionalidade, siga o fluxo de dentro para fora: (1) Domain (entidade + interface), (2) Infrastructure (implementação), (3) Application (service), (4) API (router + schemas). Isso garante que a Clean Architecture seja respeitada.
