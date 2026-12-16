"""Formato de respuesta de los agentes. Ollama genera la salida forzada a estos esquemas."""

from typing import Literal

from pydantic import BaseModel, ConfigDict


class _Estricto(BaseModel):
    model_config = ConfigDict(extra="forbid")


class CriterioEspecificacion(_Estricto):
    criterio: str
    analisis: str
    estado: Literal["cumple", "no_cumple", "sin_evidencia"]
    archivo: str
    cita: str


class RespuestaEspecificacion(_Estricto):
    criterios: list[CriterioEspecificacion]


class RespuestaAlcance(_Estricto):
    fuera_de_alcance: list[str]


class CriterioPrueba(_Estricto):
    criterio: str
    prueba: str
    analisis: str
    cubre: bool


class RespuestaPruebas(_Estricto):
    criterios: list[CriterioPrueba]


class HallazgoEstandar(_Estricto):
    estandar: str
    analisis: str
    archivo: str
    cita: str


class RespuestaEstandares(_Estricto):
    hallazgos: list[HallazgoEstandar]


ESQUEMAS = {
    "especificacion": RespuestaEspecificacion,
    "alcance": RespuestaAlcance,
    "pruebas": RespuestaPruebas,
    "estandares": RespuestaEstandares,
}
