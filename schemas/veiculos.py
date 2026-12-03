from pydantic import BaseModel, Field, field_validator

class Veiculo(BaseModel):
    modelo: str = Field(min_length=2, max_length=50)
    cliente_id: int = Field(gt=0)

    @field_validator('modelo', mode='before')
    @classmethod
    def validar(cls, valor):
        if not isinstance(valor, str):
            raise ValueError('Texto inválido!')

        name = valor.strip().upper()

        if not name:
            raise ValueError('Texto inválido!')

        return name