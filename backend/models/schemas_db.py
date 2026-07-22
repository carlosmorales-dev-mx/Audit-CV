from pydantic import BaseModel


class PuestoCreate(BaseModel):
    titulo: str
    descripcion: str