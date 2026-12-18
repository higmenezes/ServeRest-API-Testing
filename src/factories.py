from uuid import uuid4

from faker import Faker


class UserFactory:
    def __init__(self, faker: Faker) -> None:
        self._faker = faker

    def build(self, **overrides: object) -> dict[str, object]:
        payload: dict[str, object] = {
            "nome": self._faker.name(),
            "email": f"{uuid4().hex}@example.com",
            "password": self._faker.password(length=12),
            "administrador": "false",
        }
        payload.update(overrides)
        return payload
