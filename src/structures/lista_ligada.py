"""Implementação própria de Lista Duplamente Ligada utilizando nós encadeados.

Escolha de projeto:
- Adotou-se uma Lista Duplamente Ligada (`ListaDuplamenteLigada`) com ponteiros
  `inicio`, `fim`, `anterior` e `proximo` para garantir inserção e remoção tanto
  no início quanto no fim em O(1), além de simplificar o desacoplamento direto de
  nós intermediários em `remover_valor` e permitir auditoria bidirecional da
  integridade dos encadeamentos.

Restrições atendidas:
- Armazenamento interno 100% baseado em nós duplamente encadeados (`_NoDuplo`).
- Proibido usar `collections.deque`, `queue.Queue` ou simular com `list` nativa.
- Remoções em lista vazia ou índices/valores inexistentes são tratados com segurança.
"""

from __future__ import annotations

from typing import Generic, TypeVar

T = TypeVar("T")


class _NoDuplo(Generic[T]):
    """Nó interno com ponteiros para o elemento anterior e para o próximo."""

    __slots__ = ("valor", "anterior", "proximo")

    def __init__(
        self,
        valor: T,
        anterior: _NoDuplo[T] | None = None,
        proximo: _NoDuplo[T] | None = None,
    ) -> None:
        self.valor: T = valor
        self.anterior: _NoDuplo[T] | None = anterior
        self.proximo: _NoDuplo[T] | None = proximo


class ListaDuplamenteLigada(Generic[T]):
    """Lista Duplamente Ligada própria com inserção/remoção no início e fim em O(1).

    A escolha pela estrutura duplamente ligada (em vez de simplesmente ligada)
    evita percorrer toda a lista ao remover o último elemento — operação crítica
    para o mecanismo de `desfazer()` na trilha de custódia da Fase 2 — mantendo
    `inserir_inicio`, `inserir_fim`, `remover_inicio`, `remover_fim`,
    `consultar_inicio` e `consultar_fim` em tempo constante O(1).
    """

    def __init__(self) -> None:
        self._inicio: _NoDuplo[T] | None = None
        self._fim: _NoDuplo[T] | None = None
        self._tamanho: int = 0

    @property
    def tamanho(self) -> int:
        """Retorna a quantidade de elementos atualmente na lista em O(1)."""
        return self._tamanho

    def is_empty(self) -> bool:
        """Retorna True se a lista estiver vazia, False caso contrário."""
        return self._tamanho == 0

    def consultar_inicio(self) -> T | None:
        """Retorna o valor do primeiro nó em O(1), ou `None` se vazia."""
        if self._inicio is None:
            return None
        return self._inicio.valor

    def consultar_fim(self) -> T | None:
        """Retorna o valor do último nó em O(1), ou `None` se vazia."""
        if self._fim is None:
            return None
        return self._fim.valor

    def inserir_inicio(self, valor: T) -> None:
        """Insere `valor` no início da lista em O(1)."""
        novo_no = _NoDuplo(valor=valor, anterior=None, proximo=self._inicio)
        if self._inicio is None:
            self._inicio = novo_no
            self._fim = novo_no
        else:
            self._inicio.anterior = novo_no
            self._inicio = novo_no
        self._tamanho += 1

    def inserir_fim(self, valor: T) -> None:
        """Insere `valor` no fim da lista em O(1)."""
        novo_no = _NoDuplo(valor=valor, anterior=self._fim, proximo=None)
        if self._fim is None:
            self._inicio = novo_no
            self._fim = novo_no
        else:
            self._fim.proximo = novo_no
            self._fim = novo_no
        self._tamanho += 1

    def inserir_em(self, indice: int, valor: T) -> bool:
        """Insere `valor` na posição `indice` (0 <= indice <= tamanho).

        Retorna True se a inserção foi realizada; retorna False sem alterar a
        lista caso `indice` seja inválido.
        """
        if isinstance(indice, bool) or not isinstance(indice, int):
            return False
        if indice < 0 or indice > self._tamanho:
            return False

        if indice == 0:
            self.inserir_inicio(valor)
            return True

        if indice == self._tamanho:
            self.inserir_fim(valor)
            return True

        atual = self._no_no_indice(indice)
        assert atual is not None and atual.anterior is not None

        novo_no = _NoDuplo(valor=valor, anterior=atual.anterior, proximo=atual)
        atual.anterior.proximo = novo_no
        atual.anterior = novo_no
        self._tamanho += 1
        return True

    def remover_inicio(self) -> T | None:
        """Remove e retorna o primeiro elemento em O(1), ou `None` se vazia."""
        if self._inicio is None:
            return None

        no_removido = self._inicio
        self._inicio = no_removido.proximo
        if self._inicio is None:
            self._fim = None
        else:
            self._inicio.anterior = None

        no_removido.proximo = None
        no_removido.anterior = None
        self._tamanho -= 1
        return no_removido.valor

    def remover_fim(self) -> T | None:
        """Remove e retorna o último elemento em O(1), ou `None` se vazia."""
        if self._fim is None:
            return None

        no_removido = self._fim
        self._fim = no_removido.anterior
        if self._fim is None:
            self._inicio = None
        else:
            self._fim.proximo = None

        no_removido.proximo = None
        no_removido.anterior = None
        self._tamanho -= 1
        return no_removido.valor

    def remover_valor(self, valor: T) -> bool:
        """Remove a primeira ocorrência de `valor` na lista.

        Retorna True se o valor foi encontrado e removido; retorna False sem
        corromper a lista caso o valor não exista ou a lista esteja vazia.
        """
        atual = self._inicio
        while atual is not None:
            if atual.valor == valor:
                if atual.anterior is None:
                    self._inicio = atual.proximo
                else:
                    atual.anterior.proximo = atual.proximo

                if atual.proximo is None:
                    self._fim = atual.anterior
                else:
                    atual.proximo.anterior = atual.anterior

                atual.anterior = None
                atual.proximo = None
                self._tamanho -= 1
                return True
            atual = atual.proximo
        return False

    def buscar(self, valor: T) -> int:
        """Retorna o índice (base 0) da primeira ocorrência de `valor`, ou -1 se ausente."""
        atual = self._inicio
        indice = 0
        while atual is not None:
            if atual.valor == valor:
                return indice
            atual = atual.proximo
            indice += 1
        return -1

    def percorrer(self) -> list[T]:
        """Percorre a lista do início ao fim retornando uma lista de visualização."""
        elementos: list[T] = []
        atual = self._inicio
        while atual is not None:
            elementos.append(atual.valor)
            atual = atual.proximo
        return elementos

    def percorrer_reverso(self) -> list[T]:
        """Percorre a lista do fim ao início utilizando os ponteiros `anterior`."""
        elementos: list[T] = []
        atual = self._fim
        while atual is not None:
            elementos.append(atual.valor)
            atual = atual.anterior
        return elementos

    def _no_no_indice(self, indice: int) -> _NoDuplo[T] | None:
        """Localiza o nó na posição `indice`, percorrendo pela extremidade mais próxima."""
        if indice < 0 or indice >= self._tamanho:
            return None

        if indice <= self._tamanho // 2:
            atual = self._inicio
            for _ in range(indice):
                assert atual is not None
                atual = atual.proximo
            return atual

        atual = self._fim
        for _ in range(self._tamanho - 1 - indice):
            assert atual is not None
            atual = atual.anterior
        return atual

    def __len__(self) -> int:
        return self._tamanho

    def __contains__(self, valor: object) -> bool:
        atual = self._inicio
        while atual is not None:
            if atual.valor == valor:
                return True
            atual = atual.proximo
        return False

    def __repr__(self) -> str:
        return f"ListaDuplamenteLigada({self.percorrer()!r})"
