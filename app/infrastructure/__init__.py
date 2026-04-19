# =============================================================================
# PACOTE DE INFRAESTRUTURA
# =============================================================================
# Este arquivo `__init__.py` marca o diretório `infrastructure/` como um pacote
# Python, permitindo que seus módulos sejam importados por outras camadas.
#
# CONCEITO — O que é a camada de Infraestrutura?
# -----------------------------------------------------------------------------
# A infraestrutura é a camada responsável por detalhes técnicos de baixo nível:
#   - Conexão com banco de dados
#   - Configurações de ambiente
#   - Integrações com serviços externos (email, cache, filas)
#
# Ela isola as camadas de negócio (services) e apresentação (routers) dos
# detalhes de implementação. Se amanhã trocarmos PostgreSQL por MySQL, apenas
# esta camada precisa mudar.
# =============================================================================
