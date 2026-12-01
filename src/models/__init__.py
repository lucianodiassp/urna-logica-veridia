"""Modelos de domínio do universo fictício de Verídia (2042)."""

from src.models.estado import ChaveEstado, Estado
from src.models.registro import (
    STATUS_CONFERIDO,
    STATUS_DIVERGENTE,
    STATUS_PENDENTE,
    STATUS_VALIDOS,
    Registro,
)

__all__ = [
    "Registro",
    "STATUS_PENDENTE",
    "STATUS_CONFERIDO",
    "STATUS_DIVERGENTE",
    "STATUS_VALIDOS",
    "Estado",
    "ChaveEstado",
]
