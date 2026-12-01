"""Implementação própria dos algoritmos Bubble Sort, Merge Sort e Quick Sort.

Restrições atendidas:
- Proibido usar `sorted()` ou `.sort()`.
- Suporte a função `key` arbitrária (chave simples ou composta).
- Instrumentação completa de métricas (tempo em ms, comparações e movimentações).
"""

from __future__ import annotations

from dataclasses import dataclass
import time
from typing import Any, Callable, Generic, Sequence, TypeVar

T = TypeVar("T")
KeyFn = Callable[[T], Any]


@dataclass
class ResultadoOrdenacao(Generic[T]):
    """Resultado instrumentado de um algoritmo de ordenação."""

    algoritmo: str
    dados_ordenados: list[T]
    tempo_ms: float
    comparacoes: int
    movimentacoes: int

    def to_dict(self) -> dict[str, Any]:
        """Converte o resultado em dicionário para relatórios ou visualizações."""
        return {
            "algoritmo": self.algoritmo,
            "dados_ordenados": self.dados_ordenados,
            "tempo_ms": self.tempo_ms,
            "comparacoes": self.comparacoes,
            "movimentacoes": self.movimentacoes,
        }


def _identidade(item: T) -> T:
    return item


def bubble_sort(
    itens: Sequence[T],
    key: KeyFn[T] | None = None,
) -> ResultadoOrdenacao[T]:
    """Ordena uma sequência utilizando Bubble Sort estável com parada antecipada.

    Não modifica a sequência original.
    """
    inicio = time.perf_counter()
    chave_fn: Callable[[T], Any] = key if key is not None else _identidade
    pares: list[tuple[Any, T]] = [(chave_fn(item), item) for item in itens]

    n = len(pares)
    comparacoes = 0
    movimentacoes = 0

    for i in range(n):
        houve_troca = False
        limite = n - 1 - i
        for j in range(limite):
            comparacoes += 1
            if pares[j][0] > pares[j + 1][0]:
                pares[j], pares[j + 1] = pares[j + 1], pares[j]
                movimentacoes += 1
                houve_troca = True
        if not houve_troca:
            break

    dados_ordenados = [item for _, item in pares]
    tempo_ms = (time.perf_counter() - inicio) * 1000.0

    return ResultadoOrdenacao(
        algoritmo="bubble_sort",
        dados_ordenados=dados_ordenados,
        tempo_ms=tempo_ms,
        comparacoes=comparacoes,
        movimentacoes=movimentacoes,
    )


def merge_sort(
    itens: Sequence[T],
    key: KeyFn[T] | None = None,
) -> ResultadoOrdenacao[T]:
    """Ordena uma sequência utilizando Merge Sort estável (divisão e conquista).

    Não modifica a sequência original.
    """
    inicio = time.perf_counter()
    chave_fn: Callable[[T], Any] = key if key is not None else _identidade
    pares: list[tuple[Any, T]] = [(chave_fn(item), item) for item in itens]

    comparacoes = 0
    movimentacoes = 0

    def _intercalar(
        esquerda: list[tuple[Any, T]],
        direita: list[tuple[Any, T]],
    ) -> list[tuple[Any, T]]:
        nonlocal comparacoes, movimentacoes
        intercalada: list[tuple[Any, T]] = []
        i = 0
        j = 0
        tam_esq = len(esquerda)
        tam_dir = len(direita)

        while i < tam_esq and j < tam_dir:
            comparacoes += 1
            if esquerda[i][0] <= direita[j][0]:
                intercalada.append(esquerda[i])
                i += 1
            else:
                intercalada.append(direita[j])
                j += 1
            movimentacoes += 1

        while i < tam_esq:
            intercalada.append(esquerda[i])
            i += 1
            movimentacoes += 1

        while j < tam_dir:
            intercalada.append(direita[j])
            j += 1
            movimentacoes += 1

        return intercalada

    def _ordenar(sublista: list[tuple[Any, T]]) -> list[tuple[Any, T]]:
        if len(sublista) <= 1:
            return sublista
        meio = len(sublista) // 2
        esquerda = _ordenar(sublista[:meio])
        direita = _ordenar(sublista[meio:])
        return _intercalar(esquerda, direita)

    pares_ordenados = _ordenar(pares)
    dados_ordenados = [item for _, item in pares_ordenados]
    tempo_ms = (time.perf_counter() - inicio) * 1000.0

    return ResultadoOrdenacao(
        algoritmo="merge_sort",
        dados_ordenados=dados_ordenados,
        tempo_ms=tempo_ms,
        comparacoes=comparacoes,
        movimentacoes=movimentacoes,
    )


def quick_sort(
    itens: Sequence[T],
    key: KeyFn[T] | None = None,
) -> ResultadoOrdenacao[T]:
    """Ordena uma sequência utilizando Quick Sort estável com particionamento em 3 vias.

    O pivô central evita degeneração em listas já ordenadas ou inversas, e o
    particionamento em 3 vias (menores, iguais, maiores) preserva a estabilidade
    em chaves repetidas. Não modifica a sequência original.
    """
    inicio = time.perf_counter()
    chave_fn: Callable[[T], Any] = key if key is not None else _identidade
    pares: list[tuple[Any, T]] = [(chave_fn(item), item) for item in itens]

    comparacoes = 0
    movimentacoes = 0

    def _ordenar(sublista: list[tuple[Any, T]]) -> list[tuple[Any, T]]:
        nonlocal comparacoes, movimentacoes
        if len(sublista) <= 1:
            return sublista

        chave_pivo = sublista[len(sublista) // 2][0]
        menores: list[tuple[Any, T]] = []
        iguais: list[tuple[Any, T]] = []
        maiores: list[tuple[Any, T]] = []

        for par in sublista:
            comparacoes += 1
            if par[0] < chave_pivo:
                menores.append(par)
                movimentacoes += 1
            else:
                comparacoes += 1
                if par[0] > chave_pivo:
                    maiores.append(par)
                    movimentacoes += 1
                else:
                    iguais.append(par)
                    movimentacoes += 1

        return _ordenar(menores) + iguais + _ordenar(maiores)

    pares_ordenados = _ordenar(pares)
    dados_ordenados = [item for _, item in pares_ordenados]
    tempo_ms = (time.perf_counter() - inicio) * 1000.0

    return ResultadoOrdenacao(
        algoritmo="quick_sort",
        dados_ordenados=dados_ordenados,
        tempo_ms=tempo_ms,
        comparacoes=comparacoes,
        movimentacoes=movimentacoes,
    )
