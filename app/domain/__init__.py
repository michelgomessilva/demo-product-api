# =============================================================================
# CAMADA DE DOMÍNIO (Domain)
# =============================================================================
# Este pacote contém o NÚCLEO do sistema — as entidades de negócio e os
# contratos (interfaces) que definem como o domínio interage com o mundo.
#
# Em Clean Architecture, o domínio é a camada mais INTERNA. Ele:
#   - NÃO depende de nenhuma outra camada
#   - NÃO conhece frameworks (FastAPI, SQLAlchemy, Pydantic são exceções
#     pragmáticas por serem parte do ecossistema Python padrão)
#   - Define as REGRAS que outras camadas devem seguir
#
# Estrutura:
#   - models/       → entidades de negócio (Product, etc.)
#   - repositories/ → interfaces (contratos ABC) que definem como acessar dados
#
# REGRA DE DEPENDÊNCIA (Dependency Rule):
# O domínio define O QUE precisa. As camadas externas implementam o COMO.
# Dependências SEMPRE apontam para dentro (em direção ao domínio).
# =============================================================================
