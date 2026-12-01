"""Modelo de Estado para exploração do espaço de estados em Verídia (2042).

Restrições atendidas:
- Representação imutável de estado contendo `posicao_atual`, `pistas_coletadas`,
  `portas_liberadas`, `energia_restante` e `custo_acumulado`.
- Normalização canônica ordenada das pistas e portas sem utilizar `sorted()` nem
  `.sort()`, mantendo o módulo `models/` estritamente isolado de `algorithms/`.
- Método `chave_estado()` retornando chave única e comparável pronta para
  indexação na Árvore AVL (Sprint 4), diferenciando estados na mesma posição
  sempre que `pistas_coletadas` ou `portas_liberadas` forem diferentes.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

ChaveEstado = tuple[str, tuple[str, ...], tuple[str, ...]]


def _normalizar_tupla_ordenada(itens: Iterable[str]) -> tuple[str, ...]:
    """Remove duplicatas e ordena strings lexicograficamente por inserção própria."""
    if isinstance(itens, str):
        raise ValueError("Esperado um iterável de identificadores, não uma string isolada.")

    ordenados: list[str] = []
    for item in itens:
        if not isinstance(item, str) or not item.strip():
            raise ValueError("Cada identificador de pista/porta deve ser uma string não vazia.")

        duplicado = False
        indice = 0
        total = len(ordenados)
        while indice < total:
            atual = ordenados[indice]
            if atual == item:
                duplicado = True
                break
            if atual > item:
                break
            indice += 1

        if not duplicado:
            ordenados.insert(indice, item)

    return tuple(ordenados)


@dataclass(frozen=True)
class Estado:
    """Representa um estado imutável do agente no Mapa das Seções de Verídia."""

    posicao_atual: str
    pistas_coletadas: tuple[str, ...] = ()
    portas_liberadas: tuple[str, ...] = ()
    energia_restante: int = 0
    custo_acumulado: int = 0

    def __post_init__(self) -> None:
        if not isinstance(self.posicao_atual, str) or not self.posicao_atual.strip():
            raise ValueError("posicao_atual deve ser uma string não vazia.")

        if isinstance(self.energia_restante, bool) or not isinstance(self.energia_restante, int):
            raise ValueError("energia_restante deve ser um inteiro.")
        if self.energia_restante < 0:
            raise ValueError("energia_restante não pode ser negativa.")

        if isinstance(self.custo_acumulado, bool) or not isinstance(self.custo_acumulado, int):
            raise ValueError("custo_acumulado deve ser um inteiro.")
        if self.custo_acumulado < 0:
            raise ValueError("custo_acumulado não pode ser negativo.")

        pistas_norm = _normalizar_tupla_ordenada(self.pistas_coletadas)
        portas_norm = _normalizar_tupla_ordenada(self.portas_liberadas)
        object.__setattr__(self, "pistas_coletadas", pistas_norm)
        object.__setattr__(self, "portas_liberadas", portas_norm)

    def possui_pista(self, pista: str) -> bool:
        """Retorna True se `pista` já foi coletada neste estado."""
        return pista in self.pistas_coletadas

    def porta_esta_liberada(self, porta: str) -> bool:
        """Retorna True se `porta` já está liberada neste estado."""
        return porta in self.portas_liberadas

    def chave_estado(self) -> ChaveEstado:
        """Retorna a chave canônica única e comparável do estado.

        A chave é composta por `(posicao_atual, pistas_coletadas, portas_liberadas)`,
        garantindo comparação total (`<`, `>`, `==`) para uso direto na Árvore AVL
        e diferenciando estados no mesmo vértice quando pistas ou portas diferem.
        """
        return (self.posicao_atual, self.pistas_coletadas, self.portas_liberadas)

    def chave_textual(self) -> str:
        """Retorna uma representação textual legível da chave canônica para logs/UI."""
        pistas = ",".join(self.pistas_coletadas) if self.pistas_coletadas else "-"
        portas = ",".join(self.portas_liberadas) if self.portas_liberadas else "-"
        return f"{self.posicao_atual}|pistas:{pistas}|portas:{portas}"

    def com_transicao(
        self,
        nova_posicao: str,
        custo_energia: int,
        nova_pista: str | None = None,
        nova_porta: str | None = None,
    ) -> Estado:
        """Gera um novo `Estado` aplicando deslocamento, consumo e eventuais desbloqueios."""
        if isinstance(custo_energia, bool) or not isinstance(custo_energia, int) or custo_energia < 0:
            raise ValueError("custo_energia deve ser um inteiro não negativo.")
        if custo_energia > self.energia_restante:
            raise ValueError("Energia insuficiente para executar a transição.")

        pistas = (
            self.pistas_coletadas + (nova_pista,)
            if nova_pista is not None
            else self.pistas_coletadas
        )
        portas = (
            self.portas_liberadas + (nova_porta,)
            if nova_porta is not None
            else self.portas_liberadas
        )
        return Estado(
            posicao_atual=nova_posicao,
            pistas_coletadas=pistas,
            portas_liberadas=portas,
            energia_restante=self.energia_restante - custo_energia,
            custo_acumulado=self.custo_acumulado + custo_energia,
        )
