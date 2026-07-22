from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey
from sqlalchemy.orm import relationship

from database import Base


class Puesto(Base):
    __tablename__ = "puestos"

    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String, nullable=False)
    descripcion = Column(Text, nullable=False)

    candidatos = relationship(
        "Candidato", back_populates="puesto", cascade="all, delete-orphan"
    )


class Candidato(Base):
    __tablename__ = "candidatos"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    puntuacion = Column(Integer, nullable=False)
    cobertura_requisitos = Column(Integer, nullable=False)
    prometedor = Column(Boolean, default=False)

    correo = Column(String, nullable=True)
    telefono = Column(String, nullable=True)
    enlace = Column(String, nullable=True)

    habilidades_detectadas_es = Column(Text, nullable=False)
    habilidades_faltantes_es = Column(Text, nullable=False)
    justificacion_es = Column(Text, nullable=False)

    habilidades_detectadas_en = Column(Text, nullable=False)
    habilidades_faltantes_en = Column(Text, nullable=False)
    justificacion_en = Column(Text, nullable=False)

    puesto_id = Column(Integer, ForeignKey("puestos.id"), nullable=False)
    puesto = relationship("Puesto", back_populates="candidatos")
