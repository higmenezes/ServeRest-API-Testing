# Test Cases: ServeRest Users API

Test cases for the `usuarios` resource of ServeRest. Implemented cases live in `tests/test_users.py`. Each row of the implemented tables is one executed test: parametrized functions produce one test per data value.

- **Endpoints covered today:** `POST /usuarios`, `GET /usuarios`, `GET /usuarios/{_id}`, `PUT /usuarios/{_id}`, `DELETE /usuarios/{_id}`
- **Implemented:** 42 tests from 34 test functions (10 positive, 27 negative, 5 edge cases)
- **Smoke:** TC-USR-001 to TC-USR-003
- **Planned:** 0 test cases

All test data is generated at runtime. Users created by a test are deleted in fixture teardown.

## Implemented

### Positive

| ID | Scenario | Endpoint | Preconditions / data | Expected result | Smoke | Test function |
|---|---|---|---|---|---|---|
| TC-USR-001 | Create a user with valid data | POST /usuarios | Valid payload with a unique e-mail | 201; message `Cadastro realizado com sucesso`; `_id` with 16 alphanumeric characters | Yes | `test_create_valid_user_returns_201_and_schema` |
| TC-USR-002 | Get a user by ID | GET /usuarios/{_id} | An existing user | 200; `nome`, `email`, `password`, `administrador` and `_id` match the created user | Yes | `test_get_created_user_returns_200_and_schema` |
| TC-USR-003 | Delete an existing user | DELETE /usuarios/{_id} | An existing user | 200; message `Registro excluído com sucesso` | Yes | `test_delete_created_user_returns_200_and_message` |
| TC-USR-025 | Create an administrator user | POST /usuarios | `administrador="true"` | 201; message `Cadastro realizado com sucesso` | No | `test_create_administrator_user_returns_201_and_schema` |
| TC-USR-030 | Update an existing user | PUT /usuarios/{_id} | An existing user; new valid values | 200; message `Registro alterado com sucesso`; a following GET returns the new values | No | `test_update_existing_user_returns_200_and_persisted_values` |
| TC-USR-031 | Update with an ID that does not exist | PUT /usuarios/{_id} | 16-character ID that does not exist; valid body | 201; message `Cadastro realizado com sucesso`; the returned `_id` is registered for cleanup | No | `test_update_nonexistent_id_returns_201_and_registers_returned_id` |
| TC-USR-035 | List users | GET /usuarios | No filter | 200; `quantidade` is a number and `usuarios` is a list of valid users | No | `test_list_users_returns_200_and_valid_structure` |
| TC-USR-036 | Filter users by e-mail | GET /usuarios | An existing user; filter by its unique e-mail | 200; the list contains that user | No | `test_list_users_by_email_returns_200_and_created_user` |
| TC-USR-037 | Filter users by `_id` | GET /usuarios | An existing user | 200; the list contains only that user | No | `test_list_users_by_id_returns_200_and_only_created_user` |
| TC-USR-038 | Filter users by `administrador` | GET /usuarios | `administrador="true"` | 200; the list contains the created user, and every returned user has administrador="true" | No | `test_list_users_by_administrador_returns_200_and_matching_users` |

### Negative

| ID | Scenario | Endpoint | Preconditions / data | Expected result | Test function |
|---|---|---|---|---|---|
| TC-USR-004 | Get a user that was deleted | GET /usuarios/{_id} | A user created and then deleted | 400; message `Usuário não encontrado` | `test_get_deleted_user_returns_400_not_found` |
| TC-USR-005 | Create a user with an e-mail already in use | POST /usuarios | An existing user; second payload with the same e-mail | 400; message `Este email já está sendo usado` | `test_create_duplicate_email_returns_400_and_message` |
| TC-USR-006 | Create a user without `nome` | POST /usuarios | `missing_field="nome"` | 400; `nome` message `nome é obrigatório` | `test_create_missing_required_field_returns_400` |
| TC-USR-007 | Create a user without `email` | POST /usuarios | `missing_field="email"` | 400; `email` message `email é obrigatório` | `test_create_missing_required_field_returns_400` |
| TC-USR-008 | Create a user without `password` | POST /usuarios | `missing_field="password"` | 400; `password` message `password é obrigatório` | `test_create_missing_required_field_returns_400` |
| TC-USR-009 | Create a user without `administrador` | POST /usuarios | `missing_field="administrador"` | 400; `administrador` message `administrador é obrigatório` | `test_create_missing_required_field_returns_400` |
| TC-USR-010 | Create a user with `administrador="TRUE"` | POST /usuarios | `invalid_value="TRUE"` | 400; `administrador` message `administrador deve ser 'true' ou 'false'` | `test_create_invalid_administrador_returns_400` |
| TC-USR-011 | Create a user with `administrador="1"` | POST /usuarios | `invalid_value="1"` | 400; `administrador` message `administrador deve ser 'true' ou 'false'` | `test_create_invalid_administrador_returns_400` |
| TC-USR-012 | Create a user with `administrador=""` | POST /usuarios | `invalid_value=""` | 400; `administrador` message `administrador deve ser 'true' ou 'false'` | `test_create_invalid_administrador_returns_400` |
| TC-USR-013 | Create a user with an extra property | POST /usuarios | Valid payload plus `extra="unexpected"` | 400; `extra` message `extra não é permitido` | `test_create_extra_property_returns_400` |
| TC-USR-014 | Get a user with an invalid ID format | GET /usuarios/{_id} | `_id="invalid"` | 400; `id` message: `id deve ter exatamente 16 caracteres alfanuméricos` | `test_get_invalid_id_returns_400_validation_message` |
| TC-USR-015 | Get a user with a valid but non-existent ID | GET /usuarios/{_id} | 16-character ID that does not exist | 400; message `Usuário não encontrado` | `test_get_nonexistent_valid_id_returns_400_not_found` |
| TC-USR-016 | Delete with an invalid ID format | DELETE /usuarios/{_id} | `_id="invalid"` | 200; message `Nenhum registro excluído` | `test_delete_invalid_id_returns_200_and_message` |
| TC-USR-017 | Delete with a valid but non-existent ID | DELETE /usuarios/{_id} | 16-character ID that does not exist | 200; message `Nenhum registro excluído` | `test_delete_nonexistent_valid_id_returns_200_and_message` |
| TC-USR-019 | Create a user with an invalid e-mail format | POST /usuarios | `email="sem-arroba"` | 400; `email` message: `email deve ser um email válido` | `test_create_invalid_email_returns_400` |
| TC-USR-020 | Create a user with an empty `nome` | POST /usuarios | `nome=""` | 400; `nome` message `nome não pode ficar em branco` | `test_create_empty_nome_returns_400` |
| TC-USR-021 | Create a user with an empty `password` | POST /usuarios | `password=""` | 400; `password` message `password não pode ficar em branco` | `test_create_empty_password_returns_400` |
| TC-USR-022 | Create a user with an empty body | POST /usuarios | `{}` | 400; `nome="nome é obrigatório"`; `email="email é obrigatório"`; `password="password é obrigatório"`; `administrador="administrador é obrigatório"` | `test_create_empty_body_returns_400` |
| TC-USR-023 | Create a user with `administrador` as a boolean | POST /usuarios | `administrador=true` (JSON boolean, not string) | 400 | `test_create_boolean_administrador_returns_400` |
| TC-USR-024 | Create a user with a numeric `nome` | POST /usuarios | `nome=123` (JSON number) | 400 | `test_create_numeric_nome_returns_400` |
| TC-USR-032 | Update using the e-mail of another user | PUT /usuarios/{_id} | Two existing users | 400; message `Este email já está sendo usado` | `test_update_duplicate_email_returns_400_and_message` |
| TC-USR-033a | Update without `nome` | PUT /usuarios/{_id} | An existing user; body without `nome` | 400; `nome` message `nome é obrigatório` | `test_update_missing_required_field_returns_400` |
| TC-USR-033b | Update without `email` | PUT /usuarios/{_id} | An existing user; body without `email` | 400; `email` message `email é obrigatório` | `test_update_missing_required_field_returns_400` |
| TC-USR-033c | Update without `password` | PUT /usuarios/{_id} | An existing user; body without `password` | 400; `password` message `password é obrigatório` | `test_update_missing_required_field_returns_400` |
| TC-USR-033d | Update without `administrador` | PUT /usuarios/{_id} | An existing user; body without `administrador` | 400; `administrador` message `administrador é obrigatório` | `test_update_missing_required_field_returns_400` |
| TC-USR-034 | Update with an extra property | PUT /usuarios/{_id} | An existing user; valid body plus `extra="unexpected"` | 400; `extra` message `extra não é permitido` | `test_update_extra_property_returns_400` |
| TC-USR-039 | Filter users with an invalid e-mail | GET /usuarios | `email="sem-arroba"` | 400; message `email deve ser um email válido` | `test_list_users_by_invalid_email_returns_400_and_message` |

### Edge cases

| ID | Scenario | Endpoint | Preconditions / data | Expected result | Test function |
|---|---|---|---|---|---|
| TC-USR-018 | Create a user whose name has accented characters | POST /usuarios | `nome="José da Silva"` | 201; message `Cadastro realizado com sucesso` | `test_create_unicode_name_returns_201_and_schema` |
| TC-USR-026 | Create a user with the minimum length in text fields | POST /usuarios | `nome` and `password` with exactly 1 character | 201 | `test_create_minimum_length_text_fields_returns_201_and_schema` |
| TC-USR-027 | Create a user with `+` in the e-mail | POST /usuarios | `email` with a `+` in the local part (for example `<unique>+teste@example.com`) | 201 | `test_create_email_with_plus_returns_201_and_schema` |
| TC-USR-028 | Create a user whose e-mail differs only by letter case from an existing one | POST /usuarios | Existing user; second payload with the same e-mail in upper case | 201 | `test_create_email_with_different_case_returns_201_and_schema` |
| TC-USR-029 | Create a user with a very long name | POST /usuarios | `nome` with several hundred characters | 201 | `test_create_very_long_name_returns_201_and_schema` |

## Planned

None. All planned cases are implemented.

## Considered, not planned

- **413 and 415 on POST and PUT** (body over 100 KB or more than 1000 parameters; unsupported charset or encoding). They are in the contract, but send heavy or unusual requests to a shared public server.
- **429 rate limit.** Do not provoke it on the public server.
- **Deleting a user that has a cart** (400, with `idCarrinho`). It needs login, products and carts, so it belongs to a future phase that covers those endpoints.
- **Ordering of the list** (most recently registered or edited first). Other people also create users on the public server, which makes it unstable.

## Observations

Behaviors that the tests document as they are today, but that would be findings in a real system. The tests that cover them carry the `known_issue` marker (`pytest -m known_issue`).

- **TC-USR-028:** a user can be created with an e-mail that differs only by letter case from an existing one (201). A real system would likely treat these as duplicates.
- **TC-USR-031:** `PUT /usuarios/{_id}` with an ID that does not exist creates a new user (201) with a different `_id`, instead of failing or using the ID from the URL.
- **Plain-text password:** `GET` returns the `password` field in plain text. It is the documented behavior of this practice API.