"""Implementação própria de Grafo utilizando Lista de Adjacência (Verídia, 2042).

Escolha de projeto:
- Adotou-se a representação por **lista de adjacência** em vez de matriz de
  adjacência por ser significativamente mais eficiente em memória para grafos
  esparsos, como mapas de locais e seções eleitorais: enquanto uma matriz
  consome O(V^2) independentemente do número de conexões, a lista de adjacência
  consome apenas O(V + E) e permite percorrer os vizinhos de um vértice `v` em
  tempo proporcional ao seu grau O(deg(v)).

Restrições atendidas:
- Implementação 100% própria, sem uso de `networkx` ou bibliotecas prontas de grafos.
- Suporte a metadados nos vértices (nome, descrição e pista disponível).
- Suporte a arestas com custo de energia e condição opcional de porta bloqueada.
- Prevenção explícita de duplicação de vizinhos repetidos na lista de adjacência.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Vertice:
    """Metadados imutáveis de um vértice (local) do grafo."""

    id_vertice: str
    nome: str = ""
    descricao: str = ""
    pista_disponivel: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.id_vertice, str) or not self.id_vertice.strip():
            raise ValueError("id_vertice deve ser uma string não vazia.")
        if not isinstance(self.nome, str):
            raise ValueError("nome do vértice deve ser uma string.")
        if not isinstance(self.descricao, str):
            raise ValueError("descricao do vértice deve ser uma string.")
        if self.pista_disponivel is not None:
            if not isinstance(self.pista_disponivel, str) or not self.pista_disponivel.strip():
                raise ValueError("pista_disponivel deve ser None ou uma string não vazia.")


@dataclass(frozen=True)
class Aresta:
    """Conexão entre dois vértices com custo de energia e condição opcional de acesso."""

    origem: str
    destino: str
    custo_energia: int = 1
    condicao_pista: str | None = None
    porta_id: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.origem, str) or not self.origem.strip():
            raise ValueError("origem da aresta deve ser uma string não vazia.")
        if not isinstance(self.destino, str) or not self.destino.strip():
            raise ValueError("destino da aresta deve ser uma string não vazia.")
        if isinstance(self.custo_energia, bool) or not isinstance(self.custo_energia, int):
            raise ValueError("custo_energia deve ser um número inteiro.")
        if self.custo_energia < 0:
            raise ValueError("custo_energia não pode ser negativo.")
        if self.condicao_pista is not None:
            if not isinstance(self.condicao_pista, str) or not self.condicao_pista.strip():
                raise ValueError("condicao_pista deve ser None ou uma string não vazia.")
        if self.porta_id is not None:
            if not isinstance(self.porta_id, str) or not self.porta_id.strip():
                raise ValueError("porta_id deve ser None ou uma string não vazia.")


class Grafo:
    """Grafo próprio representado por **lista de adjacência**.

    A lista de adjacência é mais eficiente em memória — O(V + E) contra O(V^2)
    da matriz de adjacência — para grafos esparsos como mapas de locais, além de
    iterar somente sobre as conexões reais de cada vértice em O(deg(v)).
    """

    def __init__(self, direcionado: bool = False) -> None:
        self._direcionado: bool = bool(direcionado)
        self._vertices: dict[str, Vertice] = {}
        self._adjacencia: dict[str, list[Aresta]] = {}
        self._total_arestas: int = 0

    @property
    def direcionado(self) -> bool:
        """Indica se o grafo é direcionado por padrão."""
        return self._direcionado

    @property
    def total_vertices(self) -> int:
        """Retorna o total de vértices cadastrados no grafo."""
        return len(self._vertices)

    @property
    def total_arestas(self) -> int:
        """Retorna a quantidade de conexões registradas via `adicionar_aresta`."""
        return self._total_arestas

    def existe_vertice(self, vertice: str) -> bool:
        """Retorna True se o vértice existir no grafo, False caso contrário."""
        return vertice in self._vertices

    def existe_aresta(self, origem: str, destino: str) -> bool:
        """Retorna True se houver conexão direta `origem -> destino` na lista de adjacência."""
        vizinhos = self._adjacencia.get(origem)
        if vizinhos is None:
            return False
        for aresta in vizinhos:
            if aresta.destino == destino:
                return True
        return False

    def adicionar_vertice(
        self,
        vertice: str,
        nome: str = "",
        descricao: str = "",
        pista_disponivel: str | None = None,
    ) -> bool:
        """Adiciona um vértice com metadados ao grafo.

        Se o vértice já existir, preserva sua lista de adjacência sem duplicá-lo
        e retorna False. Retorna True quando um novo vértice é inserido.
        """
        novo = Vertice(
            id_vertice=vertice,
            nome=nome or vertice,
            descricao=descricao,
            pista_disponivel=pista_disponivel,
        )
        if vertice in self._vertices:
            return False

        self._vertices[vertice] = novo
        self._adjacencia[vertice] = []
        return True

    def adicionar_aresta(
        self,
        origem: str,
        destino: str,
        custo_energia: int = 1,
        condicao_pista: str | None = None,
        bidirecional: bool | None = None,
        porta_id: str | None = None,
    ) -> bool:
        """Adiciona uma conexão entre `origem` e `destino` sem duplicar vizinhos.

        Parâmetros:
        - `origem` e `destino`: devem existir previamente no grafo.
        - `custo_energia`: custo inteiro não negativo para atravessar a aresta.
        - `condicao_pista`: pista opcional exigida para atravessar porta bloqueada.
        - `bidirecional`: quando None, segue `not self.direcionado`.
        - `porta_id`: identificador lógico opcional da porta; quando `condicao_pista`
          é informado e `porta_id` é None, gera `porta_<destino>`.

        Retorna True se ao menos uma direção nova foi inserida; False se a conexão
        já existia (evitando vizinhos repetidos).
        """
        if not self.existe_vertice(origem):
            raise ValueError(f"Vértice de origem '{origem}' não existe no grafo.")
        if not self.existe_vertice(destino):
            raise ValueError(f"Vértice de destino '{destino}' não existe no grafo.")

        eh_bidirecional = (not self._direcionado) if bidirecional is None else bool(bidirecional)
        identificador_porta = porta_id
        if condicao_pista is not None and identificador_porta is None:
            identificador_porta = f"porta_{destino}"

        inseriu_algo = False

        if not self.existe_aresta(origem, destino):
            aresta_ida = Aresta(
                origem=origem,
                destino=destino,
                custo_energia=custo_energia,
                condicao_pista=condicao_pista,
                porta_id=identificador_porta,
            )
            self._adjacencia[origem].append(aresta_ida)
            inseriu_algo = True

        if eh_bidirecional and origem != destino and not self.existe_aresta(destino, origem):
            aresta_volta = Aresta(
                origem=destino,
                destino=origem,
                custo_energia=custo_energia,
                condicao_pista=condicao_pista,
                porta_id=identificador_porta,
            )
            self._adjacencia[destino].append(aresta_volta)
            inseriu_algo = True

        if inseriu_algo:
            self._total_arestas += 1

        return inseriu_algo

    def obter_vertice(self, vertice: str) -> Vertice | None:
        """Retorna os metadados de `vertice`, ou None se não existir."""
        return self._vertices.get(vertice)

    def obter_vizinhos(self, vertice: str) -> list[Aresta]:
        """Retorna uma cópia da lista de arestas que saem de `vertice`.

        Retorna lista vazia com segurança caso o vértice não exista ou seja isolado.
        """
        vizinhos = self._adjacencia.get(vertice)
        if vizinhos is None:
            return []
        return list(vizinhos)

    def obter_aresta(self, origem: str, destino: str) -> Aresta | None:
        """Retorna a `Aresta` de `origem` até `destino`, ou None se inexistente."""
        vizinhos = self._adjacencia.get(origem)
        if vizinhos is None:
            return None
        for aresta in vizinhos:
            if aresta.destino == destino:
                return aresta
        return None

    def listar_vertices(self) -> list[str]:
        """Retorna os identificadores de todos os vértices na ordem de inserção."""
        return list(self._vertices.keys())

    def listar_arestas(self) -> list[Aresta]:
        """Retorna todas as arestas armazenadas nas listas de adjacência."""
        todas: list[Aresta] = []
        for vizinhos in self._adjacencia.values():
            todas.extend(vizinhos)
        return todas

    def __repr__(self) -> str:
        return (
            f"Grafo(direcionado={self._direcionado!r}, "
            f"vertices={self.total_vertices}, arestas={self.total_arestas})"
        )
