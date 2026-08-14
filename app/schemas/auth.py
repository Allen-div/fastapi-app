from pydantic import Field


class LoginRequest:
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6)