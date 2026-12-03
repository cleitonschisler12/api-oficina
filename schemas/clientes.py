from pydantic import BaseModel, Field, field_validator

class Cliente(BaseModel):
    nome: str = Field(min_length=3, max_length=50)

    @field_validator('nome', mode='before')
    @classmethod
    def validar_nome(cls, valor):
        if not isinstance(valor, str):
            raise ValueError('O nome deve ser um texto!')

        name = valor.strip().upper()

        if not name:
            raise ValueError('Nome inválido!')

        return name

class ClienteAtualizacao(BaseModel):
    nome: str | None = Field(default=None, min_length=3, max_length=50)
    cidade: str | None = None

    @field_validator('nome', mode='before')
    @classmethod
    def validar_nomme(cls, valor):
        if valor is None:
            return valor
        
        if not isinstance(valor, str):
            raise ValueError('Digite um nome válido!')
        
        name = valor.strip().upper()

        if not name:
            raise ValueError('Nome inválido1')

        return name