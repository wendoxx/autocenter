"""Schemas Pydantic: validação de entrada."""
from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.security import cpf_valido, somente_digitos

EMAIL_RE = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


class ClienteIn(BaseModel):
    nome: str = Field(min_length=3, max_length=120)
    cpf: str
    telefone: str = Field(min_length=8, max_length=20)
    email: str = Field(max_length=150, pattern=EMAIL_RE)

    @field_validator("cpf")
    @classmethod
    def _cpf(cls, v):
        d = somente_digitos(v)
        if not cpf_valido(d):
            raise ValueError("CPF inválido.")
        return d


class VeiculoIn(BaseModel):
    cliente_id: int
    placa: str
    marca: str = Field(min_length=2, max_length=60)
    modelo: str = Field(min_length=1, max_length=80)
    ano: int = Field(ge=1950, le=2100)

    @field_validator("placa")
    @classmethod
    def _placa(cls, v):
        p = v.strip().upper().replace("-", "")
        import re
        if not re.fullmatch(r"[A-Z]{3}[0-9][A-Z0-9][0-9]{2}", p):
            raise ValueError("Placa inválida (ex.: ABC1D23).")
        return p


class AgendamentoIn(BaseModel):
    cliente_id: int
    veiculo_id: int
    data_hora: datetime
    servico: str = Field(min_length=3, max_length=150)


class ReagendarIn(BaseModel):
    data_hora: datetime
