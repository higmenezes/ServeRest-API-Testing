from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, RootModel


class CreateUserResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    message: Literal["Cadastro realizado com sucesso"]
    id: str = Field(
        alias="_id",
        min_length=16,
        max_length=16,
        pattern=r"^[A-Za-z0-9]{16}$",
    )


class UpdateUserResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    message: Literal["Registro alterado com sucesso"]


class UserResponse(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    nome: str
    email: str
    password: str
    administrador: Literal["true", "false"]
    id: str = Field(
        alias="_id",
        min_length=16,
        max_length=16,
        pattern=r"^[A-Za-z0-9]{16}$",
    )


class ListUsersResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    quantidade: int
    usuarios: list[UserResponse]


class DeleteUserResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    message: Literal[
        "Registro excluído com sucesso",
        "Nenhum registro excluído",
    ]


class ErrorResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    message: str


class IdValidationErrorResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str


class EmailValidationErrorResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: str


class ValidationErrorResponse(RootModel[dict[str, str]]):
    pass
