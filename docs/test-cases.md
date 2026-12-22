# Test Cases: ServeRest Users API

Test cases implemented in `tests/test_users.py`. Each row is one executed test: parametrized functions produce one test per data value.

- **Endpoints:** `POST /usuarios`, `GET /usuarios/{_id}`, `DELETE /usuarios/{_id}`
- **Total:** 18 tests from 13 test functions (3 positive, 14 negative, 1 edge case)
- **Smoke:** TC-USR-001 to TC-USR-003

All test data is generated at runtime. Users created by a test are deleted in fixture teardown.

## Positive

| ID | Scenario | Endpoint | Preconditions / data | Expected result | Smoke | Test function |
|---|---|---|---|---|---|---|
| TC-USR-001 | Create a user with valid data | POST /usuarios | Valid payload with a unique e-mail | 201; message `Cadastro realizado com sucesso`; `_id` with 16 alphanumeric characters | Yes | `test_create_valid_user_returns_201_and_schema` |
| TC-USR-002 | Get a user by ID | GET /usuarios/{_id} | An existing user | 200; `nome`, `email`, `password`, `administrador` and `_id` match the created user | Yes | `test_get_created_user_returns_200_and_schema` |
| TC-USR-003 | Delete an existing user | DELETE /usuarios/{_id} | An existing user | 200; message `Registro excluído com sucesso` | Yes | `test_delete_created_user_returns_200_and_message` |

## Negative

| ID | Scenario | Endpoint | Preconditions / data | Expected result | Test function |
|---|---|---|---|---|---|
| TC-USR-004 | Get a user that was deleted | GET /usuarios/{_id} | A user created and then deleted | 400; message `Usuário não encontrado` | `test_get_deleted_user_returns_400_not_found` |
| TC-USR-005 | Create a user with an e-mail already in use | POST /usuarios | An existing user; second payload with the same e-mail | 400; message `Este email já está sendo usado` | `test_create_duplicate_email_returns_400_and_message` |
| TC-USR-006 | Create a user without `nome` | POST /usuarios | `missing_field="nome"` | 400 | `test_create_missing_required_field_returns_400` |
| TC-USR-007 | Create a user without `email` | POST /usuarios | `missing_field="email"` | 400 | `test_create_missing_required_field_returns_400` |
| TC-USR-008 | Create a user without `password` | POST /usuarios | `missing_field="password"` | 400 | `test_create_missing_required_field_returns_400` |
| TC-USR-009 | Create a user without `administrador` | POST /usuarios | `missing_field="administrador"` | 400 | `test_create_missing_required_field_returns_400` |
| TC-USR-010 | Create a user with `administrador="TRUE"` | POST /usuarios | `invalid_value="TRUE"` | 400 | `test_create_invalid_administrador_returns_400` |
| TC-USR-011 | Create a user with `administrador="1"` | POST /usuarios | `invalid_value="1"` | 400 | `test_create_invalid_administrador_returns_400` |
| TC-USR-012 | Create a user with `administrador=""` | POST /usuarios | `invalid_value=""` | 400 | `test_create_invalid_administrador_returns_400` |
| TC-USR-013 | Create a user with an extra property | POST /usuarios | Valid payload plus `extra="unexpected"` | 400 | `test_create_extra_property_returns_400` |
| TC-USR-014 | Get a user with an invalid ID format | GET /usuarios/{_id} | `_id="invalid"` | 400; `id` message: `id deve ter exatamente 16 caracteres alfanuméricos` | `test_get_invalid_id_returns_400_validation_message` |
| TC-USR-015 | Get a user with a valid but non-existent ID | GET /usuarios/{_id} | 16-character ID that does not exist | 400; message `Usuário não encontrado` | `test_get_nonexistent_valid_id_returns_400_not_found` |
| TC-USR-016 | Delete with an invalid ID format | DELETE /usuarios/{_id} | `_id="invalid"` | 200; message `Nenhum registro excluído` | `test_delete_invalid_id_returns_200_and_message` |
| TC-USR-017 | Delete with a valid but non-existent ID | DELETE /usuarios/{_id} | 16-character ID that does not exist | 200; message `Nenhum registro excluído` | `test_delete_nonexistent_valid_id_returns_200_and_message` |

## Edge cases

| ID | Scenario | Endpoint | Preconditions / data | Expected result | Test function |
|---|---|---|---|---|---|
| TC-USR-018 | Create a user whose name has accented characters | POST /usuarios | `nome="José da Silva"` | 201; message `Cadastro realizado com sucesso` | `test_create_unicode_name_returns_201_and_schema` |

## Planned (not implemented yet)

These scenarios come from the API contract and are not covered by the suite today.

| Scenario | Endpoint | Expected result (confirm against the real response) |
|---|---|---|
| Create a user with an invalid e-mail format | POST /usuarios | 400 |
| Create a user with an empty `nome` | POST /usuarios | 400 |
| Create a user with an empty `password` | POST /usuarios | 400 |
| Create a user whose e-mail differs only by letter case from an existing one | POST /usuarios | To be confirmed |
| Create a user with an e-mail containing `+` | POST /usuarios | 201 |
| Create a user with a very long name | POST /usuarios | To be confirmed: no maximum length is documented |
