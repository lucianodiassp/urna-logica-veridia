"""Implementação própria de Fila (FIFO) utilizando nós encadeados com ponteiros `inicio` e `fim`.

Restrições atendidas:
- Armazenamento interno 100% baseado em nós encadeados (`_NoFila`) com ponteiros
  explícitos `_inicio` e `_fim`.
- Proibido usar `collections.deque`, `queue.Queue` ou simular a fila com `list`.
- Operações `enqueue`, `dequeue`, `front`, `peek`, `is_empty` e `tamanho` em O(1).
- `dequeue`, `front` e `peek` em fila vazia retornam `None` com segurança.
"""

from __future__ import annotations

from typing import Generic, TypeVar

T = TypeVar("T")


class _NoFila(Generic[T]):
    """Nó interno de encadeamento simples da Fila."""

    __slots__ = ("valor", "proximo")

    def __init__(self, valor: T, proximo: _NoFila[T] | None = None) -> None:
        self.valor: T = valor
        self.proximo: _NoFila[T] | None = proximo


class Fila(Generic[T]):
    """Estrutura de dados Fila (FIFO — First In, First Out) com ponteiros `inicio` e `fim`."""

    def __init__(self) -> None:
        self._inicio: _NoFila[T] | None = None
        self._fim: _NoFila[T] | None = None
        self._tamanho: int = 0

    @property
    def tamanho(self) -> int:
        """Retorna a quantidade de elementos atualmente na fila em O(1)."""
        return self._tamanho

    def is_empty(self) -> bool:
        """Retorna True se a fila estiver vazia, False caso contrário."""
        return self._tamanho == 0

    def enqueue(self, valor: T) -> None:
        """Insere `valor` no fim da fila em O(1)."""
        novo_no = _NoFila(valor=valor)
        if self._fim is None:
            self._inicio = novo_no
            self._fim = novo_no
        else:
            self._fim.proximo = novo_no
            self._fim = novo_no
        self._tamanho += 1

    def dequeue(self) -> T | None:
        """Remove e retorna o elemento do início da fila em O(1).

        Retorna `None` com segurança caso a fila esteja vazia.
        """
        if self._inicio is None:
            return None

        no_removido = self._inicio
        self._inicio = no_removido.proximo
        no_removido.proximo = None
        if self._inicio is None:
            self._fim = None
        self._tamanho -= 1
        return no_removido.valor

    def front(self) -> T | None:
        """Consulta o elemento no início da fila sem removê-lo em O(1).

        Retorna `None` com segurança caso a fila esteja vazia.
        """
        if self._inicio is None:
            return None
        return self._inicio.valor

    def peek(self) -> T | None:
        """Alias de `front()`: consulta o primeiro elemento sem removê-lo em O(1)."""
        return self.front()

    def listar(self) -> list[T]:
        """Retorna os elementos da fila do início ao fim apenas para visualização."""
        elementos: list[T] = []
        atual = self._inicio
        while atual is not None:
            elementos.append(atual.valor)
            atual = atual.proximo
        return elementos

    def __len__(self) -> int:
        return self._tamanho

    def __repr__(self) -> str:
        return f"Fila(inicio->fim={self.listar()!r})"
