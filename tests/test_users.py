from uuid import uuid4

import pytest

from src.api_client import UsersApiClient
from src.factories import UserFactory
from src.models import (
    CreateUserResponse,
    DeleteUserResponse,
    EmailValidationErrorResponse,
    ErrorResponse,
    IdValidationErrorResponse,
    ListUsersResponse,
    UpdateUserResponse,
    UserResponse,
    ValidationErrorResponse,
)
from tests.helpers import assert_status, register_created_user_id


# ===== Testes positivos =====
@pytest.mark.positive
@pytest.mark.smoke
@pytest.mark.tc_id("TC-USR-001")
def test_create_valid_user_returns_201_and_schema(
    users_client: UsersApiClient,
    user_factory: UserFactory,
    created_user_ids: set[str],
) -> None:
    # Arrange
    payload = user_factory.build()

    # Act
    response = users_client.create(payload)
    register_created_user_id(response, created_user_ids)

    # Assert
    assert_status(response, 201)
    body = CreateUserResponse.model_validate(response.json())
    assert body.message == "Cadastro realizado com sucesso"
    assert len(body.id) == 16


@pytest.mark.positive
@pytest.mark.tc_id("TC-USR-025")
def test_create_administrator_user_returns_201_and_schema(
    users_client: UsersApiClient,
    user_factory: UserFactory,
    created_user_ids: set[str],
) -> None:
    # Arrange
    payload = user_factory.build(administrador="true")

    # Act
    response = users_client.create(payload)
    register_created_user_id(response, created_user_ids)

    # Assert
    assert_status(response, 201)
    body = CreateUserResponse.model_validate(response.json())
    assert body.message == "Cadastro realizado com sucesso"


@pytest.mark.positive
@pytest.mark.tc_id("TC-USR-030")
def test_update_existing_user_returns_200_and_persisted_values(
    users_client: UsersApiClient,
    user_factory: UserFactory,
    created_user_ids: set[str],
) -> None:
    # Arrange
    existing_payload = user_factory.build()
    existing_response = users_client.create(existing_payload)
    register_created_user_id(existing_response, created_user_ids)
    assert_status(existing_response, 201)
    existing = CreateUserResponse.model_validate(existing_response.json())

    updated_payload = user_factory.build(
        nome="Usuário Atualizado",
        administrador="true",
    )

    # Act
    response = users_client.update(existing.id, updated_payload)
    register_created_user_id(response, created_user_ids)

    # Assert
    assert_status(response, 200)
    body = UpdateUserResponse.model_validate(response.json())
    assert body.message == "Registro alterado com sucesso"

    get_response = users_client.get(existing.id)
    assert_status(get_response, 200)
    stored = UserResponse.model_validate(get_response.json())
    assert stored.nome == updated_payload["nome"]
    assert stored.email == updated_payload["email"]
    assert stored.password == updated_payload["password"]
    assert stored.administrador == updated_payload["administrador"]
    assert stored.id == existing.id


@pytest.mark.positive
@pytest.mark.tc_id("TC-USR-031")
def test_update_nonexistent_id_returns_201_and_registers_returned_id(
    users_client: UsersApiClient,
    user_factory: UserFactory,
    created_user_ids: set[str],
) -> None:
    # Arrange
    nonexistent_id = uuid4().hex[:16]
    payload = user_factory.build()

    # Act
    response = users_client.update(nonexistent_id, payload)
    register_created_user_id(response, created_user_ids)

    # Assert
    assert_status(response, 201)
    body = CreateUserResponse.model_validate(response.json())
    assert body.message == "Cadastro realizado com sucesso"

    get_response = users_client.get(body.id)
    assert_status(get_response, 200)


@pytest.mark.positive
@pytest.mark.tc_id("TC-USR-035")
def test_list_users_returns_200_and_valid_structure(
    users_client: UsersApiClient,
) -> None:
    # Act
    response = users_client.list()

    # Assert
    assert_status(response, 200)
    body = ListUsersResponse.model_validate(response.json())
    assert body.quantidade == len(body.usuarios)


@pytest.mark.positive
@pytest.mark.tc_id("TC-USR-036")
def test_list_users_by_email_returns_200_and_created_user(
    users_client: UsersApiClient,
    created_user: tuple[dict[str, object], CreateUserResponse],
) -> None:
    # Arrange
    payload, created = created_user

    # Act
    response = users_client.list(email=str(payload["email"]))

    # Assert
    assert_status(response, 200)
    body = ListUsersResponse.model_validate(response.json())
    assert any(user.id == created.id for user in body.usuarios)


@pytest.mark.positive
@pytest.mark.tc_id("TC-USR-037")
def test_list_users_by_id_returns_200_and_only_created_user(
    users_client: UsersApiClient,
    created_user: tuple[dict[str, object], CreateUserResponse],
) -> None:
    # Arrange
    _, created = created_user

    # Act
    response = users_client.list(_id=created.id)

    # Assert
    assert_status(response, 200)
    body = ListUsersResponse.model_validate(response.json())
    assert len(body.usuarios) == 1
    assert body.usuarios[0].id == created.id


@pytest.mark.positive
@pytest.mark.tc_id("TC-USR-038")
def test_list_users_by_administrador_returns_200_and_matching_users(
    users_client: UsersApiClient,
    user_factory: UserFactory,
    created_user_ids: set[str],
) -> None:
    # Arrange
    payload = user_factory.build(administrador="true")
    create_response = users_client.create(payload)
    register_created_user_id(create_response, created_user_ids)
    assert_status(create_response, 201)
    created = CreateUserResponse.model_validate(create_response.json())

    # Act
    response = users_client.list(administrador="true")

    # Assert
    assert_status(response, 200)
    body = ListUsersResponse.model_validate(response.json())
    assert any(user.id == created.id for user in body.usuarios)
    assert all(user.administrador == "true" for user in body.usuarios)


@pytest.mark.positive
@pytest.mark.smoke
@pytest.mark.tc_id("TC-USR-002")
def test_get_created_user_returns_200_and_schema(
    users_client: UsersApiClient,
    created_user: tuple[dict[str, object], CreateUserResponse],
) -> None:
    # Arrange
    payload, created = created_user

    # Act
    response = users_client.get(created.id)

    # Assert
    assert_status(response, 200)
    body = UserResponse.model_validate(response.json())
    assert body.nome == payload["nome"]
    assert body.email == payload["email"]
    assert body.password == payload["password"]
    assert body.administrador == payload["administrador"]
    assert body.id == created.id


@pytest.mark.positive
@pytest.mark.smoke
@pytest.mark.tc_id("TC-USR-003")
def test_delete_created_user_returns_200_and_message(
    users_client: UsersApiClient,
    created_user: tuple[dict[str, object], CreateUserResponse],
) -> None:
    # Arrange
    _, created = created_user

    # Act
    response = users_client.delete(created.id)

    # Assert
    assert_status(response, 200)
    body = DeleteUserResponse.model_validate(response.json())
    assert body.message == "Registro excluído com sucesso"


# ===== Testes negativos =====
@pytest.mark.negative
@pytest.mark.tc_id("TC-USR-004")
def test_get_deleted_user_returns_400_not_found(
    users_client: UsersApiClient,
    created_user: tuple[dict[str, object], CreateUserResponse],
) -> None:
    # Arrange
    _, created = created_user
    delete_response = users_client.delete(created.id)
    assert_status(delete_response, 200)

    # Act
    response = users_client.get(created.id)

    # Assert
    assert_status(response, 400)
    body = ErrorResponse.model_validate(response.json())
    assert body.message == "Usuário não encontrado"


@pytest.mark.negative
@pytest.mark.tc_id("TC-USR-005")
def test_create_duplicate_email_returns_400_and_message(
    users_client: UsersApiClient,
    user_factory: UserFactory,
    created_user_ids: set[str],
) -> None:
    # Arrange
    existing_payload = user_factory.build()
    existing_response = users_client.create(existing_payload)
    register_created_user_id(existing_response, created_user_ids)
    assert_status(existing_response, 201)

    duplicate_payload = user_factory.build(
        email=str(existing_payload["email"]),
    )

    # Act
    response = users_client.create(duplicate_payload)
    register_created_user_id(response, created_user_ids)

    # Assert
    assert_status(response, 400)
    body = ErrorResponse.model_validate(response.json())
    assert body.message == "Este email já está sendo usado"


@pytest.mark.parametrize(
    ("missing_field", "expected_message"),
    [
        pytest.param(
            "nome",
            "nome é obrigatório",
            marks=pytest.mark.tc_id("TC-USR-006"),
        ),
        pytest.param(
            "email",
            "email é obrigatório",
            marks=pytest.mark.tc_id("TC-USR-007"),
        ),
        pytest.param(
            "password",
            "password é obrigatório",
            marks=pytest.mark.tc_id("TC-USR-008"),
        ),
        pytest.param(
            "administrador",
            "administrador é obrigatório",
            marks=pytest.mark.tc_id("TC-USR-009"),
        ),
    ],
)
@pytest.mark.negative
def test_create_missing_required_field_returns_400(
    users_client: UsersApiClient,
    user_factory: UserFactory,
    created_user_ids: set[str],
    missing_field: str,
    expected_message: str,
) -> None:
    # Arrange
    payload = user_factory.build()
    payload.pop(missing_field)

    # Act
    response = users_client.create(payload)
    register_created_user_id(response, created_user_ids)

    # Assert
    assert_status(response, 400)
    body = ValidationErrorResponse.model_validate(response.json())
    assert body.root == {missing_field: expected_message}


@pytest.mark.parametrize(
    ("invalid_value", "expected_message"),
    [
        pytest.param(
            "TRUE",
            "administrador deve ser 'true' ou 'false'",
            marks=pytest.mark.tc_id("TC-USR-010"),
        ),
        pytest.param(
            "1",
            "administrador deve ser 'true' ou 'false'",
            marks=pytest.mark.tc_id("TC-USR-011"),
        ),
        pytest.param(
            "",
            "administrador deve ser 'true' ou 'false'",
            marks=pytest.mark.tc_id("TC-USR-012"),
        ),
    ],
)
@pytest.mark.negative
def test_create_invalid_administrador_returns_400(
    users_client: UsersApiClient,
    user_factory: UserFactory,
    created_user_ids: set[str],
    invalid_value: str,
    expected_message: str,
) -> None:
    # Arrange
    payload = user_factory.build(administrador=invalid_value)

    # Act
    response = users_client.create(payload)
    register_created_user_id(response, created_user_ids)

    # Assert
    assert_status(response, 400)
    body = ValidationErrorResponse.model_validate(response.json())
    assert body.root == {"administrador": expected_message}


@pytest.mark.negative
@pytest.mark.tc_id("TC-USR-013")
def test_create_extra_property_returns_400(
    users_client: UsersApiClient,
    user_factory: UserFactory,
    created_user_ids: set[str],
) -> None:
    # Arrange
    payload = user_factory.build(extra="unexpected")

    # Act
    response = users_client.create(payload)
    register_created_user_id(response, created_user_ids)

    # Assert
    assert_status(response, 400)
    body = ValidationErrorResponse.model_validate(response.json())
    assert body.root == {"extra": "extra não é permitido"}


@pytest.mark.negative
@pytest.mark.tc_id("TC-USR-014")
def test_get_invalid_id_returns_400_validation_message(
    users_client: UsersApiClient,
) -> None:
    # Arrange
    invalid_id = "invalid"

    # Act
    response = users_client.get(invalid_id)

    # Assert
    assert_status(response, 400)
    body = IdValidationErrorResponse.model_validate(response.json())
    assert body.id == "id deve ter exatamente 16 caracteres alfanuméricos"


@pytest.mark.negative
@pytest.mark.tc_id("TC-USR-015")
def test_get_nonexistent_valid_id_returns_400_not_found(
    users_client: UsersApiClient,
) -> None:
    # Arrange
    nonexistent_id = uuid4().hex[:16]

    # Act
    response = users_client.get(nonexistent_id)

    # Assert
    assert_status(response, 400)
    body = ErrorResponse.model_validate(response.json())
    assert body.message == "Usuário não encontrado"


@pytest.mark.negative
@pytest.mark.tc_id("TC-USR-016")
def test_delete_invalid_id_returns_200_and_message(
    users_client: UsersApiClient,
) -> None:
    # Arrange
    invalid_id = "invalid"

    # Act
    response = users_client.delete(invalid_id)

    # Assert
    assert_status(response, 200)
    body = DeleteUserResponse.model_validate(response.json())
    assert body.message == "Nenhum registro excluído"


@pytest.mark.negative
@pytest.mark.tc_id("TC-USR-017")
def test_delete_nonexistent_valid_id_returns_200_and_message(
    users_client: UsersApiClient,
) -> None:
    # Arrange
    nonexistent_id = uuid4().hex[:16]

    # Act
    response = users_client.delete(nonexistent_id)

    # Assert
    assert_status(response, 200)
    body = DeleteUserResponse.model_validate(response.json())
    assert body.message == "Nenhum registro excluído"


@pytest.mark.negative
@pytest.mark.tc_id("TC-USR-019")
def test_create_invalid_email_returns_400(
    users_client: UsersApiClient,
    user_factory: UserFactory,
    created_user_ids: set[str],
) -> None:
    # Arrange
    payload = user_factory.build(email="sem-arroba")

    # Act
    response = users_client.create(payload)
    register_created_user_id(response, created_user_ids)

    # Assert
    assert_status(response, 400)
    body = EmailValidationErrorResponse.model_validate(response.json())
    assert body.email == "email deve ser um email válido"


@pytest.mark.negative
@pytest.mark.tc_id("TC-USR-020")
def test_create_empty_nome_returns_400(
    users_client: UsersApiClient,
    user_factory: UserFactory,
    created_user_ids: set[str],
) -> None:
    # Arrange
    payload = user_factory.build(nome="")

    # Act
    response = users_client.create(payload)
    register_created_user_id(response, created_user_ids)

    # Assert
    assert_status(response, 400)
    body = ValidationErrorResponse.model_validate(response.json())
    assert body.root == {"nome": "nome não pode ficar em branco"}


@pytest.mark.negative
@pytest.mark.tc_id("TC-USR-021")
def test_create_empty_password_returns_400(
    users_client: UsersApiClient,
    user_factory: UserFactory,
    created_user_ids: set[str],
) -> None:
    # Arrange
    payload = user_factory.build(password="")

    # Act
    response = users_client.create(payload)
    register_created_user_id(response, created_user_ids)

    # Assert
    assert_status(response, 400)
    body = ValidationErrorResponse.model_validate(response.json())
    assert body.root == {"password": "password não pode ficar em branco"}


@pytest.mark.negative
@pytest.mark.tc_id("TC-USR-022")
def test_create_empty_body_returns_400(
    users_client: UsersApiClient,
    created_user_ids: set[str],
) -> None:
    # Arrange
    payload: dict[str, object] = {}

    # Act
    response = users_client.create(payload)
    register_created_user_id(response, created_user_ids)

    # Assert
    assert_status(response, 400)
    body = ValidationErrorResponse.model_validate(response.json())
    assert body.root == {
        "nome": "nome é obrigatório",
        "email": "email é obrigatório",
        "password": "password é obrigatório",
        "administrador": "administrador é obrigatório",
    }


@pytest.mark.negative
@pytest.mark.tc_id("TC-USR-023")
def test_create_boolean_administrador_returns_400(
    users_client: UsersApiClient,
    user_factory: UserFactory,
    created_user_ids: set[str],
) -> None:
    # Arrange
    payload = user_factory.build(administrador=True)

    # Act
    response = users_client.create(payload)
    register_created_user_id(response, created_user_ids)

    # Assert
    assert_status(response, 400)


@pytest.mark.negative
@pytest.mark.tc_id("TC-USR-024")
def test_create_numeric_nome_returns_400(
    users_client: UsersApiClient,
    user_factory: UserFactory,
    created_user_ids: set[str],
) -> None:
    # Arrange
    payload = user_factory.build(nome=123)

    # Act
    response = users_client.create(payload)
    register_created_user_id(response, created_user_ids)

    # Assert
    assert_status(response, 400)


@pytest.mark.negative
@pytest.mark.tc_id("TC-USR-032")
def test_update_duplicate_email_returns_400_and_message(
    users_client: UsersApiClient,
    user_factory: UserFactory,
    created_user_ids: set[str],
) -> None:
    # Arrange
    first_payload = user_factory.build()
    first_response = users_client.create(first_payload)
    register_created_user_id(first_response, created_user_ids)
    assert_status(first_response, 201)

    second_payload = user_factory.build()
    second_response = users_client.create(second_payload)
    register_created_user_id(second_response, created_user_ids)
    assert_status(second_response, 201)
    second = CreateUserResponse.model_validate(second_response.json())

    duplicate_payload = user_factory.build(
        email=str(first_payload["email"]),
    )

    # Act
    response = users_client.update(second.id, duplicate_payload)
    register_created_user_id(response, created_user_ids)

    # Assert
    assert_status(response, 400)
    body = ErrorResponse.model_validate(response.json())
    assert body.message == "Este email já está sendo usado"


@pytest.mark.parametrize(
    ("missing_field", "expected_message"),
    [
        pytest.param(
            "nome",
            "nome é obrigatório",
            marks=pytest.mark.tc_id("TC-USR-033a"),
        ),
        pytest.param(
            "email",
            "email é obrigatório",
            marks=pytest.mark.tc_id("TC-USR-033b"),
        ),
        pytest.param(
            "password",
            "password é obrigatório",
            marks=pytest.mark.tc_id("TC-USR-033c"),
        ),
        pytest.param(
            "administrador",
            "administrador é obrigatório",
            marks=pytest.mark.tc_id("TC-USR-033d"),
        ),
    ],
)
@pytest.mark.negative
def test_update_missing_required_field_returns_400(
    users_client: UsersApiClient,
    user_factory: UserFactory,
    created_user_ids: set[str],
    missing_field: str,
    expected_message: str,
) -> None:
    # Arrange
    existing_payload = user_factory.build()
    existing_response = users_client.create(existing_payload)
    register_created_user_id(existing_response, created_user_ids)
    assert_status(existing_response, 201)
    existing = CreateUserResponse.model_validate(existing_response.json())

    payload = user_factory.build()
    payload.pop(missing_field)

    # Act
    response = users_client.update(existing.id, payload)
    register_created_user_id(response, created_user_ids)

    # Assert
    assert_status(response, 400)
    body = ValidationErrorResponse.model_validate(response.json())
    assert body.root == {missing_field: expected_message}


@pytest.mark.negative
@pytest.mark.tc_id("TC-USR-034")
def test_update_extra_property_returns_400(
    users_client: UsersApiClient,
    user_factory: UserFactory,
    created_user_ids: set[str],
) -> None:
    # Arrange
    existing_payload = user_factory.build()
    existing_response = users_client.create(existing_payload)
    register_created_user_id(existing_response, created_user_ids)
    assert_status(existing_response, 201)
    existing = CreateUserResponse.model_validate(existing_response.json())

    payload = user_factory.build(extra="unexpected")

    # Act
    response = users_client.update(existing.id, payload)
    register_created_user_id(response, created_user_ids)

    # Assert
    assert_status(response, 400)
    body = ValidationErrorResponse.model_validate(response.json())
    assert body.root == {"extra": "extra não é permitido"}


@pytest.mark.negative
@pytest.mark.tc_id("TC-USR-039")
def test_list_users_by_invalid_email_returns_400_and_message(
    users_client: UsersApiClient,
) -> None:
    # Act
    response = users_client.list(email="sem-arroba")

    # Assert
    assert_status(response, 400)
    body = EmailValidationErrorResponse.model_validate(response.json())
    assert body.email == "email deve ser um email válido"


# ===== Edge cases =====
@pytest.mark.edge_case
@pytest.mark.tc_id("TC-USR-018")
def test_create_unicode_name_returns_201_and_schema(
    users_client: UsersApiClient,
    user_factory: UserFactory,
    created_user_ids: set[str],
) -> None:
    # Arrange
    payload = user_factory.build(nome="José da Silva")

    # Act
    response = users_client.create(payload)
    register_created_user_id(response, created_user_ids)

    # Assert
    assert_status(response, 201)
    body = CreateUserResponse.model_validate(response.json())
    assert body.message == "Cadastro realizado com sucesso"


@pytest.mark.edge_case
@pytest.mark.tc_id("TC-USR-026")
def test_create_minimum_length_text_fields_returns_201_and_schema(
    users_client: UsersApiClient,
    user_factory: UserFactory,
    created_user_ids: set[str],
) -> None:
    # Arrange
    payload = user_factory.build(nome="A", password="B")

    # Act
    response = users_client.create(payload)
    register_created_user_id(response, created_user_ids)

    # Assert
    assert_status(response, 201)
    body = CreateUserResponse.model_validate(response.json())
    assert body.message == "Cadastro realizado com sucesso"


@pytest.mark.edge_case
@pytest.mark.tc_id("TC-USR-027")
def test_create_email_with_plus_returns_201_and_schema(
    users_client: UsersApiClient,
    user_factory: UserFactory,
    created_user_ids: set[str],
) -> None:
    # Arrange
    payload = user_factory.build(
        email=f"{uuid4().hex}+teste@example.com",
    )

    # Act
    response = users_client.create(payload)
    register_created_user_id(response, created_user_ids)

    # Assert
    assert_status(response, 201)
    body = CreateUserResponse.model_validate(response.json())
    assert body.message == "Cadastro realizado com sucesso"


@pytest.mark.edge_case
@pytest.mark.tc_id("TC-USR-028")
def test_create_email_with_different_case_returns_201_and_schema(
    users_client: UsersApiClient,
    user_factory: UserFactory,
    created_user_ids: set[str],
) -> None:
    # Arrange
    email = f"{uuid4().hex}@example.com"
    existing_payload = user_factory.build(email=email)
    existing_response = users_client.create(existing_payload)
    register_created_user_id(existing_response, created_user_ids)
    assert_status(existing_response, 201)

    case_different_payload = user_factory.build(email=email.upper())

    # Act
    response = users_client.create(case_different_payload)
    register_created_user_id(response, created_user_ids)

    # Assert
    assert_status(response, 201)
    body = CreateUserResponse.model_validate(response.json())
    assert body.message == "Cadastro realizado com sucesso"


@pytest.mark.edge_case
@pytest.mark.tc_id("TC-USR-029")
def test_create_very_long_name_returns_201_and_schema(
    users_client: UsersApiClient,
    user_factory: UserFactory,
    created_user_ids: set[str],
) -> None:
    # Arrange
    payload = user_factory.build(nome="A" * 500)

    # Act
    response = users_client.create(payload)
    register_created_user_id(response, created_user_ids)

    # Assert
    assert_status(response, 201)
    body = CreateUserResponse.model_validate(response.json())
    assert body.message == "Cadastro realizado com sucesso"
