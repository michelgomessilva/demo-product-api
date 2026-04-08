# Demo Product API

API REST de demonstração para gerenciamento de produtos, construída com **FastAPI** e **Python**. Este projeto serve como referência prática de como estruturar uma API com arquitetura em camadas, validação de dados com Pydantic e documentação automática.

---

## Sumário

- [Sobre o Projeto](#sobre-o-projeto)
- [Tecnologias](#tecnologias)
- [Arquitetura](#arquitetura)
- [Estrutura de Pastas](#estrutura-de-pastas)
- [Como Rodar](#como-rodar)
- [Endpoints da API](#endpoints-da-api)
- [Exemplos de Uso](#exemplos-de-uso)
- [Ferramentas de Desenvolvimento](#ferramentas-de-desenvolvimento)

---

## Sobre o Projeto

Este projeto implementa um CRUD parcial de produtos (listar, buscar por ID e criar) com foco em boas práticas de organização de código. O armazenamento é feito **em memória** (sem banco de dados), o que o torna ideal para aprendizado e prototipagem.

> **Nota:** Por usar armazenamento em memória, os dados são perdidos ao reiniciar o servidor.

---

## Tecnologias

| Tecnologia | Versão | Papel |
| --- | --- | --- |
| Python | >= 3.10 | Linguagem principal |
| FastAPI | >= 0.135 | Framework web para construção da API |
| Pydantic | (incluso no FastAPI) | Validação de dados e serialização |
| Uvicorn | >= 0.42 | Servidor ASGI para rodar a aplicação |
| uv | — | Gerenciador de pacotes e ambientes virtuais |
| Ruff | — | Linter e formatador de código |
| pre-commit | >= 4.5 | Hooks para garantir qualidade antes de cada commit |

---

## Arquitetura

O projeto segue uma **arquitetura em camadas** (Layered Architecture), onde cada camada tem uma responsabilidade bem definida:

```text
Requisição HTTP
      │
      ▼
┌─────────────┐
│   Router    │  ← Recebe a requisição, valida entrada, devolve resposta
└──────┬──────┘
       │ chama
       ▼
┌─────────────┐
│   Service   │  ← Contém a lógica de negócio (buscar, criar, validar regras)
└──────┬──────┘
       │ usa
       ▼
┌─────────────┐
│    Model    │  ← Define a estrutura de dados do produto
└─────────────┘
```

**Por que separar em camadas?**

- **Manutenibilidade:** Trocar o banco de dados (ex: de memória para PostgreSQL) exige mudanças apenas no Service — o Router não sabe nem se importa com onde os dados são salvos.
- **Testabilidade:** Cada camada pode ser testada de forma isolada (unit tests no service, integration tests no router).
- **Legibilidade:** Cada arquivo tem um propósito claro. Novos desenvolvedores sabem exatamente onde adicionar uma nova regra de negócio.

### Schemas vs Models

| | Model (`app/models/`) | Schema (`app/schemas/`) |
| --- | --- | --- |
| **Propósito** | Representa o dado internamente | Define o contrato da API (entrada/saída) |
| **Tem `id`?** | Sim | `ProductCreate` não; `ProductResponse` sim (herda do Model) |
| **Tem validações?** | Não | Sim (`min_length`, `gt`, `ge`, etc.) |

---

## Estrutura de Pastas

```text
DemoProductAPI/
│
├── main.py                    # Ponto de entrada: inicia o servidor uvicorn
│
├── app/
│   ├── main.py                # Cria a instância FastAPI e registra os routers
│   │
│   ├── models/
│   │   └── product.py         # Entidade Product (estrutura interna do dado)
│   │
│   ├── schemas/
│   │   └── product.py         # ProductCreate (entrada) e ProductResponse (saída)
│   │
│   ├── routers/
│   │   └── products.py        # Endpoints HTTP: GET /products, POST /products, etc.
│   │
│   └── services/
│       └── product_services.py  # Lógica de negócio: buscar, criar produtos
│
├── pyproject.toml             # Configuração do projeto e dependências
├── uv.lock                    # Lock file das dependências (gerado pelo uv)
├── .pre-commit-config.yaml    # Configuração dos hooks de qualidade de código
└── .python-version            # Versão do Python usada no projeto
```

---

## Como Rodar

### Pré-requisitos

- Python 3.10 ou superior
- [uv](https://docs.astral.sh/uv/) instalado

### Instalação

```bash
# 1. Clone o repositório
git clone <url-do-repositorio>
cd DemoProductAPI

# 2. Crie o ambiente virtual e instale as dependências
uv sync

# 3. Ative o ambiente virtual
# Windows:
.\.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

# 4. (Opcional) Instale os hooks de pre-commit
uv run pre-commit install
```

### Executando

```bash
# Inicia o servidor em modo de desenvolvimento (com reload automático)
python main.py
```

O servidor estará disponível em: **<http://localhost:8000>**

### Documentação Interativa

O FastAPI gera documentação automática a partir do código:

| Interface | URL |
| --- | --- |
| Swagger UI (interativo) | <http://localhost:8000/docs> |
| ReDoc (referência) | <http://localhost:8000/redoc> |
| Schema OpenAPI (JSON) | <http://localhost:8000/openapi.json> |

---

## Endpoints da API

Base URL: `/v1/products`

### `GET /v1/products/`

Retorna todos os produtos cadastrados.

- **Resposta de sucesso:** `200 OK` — array de produtos (pode ser vazio `[]`)

### `POST /v1/products/`

Cria um novo produto.

- **Body:** JSON com os campos do produto (ver abaixo)
- **Resposta de sucesso:** `201 Created` — produto criado com `id` gerado
- **Resposta de erro:** `422 Unprocessable Entity` — se os dados não passarem na validação

**Campos obrigatórios no body:**

| Campo | Tipo | Regras | Descrição |
| --- | --- | --- | --- |
| `name` | string | 3–100 caracteres | Nome do produto |
| `description` | string | 10–500 caracteres | Descrição do produto |
| `price` | float | maior que 0 | Preço de venda |
| `stock` | integer | maior ou igual a 0 | Quantidade em estoque |

### `GET /v1/products/{product_id}`

Retorna um produto específico pelo ID.

- **Path param:** `product_id` (inteiro)
- **Resposta de sucesso:** `200 OK` — objeto do produto
- **Resposta de erro:** `404 Not Found` — se o ID não existir

---

## Exemplos de Uso

### Criar um produto

```bash
curl -X POST http://localhost:8000/v1/products/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Teclado Mecânico",
    "description": "Teclado com switches Cherry MX Red, retroiluminado",
    "price": 450.00,
    "stock": 25
  }'
```

Resposta:

```json
{
  "id": 1,
  "name": "Teclado Mecânico",
  "description": "Teclado com switches Cherry MX Red, retroiluminado",
  "price": 450.0,
  "stock": 25
}
```

### Listar todos os produtos

```bash
curl http://localhost:8000/v1/products/
```

### Buscar produto por ID

```bash
curl http://localhost:8000/v1/products/1
```

Resposta quando não encontrado:

```json
{
  "detail": "Produto com id=99 não encontrado."
}
```

---

## Ferramentas de Desenvolvimento

### Ruff (Linter + Formatador)

O [Ruff](https://docs.astral.sh/ruff/) substitui ferramentas como Flake8, isort e Black em uma única ferramenta extremamente rápida.

```bash
# Verificar problemas de estilo
uv run ruff check .

# Corrigir automaticamente o que for possível
uv run ruff check --fix .

# Formatar o código
uv run ruff format .
```

### pre-commit

Os hooks configurados em `.pre-commit-config.yaml` executam automaticamente antes de cada `git commit`, garantindo que o código commitado sempre passe pelas verificações:

- Remoção de espaços em branco no fim das linhas
- Garantia de nova linha no fim dos arquivos
- Validação de sintaxe YAML
- Proteção contra arquivos grandes acidentais
- Lint e formatação com Ruff

```bash
# Rodar todos os hooks manualmente (sem precisar fazer um commit)
uv run pre-commit run --all-files
```
