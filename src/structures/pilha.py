"""Implementação própria de Pilha (LIFO) utilizando nós encadeados.

Restrições atendidas:
- Armazenamento interno 100% baseado em nós encadeados (`_NoPilha`).
- Proibido usar `collections.deque`, `queue.Queue` ou simular a pilha com `list`.
- Operações `push`, `pop`, `peek`, `is_empty` e `tamanho` em O(1).
- `pop` e `peek` em pilha vazia retornam `None` com segurança, sem lançar exceções
  nem corromper o estado interno.
"""

from __future__ import annotations

from typing import Generic, TypeVar

T = TypeVar("T")


class _NoPilha(Generic[T]):
    """Nó interno de encadeamento simples da Pilha."""

    __slots__ = ("valor", "proximo")

    def __init__(self, valor: T, proximo: _NoPilha[T] | None = None) -> None:
        self.valor: T = valor
        self.proximo: _NoPilha[T] | None = proximo


class Pilha(Generic[T]):
    """Estrutura de dados Pilha (LIFO — Last In, First Out) com nós encadeados."""

    def __init__(self) -> None:
        self._topo: _NoPilha[T] | None = None
        self._tamanho: int = 0

    @property
    def tamanho(self) -> int:
        """Retorna a quantidade de elementos atualmente na pilha em O(1)."""
        return self._tamanho

    def is_empty(self) -> bool:
        """Retorna True se a pilha estiver vazia, False caso contrário."""
        return self._tamanho == 0

    def push(self, valor: T) -> None:
        """Empilha `valor` no topo da pilha em O(1)."""
        novo_no = _NoPilha(valor=valor, proximo=self._topo)
        self._topo = novo_no
        self._tamanho += 1

    def pop(self) -> T | None:
        """Remove e retorna o elemento do topo da pilha em O(1).

        Retorna `None` com segurança caso a pilha esteja vazia.
        """
        if self._topo is None:
            return None

        no_removido = self._topo
        self._topo = no_removido.proximo
        no_removido.proximo = None
        self._tamanho -= 1
        return no_removido.valor

    def peek(self) -> T | None:
        """Consulta o elemento do topo sem removê-lo em O(1).

        Retorna `None` com segurança caso a pilha esteja vazia.
        """
        if self._topo is None:
            return None
        return self._topo.valor

    def listar(self) -> list[T]:
        """Retorna os elementos da pilha do topo para a base apenas para visualização."""
        elementos: list[T] = []
        atual = self._topo
        while atual is not None:
            elementos.append(atual.valor)
            atual = atual.proximo
        return elementos

    def __len__(self) -> int:
        return self._tamanho

    def __repr__(self) -> str:
        return f"Pilha(topo->base={self.listar()!r})"
