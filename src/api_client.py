from playwright.sync_api import APIRequestContext, APIResponse


class UsersApiClient:
    def __init__(self, context: APIRequestContext) -> None:
        self._context = context

    def create(self, payload: dict[str, object]) -> APIResponse:
        return self._context.post("/usuarios", data=payload)

    def get(self, user_id: str) -> APIResponse:
        return self._context.get(f"/usuarios/{user_id}")

    def list(self, **params: str) -> APIResponse:
        return self._context.get("/usuarios", params=params)

    def update(
        self,
        user_id: str,
        payload: dict[str, object],
    ) -> APIResponse:
        return self._context.put(f"/usuarios/{user_id}", data=payload)

    def delete(self, user_id: str) -> APIResponse:
        return self._context.delete(f"/usuarios/{user_id}")
