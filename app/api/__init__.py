# =============================================================================
# CAMADA API (Apresentação)
# =============================================================================
# Este pacote agrupa tudo que é relacionado à interface HTTP da aplicação:
#   - routers/  → endpoints HTTP (recebem requisições, devolvem respostas)
#   - schemas/  → contratos de entrada e saída da API (validação Pydantic)
#
# Em Clean Architecture, esta camada é chamada de "Interface Adapters" ou
# "Presentation Layer". Ela é a mais EXTERNA e lida com detalhes de
# comunicação (HTTP, JSON, status codes).
#
# REGRA: Esta camada pode depender de:
#   - application/ (serviços)
#   - domain/ (modelos, interfaces de repositório)
# Mas NUNCA o contrário.
# =============================================================================
