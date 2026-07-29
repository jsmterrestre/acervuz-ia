"""Authentication schemas."""

from pydantic import BaseModel, EmailStr, field_validator

VALID_ROLES = ["admin", "lawyer", "paralegal"]


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: str = "lawyer"

    @field_validator("role")
    @classmethod
    def validate_role(cls, v: str) -> str:
        if v not in VALID_ROLES:
            raise ValueError(f"Role inválida. Permitidas: {', '.join(VALID_ROLES)}")
        return v


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
