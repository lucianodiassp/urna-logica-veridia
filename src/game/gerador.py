"""Gerador determinístico de registros fictícios (Verídia, 2042) e embaralhamento próprio."""

from __future__ import annotations

import random
from typing import Sequence, TypeVar

from src.models.registro import (
    STATUS_CONFERIDO,
    STATUS_DIVERGENTE,
    STATUS_PENDENTE,
    Registro,
)

T = TypeVar("T")

ZONAS_VERIDIA: tuple[str, ...] = (
    "VRD-Z01",
    "VRD-Z02",
    "VRD-Z03",
    "VRD-Z04",
    "VRD-Z05",
)

SECOES_VERIDIA: tuple[str, ...] = (
    "SEC-001",
    "SEC-002",
    "SEC-003",
    "SEC-004",
    "SEC-005",
    "SEC-006",
)

OPCOES_VERIDIA: tuple[int, ...] = (101, 102, 103, 104, 105)

_STATUS_GERACAO: tuple[str, ...] = (
    STATUS_PENDENTE,
    STATUS_CONFERIDO,
    STATUS_DIVERGENTE,
)
_PESOS_STATUS: tuple[int, ...] = (70, 20, 10)


def embaralhar_fisher_yates(itens: Sequence[T], seed: int) -> list[T]:
    """Retorna uma nova lista embaralhada via algoritmo de Fisher-Yates com seed fixa.

    Não modifica a sequência original recebida.
    """
    resultado = list(itens)
    rng = random.Random(seed)

    for i in range(len(resultado) - 1, 0, -1):
        j = rng.randint(0, i)
        resultado[i], resultado[j] = resultado[j], resultado[i]

    return resultado


def gerar_registros(
    n: int,
    seed: int = 2042,
    embaralhar: bool = True,
) -> list[Registro]:
    """Gera `n` registros fictícios de Verídia (2042) com `id_registro` único e seed fixa.

    Quando `embaralhar=True`, aplica Fisher-Yates usando a mesma `seed`.
    """
    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
        raise ValueError("n deve ser um inteiro não negativo.")

    if n == 0:
        return []

    rng = random.Random(seed)
    registros: list[Registro] = []

    for indice in range(1, n + 1):
        id_registro = f"VRD-2042-{indice:06d}"
        zona = rng.choice(ZONAS_VERIDIA)
        secao = rng.choice(SECOES_VERIDIA)
        opcao = rng.choice(OPCOES_VERIDIA)

        hora = rng.randint(8, 17)
        minuto = rng.randint(0, 59)
        segundo = rng.randint(0, 59)
        timestamp = f"{hora:02d}:{minuto:02d}:{segundo:02d}"

        status = rng.choices(_STATUS_GERACAO, weights=_PESOS_STATUS, k=1)[0]

        registros.append(
            Registro(
                id_registro=id_registro,
                zona=zona,
                secao=secao,
                opcao=opcao,
                timestamp=timestamp,
                status=status,
            )
        )

    if embaralhar:
        return embaralhar_fisher_yates(registros, seed=seed)

    return registros
