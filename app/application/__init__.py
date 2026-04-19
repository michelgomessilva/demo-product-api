# =============================================================================
# CAMADA DE APLICAÇÃO (Application / Use Cases)
# =============================================================================
# Este pacote contém os serviços que orquestram a lógica de negócio.
#
# Em Clean Architecture, a camada de aplicação:
#   - Coordena o fluxo entre o domínio e as camadas externas
#   - Implementa os "casos de uso" (use cases) da aplicação
#   - Depende do domínio (models, interfaces de repositório)
#   - NÃO depende de detalhes de infraestrutura (SQL, HTTP)
#
# Estrutura:
#   - services/ → funções que implementam regras de negócio e coordenam CRUD
#
# REGRA: Esta camada pode depender de:
#   - domain/ (modelos, interfaces de repositório)
# Mas NÃO depende de:
#   - api/ (routers, schemas)
#   - infrastructure/ (banco de dados, ORM)
# =============================================================================
