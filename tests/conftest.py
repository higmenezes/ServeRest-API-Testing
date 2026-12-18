from collections.abc import Generator

import pytest
from faker import Faker
from playwright.sync_api import APIRequestContext, Playwright
from src.api_client import UsersApiClient
from src.config import Settings
from src.factories import UserFactory
from src.models import CreateUserResponse

from tests.helpers import assert_status, register_created_user_id


@pytest.fixture(scope="session")
def settings() -> Settings:
    return Settings.from_env()


@pytest.fixture
def api_context(
    playwright: Playwright,
    settings: Settings,
) -> Generator[APIRequestContext, None, None]:
    context = playwright.request.new_context(base_url=str(settings.api_base_url))
    yield context
    context.dispose()


@pytest.fixture
def users_client(api_context: APIRequestContext) -> UsersApiClient:
    return UsersApiClient(api_context)


@pytest.fixture
def user_factory() -> UserFactory:
    return UserFactory(Faker("pt_BR"))


@pytest.fixture
def created_user_ids(
    users_client: UsersApiClient,
) -> Generator[set[str], None, None]:
    user_ids: set[str] = set()
    yield user_ids

    for user_id in user_ids:
        response = users_client.delete(user_id)
        assert_status(response, 200)


@pytest.fixture
def created_user(
    users_client: UsersApiClient,
    user_factory: UserFactory,
    created_user_ids: set[str],
) -> tuple[dict[str, object], CreateUserResponse]:
    payload = user_factory.build()
    response = users_client.create(payload)
    register_created_user_id(response, created_user_ids)
    assert_status(response, 201)
    return payload, CreateUserResponse.model_validate(response.json())
