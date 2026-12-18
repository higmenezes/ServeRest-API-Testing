from playwright.sync_api import APIResponse


def assert_status(response: APIResponse, expected_status: int) -> None:
    assert response.status == expected_status, (
        f"Expected HTTP {expected_status}, got {response.status}. "
        f"Response body: {response.text()}"
    )


def register_created_user_id(
    response: APIResponse,
    created_user_ids: set[str],
) -> None:
    payload = response.json()
    if isinstance(payload, dict):
        user_id = payload.get("_id")
        if isinstance(user_id, str):
            created_user_ids.add(user_id)
