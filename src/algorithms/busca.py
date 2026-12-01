"""Algoritmos de busca em espaço de estados (BFS e DFS Recursiva) — Verídia (2042).

Restrições atendidas:
- `buscar_bfs` utiliza obrigatoriamente a classe própria `Fila` de
  `src/structures/fila.py` (sem `collections.deque` nem `queue.Queue`).
- `buscar_dfs_recursiva` é implementada recursivamente com comentários explícitos
  de caso-base, chamadas recursivas e condição de retorno.
- Ambos consomem a mesma função `gerar_sucessores` utilizada pelo modo manual
  da Fase 3, sem qualquer solução fixa (*hardcoded*).
- O controle de estados visitados é injetado pelo parâmetro desacoplado
  `controlador_visitados`, utilizando nesta Sprint 3 um registro temporário
  baseado na `ListaDuplamenteLigada` própria (sem `set`/`dict` nativos para
  visitados) e pronto para receber a Árvore AVL na Sprint 4 sem reescrever
  BFS nem DFS.
"""

from __future__ import annotations

from dataclasses import dataclass
import time
from typing import Any, Callable, Protocol, Sequence, runtime_checkable

from src.models.estado import ChaveEstado, Estado
from src.structures.fila import Fila
from src.structures.lista_ligada import ListaDuplamenteLigada

SucessorItem = tuple[str, Estado] | Estado
GeradorSucessoresFn = Callable[[Estado], Sequence[SucessorItem]]
ObjetivoFn = Callable[[Estado], bool]


@runtime_checkable
class ControladorVisitados(Protocol):
    """Contrato desacoplado de controle de visitados (permite plugar a AVL na Sprint 4)."""

    def contem(self, chave: ChaveEstado) -> bool:
        """Retorna True se a chave canônica já foi registrada como visitada."""
        ...

    def inserir(self, chave: ChaveEstado) -> bool:
        """Insere a chave se ainda não existir; retorna True se nova, False se repetida."""
        ...

    @property
    def tamanho(self) -> int:
        """Retorna a quantidade de chaves distintas armazenadas."""
        ...


class RegistroVisitadosTemporario:
    """Registro linear temporário de estados visitados para a Sprint 3.

    Implementado sobre `ListaDuplamenteLigada` própria (evitando `set`/`dict`
    nativos) para manter conformidade com `RULES.md` enquanto a Árvore AVL não
    entra na Sprint 4. Será substituído por `ArvoreAVL` via injeção em
    `controlador_visitados` sem alterar `buscar_bfs` ou `buscar_dfs_recursiva`.
    """

    def __init__(self) -> None:
        self._chaves: ListaDuplamenteLigada[ChaveEstado] = ListaDuplamenteLigada()

    @property
    def tamanho(self) -> int:
        """Retorna o total de chaves distintas registradas."""
        return self._chaves.tamanho

    def contem(self, chave: ChaveEstado) -> bool:
        """Verifica se `chave` já foi registrada na lista própria."""
        return chave in self._chaves

    def inserir(self, chave: ChaveEstado) -> bool:
        """Insere `chave` caso ainda não exista; retorna True se inserida."""
        if self.contem(chave):
            return False
        self._chaves.inserir_fim(chave)
        return True

    def listar(self) -> list[ChaveEstado]:
        """Retorna as chaves registradas na ordem de inserção (para depuração/testes)."""
        return self._chaves.percorrer()


@dataclass
class ResultadoBusca:
    """Resultado instrumentado de uma execução de busca em espaço de estados."""

    algoritmo: str
    encontrou: bool
    caminho: list[Estado]
    ordem_visita: list[Estado]
    arvore_busca: dict[Estado, tuple[Estado | None, str | None]]
    tempo_ms: float
    estados_visitados: int
    tamanho_max_estrutura: int
    custo_total: int

    @property
    def caminho_vertices(self) -> list[str]:
        """Retorna a sequência de vértices do caminho encontrado."""
        return [estado.posicao_atual for estado in self.caminho]

    def to_dict(self) -> dict[str, Any]:
        """Converte o resultado em dicionário serializável para relatórios e interface."""
        return {
            "algoritmo": self.algoritmo,
            "encontrou": self.encontrou,
            "caminho": self.caminho,
            "caminho_vertices": self.caminho_vertices,
            "ordem_visita": self.ordem_visita,
            "arvore_busca": self.arvore_busca,
            "tempo_ms": self.tempo_ms,
            "estados_visitados": self.estados_visitados,
            "tamanho_max_estrutura": self.tamanho_max_estrutura,
            "custo_total": self.custo_total,
        }


def _normalizar_sucessores(
    estado_atual: Estado,
    brutos: Sequence[SucessorItem],
) -> list[tuple[str, Estado]]:
    """Normaliza sucessores no formato `(acao, proximo_estado)`."""
    normalizados: list[tuple[str, Estado]] = []
    for item in brutos:
        if isinstance(item, tuple) and len(item) == 2:
            acao, proximo = item
            normalizados.append((acao, proximo))
        elif isinstance(item, Estado):
            acao = f"{estado_atual.posicao_atual}->{item.posicao_atual}"
            normalizados.append((acao, item))
        else:
            raise TypeError(
                "gerar_sucessores deve retornar itens do tipo (acao: str, Estado) ou Estado."
            )
    return normalizados


def _reconstruir_caminho(
    arvore_busca: dict[Estado, tuple[Estado | None, str | None]],
    estado_final: Estado,
) -> list[Estado]:
    """Reconstrói o caminho da raiz até `estado_final` percorrendo os ponteiros de pai."""
    caminho_reverso: list[Estado] = []
    atual: Estado | None = estado_final
    while atual is not None:
        caminho_reverso.append(atual)
        pai, _ = arvore_busca[atual]
        atual = pai
    return caminho_reverso[::-1]


def buscar_bfs(
    estado_inicial: Estado,
    eh_objetivo: ObjetivoFn,
    gerar_sucessores: GeradorSucessoresFn,
    controlador_visitados: ControladorVisitados | None = None,
) -> ResultadoBusca:
    """Executa Busca em Largura (BFS) sobre o espaço de estados usando `Fila` própria.

    Garante encontrar o caminho válido com menor número de transições (arestas)
    no espaço de estados quando existir solução.
    """
    inicio = time.perf_counter()
    visitados: ControladorVisitados = (
        controlador_visitados
        if controlador_visitados is not None
        else RegistroVisitadosTemporario()
    )

    fila: Fila[Estado] = Fila()
    visitados.inserir(estado_inicial.chave_estado())
    fila.enqueue(estado_inicial)

    tamanho_max_fila = fila.tamanho
    arvore_busca: dict[Estado, tuple[Estado | None, str | None]] = {
        estado_inicial: (None, None)
    }
    ordem_visita: list[Estado] = []
    estado_final: Estado | None = None

    while not fila.is_empty():
        atual = fila.dequeue()
        assert atual is not None
        ordem_visita.append(atual)

        if eh_objetivo(atual):
            estado_final = atual
            break

        sucessores = _normalizar_sucessores(atual, gerar_sucessores(atual))
        for acao, proximo in sucessores:
            chave_proximo = proximo.chave_estado()
            if not visitados.contem(chave_proximo):
                visitados.inserir(chave_proximo)
                arvore_busca[proximo] = (atual, acao)
                fila.enqueue(proximo)
                if fila.tamanho > tamanho_max_fila:
                    tamanho_max_fila = fila.tamanho

    encontrou = estado_final is not None
    caminho = _reconstruir_caminho(arvore_busca, estado_final) if estado_final is not None else []
    custo_total = estado_final.custo_acumulado if estado_final is not None else 0
    tempo_ms = (time.perf_counter() - inicio) * 1000.0

    return ResultadoBusca(
        algoritmo="bfs",
        encontrou=encontrou,
        caminho=caminho,
        ordem_visita=ordem_visita,
        arvore_busca=arvore_busca,
        tempo_ms=tempo_ms,
        estados_visitados=len(ordem_visita),
        tamanho_max_estrutura=tamanho_max_fila,
        custo_total=custo_total,
    )


def buscar_dfs_recursiva(
    estado_inicial: Estado,
    eh_objetivo: ObjetivoFn,
    gerar_sucessores: GeradorSucessoresFn,
    controlador_visitados: ControladorVisitados | None = None,
) -> ResultadoBusca:
    """Executa Busca em Profundidade (DFS) estritamente recursiva sobre o espaço de estados.

    Registra `tamanho_max_estrutura` como a profundidade máxima atingida pela
    pilha de chamadas recursivas (raiz na profundidade 1).
    """
    inicio = time.perf_counter()
    visitados: ControladorVisitados = (
        controlador_visitados
        if controlador_visitados is not None
        else RegistroVisitadosTemporario()
    )

    arvore_busca: dict[Estado, tuple[Estado | None, str | None]] = {
        estado_inicial: (None, None)
    }
    ordem_visita: list[Estado] = []
    profundidade_maxima = 0

    def _dfs(atual: Estado, profundidade: int) -> Estado | None:
        nonlocal profundidade_maxima

        if profundidade > profundidade_maxima:
            profundidade_maxima = profundidade

        visitados.inserir(atual.chave_estado())
        ordem_visita.append(atual)

        # CASO-BASE (sucesso): o estado atual satisfaz a condição de objetivo;
        # encerra a recursão retornando o estado-solução encontrado.
        if eh_objetivo(atual):
            return atual

        sucessores = _normalizar_sucessores(atual, gerar_sucessores(atual))
        for acao, proximo in sucessores:
            chave_proximo = proximo.chave_estado()
            if not visitados.contem(chave_proximo):
                arvore_busca[proximo] = (atual, acao)

                # CHAMADA RECURSIVA: aprofunda a exploração no sucessor ainda não visitado,
                # incrementando a profundidade atual em +1.
                encontrado = _dfs(proximo, profundidade + 1)

                # CONDIÇÃO DE RETORNO (propagação do objetivo): ao localizar a solução
                # em um ramo filho, propaga imediatamente o estado-solução de volta.
                if encontrado is not None:
                    return encontrado

        # CASO-BASE / CONDIÇÃO DE RETORNO (esgotamento do ramo): todos os sucessores
        # deste estado foram explorados ou já estavam visitados sem atingir o objetivo;
        # retorna None para realizar o backtracking ao estado pai.
        return None

    estado_final = _dfs(estado_inicial, 1)

    encontrou = estado_final is not None
    caminho = _reconstruir_caminho(arvore_busca, estado_final) if estado_final is not None else []
    custo_total = estado_final.custo_acumulado if estado_final is not None else 0
    tempo_ms = (time.perf_counter() - inicio) * 1000.0

    return ResultadoBusca(
        algoritmo="dfs_recursiva",
        encontrou=encontrou,
        caminho=caminho,
        ordem_visita=ordem_visita,
        arvore_busca=arvore_busca,
        tempo_ms=tempo_ms,
        estados_visitados=len(ordem_visita),
        tamanho_max_estrutura=profundidade_maxima,
        custo_total=custo_total,
    )
