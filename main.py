# =============================================================================
# PONTO DE ENTRADA DA APLICAÇÃO
# =============================================================================
# Este arquivo é o "gatilho" para rodar o servidor localmente durante o
# desenvolvimento. Ele não faz parte da lógica da API em si — apenas instrui
# o servidor ASGI (uvicorn) a carregar a aplicação e escutar requisições.
#
# COMO RODAR:
#   python main.py
# =============================================================================

import uvicorn

# O bloco `if __name__ == "__main__"` garante que o servidor só seja iniciado
# quando este arquivo for executado DIRETAMENTE (ex: `python main.py`).
# Se este arquivo for importado por outro módulo, o servidor NÃO será iniciado.
if __name__ == "__main__":
    uvicorn.run(
        # Caminho para o objeto `app` no módulo `app/main.py`.
        # Formato: "pacote.modulo:variavel"
        # O uvicorn importa esse caminho e usa o objeto FastAPI como servidor.
        "app.main:app",
        # Endereço IP onde o servidor vai escutar.
        # "127.0.0.1" significa apenas a máquina local (localhost).
        # Para expor na rede local, use "0.0.0.0".
        host="127.0.0.1",
        # Porta TCP onde a API ficará disponível.
        # Acesso via: http://127.0.0.1:8000
        port=8000,
        # Modo de recarga automática: sempre que um arquivo Python for salvo,
        # o uvicorn reinicia o servidor sozinho. Ideal para desenvolvimento,
        # mas NUNCA deve ser usado em produção (gera overhead desnecessário).
        reload=True,
    )
