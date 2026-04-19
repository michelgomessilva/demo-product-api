# =============================================================================
# PACOTE DE IMPLEMENTAÇÕES CONCRETAS DOS REPOSITÓRIOS
# =============================================================================
# Este diretório contém as implementações CONCRETAS dos repositórios definidos
# como interfaces abstratas em `app/repositories/`.
#
# Cada implementação aqui conecta-se a uma tecnologia específica de armazenamento.
# Atualmente temos apenas a implementação com SQLAlchemy + PostgreSQL, mas
# poderíamos ter, por exemplo:
#   - product_repository_memory.py   → armazenamento em memória (para testes)
#   - product_repository_mongo.py    → MongoDB
#   - product_repository_redis.py    → Redis (para cache)
#
# Todas as implementações DEVEM herdar da interface correspondente em
# app/repositories/ e implementar TODOS os métodos abstratos.
# =============================================================================
