# =============================================================================
# CAMADA DE SERVIÇO: CATEGORIAS
# =============================================================================
# Este módulo contém toda a lógica de negócio relacionada a categorias.
#
# REGRAS DE NEGÓCIO IMPLEMENTADAS:
#   1. Uma categoria deve existir para ser retornada, atualizada ou deletada
#      → CategoryNotFoundException se não encontrada (→ HTTP 404)
#   2. Uma categoria não pode ser deletada se possuir produtos vinculados
#      → CategoryInUseException se tiver produtos (→ HTTP 409 Conflict)
#
# EXCEÇÕES DE DOMÍNIO:
# Este serviço NÃO lança HTTPException (conceito HTTP/FastAPI). Em vez disso,
# lança exceções de DOMÍNIO que são capturadas pela camada API e convertidas
# em respostas HTTP via Exception Handlers. Isso mantém o serviço 100%
# independente de frameworks e protocolos HTTP.
#
# PRINCÍPIO SOLID APLICADO:
# Dependency Inversion Principle (D) — O serviço depende de uma ABSTRAÇÃO
# (CategoryRepositoryInterface), não de uma implementação concreta.
# =============================================================================

from app.api.schemas.category import CategoryCreate, CategoryPatch, CategoryUpdate
from app.domain.exceptions import CategoryInUseException, CategoryNotFoundException
from app.domain.repositories.category_repository import CategoryRepositoryInterface
from app.infrastructure.models.category_model import CategoryModel


# -----------------------------------------------------------------------------
# Funções de serviço (operações de negócio)
# -----------------------------------------------------------------------------


def get_all_categories(
    repository: CategoryRepositoryInterface,
) -> list[CategoryModel]:
    """
    Retorna a lista completa de categorias cadastradas.

    Esta função delega a busca ao repositório. O serviço não sabe como
    os dados são armazenados — ele apenas pede ao repositório e retorna
    o resultado.

    Argumentos:
        repository (CategoryRepositoryInterface): Repositório injetado que
            fornece acesso aos dados, independente da tecnologia usada.

    Retorna:
        list[CategoryModel]: Lista com todas as categorias. Retorna lista
                              vazia se nenhuma categoria foi cadastrada ainda.

    Exemplo:
        categorias = get_all_categories(repository)
        # → [CategoryModel(id=1, name="Eletrônicos", ...), ...]
    """
    return repository.get_all()


def get_category_by_id(
    repository: CategoryRepositoryInterface,
    category_id: int,
) -> CategoryModel:
    """
    Busca e retorna uma única categoria pelo seu ID.

    O repositório retorna `None` se a categoria não existir. A decisão de
    lançar uma exceção é responsabilidade do serviço, não do repositório.

    Argumentos:
        repository (CategoryRepositoryInterface): Repositório injetado.
        category_id (int): O ID da categoria a ser encontrada.

    Retorna:
        CategoryModel: O objeto categoria correspondente ao ID.

    Lança:
        CategoryNotFoundException: Se nenhuma categoria com o ID fornecido existir.
                                    A camada API converte esta exceção em HTTP 404
                                    com formato Problem Details (RFC 9457).

    Exemplo:
        categoria = get_category_by_id(repository, 1)
        # → CategoryModel(id=1, name="Eletrônicos", ...)

        categoria = get_category_by_id(repository, 999)
        # → CategoryNotFoundException(category_id=999)
    """
    category = repository.get_by_id(category_id)

    # Regra de negócio: se a categoria não existe, lança exceção de domínio.
    if category is None:
        raise CategoryNotFoundException(category_id=category_id)

    return category


def create_category(
    repository: CategoryRepositoryInterface,
    data: CategoryCreate,
) -> CategoryModel:
    """
    Cria e persiste uma nova categoria.

    Argumentos:
        repository (CategoryRepositoryInterface): Repositório injetado.
        data (CategoryCreate): Objeto com os dados validados da nova categoria,
                               vindos do corpo da requisição HTTP.

    Retorna:
        CategoryModel: A categoria recém-criada, incluindo `id` e `created_at`
                       gerados pelo armazenamento.

    Exemplo:
        payload = CategoryCreate(name="Eletrônicos",
                                 description="Computadores e smartphones")
        nova = create_category(repository, payload)
        # → CategoryModel(id=1, name="Eletrônicos", ..., created_at=datetime(...))
    """
    # Cria uma instância do modelo ORM a partir dos dados do schema Pydantic.
    # Os campos `id` e `created_at` são omitidos pois são gerados pelo banco.
    new_category = CategoryModel(
        name=data.name,
        description=data.description,
    )

    return repository.create(new_category)


def update_category(
    repository: CategoryRepositoryInterface,
    category_id: int,
    data: CategoryUpdate,
) -> CategoryModel:
    """
    Atualiza TODOS os campos de uma categoria existente.

    Implementa a semântica do verbo HTTP PUT: o recurso inteiro é substituído
    pelos novos dados. O `id` e `created_at` são preservados.

    Argumentos:
        repository (CategoryRepositoryInterface): Repositório injetado.
        category_id (int): O ID da categoria a ser atualizada.
        data (CategoryUpdate): Objeto com todos os campos obrigatórios preenchidos.

    Retorna:
        CategoryModel: A categoria com os dados atualizados.

    Lança:
        CategoryNotFoundException: Se a categoria não existir.

    Exemplo:
        payload = CategoryUpdate(name="Eletrônicos & Gadgets",
                                 description="Descrição atualizada")
        atualizada = update_category(repository, 1, payload)
        # → CategoryModel(id=1, name="Eletrônicos & Gadgets", ...)
    """
    category = get_category_by_id(repository, category_id)

    # Sobrescreve todos os campos editáveis da categoria.
    category.name = data.name
    category.description = data.description

    return repository.update(category)


def patch_category(
    repository: CategoryRepositoryInterface,
    category_id: int,
    data: CategoryPatch,
) -> CategoryModel:
    """
    Atualiza PARCIALMENTE os campos de uma categoria existente.

    Diferente do `update_category` (PUT), esta função altera apenas os campos
    que foram explicitamente enviados pelo cliente.

    A técnica utilizada:
      1. `data.model_dump(exclude_unset=True)` retorna um dicionário contendo
         APENAS os campos que o cliente enviou no JSON.
      2. `setattr(category, campo, valor)` atualiza dinamicamente cada atributo.

    Argumentos:
        repository (CategoryRepositoryInterface): Repositório injetado.
        category_id (int): O ID da categoria a ser parcialmente atualizada.
        data (CategoryPatch): Objeto com os campos opcionais a serem alterados.

    Retorna:
        CategoryModel: A categoria com os campos modificados atualizados.

    Lança:
        CategoryNotFoundException: Se a categoria não existir.

    Exemplo:
        payload = CategoryPatch(name="Informática")  # Altera apenas o nome
        atualizada = patch_category(repository, 1, payload)
        # → CategoryModel(id=1, name="Informática", description="Descrição antiga", ...)
    """
    category = get_category_by_id(repository, category_id)

    # `exclude_unset=True` garante que apenas os campos enviados pelo cliente
    # sejam atualizados — os demais permanecem inalterados.
    update_data = data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(category, field, value)

    return repository.update(category)


def delete_category(
    repository: CategoryRepositoryInterface,
    category_id: int,
) -> CategoryModel:
    """
    Remove uma categoria do sistema.

    REGRA DE NEGÓCIO — Deleção Restrita (RESTRICT):
    Uma categoria não pode ser removida se existirem produtos vinculados a ela.
    Antes de deletar, verifica a existência de produtos associados e lança
    CategoryInUseException se necessário.

    Por que verificar explicitamente em vez de deixar o banco lançar erro?
      - Um erro de IntegrityError do PostgreSQL causaria HTTP 500 (não tratado)
      - A verificação prévia permite retornar HTTP 409 Conflict estruturado
        com mensagem amigável no formato Problem Details (RFC 9457)

    O fluxo é:
      1. Busca a categoria (lança CategoryNotFoundException se não existir)
      2. Verifica se existem produtos vinculados (lança CategoryInUseException
         se existirem)
      3. Delega a exclusão ao repositório
      4. Retorna a categoria removida para confirmação ao cliente

    Argumentos:
        repository (CategoryRepositoryInterface): Repositório injetado.
        category_id (int): O ID da categoria a ser removida.

    Retorna:
        CategoryModel: A categoria que foi removida (para confirmação ao cliente).

    Lança:
        CategoryNotFoundException: Se a categoria não existir.
        CategoryInUseException: Se existirem produtos vinculados à categoria.

    Exemplo:
        removida = delete_category(repository, 1)
        # → CategoryModel(id=1, ...) — categoria já removida do banco
    """
    category = get_category_by_id(repository, category_id)

    # Regra de negócio: impede deleção se existirem produtos vinculados.
    if repository.has_linked_products(category_id):
        raise CategoryInUseException(category_id=category_id)

    repository.delete(category)

    # Retorna a categoria removida. O objeto Python ainda está em memória
    # mesmo após a exclusão no armazenamento.
    return category
