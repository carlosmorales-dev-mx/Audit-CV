import json
import os
import tempfile

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

import db_models
from core.analyzer import analizar_cv
from core.contacto import extraer_contacto
from core.pdf_reader import extraer_texto_cv
from database import get_db
from models.schemas_db import PuestoCreate

router = APIRouter()


def candidato_a_dict(c: db_models.Candidato) -> dict:
    return {
        "id": c.id,
        "nombre": c.nombre,
        "puntuacion": c.puntuacion,
        "cobertura": c.cobertura_requisitos,
        "prometedor": c.prometedor,
        "puesto_id": c.puesto_id,
        "correo": c.correo or "",
        "telefono": c.telefono or "",
        "enlace": c.enlace or "",
        "habilidades_detectadas": {
            "es": json.loads(c.habilidades_detectadas_es),
            "en": json.loads(c.habilidades_detectadas_en),
        },
        "habilidades_faltantes": {
            "es": json.loads(c.habilidades_faltantes_es),
            "en": json.loads(c.habilidades_faltantes_en),
        },
        "justificacion": {
            "es": c.justificacion_es,
            "en": c.justificacion_en,
        },
    }


def puesto_a_dict(p: db_models.Puesto) -> dict:
    return {
        "id": p.id,
        "titulo": p.titulo,
        "descripcion": p.descripcion,
        "candidatos": [candidato_a_dict(c) for c in p.candidatos],
    }


@router.get("/puestos")
def listar_puestos(db: Session = Depends(get_db)):
    puestos = db.query(db_models.Puesto).all()
    return [puesto_a_dict(p) for p in puestos]


@router.post("/puestos", status_code=201)
def crear_puesto(datos: PuestoCreate, db: Session = Depends(get_db)):
    nuevo = db_models.Puesto(titulo=datos.titulo, descripcion=datos.descripcion)
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return puesto_a_dict(nuevo)


@router.put("/puestos/{puesto_id}")
def actualizar_puesto(puesto_id: int, datos: PuestoCreate, db: Session = Depends(get_db)):
    puesto = db.query(db_models.Puesto).filter(db_models.Puesto.id == puesto_id).first()
    if not puesto:
        raise HTTPException(status_code=404, detail="Puesto no encontrado")
    puesto.titulo = datos.titulo
    puesto.descripcion = datos.descripcion
    db.commit()
    db.refresh(puesto)
    return puesto_a_dict(puesto)


@router.delete("/puestos/{puesto_id}", status_code=204)
def eliminar_puesto(puesto_id: int, db: Session = Depends(get_db)):
    puesto = db.query(db_models.Puesto).filter(db_models.Puesto.id == puesto_id).first()
    if not puesto:
        raise HTTPException(status_code=404, detail="Puesto no encontrado")
    db.delete(puesto)
    db.commit()


@router.post("/puestos/{puesto_id}/analizar-cv", status_code=201)
async def analizar_cv_endpoint(
    puesto_id: int, cv: UploadFile = File(...), db: Session = Depends(get_db)
):
    puesto = db.query(db_models.Puesto).filter(db_models.Puesto.id == puesto_id).first()
    if not puesto:
        raise HTTPException(status_code=404, detail="Puesto no encontrado")

    if cv.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="El archivo debe ser un PDF")

    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        contenido = await cv.read()
        tmp.write(contenido)
        ruta_temporal = tmp.name

    try:
        texto_cv = extraer_texto_cv(ruta_temporal)
        resultado = analizar_cv(texto_cv, puesto.descripcion)
        contacto = extraer_contacto(texto_cv)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        os.remove(ruta_temporal)

    reporte_es = resultado["es"]
    reporte_en = resultado["en"]

    nombre_extraido = reporte_es.nombre_candidato.strip()
    nombre_final = nombre_extraido if nombre_extraido else cv.filename.replace(".pdf", "")

    nuevo_candidato = db_models.Candidato(
        nombre=nombre_final,
        puntuacion=reporte_es.puntuacion,
        cobertura_requisitos=reporte_es.cobertura_requisitos,
        prometedor=False,
        puesto_id=puesto.id,
        correo=contacto["correo"],
        telefono=contacto["telefono"],
        enlace=contacto["enlace"],
        habilidades_detectadas_es=json.dumps(reporte_es.habilidades_detectadas),
        habilidades_faltantes_es=json.dumps(reporte_es.habilidades_faltantes),
        justificacion_es=reporte_es.justificacion,
        habilidades_detectadas_en=json.dumps(reporte_en.habilidades_detectadas),
        habilidades_faltantes_en=json.dumps(reporte_en.habilidades_faltantes),
        justificacion_en=reporte_en.justificacion,
    )
    db.add(nuevo_candidato)
    db.commit()
    db.refresh(nuevo_candidato)
    return candidato_a_dict(nuevo_candidato)


@router.delete("/candidatos/{candidato_id}", status_code=204)
def eliminar_candidato(candidato_id: int, db: Session = Depends(get_db)):
    candidato = db.query(db_models.Candidato).filter(db_models.Candidato.id == candidato_id).first()
    if not candidato:
        raise HTTPException(status_code=404, detail="Candidato no encontrado")
    db.delete(candidato)
    db.commit()


@router.patch("/candidatos/{candidato_id}/prometedor")
def alternar_prometedor(candidato_id: int, db: Session = Depends(get_db)):
    candidato = db.query(db_models.Candidato).filter(db_models.Candidato.id == candidato_id).first()
    if not candidato:
        raise HTTPException(status_code=404, detail="Candidato no encontrado")
    candidato.prometedor = not candidato.prometedor
    db.commit()
    db.refresh(candidato)
    return candidato_a_dict(candidato)
