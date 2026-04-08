# =============================================================================
# CAMADA DE SERVIÇO: PRODUTOS
# =============================================================================
# Este módulo contém toda a lógica de negócio relacionada a produtos.
#
# CONCEITO — O que é a camada de Serviço (Service Layer)?
# -----------------------------------------------------------------------------
# Em arquiteturas em camadas, os "services" são responsáveis por:
#   - Implementar as regras de negócio (ex: validar estoque, calcular preço)
#   - Coordenar operações de dados (buscar, criar, atualizar, deletar)
#   - Isolar a lógica de negócio das camadas de apresentação (routers)
#     e de persistência (banco de dados)
#
# Esta separação tem um benefício prático importante: se amanhã trocarmos o
# banco de dados em memória por PostgreSQL, só precisamos alterar ESTE arquivo
# — os routers e models continuam intocados.
#
# ARMAZENAMENTO EM MEMÓRIA:
# Neste projeto de demonstração, os dados são armazenados em uma lista Python
# (`_db`) que vive na memória RAM do processo. Isso significa:
#   - Os dados são perdidos ao reiniciar o servidor
#   - Funciona apenas com um único processo (não escala horizontalmente)
#   - É ideal para aprendizado e prototipagem rápida
# Em produção, substituiríamos `_db` por chamadas a um banco de dados real.
# =============================================================================

from fastapi import HTTPException

from app.models.product import Product
from app.schemas.product import ProductCreate

# -----------------------------------------------------------------------------
# "Banco de dados" em memória
# -----------------------------------------------------------------------------

# Lista que simula uma tabela de produtos no banco de dados.
# O prefixo `_` (underscore) é uma convenção Python para indicar que esta
# variável é de uso INTERNO do módulo — não deve ser acessada diretamente
# por outros módulos (use as funções abaixo).
_db: list[Product] = []

# Contador global que simula o AUTO INCREMENT de bancos de dados relacionais.
# Cada produto criado recebe o próximo número sequencial como ID.
# Também prefixado com `_` por ser de uso interno.
_id_counter: int = 0


# -----------------------------------------------------------------------------
# Funções de serviço (operações de negócio)
# -----------------------------------------------------------------------------


def get_all_products() -> list[Product]:
    """
    Retorna a lista completa de produtos cadastrados.

    Esta função implementa a operação de leitura total (equivalente ao
    SELECT * FROM products em SQL).

    Retorna:
        list[Product]: Lista com todos os produtos. Retorna lista vazia
                       se nenhum produto foi cadastrado ainda.

    Exemplo:
        produtos = get_all_products()
        # → [Product(id=1, name="Mouse", ...), Product(id=2, name="Teclado", ...)]
    """
    # Retorna a referência direta para a lista interna.
    # Em um sistema com banco de dados, aqui haveria uma query como:
    # return db.query(ProductModel).all()
    return _db


def get_product_by_id(product_id: int) -> Product:
    """
    Busca e retorna um único produto pelo seu ID.

    Itera sobre todos os produtos em memória procurando aquele cujo `id`
    corresponde ao `product_id` fornecido. Em um banco de dados real, seria
    uma query com WHERE id = :product_id (muito mais eficiente).

    Argumentos:
        product_id (int): O ID do produto a ser encontrado.

    Retorna:
        Product: O objeto produto correspondente ao ID.

    Lança:
        HTTPException (404): Se nenhum produto com o ID fornecido existir.
                             O FastAPI captura esta exceção e retorna a
                             resposta HTTP 404 automaticamente ao cliente.

    Exemplo:
        produto = get_product_by_id(1)
        # → Product(id=1, name="Mouse", ...)

        produto = get_product_by_id(999)
        # → HTTPException: 404 "Produto com id=999 não encontrado."
    """
    # Percorre todos os produtos em busca do ID correspondente.
    # Complexidade: O(n) — quanto mais produtos, mais lenta a busca.
    # Em produção com banco de dados, o índice na coluna `id` tornaria isso O(1).
    for product in _db:
        if product.id == product_id:
            # Produto encontrado: retorna imediatamente, encerrando o loop.
            return product

    # Se o loop terminar sem encontrar o produto, lança o erro 404.
    # `HTTPException` é uma classe do FastAPI que interrompe o fluxo da
    # requisição e retorna uma resposta de erro estruturada ao cliente:
    # {"detail": "Produto com id=X não encontrado."}
    raise HTTPException(
        status_code=404,
        detail=f"Produto com id={product_id} não encontrado.",
    )


def create_product(data: ProductCreate) -> Product:
    """
    Cria e persiste um novo produto a partir dos dados fornecidos.

    Esta função implementa a operação de escrita (equivalente ao INSERT INTO
    products em SQL). Ela:
      1. Incrementa o contador global para gerar um ID único
      2. Instancia um objeto `Product` com os dados recebidos e o novo ID
      3. Adiciona o produto à lista em memória
      4. Retorna o produto criado (com o ID preenchido)

    Argumentos:
        data (ProductCreate): Objeto com os dados validados do novo produto,
                              vindos do corpo da requisição HTTP.

    Retorna:
        Product: O produto recém-criado, incluindo o `id` gerado pelo servidor.

    Exemplo:
        payload = ProductCreate(name="Headset", description="Headset 7.1 surround",
                                price=350.0, stock=15)
        novo = create_product(payload)
        # → Product(id=3, name="Headset", description="...", price=350.0, stock=15)
    """
    # `global` é necessário para MODIFICAR uma variável de escopo de módulo
    # dentro de uma função. Sem ele, Python criaria uma variável local com
    # o mesmo nome e o contador global não seria incrementado.
    global _id_counter

    # Incrementa o contador ANTES de criar o produto para garantir que o
    # primeiro produto receba id=1 (não id=0).
    _id_counter += 1

    # Cria o objeto Product combinando o novo ID com os dados do schema.
    # Acessamos cada campo de `data` individualmente para deixar explícito
    # quais dados estão sendo transferidos do schema para o modelo.
    new_product = Product(
        id=_id_counter,
        name=data.name,
        description=data.description,
        price=data.price,
        stock=data.stock,
    )

    # Persiste o produto no "banco de dados" em memória.
    # Em produção, aqui haveria: db.add(new_product); db.commit()
    _db.append(new_product)

    # Retorna o produto criado. O router usará o `ProductResponse` schema
    # para serializar este objeto e enviá-lo como JSON na resposta HTTP.
    return new_product
