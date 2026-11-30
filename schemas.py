from pydantic import BaseModel, Field, ConfigDict, EmailStr


class EpiCreate(BaseModel):
    nome: str = Field(min_length=3, max_length=100)
    tipo: str = Field(min_length=2, max_length=50)
    quantidade: int = Field(default=0, ge=0)
    quantidade_minima: int = Field(default=5, ge=0)


class Epi(EpiCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)


class UsuarioCreate(BaseModel):
    email: EmailStr
    senha: str = Field(min_length=6, max_length=72)


class UsuarioOut(BaseModel):
    id: int
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str