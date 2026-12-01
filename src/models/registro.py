"""Modelo de dados para registros fictícios de votação de Verídia (2042)."""

from __future__ import annotations

from dataclasses import dataclass
import re

STATUS_PENDENTE = "PENDENTE"
STATUS_CONFERIDO = "CONFERIDO"
STATUS_DIVERGENTE = "DIVERGENTE"
STATUS_VALIDOS = (STATUS_PENDENTE, STATUS_CONFERIDO, STATUS_DIVERGENTE)

_TIMESTAMP_PATTERN = re.compile(r"^(?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d$")


@dataclass
class Registro:
    """Representa um registro fictício de apuração da eleição de Verídia (2042)."""

    id_registro: str
    zona: str
    secao: str
    opcao: int
    timestamp: str
    status: str = STATUS_PENDENTE

    def __post_init__(self) -> None:
        if not isinstance(self.id_registro, str) or not self.id_registro.strip():
            raise ValueError("id_registro não pode ser vazio.")

        if not isinstance(self.zona, str) or not self.zona.strip():
            raise ValueError("zona não pode ser vazia.")

        if not isinstance(self.secao, str) or not self.secao.strip():
            raise ValueError("secao não pode ser vazia.")

        if isinstance(self.opcao, bool) or not isinstance(self.opcao, int):
            raise ValueError("opcao deve ser um inteiro.")

        if not isinstance(self.timestamp, str) or not _TIMESTAMP_PATTERN.match(self.timestamp):
            raise ValueError(
                "timestamp deve estar no formato válido HH:MM:SS (00:00:00 a 23:59:59)."
            )

        if self.status not in STATUS_VALIDOS:
            raise ValueError(
                f"status inválido: {self.status!r}. Valores permitidos: {', '.join(STATUS_VALIDOS)}."
            )

    def chave_composta(self) -> tuple[str, str, str]:
        """Retorna a chave composta padrão de ordenação: (zona, secao, timestamp)."""
        return (self.zona, self.secao, self.timestamp)
