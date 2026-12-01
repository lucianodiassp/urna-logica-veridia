"""Implementação própria de Árvore AVL (Verídia, 2042).

Restrições atendidas:
- Implementação 100% própria utilizando nós encadeados (`NoAVL`), sem uso de
  bibliotecas prontas de árvores nem substituição por `set`/`dict` nativos.
- Suporte completo às 4 rotações de balanceamento:
  * LL — Rotação simples à direita (`rotacao_simples_direita`)
  * RR — Rotação simples à esquerda (`rotacao_simples_esquerda`)
  * LR — Rotação dupla à direita (`rotacao_dupla_direita`)
  * RL — Rotação dupla à esquerda (`rotacao_dupla_esquerda`)
- Instrumentação nativa de métricas: `total_nos`, `total_rotacoes`, contagem
  por tipo (`LL`, `RR`, `LR`, `RL`), histórico estruturado de rotações e
  renderização ASCII exibindo `chave`, `altura` e `fator_balanceamento` (FB).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Generic, TypeVar

K = TypeVar("K")
V = TypeVar("V")


@dataclass(frozen=True)
class RegistroRotacao:
    """Registro estruturado de uma operação de rotação executada na Árvore AVL."""

    tipo: str
    chave_pivo: Any
    nova_raiz_subarvore: Any
    fator_balanceamento_antes: int
    descricao: str
    subarvore_antes_ascii: str | None = None
    subarvore_depois_ascii: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Serializa o registro de rotação para relatórios e interface."""
        return {
            "tipo": self.tipo,
            "chave_pivo": self.chave_pivo,
            "nova_raiz_subarvore": self.nova_raiz_subarvore,
            "fator_balanceamento_antes": self.fator_balanceamento_antes,
            "descricao": self.descricao,
            "subarvore_antes_ascii": self.subarvore_antes_ascii,
            "subarvore_depois_ascii": self.subarvore_depois_ascii,
        }


class NoAVL(Generic[K, V]):
    """Nó de uma Árvore Binária de Busca Balanceada (AVL)."""

    __slots__ = ("chave", "valor", "esquerda", "direita", "altura")

    def __init__(
        self,
        chave: K,
        valor: V | None = None,
        esquerda: NoAVL[K, V] | None = None,
        direita: NoAVL[K, V] | None = None,
        altura: int = 1,
    ) -> None:
        self.chave: K = chave
        self.valor: V | None = valor
        self.esquerda: NoAVL[K, V] | None = esquerda
        self.direita: NoAVL[K, V] | None = direita
        self.altura: int = altura

    def __repr__(self) -> str:
        return f"NoAVL(chave={self.chave!r}, valor={self.valor!r}, altura={self.altura})"


class ArvoreAVL(Generic[K, V]):
    """Árvore AVL própria para indexação balanceada em tempo O(log n).

    Convenções adotadas:
    - Árvore vazia possui altura `0`; nó folha possui altura `1`.
    - Fator de balanceamento: `FB(no) = altura(no.esquerda) - altura(no.direita)`.
    - Invariante AVL mantida após toda inserção: `-1 <= FB(no) <= 1` para todo nó.
    """

    def __init__(self, registrar_snapshots_rotacao: bool = False) -> None:
        self._raiz: NoAVL[K, V] | None = None
        self._total_nos: int = 0
        self._total_rotacoes: int = 0
        self._rotacoes_ll: int = 0
        self._rotacoes_rr: int = 0
        self._rotacoes_lr: int = 0
        self._rotacoes_rl: int = 0
        self._historico_rotacoes: list[RegistroRotacao] = []
        self._registrar_snapshots_rotacao: bool = bool(registrar_snapshots_rotacao)

    @property
    def raiz(self) -> NoAVL[K, V] | None:
        """Retorna o nó raiz da árvore (ou None se vazia)."""
        return self._raiz

    @property
    def total_nos(self) -> int:
        """Retorna o número total de nós armazenados na árvore."""
        return self._total_nos

    @property
    def tamanho(self) -> int:
        """Alias compatível com `ControladorVisitados` para o total de nós."""
        return self._total_nos

    @property
    def total_rotacoes(self) -> int:
        """Retorna o total acumulado de rotações realizadas (LL + RR + LR + RL)."""
        return self._total_rotacoes

    @property
    def rotacoes_por_tipo(self) -> dict[str, int]:
        """Retorna uma cópia da contagem de rotações agrupadas por tipo."""
        return {
            "LL": self._rotacoes_ll,
            "RR": self._rotacoes_rr,
            "LR": self._rotacoes_lr,
            "RL": self._rotacoes_rl,
        }

    @property
    def historico_rotacoes(self) -> list[RegistroRotacao]:
        """Retorna cópia do histórico ordenado de rotações realizadas."""
        return list(self._historico_rotacoes)

    def is_empty(self) -> bool:
        """Retorna True se a árvore estiver vazia."""
        return self._raiz is None

    def __len__(self) -> int:
        return self._total_nos

    def __contains__(self, chave: object) -> bool:
        try:
            return self.contem(chave)  # type: ignore[arg-type]
        except TypeError:
            return False

    @staticmethod
    def _altura_no(no: NoAVL[K, V] | None) -> int:
        """Retorna a altura de um nó (0 quando `no` é None)."""
        return no.altura if no is not None else 0

    def _atualizar_altura(self, no: NoAVL[K, V]) -> None:
        """Recalcula a altura de `no` a partir das alturas de seus filhos."""
        alt_esq = self._altura_no(no.esquerda)
        alt_dir = self._altura_no(no.direita)
        no.altura = 1 + (alt_esq if alt_esq >= alt_dir else alt_dir)

    def altura(self) -> int:
        """Retorna a altura atual da árvore (0 se vazia, 1 se possuir apenas a raiz)."""
        return self._altura_no(self._raiz)

    def fator_balanceamento(self, no: NoAVL[K, V] | None) -> int:
        """Calcula o fator de balanceamento `altura(esquerda) - altura(direita)`."""
        if no is None:
            return 0
        return self._altura_no(no.esquerda) - self._altura_no(no.direita)

    # -----------------------------------------------------------------------
    # Operações de Busca e Percurso
    # -----------------------------------------------------------------------

    def buscar(self, chave: K) -> NoAVL[K, V] | None:
        """Busca iterativamente `chave` na árvore e retorna o `NoAVL` ou `None`."""
        atual = self._raiz
        while atual is not None:
            if chave == atual.chave:
                return atual
            if chave < atual.chave:  # type: ignore[operator]
                atual = atual.esquerda
            else:
                atual = atual.direita
        return None

    def contem(self, chave: K) -> bool:
        """Retorna True se `chave` existir na árvore, False caso contrário."""
        return self.buscar(chave) is not None

    def em_ordem(self) -> list[tuple[K, V | None]]:
        """Retorna o percurso em ordem (esquerda, raiz, direita) como `(chave, valor)`."""
        resultado: list[tuple[K, V | None]] = []

        def _percorrer(no: NoAVL[K, V] | None) -> None:
            if no is None:
                return
            _percorrer(no.esquerda)
            resultado.append((no.chave, no.valor))
            _percorrer(no.direita)

        _percorrer(self._raiz)
        return resultado

    def chaves_em_ordem(self) -> list[K]:
        """Retorna apenas as chaves da árvore em ordem crescente."""
        return [chave for chave, _ in self.em_ordem()]

    def nos_em_ordem(self) -> list[NoAVL[K, V]]:
        """Retorna os objetos `NoAVL` em ordem crescente de chave."""
        nos: list[NoAVL[K, V]] = []

        def _percorrer(no: NoAVL[K, V] | None) -> None:
            if no is None:
                return
            _percorrer(no.esquerda)
            nos.append(no)
            _percorrer(no.direita)

        _percorrer(self._raiz)
        return nos

    # -----------------------------------------------------------------------
    # Rotações de Balanceamento (LL, RR, LR, RL)
    # -----------------------------------------------------------------------

    def _rotacionar_direita_primitiva(self, pivo: NoAVL[K, V]) -> NoAVL[K, V]:
        """Executa o rearranjo de ponteiros de uma rotação à direita sobre `pivo`."""
        nova_raiz = pivo.esquerda
        if nova_raiz is None:
            raise ValueError("Rotação à direita inválida: filho esquerdo inexistente.")
        subarvore_transferida = nova_raiz.direita

        nova_raiz.direita = pivo
        pivo.esquerda = subarvore_transferida

        self._atualizar_altura(pivo)
        self._atualizar_altura(nova_raiz)
        return nova_raiz

    def _rotacionar_esquerda_primitiva(self, pivo: NoAVL[K, V]) -> NoAVL[K, V]:
        """Executa o rearranjo de ponteiros de uma rotação à esquerda sobre `pivo`."""
        nova_raiz = pivo.direita
        if nova_raiz is None:
            raise ValueError("Rotação à esquerda inválida: filho direito inexistente.")
        subarvore_transferida = nova_raiz.esquerda

        nova_raiz.esquerda = pivo
        pivo.direita = subarvore_transferida

        self._atualizar_altura(pivo)
        self._atualizar_altura(nova_raiz)
        return nova_raiz

    def _registrar_rotacao(
        self,
        tipo: str,
        chave_pivo: K,
        nova_raiz: NoAVL[K, V],
        fb_antes: int,
        snapshot_antes: str | None,
    ) -> None:
        """Atualiza contadores e histórico estruturado da rotação executada."""
        self._total_rotacoes += 1
        if tipo == "LL":
            self._rotacoes_ll += 1
            nome_rotacao = "Rotação simples à direita (LL)"
        elif tipo == "RR":
            self._rotacoes_rr += 1
            nome_rotacao = "Rotação simples à esquerda (RR)"
        elif tipo == "LR":
            self._rotacoes_lr += 1
            nome_rotacao = "Rotação dupla à direita (LR)"
        elif tipo == "RL":
            self._rotacoes_rl += 1
            nome_rotacao = "Rotação dupla à esquerda (RL)"
        else:
            raise ValueError(f"Tipo de rotação desconhecido: {tipo!r}")

        snapshot_depois = (
            self._renderizar_no_ascii(nova_raiz)
            if self._registrar_snapshots_rotacao
            else None
        )
        descricao = (
            f"{nome_rotacao} no pivô {chave_pivo!r} (FB={fb_antes}) -> "
            f"nova raiz da subárvore: {nova_raiz.chave!r}."
        )
        self._historico_rotacoes.append(
            RegistroRotacao(
                tipo=tipo,
                chave_pivo=chave_pivo,
                nova_raiz_subarvore=nova_raiz.chave,
                fator_balanceamento_antes=fb_antes,
                descricao=descricao,
                subarvore_antes_ascii=snapshot_antes,
                subarvore_depois_ascii=snapshot_depois,
            )
        )

    def rotacao_simples_direita(self, pivo: NoAVL[K, V]) -> NoAVL[K, V]:
        """Caso LL: executa rotação simples à direita sobre `pivo`."""
        fb_antes = self.fator_balanceamento(pivo)
        chave_pivo = pivo.chave
        snapshot_antes = (
            self._renderizar_no_ascii(pivo) if self._registrar_snapshots_rotacao else None
        )
        nova_raiz = self._rotacionar_direita_primitiva(pivo)
        self._registrar_rotacao("LL", chave_pivo, nova_raiz, fb_antes, snapshot_antes)
        return nova_raiz

    def rotacao_simples_esquerda(self, pivo: NoAVL[K, V]) -> NoAVL[K, V]:
        """Caso RR: executa rotação simples à esquerda sobre `pivo`."""
        fb_antes = self.fator_balanceamento(pivo)
        chave_pivo = pivo.chave
        snapshot_antes = (
            self._renderizar_no_ascii(pivo) if self._registrar_snapshots_rotacao else None
        )
        nova_raiz = self._rotacionar_esquerda_primitiva(pivo)
        self._registrar_rotacao("RR", chave_pivo, nova_raiz, fb_antes, snapshot_antes)
        return nova_raiz

    def rotacao_dupla_direita(self, pivo: NoAVL[K, V]) -> NoAVL[K, V]:
        """Caso LR: rotação à esquerda no filho esquerdo seguida de rotação à direita em `pivo`."""
        if pivo.esquerda is None:
            raise ValueError("Rotação dupla à direita (LR) inválida: filho esquerdo inexistente.")
        fb_antes = self.fator_balanceamento(pivo)
        chave_pivo = pivo.chave
        snapshot_antes = (
            self._renderizar_no_ascii(pivo) if self._registrar_snapshots_rotacao else None
        )
        pivo.esquerda = self._rotacionar_esquerda_primitiva(pivo.esquerda)
        nova_raiz = self._rotacionar_direita_primitiva(pivo)
        self._registrar_rotacao("LR", chave_pivo, nova_raiz, fb_antes, snapshot_antes)
        return nova_raiz

    def rotacao_dupla_esquerda(self, pivo: NoAVL[K, V]) -> NoAVL[K, V]:
        """Caso RL: rotação à direita no filho direito seguida de rotação à esquerda em `pivo`."""
        if pivo.direita is None:
            raise ValueError("Rotação dupla à esquerda (RL) inválida: filho direito inexistente.")
        fb_antes = self.fator_balanceamento(pivo)
        chave_pivo = pivo.chave
        snapshot_antes = (
            self._renderizar_no_ascii(pivo) if self._registrar_snapshots_rotacao else None
        )
        pivo.direita = self._rotacionar_direita_primitiva(pivo.direita)
        nova_raiz = self._rotacionar_esquerda_primitiva(pivo)
        self._registrar_rotacao("RL", chave_pivo, nova_raiz, fb_antes, snapshot_antes)
        return nova_raiz

    def _balancear(self, no: NoAVL[K, V]) -> NoAVL[K, V]:
        """Atualiza a altura de `no` e aplica a rotação necessária se |FB| > 1."""
        self._atualizar_altura(no)
        fb = self.fator_balanceamento(no)

        # Desbalanceamento à esquerda (FB > 1): casos LL ou LR
        if fb > 1:
            if self.fator_balanceamento(no.esquerda) >= 0:
                return self.rotacao_simples_direita(no)
            return self.rotacao_dupla_direita(no)

        # Desbalanceamento à direita (FB < -1): casos RR ou RL
        if fb < -1:
            if self.fator_balanceamento(no.direita) <= 0:
                return self.rotacao_simples_esquerda(no)
            return self.rotacao_dupla_esquerda(no)

        return no

    # -----------------------------------------------------------------------
    # Inserção com Rejeição de Duplicatas e Rebalanceamento
    # -----------------------------------------------------------------------

    def inserir(self, chave: K, valor: V | None = None) -> bool:
        """Insere `(chave, valor)` mantendo a propriedade AVL.

        Retorna `True` se a chave era nova e foi inserida; retorna `False` sem
        duplicar nem modificar a árvore caso `chave` já exista.
        """

        def _inserir_recursivo(
            no: NoAVL[K, V] | None,
        ) -> tuple[NoAVL[K, V], bool]:
            if no is None:
                return NoAVL(chave=chave, valor=valor, altura=1), True

            if chave == no.chave:
                return no, False

            if chave < no.chave:  # type: ignore[operator]
                novo_esq, inseriu = _inserir_recursivo(no.esquerda)
                if not inseriu:
                    return no, False
                no.esquerda = novo_esq
            else:
                novo_dir, inseriu = _inserir_recursivo(no.direita)
                if not inseriu:
                    return no, False
                no.direita = novo_dir

            return self._balancear(no), True

        self._raiz, inseriu = _inserir_recursivo(self._raiz)
        if inseriu:
            self._total_nos += 1
        return inseriu

    # -----------------------------------------------------------------------
    # Validação de Invariantes e Renderização ASCII
    # -----------------------------------------------------------------------

    def validar_invariantes(self) -> bool:
        """Verifica se ordenação BST, alturas e fatores de balanceamento (-1..1) são válidos."""

        def _verificar(
            no: NoAVL[K, V] | None,
            limite_min: tuple[bool, Any] = (False, None),
            limite_max: tuple[bool, Any] = (False, None),
        ) -> tuple[bool, int, int]:
            if no is None:
                return True, 0, 0

            tem_min, valor_min = limite_min
            tem_max, valor_max = limite_max
            if tem_min and not (no.chave > valor_min):  # type: ignore[operator]
                return False, 0, 0
            if tem_max and not (no.chave < valor_max):  # type: ignore[operator]
                return False, 0, 0

            ok_esq, alt_esq, qtd_esq = _verificar(no.esquerda, limite_min, (True, no.chave))
            if not ok_esq:
                return False, 0, 0

            ok_dir, alt_dir, qtd_dir = _verificar(no.direita, (True, no.chave), limite_max)
            if not ok_dir:
                return False, 0, 0

            alt_esperada = 1 + (alt_esq if alt_esq >= alt_dir else alt_dir)
            if no.altura != alt_esperada:
                return False, 0, 0

            fb = alt_esq - alt_dir
            if fb < -1 or fb > 1:
                return False, 0, 0

            return True, alt_esperada, 1 + qtd_esq + qtd_dir

        ok, _, total_contado = _verificar(self._raiz)
        return ok and total_contado == self._total_nos

    def _renderizar_no_ascii(
        self,
        raiz_subarvore: NoAVL[K, V] | None,
        formatar_chave: Callable[[K], str] | None = None,
    ) -> str:
        """Renderiza uma subárvore em formato ASCII com `chave`, `altura` e `FB`."""
        if raiz_subarvore is None:
            return "(árvore vazia)"

        fmt = formatar_chave if formatar_chave is not None else str
        linhas: list[str] = []

        def _formatar_rotulo(no: NoAVL[K, V], lado: str) -> str:
            fb = self.fator_balanceamento(no)
            return f"[{lado}] {fmt(no.chave)} (h={no.altura}, FB={fb})"

        def _construir(no: NoAVL[K, V], prefixo: str, eh_ultimo: bool, lado: str) -> None:
            conector = "└── " if eh_ultimo else "├── "
            linhas.append(f"{prefixo}{conector}{_formatar_rotulo(no, lado)}")
            filhos: list[tuple[str, NoAVL[K, V]]] = []
            if no.esquerda is not None:
                filhos.append(("E", no.esquerda))
            if no.direita is not None:
                filhos.append(("D", no.direita))

            novo_prefixo = prefixo + ("    " if eh_ultimo else "│   ")
            for idx, (lado_filho, filho) in enumerate(filhos):
                _construir(filho, novo_prefixo, idx == len(filhos) - 1, lado_filho)

        linhas.append(_formatar_rotulo(raiz_subarvore, "R"))
        filhos_raiz: list[tuple[str, NoAVL[K, V]]] = []
        if raiz_subarvore.esquerda is not None:
            filhos_raiz.append(("E", raiz_subarvore.esquerda))
        if raiz_subarvore.direita is not None:
            filhos_raiz.append(("D", raiz_subarvore.direita))

        for idx, (lado_filho, filho) in enumerate(filhos_raiz):
            _construir(filho, "", idx == len(filhos_raiz) - 1, lado_filho)

        return "\n".join(linhas)

    def renderizar_ascii(
        self,
        formatar_chave: Callable[[K], str] | None = None,
    ) -> str:
        """Retorna representação textual ASCII da árvore com chave, altura e FB."""
        return self._renderizar_no_ascii(self._raiz, formatar_chave=formatar_chave)

    def obter_metricas(self) -> dict[str, Any]:
        """Retorna resumo estruturado das métricas internas da Árvore AVL."""
        return {
            "total_nos": self._total_nos,
            "altura": self.altura(),
            "total_rotacoes": self._total_rotacoes,
            "rotacoes_por_tipo": self.rotacoes_por_tipo,
            "historico_rotacoes": [r.to_dict() for r in self._historico_rotacoes],
        }

    def __repr__(self) -> str:
        return (
            f"ArvoreAVL(total_nos={self._total_nos}, altura={self.altura()}, "
            f"total_rotacoes={self._total_rotacoes})"
        )
