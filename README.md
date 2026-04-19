<div align="center">

# 🛒 Demo Ecommerce API

**API REST de demonstração para gerenciamento de produtos e categorias**

Referência prática de **Clean Architecture** com Repository Pattern, ORM Relationships, Domain Exceptions e Problem Details (RFC 9457).

<br>

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.135%2B-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Latest-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0%2B-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white)](https://www.sqlalchemy.org/)
[![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063?style=for-the-badge&logo=pydantic&logoColor=white)](https://docs.pydantic.dev/)

[![uv](https://img.shields.io/badge/uv-package_manager-7C3AED?style=flat-square)](https://docs.astral.sh/uv/)
[![Ruff](https://img.shields.io/badge/Ruff-linter_%26_formatter-D7FF64?style=flat-square&logoColor=black)](https://docs.astral.sh/ruff/)
[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-FAB040?style=flat-square&logo=pre-commit&logoColor=white)](https://pre-commit.com/)
[![Uvicorn](https://img.shields.io/badge/Uvicorn-ASGI_server-499848?style=flat-square)](https://www.uvicorn.org/)

</div>

---

## 📋 Sumário

- [📦 Sobre o Projeto](#-sobre-o-projeto)
- [⚙️ Tecnologias](#️-tecnologias)
- [🏛️ Arquitetura](#️-arquitetura)
- [📁 Estrutura de Pastas](#-estrutura-de-pastas)
- [🚀 Como Rodar](#-como-rodar)
- [🔌 Endpoints da API](#-endpoints-da-api)
  - [Categorias](#categorias)
  - [Produtos](#produtos)
- [⚠️ Formato de Erros](#️-formato-de-erros)
- [💡 Exemplos de Uso](#-exemplos-de-uso)
- [🛠️ Ferramentas de Desenvolvimento](#️-ferramentas-de-desenvolvimento)

---

## 📦 Sobre o Projeto

Este projeto implementa um CRUD completo de **produtos** e **categorias** (listar, buscar por ID, criar, atualizar totalmente, atualizar parcialmente e deletar), com relacionamento ORM entre as entidades e foco em boas práticas de organização de código. O armazenamento é feito em um banco de dados **PostgreSQL** via **SQLAlchemy** como ORM.

Todo produto pertence obrigatoriamente a uma categoria. A deleção de uma categoria é bloqueada (HTTP 409) enquanto existirem produtos vinculados.

> 💡 **Destaques:** Clean Architecture · Repository Pattern (ABC) · ORM Relationships (FK + lazy="joined") · Inversão de Dependências (SOLID-D) · Injeção de Dependências via `Depends` · Domain Exceptions · Problem Details (RFC 9457) · Exception Handlers modulares (SRP/OCP/DRY)

---

## ⚙️ Tecnologias

| Tecnologia | Versão | Papel |
| --- | --- | --- |
| 🐍 Python | `>= 3.10` | Linguagem principal |
| ⚡ FastAPI | `>= 0.135` | Framework web para construção da API |
| ✅ Pydantic | *(incluso no FastAPI)* | Validação de dados e serialização |
| 🗄️ SQLAlchemy | `>= 2.0` | ORM — mapeamento objeto-relacional |
| 🐘 PostgreSQL | — | Banco de dados relacional |
| 🔌 psycopg2-binary | `>= 2.9` | Driver de conexão Python → PostgreSQL |
| 🔐 python-dotenv | `>= 1.2` | Carrega variáveis de ambiente do `.env` |
| 🦄 Uvicorn | `>= 0.42` | Servidor ASGI para rodar a aplicação |
| 📦 uv | — | Gerenciador de pacotes e ambientes virtuais |
| 🔍 Ruff | — | Linter e formatador de código |
| 🪝 pre-commit | `>= 4.5` | Hooks para garantir qualidade antes de cada commit |

---

## 🏛️ Arquitetura

O projeto segue a **Clean Architecture**, onde as dependências apontam da camada mais externa para a mais interna (**Dependency Rule**):

```text
┌────────────────────────────────────────────────────────────────┐
│                     CAMADAS EXTERNAS                           │
│                                                                │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Infrastructure (app/infrastructure/)                    │  │
│  │  • Banco de dados, ORM, drivers, configuração            │  │
│  │  • Implementação concreta dos repositórios               │  │
│  └──────────────────────────┬───────────────────────────────┘  │
│                             │                                  │
│  ┌──────────────────────────┴───────────────────────────────┐  │
│  │  API (app/api/)                                          │  │
│  │  • Routers (endpoints HTTP)                              │  │
│  │  • Schemas (validação de entrada/saída)                  │  │
│  └──────────────────────────┬───────────────────────────────┘  │
│                             │                                  │
│                     CAMADAS INTERNAS                           │
│                                                                │
│  ┌──────────────────────────┴───────────────────────────────┐  │
│  │  Application (app/application/)                          │  │
│  │  • Services (casos de uso / lógica de negócio)           │  │
│  └──────────────────────────┬───────────────────────────────┘  │
│                             │                                  │
│  ┌──────────────────────────┴───────────────────────────────┐  │
│  │  Domain (app/domain/)               ← CENTRO             │  │
│  │  • Models (entidades de negócio)                         │  │
│  │  • Repositories (interfaces/contratos ABC)               │  │
│  │  • Exceptions (exceções de domínio)                      │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────┘
```

**Fluxo de uma requisição:**

```text
Requisição HTTP
      │
      ▼
┌──────────────┐
│  API Layer   │  Router recebe a requisição, injeta repositório
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  Application │  Service aplica regras de negócio
└──────┬───────┘
       │
       ▼
┌──────────────┐
│   Domain     │  Interface do repositório (contrato ABC)
└──────┬───────┘
       │
       ▼
┌──────────────┐
│Infrastructure│  Implementação concreta (SQLAlchemy + PostgreSQL)
└──────────────┘
```

### Schemas vs Models vs ORM Models

| | Domain Model (`app/domain/models/`) | Schema (`app/api/schemas/`) | ORM Model (`app/infrastructure/models/`) |
| --- | --- | --- | --- |
| **Propósito** | Representa o dado internamente | Define o contrato da API (entrada/saída) | Mapeia a tabela do banco de dados |
| **Base** | Pydantic `BaseModel` | Pydantic `BaseModel` | SQLAlchemy `Base` |
| **Tem `id`?** | Sim | `ProductCreate` não; `ProductResponse` sim | Sim (chave primária) |
| **Tem validações?** | Não | Sim (`min_length`, `gt`, `ge`, etc.) | Não (usa constraints do banco) |

---

## 📁 Estrutura de Pastas

<details>
<summary>🗂️ Clique para expandir a árvore de arquivos</summary>

```text
DemoEcommerceAPI/
│
├── main.py                          # Ponto de entrada: inicia o servidor uvicorn
├── .env                             # Variáveis de ambiente (DATABASE_URL) — NÃO commitado
├── .env.example                     # Referência de variáveis para outros devs
│
├── app/
│   ├── main.py                      # Cria a instância FastAPI e registra os routers
│   │
│   ├── domain/                      # ← CENTRO da Clean Architecture
│   │   ├── models/
│   │   │   ├── product.py           # Entidade Product (Pydantic — domínio)
│   │   │   └── category.py          # Entidade Category (Pydantic — domínio)
│   │   ├── repositories/
│   │   │   ├── product_repository.py   # Interface ABC: ProductRepositoryInterface
│   │   │   └── category_repository.py  # Interface ABC: CategoryRepositoryInterface
│   │   └── exceptions.py            # Exceções de domínio (Product, Category)
│   │
│   ├── application/                 # ← Casos de uso / lógica de negócio
│   │   └── services/
│   │       ├── product_services.py  # Lógica de negócio de produtos
│   │       └── category_services.py # Lógica de negócio de categorias
│   │
│   ├── api/                         # ← Camada de apresentação HTTP
│   │   ├── routers/
│   │   │   ├── products.py          # Endpoints HTTP de produtos
│   │   │   └── categories.py        # Endpoints HTTP de categorias
│   │   ├── schemas/
│   │   │   ├── product.py           # Schemas de entrada/saída de produtos
│   │   │   └── category.py          # Schemas de entrada/saída de categorias
│   │   └── handlers/
│   │       └── exceptions/
│   │           ├── __init__.py              # Registro central de todos os handlers
│   │           ├── base_handler.py          # ProblemDetailHandler — utilitário DRY
│   │           ├── exception_domain_handler.py    # DomainException → 400
│   │           ├── exception_product_handler.py   # ProductNotFoundException → 404
│   │           └── exception_category_handler.py  # CategoryNotFoundException → 404
│   │                                               # CategoryInUseException → 409
│   │
│   └── infrastructure/              # ← Detalhes técnicos de baixo nível
│       ├── settings.py              # Carrega variáveis de ambiente
│       ├── database.py              # Engine, SessionLocal, Base, get_db()
│       ├── models/
│       │   ├── product_model.py     # ORM ProductModel (FK category_id, relationship)
│       │   └── category_model.py    # ORM CategoryModel (tabela products.categories)
│       └── repositories/
│           ├── product_repository_impl.py   # Implementação concreta de produtos
│           └── category_repository_impl.py  # Implementação concreta de categorias
│
├── pyproject.toml                   # Configuração do projeto e dependências
├── uv.lock                          # Lock file das dependências
├── .pre-commit-config.yaml          # Hooks de qualidade de código
├── .gitignore                       # Arquivos ignorados pelo Git
├── EXPLANATION.md                   # Documento explicativo dos conceitos
└── README.md                        # Este arquivo
```

</details>

---

## 🚀 Como Rodar

### Pré-requisitos

> Certifique-se de ter instalados:
> - 🐍 **Python 3.10+**
> - 📦 **[uv](https://docs.astral.sh/uv/)** — gerenciador de pacotes
> - 🐘 **PostgreSQL** rodando (local ou Docker)

### Instalação

```bash
# 1. Clone o repositório
git clone <url-do-repositorio>
cd DemoEcommerceAPI

# 2. Crie o ambiente virtual e instale as dependências
uv sync

# 3. Ative o ambiente virtual
# Windows:
.\.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

# 4. Configure o banco de dados
cp .env.example .env
# Edite o .env com a URL do seu PostgreSQL

# 5. (Opcional) Instale os hooks de pre-commit
uv run pre-commit install
```

### ▶️ Executando

```bash
python main.py
```

O servidor estará disponível em: **http://localhost:8000**

### 📖 Documentação Interativa

| Interface | URL |
| --- | --- |
| 📗 Swagger UI *(interativo)* | http://localhost:8000/docs |
| 📘 ReDoc *(referência)* | http://localhost:8000/redoc |
| 📄 Schema OpenAPI *(JSON)* | http://localhost:8000/openapi.json |

---

## 🔌 Endpoints da API

### Categorias

Base URL: `http://localhost:8000/v1/categories`

> ⚠️ **Pré-requisito:** As categorias devem ser criadas antes dos produtos, pois todo produto exige um `category_id` válido.

---

#### ![GET](https://img.shields.io/badge/GET-61AFFE?style=flat-square&logoColor=white) `/v1/categories/`

Lista todas as categorias cadastradas.

| | |
| --- | --- |
| ✅ **Sucesso** | `200 OK` — array de categorias (pode ser `[]`) |

---

#### ![POST](https://img.shields.io/badge/POST-49CC90?style=flat-square&logoColor=white) `/v1/categories/`

Cria uma nova categoria.

| | |
| --- | --- |
| ✅ **Sucesso** | `201 Created` — categoria criada com `id` e `created_at` gerados |
| ❌ **Erro** | `422 Unprocessable Entity` — dados inválidos |

**Body (JSON):**

| Campo | Tipo | Regras | Descrição |
| --- | --- | --- | --- |
| `name` | `string` | 3–200 caracteres | Nome da categoria |
| `description` | `string` | mínimo 10 caracteres | Descrição da categoria |

---

#### ![GET](https://img.shields.io/badge/GET-61AFFE?style=flat-square&logoColor=white) `/v1/categories/{category_id}`

Retorna uma categoria específica pelo ID.

| | |
| --- | --- |
| ✅ **Sucesso** | `200 OK` — objeto da categoria |
| ❌ **Erro** | `404 Not Found` — ID inexistente |

---

#### ![PUT](https://img.shields.io/badge/PUT-FCA130?style=flat-square&logoColor=white) `/v1/categories/{category_id}`

Substitui **todos** os campos de uma categoria existente.

| | |
| --- | --- |
| ✅ **Sucesso** | `200 OK` — categoria atualizada |
| ❌ **Erro** | `404 Not Found` — ID inexistente |

---

#### ![PATCH](https://img.shields.io/badge/PATCH-50E3C2?style=flat-square&logoColor=white) `/v1/categories/{category_id}`

Atualiza **apenas os campos enviados** de uma categoria.

| | |
| --- | --- |
| ✅ **Sucesso** | `200 OK` — categoria com campos atualizados |
| ❌ **Erro** | `404 Not Found` — ID inexistente |

---

#### ![DELETE](https://img.shields.io/badge/DELETE-F93E3E?style=flat-square&logoColor=white) `/v1/categories/{category_id}`

Remove uma categoria pelo ID.

| | |
| --- | --- |
| ✅ **Sucesso** | `200 OK` — categoria removida (retornada para confirmação) |
| ❌ **Erro** | `404 Not Found` — ID inexistente |
| ❌ **Erro** | `409 Conflict` — categoria possui produtos vinculados |

---

### Produtos

Base URL: `http://localhost:8000/v1/products`

---

#### ![GET](https://img.shields.io/badge/GET-61AFFE?style=flat-square&logoColor=white) `/v1/products/`

Lista todos os produtos cadastrados. Cada produto inclui o objeto `category` com `id`, `name` e `created_at` da categoria vinculada.

| | |
| --- | --- |
| ✅ **Sucesso** | `200 OK` — array de produtos (pode ser `[]`) |

---

#### ![POST](https://img.shields.io/badge/POST-49CC90?style=flat-square&logoColor=white) `/v1/products/`

Cria um novo produto.

| | |
| --- | --- |
| ✅ **Sucesso** | `201 Created` — produto criado com `id` e `created_at` gerados |
| ❌ **Erro** | `422 Unprocessable Entity` — dados inválidos |

**Body (JSON):**

| Campo | Tipo | Regras | Descrição |
| --- | --- | --- | --- |
| `name` | `string` | 3–200 caracteres | Nome do produto |
| `description` | `string` | mínimo 10 caracteres | Descrição do produto |
| `price` | `float` | `> 0` | Preço de venda |
| `stock` | `integer` | `>= 0` | Quantidade em estoque |
| `category_id` | `integer` | `> 0` | ID de uma categoria existente |

---

#### ![GET](https://img.shields.io/badge/GET-61AFFE?style=flat-square&logoColor=white) `/v1/products/{product_id}`

Retorna um produto específico pelo ID, incluindo o objeto `category` aninhado.

| | |
| --- | --- |
| ✅ **Sucesso** | `200 OK` — objeto do produto com category aninhada |
| ❌ **Erro** | `404 Not Found` — ID inexistente |

---

#### ![PUT](https://img.shields.io/badge/PUT-FCA130?style=flat-square&logoColor=white) `/v1/products/{product_id}`

Substitui **todos** os campos de um produto existente.

| | |
| --- | --- |
| ✅ **Sucesso** | `200 OK` — produto atualizado |
| ❌ **Erro** | `404 Not Found` — ID inexistente |

---

#### ![PATCH](https://img.shields.io/badge/PATCH-50E3C2?style=flat-square&logoColor=white) `/v1/products/{product_id}`

Atualiza **apenas os campos enviados** de um produto.

| | |
| --- | --- |
| ✅ **Sucesso** | `200 OK` — produto com campos atualizados |
| ❌ **Erro** | `404 Not Found` — ID inexistente |

---

#### ![DELETE](https://img.shields.io/badge/DELETE-F93E3E?style=flat-square&logoColor=white) `/v1/products/{product_id}`

Remove um produto pelo ID.

| | |
| --- | --- |
| ✅ **Sucesso** | `200 OK` — produto removido (retornado para confirmação) |
| ❌ **Erro** | `404 Not Found` — ID inexistente |

---

## ⚠️ Formato de Erros

Todos os erros desta API seguem a **RFC 9457 — Problem Details for HTTP APIs**, um padrão IETF que define um formato único para respostas de erro em APIs HTTP.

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

| Campo | Descrição |
| --- | --- |
| `type` | URI que identifica o tipo de erro. `"about:blank"` indica erro genérico sem documentação extra. |
| `title` | Resumo curto do **tipo** de erro (igual para todas as ocorrências deste tipo). |
| `status` | Código HTTP repetido no corpo (para clientes que não têm acesso fácil ao status HTTP). |
| `detail` | Descrição específica **desta ocorrência** do erro. |
| `instance` | URI do recurso que causou o erro. |

> 📌 O `Content-Type` da resposta de erro é sempre `application/problem+json`, conforme exigido pela RFC.

### Mapeamento de Exceções

| Exceção de Domínio | Status HTTP | `title` |
| --- | --- | --- |
| `ProductNotFoundException` | ![404](https://img.shields.io/badge/404-Not_Found-F93E3E?style=flat-square) | `"Produto não encontrado"` |
| `CategoryNotFoundException` | ![404](https://img.shields.io/badge/404-Not_Found-F93E3E?style=flat-square) | `"Categoria não encontrada"` |
| `CategoryInUseException` | ![409](https://img.shields.io/badge/409-Conflict-FCA130?style=flat-square) | `"Categoria em uso"` |
| `DomainException` *(genérico)* | ![400](https://img.shields.io/badge/400-Bad_Request-FCA130?style=flat-square) | `"Erro de negócio"` |

### Arquitetura dos Exception Handlers

Os handlers seguem uma estrutura modular baseada nos princípios SOLID:

```text
app/api/handlers/exceptions/
├── base_handler.py          ← ProblemDetailHandler.build_response() — DRY
├── __init__.py              ← register_all_exception_handlers() — OCP
├── exception_product_handler.py    ← SRP: apenas handlers de produto
└── exception_category_handler.py  ← SRP: apenas handlers de categoria
```

### Por que não usar `HTTPException` no Service?

A camada Application não deve conhecer conceitos HTTP. A solução em 3 passos:

1. 🏛️ O **Service** lança exceções de **domínio** (`ProductNotFoundException`, `CategoryInUseException`)
2. 🔄 O **Exception Handler** intercepta e converte em HTTP 404/409 com Problem Details
3. 🚦 O **Router** não precisa de `try/except`

---

## 💡 Exemplos de Uso

### Fluxo completo recomendado

> ⚠️ Crie sempre a **categoria antes** do produto, pois `category_id` é obrigatório.

---

### ➕ Criar uma categoria

```bash
curl -X POST http://localhost:8000/v1/categories/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Eletrônicos",
    "description": "Computadores, smartphones e acessórios tecnológicos"
  }'
```

<details>
<summary>📋 Ver resposta esperada</summary>

```json
{
  "id": 1,
  "name": "Eletrônicos",
  "description": "Computadores, smartphones e acessórios tecnológicos",
  "created_at": "2026-04-19T17:00:00.000000"
}
```

</details>

---

### ➕ Criar um produto (vinculado à categoria)

```bash
curl -X POST http://localhost:8000/v1/products/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Teclado Mecânico",
    "description": "Teclado com switches Cherry MX Red, retroiluminado",
    "price": 450.00,
    "stock": 25,
    "category_id": 1
  }'
```

<details>
<summary>📋 Ver resposta esperada</summary>

```json
{
  "id": 1,
  "name": "Teclado Mecânico",
  "description": "Teclado com switches Cherry MX Red, retroiluminado",
  "price": 450.0,
  "stock": 25,
  "category_id": 1,
  "category": {
    "id": 1,
    "name": "Eletrônicos",
    "created_at": "2026-04-19T17:00:00.000000"
  },
  "created_at": "2026-04-19T17:00:01.000000"
}
```

</details>

---

### 📋 Listar todos os produtos

```bash
curl http://localhost:8000/v1/products/
```

### 🔍 Buscar produto por ID

```bash
curl http://localhost:8000/v1/products/1
```

### ✏️ Atualizar parcialmente (somente o preço)

```bash
curl -X PATCH http://localhost:8000/v1/products/1 \
  -H "Content-Type: application/json" \
  -d '{"price": 399.90}'
```

### 🗑️ Remover um produto

```bash
curl -X DELETE http://localhost:8000/v1/products/1
```

### 🗑️ Tentar deletar categoria com produtos vinculados

```bash
curl -X DELETE http://localhost:8000/v1/categories/1
```

<details>
<summary>⚠️ Ver resposta 409 Conflict</summary>

`Content-Type: application/problem+json`

```json
{
  "type": "about:blank",
  "title": "Categoria em uso",
  "status": 409,
  "detail": "Categoria com id=1 possui produtos vinculados e não pode ser removida. Remova ou desvincule os produtos antes.",
  "instance": "/v1/categories/1"
}
```

</details>

<details>
<summary>⚠️ Ver resposta quando produto não encontrado</summary>

`Content-Type: application/problem+json`

```json
{
  "type": "about:blank",
  "title": "Produto não encontrado",
  "status": 404,
  "detail": "Produto com id=99 não existe no sistema.",
  "instance": "/v1/products/99"
}
```

</details>

---

## 🛠️ Ferramentas de Desenvolvimento

### 🔍 Ruff (Linter + Formatador)

O [Ruff](https://docs.astral.sh/ruff/) substitui ferramentas como Flake8, isort e Black em uma única ferramenta extremamente rápida.

```bash
# Verificar problemas de estilo
uv run ruff check .

# Corrigir automaticamente o que for possível
uv run ruff check --fix .

# Formatar o código
uv run ruff format .
```

### 🪝 pre-commit

Os hooks configurados em `.pre-commit-config.yaml` executam automaticamente antes de cada `git commit`:

- ✂️ Remoção de espaços em branco no fim das linhas
- 📄 Garantia de nova linha no fim dos arquivos
- ✅ Validação de sintaxe YAML
- 🛡️ Proteção contra arquivos grandes acidentais
- 🔍 Lint e formatação com Ruff

```bash
# Rodar todos os hooks manualmente (sem precisar fazer um commit)
uv run pre-commit run --all-files
```
