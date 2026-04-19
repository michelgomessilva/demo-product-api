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
#     e de persistência (repositórios)
#
# REFATORAÇÃO — Repository Pattern + Exceções de Domínio
# -----------------------------------------------------------------------------
# Este serviço recebe um `repository: ProductRepositoryInterface` como
# parâmetro. Ele NÃO sabe se os dados vêm do PostgreSQL, MongoDB ou de uma
# lista em memória. Ele apenas chama métodos do repositório (get_all, create,
# update, delete) e se concentra nas REGRAS DE NEGÓCIO.
#
# EXCEÇÕES DE DOMÍNIO:
# Este serviço NÃO lança HTTPException (conceito HTTP/FastAPI). Em vez disso,
# lança exceções de DOMÍNIO (ex: ProductNotFoundException) que são capturadas
# pela camada API e convertidas em respostas HTTP via Exception Handlers.
# Isso mantém o serviço 100% independente de frameworks e protocolos HTTP.
#
# PRINCÍPIO SOLID APLICADO:
# Dependency Inversion Principle (D) — O serviço depende de uma ABSTRAÇÃO
# (ProductRepositoryInterface), não de uma implementação concreta.
# =============================================================================

from app.domain.exceptions import ProductNotFoundException

from app.infrastructure.models.product_model import ProductModel
from app.domain.repositories.product_repository import ProductRepositoryInterface
from app.api.schemas.product import ProductCreate, ProductPatch, ProductUpdate


# -----------------------------------------------------------------------------
# Funções de serviço (operações de negócio)
# -----------------------------------------------------------------------------


def get_all_products(
    repository: ProductRepositoryInterface,
) -> list[ProductModel]:
    """
    Retorna a lista completa de produtos cadastrados.

    Esta função delega a busca ao repositório. O serviço não sabe como
    os dados são armazenados — ele apenas pede ao repositório e retorna
    o resultado.

    Argumentos:
        repository (ProductRepositoryInterface): Repositório injetado que
            fornece acesso aos dados, independente da tecnologia usada.

    Retorna:
        list[ProductModel]: Lista com todos os produtos. Retorna lista vazia
                            se nenhum produto foi cadastrado ainda.

    Exemplo:
        produtos = get_all_products(repository)
        # → [ProductModel(id=1, name="Mouse", ...), ProductModel(id=2, ...)]
    """
    # Delega a busca ao repositório. O serviço não precisa saber se isso
    # gera um SELECT SQL, uma consulta NoSQL ou uma leitura de arquivo.
    return repository.get_all()


def get_product_by_id(
    repository: ProductRepositoryInterface,
    product_id: int,
) -> ProductModel:
    """
    Busca e retorna um único produto pelo seu ID.

    O repositório retorna `None` se o produto não existir. A decisão de
    lançar uma exceção é RESPONSABILIDADE DO SERVIÇO, não do repositório.
    Isso porque:
      - O repositório é genérico e reutilizável (não conhece HTTP)
      - O serviço define as regras de negócio ("não encontrado" = erro)
      - A camada API converte a exceção de domínio em resposta HTTP 404

    Argumentos:
        repository (ProductRepositoryInterface): Repositório injetado.
        product_id (int): O ID do produto a ser encontrado.

    Retorna:
        ProductModel: O objeto produto correspondente ao ID.

    Lança:
        ProductNotFoundException: Se nenhum produto com o ID fornecido existir.
                                  A camada API converte esta exceção em HTTP 404
                                  com formato Problem Details (RFC 9457).

    Exemplo:
        produto = get_product_by_id(repository, 1)
        # → ProductModel(id=1, name="Mouse", ...)

        produto = get_product_by_id(repository, 999)
        # → ProductNotFoundException(product_id=999)
    """
    # O repositório retorna o produto ou `None`.
    product = repository.get_by_id(product_id)

    # Regra de negócio: se o produto não existe, lança exceção de DOMÍNIO.
    # Note: NÃO lançamos HTTPException aqui — isso é conceito HTTP.
    # A exceção de domínio será capturada pelo Exception Handler na camada API
    # e convertida em uma resposta HTTP 404 com Problem Details (RFC 9457).
    if product is None:
        raise ProductNotFoundException(product_id=product_id)

    return product


def create_product(
    repository: ProductRepositoryInterface,
    data: ProductCreate,
) -> ProductModel:
    """
    Cria e persiste um novo produto.

    Esta função cria uma instância do modelo ORM a partir dos dados validados
    pelo Pydantic e delega a persistência ao repositório.

    Argumentos:
        repository (ProductRepositoryInterface): Repositório injetado.
        data (ProductCreate): Objeto com os dados validados do novo produto,
                              vindos do corpo da requisição HTTP.

    Retorna:
        ProductModel: O produto recém-criado, incluindo `id` e `created_at`
                      gerados pelo armazenamento.

    Exemplo:
        payload = ProductCreate(name="Headset", description="Headset 7.1 surround",
                                price=350.0, stock=15)
        novo = create_product(repository, payload)
        # → ProductModel(id=3, name="Headset", ..., created_at=datetime(...))
    """
    # Cria uma instância do modelo ORM a partir dos dados do schema Pydantic.
    # Os campos `id` e `created_at` são omitidos pois são gerados pelo banco.
    new_product = ProductModel(
        name=data.name,
        description=data.description,
        price=data.price,
        stock=data.stock,
        category_id=data.category_id,
    )

    # Delega a persistência ao repositório. O serviço não sabe se isso
    # gera um INSERT SQL, salva em um arquivo ou adiciona a uma lista.
    return repository.create(new_product)


def update_product(
    repository: ProductRepositoryInterface,
    product_id: int,
    data: ProductUpdate,
) -> ProductModel:
    """
    Atualiza TODOS os campos de um produto existente.

    Esta função implementa a semântica do verbo HTTP PUT: o recurso inteiro é
    substituído pelos novos dados. O `id` e `created_at` são preservados,
    mas todos os demais campos são sobrescritos.

    Argumentos:
        repository (ProductRepositoryInterface): Repositório injetado.
        product_id (int): O ID do produto a ser atualizado.
        data (ProductUpdate): Objeto com todos os campos obrigatórios preenchidos.

    Retorna:
        ProductModel: O produto com os dados atualizados.

    Lança:
        ProductNotFoundException: Se o produto não existir.

    Exemplo:
        payload = ProductUpdate(name="Mouse Pro", description="Mouse atualizado",
                                price=299.90, stock=20)
        atualizado = update_product(repository, 1, payload)
        # → ProductModel(id=1, name="Mouse Pro", ...)
    """
    # Busca o produto. Se não existir, lança ProductNotFoundException.
    product = get_product_by_id(repository, product_id)

    # Sobrescreve todos os campos editáveis do produto.
    # O repositório perceberá essas alterações ao persistir.
    product.name = data.name
    product.description = data.description
    product.price = data.price
    product.stock = data.stock
    product.category_id = data.category_id

    # Delega a persistência ao repositório.
    return repository.update(product)


def patch_product(
    repository: ProductRepositoryInterface,
    product_id: int,
    data: ProductPatch,
) -> ProductModel:
    """
    Atualiza PARCIALMENTE os campos de um produto existente.

    Diferente do `update_product` (PUT), esta função altera apenas os campos
    que foram explicitamente enviados pelo cliente.

    A técnica utilizada:
      1. `data.model_dump(exclude_unset=True)` retorna um dicionário contendo
         APENAS os campos que o cliente enviou no JSON.
      2. `setattr(product, campo, valor)` atualiza dinamicamente cada atributo.

    Argumentos:
        repository (ProductRepositoryInterface): Repositório injetado.
        product_id (int): O ID do produto a ser parcialmente atualizado.
        data (ProductPatch): Objeto com os campos opcionais a serem alterados.

    Retorna:
        ProductModel: O produto com os campos modificados atualizados.

    Lança:
        ProductNotFoundException: Se o produto não existir.

    Exemplo:
        payload = ProductPatch(price=199.90)  # Altera apenas o preço
        atualizado = patch_product(repository, 1, payload)
        # → ProductModel(id=1, name="Mouse", ..., price=199.90, stock=50)
    """
    product = get_product_by_id(repository, product_id)

    # `exclude_unset=True` é a chave para a atualização parcial:
    # apenas os campos que o cliente enviou aparecem no dicionário.
    update_data = data.model_dump(exclude_unset=True)

    # Itera sobre os campos enviados e atualiza cada um no objeto.
    # `setattr(obj, attr_name, value)` é equivalente a `obj.attr_name = value`.
    for field, value in update_data.items():
        setattr(product, field, value)

    # Delega a persistência ao repositório.
    return repository.update(product)


def delete_product(
    repository: ProductRepositoryInterface,
    product_id: int,
) -> ProductModel:
    """
    Remove um produto do sistema.

    O fluxo é:
      1. Busca o produto pelo ID (lança ProductNotFoundException se não existir)
      2. Delega a exclusão ao repositório
      3. Retorna o produto removido para confirmação ao cliente

    Argumentos:
        repository (ProductRepositoryInterface): Repositório injetado.
        product_id (int): O ID do produto a ser removido.

    Retorna:
        ProductModel: O produto que foi removido (para confirmação ao cliente).

    Lança:
        ProductNotFoundException: Se o produto não existir.

    Exemplo:
        removido = delete_product(repository, 1)
        # → ProductModel(id=1, name="Mouse", ...) — produto já removido
    """
    product = get_product_by_id(repository, product_id)

    # Delega a exclusão ao repositório.
    repository.delete(product)

    # Retorna o produto removido. O objeto Python ainda está em memória
    # mesmo após a exclusão no armazenamento.
    return product
