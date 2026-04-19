# =============================================================================
# CONFIGURAÇÕES DA APLICAÇÃO (SETTINGS)
# =============================================================================
# Este módulo é responsável por carregar e expor as variáveis de ambiente
# necessárias para a aplicação funcionar.
#
# CONCEITO — Por que usar variáveis de ambiente?
# -----------------------------------------------------------------------------
# Variáveis de ambiente permitem separar CONFIGURAÇÃO de CÓDIGO:
#   - Credenciais de banco de dados nunca ficam hardcoded no código-fonte
#   - Cada ambiente (dev, staging, produção) tem seu próprio `.env`
#   - O mesmo código roda em qualquer ambiente sem alteração
#
# Este padrão é uma das boas práticas do "12-Factor App", uma metodologia
# amplamente adotada para construir aplicações cloud-native.
#
# COMO FUNCIONA:
#   1. O arquivo `.env` na raiz do projeto contém as variáveis (chave=valor)
#   2. A função `load_dotenv()` lê esse arquivo e injeta as variáveis no
#      ambiente do processo (como se fossem variáveis do sistema operacional)
#   3. `os.getenv("NOME")` recupera o valor da variável
# =============================================================================

import os

from dotenv import load_dotenv

# -----------------------------------------------------------------------------
# Carregamento do arquivo .env
# -----------------------------------------------------------------------------
# `load_dotenv()` procura um arquivo chamado `.env` na raiz do projeto e
# carrega todas as variáveis definidas nele para o ambiente do processo.
# Se o arquivo não existir, a função simplesmente não faz nada (sem erro).
# As variáveis ficam disponíveis via `os.getenv()` ou `os.environ`.
load_dotenv()

# -----------------------------------------------------------------------------
# URL de conexão com o banco de dados PostgreSQL
# -----------------------------------------------------------------------------
# Formato da URL: postgresql://usuario:senha@host:porta/nome_do_banco
#
# Exemplo: postgresql://user_mentoria:aaa12345@localhost:5432/ecommerce_db
#   - `postgresql://` → protocolo/driver (PostgreSQL via psycopg2)
#   - `user_mentoria` → nome de usuário do banco
#   - `aaa12345` → senha do usuário
#   - `localhost` → endereço do servidor (máquina local)
#   - `5432` → porta padrão do PostgreSQL
#   - `ecommerce_db` → nome do banco de dados
#
# `os.getenv()` retorna `None` se a variável não existir no ambiente.
# A verificação abaixo garante um erro claro caso o `.env` esteja faltando.
DATABASE_URL: str | None = os.getenv("DATABASE_URL")

# Validação de segurança: se a variável não foi definida, a aplicação não
# deve iniciar. Um erro silencioso aqui causaria falhas confusas mais tarde.
if DATABASE_URL is None:
    raise ValueError(
        "A variável de ambiente 'DATABASE_URL' não foi definida. "
        "Verifique se o arquivo '.env' existe na raiz do projeto e contém "
        "a variável DATABASE_URL com a URL de conexão do PostgreSQL."
    )
