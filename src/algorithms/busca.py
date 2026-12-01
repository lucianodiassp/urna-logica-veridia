"""Algoritmos de busca em espaço de estados (BFS e DFS Recursiva) — Verídia (2042).

Restrições atendidas:
- `buscar_bfs` utiliza obrigatoriamente a classe própria `Fila` de
  `src/structures/fila.py` (sem `collections.deque` nem `queue.Queue`).
- `buscar_dfs_recursiva` é implementada recursivamente com comentários explícitos
  de caso-base, chamadas recursivas e condição de retorno.
- Ambos consomem a mesma função `gerar_sucessores` utilizada pelo modo manual
  da Fase 3, sem qualquer solução fixa (*hardcoded*).
- O controle padrão de estados visitados utiliza `ControladorVisitadosAVL`
  baseado na `ArvoreAVL` própria (`src/structures/avl.py`), indexando cada estado
  pela chave canônica `estado.chave_estado()` em O(log n) e impedindo reexpansão
  de estados repetidos sem recorrer a `set`/`dict` nativos.
"""

from __future__ import annotations

from dataclasses import dataclass
import time
from typing import Any, Callable, Protocol, Sequence, runtime_checkable

from src.models.estado import ChaveEstado, Estado
from src.structures.avl import ArvoreAVL, NoAVL, RegistroRotacao
from src.structures.fila import Fila
from src.structures.lista_ligada import ListaDuplamenteLigada

SucessorItem = tuple[str, Estado] | Estado
GeradorSucessoresFn = Callable[[Estado], Sequence[SucessorItem]]
ObjetivoFn = Callable[[Estado], bool]


@runtime_checkable
class ControladorVisitados(Protocol):
    """Contrato desacoplado de controle de visitados (atendido por `ControladorVisitadosAVL`)."""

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


class ControladorVisitadosAVL:
    """Adaptador de controle de estados visitados baseado na `ArvoreAVL` própria.

    Utiliza `estado.chave_estado()` como chave única comparável na AVL, garantindo
    verificação e inserção em O(log n) e expondo métricas de altura e rotações.
    """

    def __init__(self, arvore: ArvoreAVL[ChaveEstado, Estado] | None = None) -> None:
        self._avl: ArvoreAVL[ChaveEstado, Estado] = (
            arvore if arvore is not None else ArvoreAVL()
        )

    @property
    def arvore(self) -> ArvoreAVL[ChaveEstado, Estado]:
        """Retorna a instância subjacente de `ArvoreAVL`."""
        return self._avl

    @property
    def tamanho(self) -> int:
        """Retorna a quantidade de estados distintos indexados na AVL."""
        return self._avl.total_nos

    @property
    def altura(self) -> int:
        """Retorna a altura atual da Árvore AVL."""
        return self._avl.altura()

    @property
    def total_rotacoes(self) -> int:
        """Retorna o total acumulado de rotações realizadas pela AVL."""
        return self._avl.total_rotacoes

    @property
    def rotacoes_por_tipo(self) -> dict[str, int]:
        """Retorna o total de rotações por tipo (`LL`, `RR`, `LR`, `RL`)."""
        return self._avl.rotacoes_por_tipo

    @property
    def historico_rotacoes(self) -> list[RegistroRotacao]:
        """Retorna o histórico estruturado das rotações da AVL."""
        return self._avl.historico_rotacoes

    def contem(self, chave: ChaveEstado) -> bool:
        """Verifica via `avl.contem(chave)` se a chave canônica já foi visitada."""
        return self._avl.contem(chave)

    def inserir(self, chave: ChaveEstado, estado: Estado | None = None) -> bool:
        """Insere `chave` (com `estado` opcional como valor) na AVL sem duplicar."""
        return self._avl.inserir(chave, estado)

    def contem_estado(self, estado: Estado) -> bool:
        """Verifica diretamente se `estado.chave_estado()` já está na AVL."""
        return self._avl.contem(estado.chave_estado())

    def inserir_estado(self, estado: Estado) -> bool:
        """Registra `estado` na AVL usando `estado.chave_estado()` como chave única."""
        return self._avl.inserir(estado.chave_estado(), estado)

    def buscar(self, chave: ChaveEstado) -> NoAVL[ChaveEstado, Estado] | None:
        """Retorna o `NoAVL` associado a `chave`, ou `None` se inexistente."""
        return self._avl.buscar(chave)

    def renderizar_ascii(
        self,
        formatar_chave: Callable[[ChaveEstado], str] | None = None,
    ) -> str:
        """Renderiza a Árvore AVL de estados visitados em formato ASCII."""
        return self._avl.renderizar_ascii(formatar_chave=formatar_chave)


class RegistroVisitadosTemporario:
    """Registro linear herdado da Sprint 3 (mantido apenas para compatibilidade/testes).

    Na Sprint 4, o controlador padrão de `buscar_bfs` e `buscar_dfs_recursiva`
    passou a ser `ControladorVisitadosAVL` apoiado em `ArvoreAVL`.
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
    avl_altura: int = 0
    avl_total_rotacoes: int = 0
    avl_nos: int = 0
    estados_repetidos_evitados: int = 0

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
            "avl_altura": self.avl_altura,
            "avl_total_rotacoes": self.avl_total_rotacoes,
            "avl_nos": self.avl_nos,
            "estados_repetidos_evitados": self.estados_repetidos_evitados,
        }


def _registrar_visitado(
    visitados: ControladorVisitados,
    chave: ChaveEstado,
    estado: Estado,
) -> bool:
    """Insere `chave` no controlador, preservando o `Estado` como valor quando for AVL."""
    if isinstance(visitados, ControladorVisitadosAVL):
        return visitados.inserir(chave, estado)
    if isinstance(visitados, ArvoreAVL):
        return visitados.inserir(chave, estado)
    return visitados.inserir(chave)


def _extrair_metricas_avl(visitados: ControladorVisitados) -> tuple[int, int, int]:
    """Extrai `(avl_altura, avl_total_rotacoes, avl_nos)` quando o controlador usa AVL."""
    if isinstance(visitados, ControladorVisitadosAVL):
        return (visitados.altura, visitados.total_rotacoes, visitados.tamanho)
    if isinstance(visitados, ArvoreAVL):
        return (visitados.altura(), visitados.total_rotacoes, visitados.total_nos)
    return (0, 0, 0)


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
    """Executa Busca em Largura (BFS) sobre o espaço de estados usando `Fila` e `ArvoreAVL`.

    Garante encontrar o caminho válido com menor número de transições (arestas)
    no espaço de estados quando existir solução, barrando estados repetidos via
    `avl.contem(chave)`.
    """
    inicio = time.perf_counter()
    visitados: ControladorVisitados = (
        controlador_visitados
        if controlador_visitados is not None
        else ControladorVisitadosAVL()
    )

    fila: Fila[Estado] = Fila()
    _registrar_visitado(visitados, estado_inicial.chave_estado(), estado_inicial)
    fila.enqueue(estado_inicial)

    tamanho_max_fila = fila.tamanho
    estados_repetidos_evitados = 0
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
            if visitados.contem(chave_proximo):
                estados_repetidos_evitados += 1
                continue

            _registrar_visitado(visitados, chave_proximo, proximo)
            arvore_busca[proximo] = (atual, acao)
            fila.enqueue(proximo)
            if fila.tamanho > tamanho_max_fila:
                tamanho_max_fila = fila.tamanho

    encontrou = estado_final is not None
    caminho = _reconstruir_caminho(arvore_busca, estado_final) if estado_final is not None else []
    custo_total = estado_final.custo_acumulado if estado_final is not None else 0
    tempo_ms = (time.perf_counter() - inicio) * 1000.0
    avl_altura, avl_total_rotacoes, avl_nos = _extrair_metricas_avl(visitados)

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
        avl_altura=avl_altura,
        avl_total_rotacoes=avl_total_rotacoes,
        avl_nos=avl_nos,
        estados_repetidos_evitados=estados_repetidos_evitados,
    )


def buscar_dfs_recursiva(
    estado_inicial: Estado,
    eh_objetivo: ObjetivoFn,
    gerar_sucessores: GeradorSucessoresFn,
    controlador_visitados: ControladorVisitados | None = None,
) -> ResultadoBusca:
    """Executa Busca em Profundidade (DFS) estritamente recursiva usando `ArvoreAVL`.

    Registra `tamanho_max_estrutura` como a profundidade máxima atingida pela
    pilha de chamadas recursivas (raiz na profundidade 1) e barra estados repetidos
    via `avl.contem(chave)`.
    """
    inicio = time.perf_counter()
    visitados: ControladorVisitados = (
        controlador_visitados
        if controlador_visitados is not None
        else ControladorVisitadosAVL()
    )

    arvore_busca: dict[Estado, tuple[Estado | None, str | None]] = {
        estado_inicial: (None, None)
    }
    ordem_visita: list[Estado] = []
    profundidade_maxima = 0
    estados_repetidos_evitados = 0

    def _dfs(atual: Estado, profundidade: int) -> Estado | None:
        nonlocal profundidade_maxima, estados_repetidos_evitados

        if profundidade > profundidade_maxima:
            profundidade_maxima = profundidade

        _registrar_visitado(visitados, atual.chave_estado(), atual)
        ordem_visita.append(atual)

        # CASO-BASE (sucesso): o estado atual satisfaz a condição de objetivo;
        # encerra a recursão retornando o estado-solução encontrado.
        if eh_objetivo(atual):
            return atual

        sucessores = _normalizar_sucessores(atual, gerar_sucessores(atual))
        for acao, proximo in sucessores:
            chave_proximo = proximo.chave_estado()
            if visitados.contem(chave_proximo):
                estados_repetidos_evitados += 1
                continue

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
    avl_altura, avl_total_rotacoes, avl_nos = _extrair_metricas_avl(visitados)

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
        avl_altura=avl_altura,
        avl_total_rotacoes=avl_total_rotacoes,
        avl_nos=avl_nos,
        estados_repetidos_evitados=estados_repetidos_evitados,
    )
