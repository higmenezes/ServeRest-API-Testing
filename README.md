# ServeRest API Testing

![API Tests](https://github.com/higmenezes/ServeRest-API-Testing/actions/workflows/api-tests.yml/badge.svg)

API test suite for the `usuarios` resource of [ServeRest](https://serverest.dev), a public practice REST API. Built with **Playwright for Python** (`APIRequestContext`) and **pytest**.

The goal of the project is to show a clean, maintainable approach to API test automation: a small API client layer, fixtures that clean up after themselves, schema validation, independent tests and a documented test case catalog.

## What is covered

All user endpoints of ServeRest:

| Endpoint | Covered by |
|---|---|
| `POST /usuarios` | create, validation errors, duplicates, edge cases |
| `GET /usuarios` | list, filters by e-mail, `_id` and `administrador`, invalid filter |
| `GET /usuarios/{_id}` | existing, deleted, non-existent and malformed IDs |
| `PUT /usuarios/{_id}` | update, non-existent ID, duplicate e-mail, validation errors |
| `DELETE /usuarios/{_id}` | existing, non-existent and malformed IDs |

The suite has **42 tests** from 34 test functions: positive, negative and edge cases. Every test has a case ID (`TC-USR-###`) that links it to the [test case catalog](docs/test-cases.md), which lists each scenario, its data and its expected result.

## Tech stack

- Python 3.10 or newer
- [Playwright for Python](https://playwright.dev/python/) (`APIRequestContext`) with `pytest-playwright`
- [pytest](https://docs.pytest.org/) and `pytest-xdist`
- [Pydantic v2](https://docs.pydantic.dev/) for response schema validation
- [Faker](https://faker.readthedocs.io/) (`pt_BR`) for test data
- [Ruff](https://docs.astral.sh/ruff/) for linting and formatting

## Project structure

```text
.
├── docs/
│   └── test-cases.md      # test case catalog (IDs, data, expected results)
├── src/
│   ├── api_client.py      # UsersApiClient: one method per endpoint
│   ├── config.py          # settings read from environment variables
│   ├── factories.py       # UserFactory: builds valid payloads with unique data
│   └── models.py          # Pydantic models for responses
├── tests/
│   ├── conftest.py        # fixtures (client, factory, cleanup)
│   ├── helpers.py         # assert_status, register_created_user_id
│   └── test_users.py      # the tests
├── .env.example           # example of the required environment variable
├── pytest.ini             # markers and default options
└── requirements.txt
```

## Getting started

1. Clone the repository and create a virtual environment:

   ```bash
   git clone https://github.com/higmenezes/ServeRest-API-Testing.git
   cd ServeRest-API-Testing
   python -m venv .venv
   ```

2. Activate it:

   ```powershell
   # Windows (PowerShell)
   .venv\Scripts\Activate.ps1
   ```

   ```bash
   # macOS / Linux
   source .venv/bin/activate
   ```

3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Set the API base URL. The project does not load the `.env` file automatically, so define the variable in your shell:

   ```powershell
   # Windows (PowerShell)
   $env:API_BASE_URL = "https://serverest.dev"
   ```

   ```bash
   # macOS / Linux
   export API_BASE_URL=https://serverest.dev
   ```

## Running the tests

```bash
pytest                          # the whole suite
pytest -m smoke                 # smoke tests only
pytest -m positive              # one category: positive, negative or edge_case
pytest -k "update"              # tests whose name contains "update"
pytest -m known_issue           # tests that document questionable API behavior
pytest --collect-only -q        # list the tests without running them
```

Code quality checks:

```bash
ruff format .
ruff check .
```

## Continuous integration

A GitHub Actions workflow (`.github/workflows/api-tests.yml`) runs `ruff format --check`, `ruff check`, the smoke tests and the full suite on every push to `main` and on pull requests.

## Test case catalog

Each test carries a marker with its case ID, for example `@pytest.mark.tc_id("TC-USR-001")`, so a failure can be traced back to the scenario it covers. The full list, with data and expected results, is in [docs/test-cases.md](docs/test-cases.md).

Parametrized tests produce one test (and one ID) per value, for example `TC-USR-033a` to `TC-USR-033d` for each missing field on update.

## Design decisions

- **API client layer.** `UsersApiClient` wraps the endpoints, so tests describe behavior and do not build URLs or requests.
- **Fixtures with teardown.** Users created by a test are registered and deleted after it, even when it fails. Tests leave no data behind on the public server.
- **Schema validation.** Responses are validated with Pydantic models using `extra="forbid"`, so an unexpected field fails the test.
- **Independent tests.** No test depends on another, and the order of execution does not matter.
- **Unique test data.** E-mails are generated with `uuid4`, and other fields with Faker, so runs do not collide.
- **Shared server aware.** The list tests filter by a value the test created and never assert on totals or ordering, because other people use the same server.
- **Arrange, Act, Assert.** Each test checks one behavior, and names follow `test_<action>_<condition>_<expected_result>`.
- **Markers.** `positive`, `negative`, `edge_case`, `smoke` and `known_issue` are registered in `pytest.ini`. Every test has a category and a case ID (`tc_id`), and `known_issue` flags tests that document questionable API behavior.

## Notes and limitations

- ServeRest is a public, shared server. Slow responses or rate limits (429) can make a run fail for reasons unrelated to the code. Run it again before investigating.
- Some behaviors are documented as they are today, even when they would be findings in a real system: `GET` returns the password in plain text, `PUT` with a non-existent ID creates a user with a new `_id`, and e-mails that differ only by letter case are accepted as different users. See the notes in the test case catalog.
- Only the `usuarios` resource is covered so far. Login, products and carts are a possible next phase.

## Author

Higson Menezes, [@higmenezes](https://github.com/higmenezes)
