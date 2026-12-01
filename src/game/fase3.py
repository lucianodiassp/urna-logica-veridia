"""Regras da Fase 3: O Mapa das Seções de Verídia (2042).

Modela o mapa fictício das seções eleitorais de Verídia com 8 vértices (`A..H`)
e 13 conexões (incluindo bifurcações, caminhos alternativos e ciclos), além de
regras formais verificáveis de acesso a portas bloqueadas e consumo de energia.

Regras formais da Fase 3:
1. A passagem para o Arquivo Oeste (`G`) só é liberada após coletar `pista_sequencia`
   (disponível na Unidade Oeste `E`).
2. A entrada no Centro de Validação (`H`) só é liberada após coletar
   `pista_autenticacao` (disponível na Unidade Leste `D`).
3. O caminho mais curto em número de arestas (`A -> F -> H`, 2 arestas) permanece
   bloqueado enquanto o agente não coletar `pista_autenticacao`.
4. Tanto o modo manual (`mover_manual`) quanto os algoritmos de busca (BFS/DFS)
   consomem exatamente a mesma função `gerar_sucessores(estado)`.
"""

from __future__ import annotations

from typing import Any

from src.models.estado import Estado
from src.structures.grafo import Aresta, Grafo

ORIGEM_PADRAO = "A"
DESTINO_PADRAO = "H"
ENERGIA_INICIAL_PADRAO = 25

PISTA_AUTENTICACAO = "pista_autenticacao"
PISTA_SEQUENCIA = "pista_sequencia"

PORTA_ARQUIVO_OESTE = "porta_arquivo_oeste"
PORTA_CENTRO_VALIDACAO = "porta_centro_validacao"


def criar_mapa_veridia() -> Grafo:
    """Constrói e retorna o grafo oficial da Fase 3 (8 vértices e 13 conexões)."""
    grafo = Grafo(direcionado=False)

    # 8 vértices fictícios de Verídia (2042)
    grafo.adicionar_vertice(
        "A",
        nome="Central de Auditoria",
        descricao="Ponto inicial da auditoria das seções de Verídia.",
    )
    grafo.adicionar_vertice(
        "B",
        nome="Arquivo Norte",
        descricao="Setor norte de conferência de boletins e lacres.",
    )
    grafo.adicionar_vertice(
        "C",
        nome="Arquivo Sul",
        descricao="Setor sul de registro e trâmite de urnas.",
    )
    grafo.adicionar_vertice(
        "D",
        nome="Unidade Leste",
        descricao="Estação técnica leste onde se obtém a credencial de autenticação.",
        pista_disponivel=PISTA_AUTENTICACAO,
    )
    grafo.adicionar_vertice(
        "E",
        nome="Unidade Oeste",
        descricao="Estação de triagem oeste onde se obtém a sequência de custódia.",
        pista_disponivel=PISTA_SEQUENCIA,
    )
    grafo.adicionar_vertice(
        "F",
        nome="Posto Intermediário",
        descricao="Corredor central com acesso direto às alas restritas.",
    )
    grafo.adicionar_vertice(
        "G",
        nome="Arquivo Oeste",
        descricao="Cofre restrito do setor oeste (exige pista_sequencia).",
    )
    grafo.adicionar_vertice(
        "H",
        nome="Centro de Validação",
        descricao="Destino final para validação oficial da apuração (exige pista_autenticacao).",
    )

    # Conexões livres (bifurcações, rotas alternativas e ciclos A-B-F-A, A-C-F-A, B-D-F-B, C-E-F-C)
    grafo.adicionar_aresta("A", "B", custo_energia=2)
    grafo.adicionar_aresta("A", "C", custo_energia=2)
    grafo.adicionar_aresta("A", "F", custo_energia=2)
    grafo.adicionar_aresta("B", "D", custo_energia=3)
    grafo.adicionar_aresta("B", "F", custo_energia=2)
    grafo.adicionar_aresta("C", "E", custo_energia=2)
    grafo.adicionar_aresta("C", "F", custo_energia=2)
    grafo.adicionar_aresta("D", "F", custo_energia=2)
    grafo.adicionar_aresta("E", "F", custo_energia=2)

    # Conexões controladas para G (Arquivo Oeste): exigem pista_sequencia
    grafo.adicionar_aresta(
        "E",
        "G",
        custo_energia=2,
        condicao_pista=PISTA_SEQUENCIA,
        porta_id=PORTA_ARQUIVO_OESTE,
    )
    grafo.adicionar_aresta(
        "F",
        "G",
        custo_energia=2,
        condicao_pista=PISTA_SEQUENCIA,
        porta_id=PORTA_ARQUIVO_OESTE,
    )

    # Conexão direta F <-> H: caminho mais curto em arestas (A -> F -> H), bloqueado sem pista_autenticacao
    grafo.adicionar_aresta(
        "F",
        "H",
        custo_energia=2,
        condicao_pista=PISTA_AUTENTICACAO,
        porta_id=PORTA_CENTRO_VALIDACAO,
    )

    # Conexão G <-> H com condições assimétricas de entrada para manter cada porta rigorosamente protegida
    grafo.adicionar_aresta(
        "G",
        "H",
        custo_energia=1,
        condicao_pista=PISTA_AUTENTICACAO,
        bidirecional=False,
        porta_id=PORTA_CENTRO_VALIDACAO,
    )
    grafo.adicionar_aresta(
        "H",
        "G",
        custo_energia=1,
        condicao_pista=PISTA_SEQUENCIA,
        bidirecional=False,
        porta_id=PORTA_ARQUIVO_OESTE,
    )

    return grafo


def _transicao_permitida_por_porta(estado: Estado, aresta: Aresta) -> bool:
    """Verifica formalmente se o estado atende à condição de porta da aresta."""
    if aresta.condicao_pista is None:
        return True
    if estado.possui_pista(aresta.condicao_pista):
        return True
    if aresta.porta_id is not None and estado.porta_esta_liberada(aresta.porta_id):
        return True
    return False


def _construir_estado_sucessor(estado: Estado, aresta: Aresta, grafo: Grafo) -> Estado:
    """Aplica formalmente uma transição válida de `estado` através de `aresta`."""
    vertice_destino = grafo.obter_vertice(aresta.destino)
    nova_pista = vertice_destino.pista_disponivel if vertice_destino is not None else None
    nova_porta = aresta.porta_id if aresta.condicao_pista is not None else None
    return estado.com_transicao(
        nova_posicao=aresta.destino,
        custo_energia=aresta.custo_energia,
        nova_pista=nova_pista,
        nova_porta=nova_porta,
    )


def gerar_sucessores(
    estado: Estado,
    grafo: Grafo | None = None,
) -> list[tuple[str, Estado]]:
    """Gera todas as transições válidas `(acao, proximo_estado)` a partir de `estado`.

    Esta função é a única fonte de verdade para transições da Fase 3, sendo usada
    tanto pelo modo manual (`Fase3MapaSecoes.mover_manual`) quanto pelos solvers
    automáticos (`buscar_bfs` e `buscar_dfs_recursiva`).
    """
    mapa = grafo if grafo is not None else criar_mapa_veridia()
    sucessores: list[tuple[str, Estado]] = []

    for aresta in mapa.obter_vizinhos(estado.posicao_atual):
        if not _transicao_permitida_por_porta(estado, aresta):
            continue
        if estado.energia_restante < aresta.custo_energia:
            continue

        proximo = _construir_estado_sucessor(estado, aresta, mapa)
        acao = f"{estado.posicao_atual}->{aresta.destino}"
        sucessores.append((acao, proximo))

    return sucessores


class Fase3MapaSecoes:
    """Controlador da Fase 3 (O Mapa das Seções) em modo manual e suporte ao solver."""

    def __init__(
        self,
        grafo: Grafo | None = None,
        origem: str = ORIGEM_PADRAO,
        destino: str = DESTINO_PADRAO,
        energia_inicial: int = ENERGIA_INICIAL_PADRAO,
    ) -> None:
        self._grafo: Grafo = grafo if grafo is not None else criar_mapa_veridia()

        if not self._grafo.existe_vertice(origem):
            raise ValueError(f"Vértice de origem '{origem}' não existe no grafo.")
        if not self._grafo.existe_vertice(destino):
            raise ValueError(f"Vértice de destino '{destino}' não existe no grafo.")
        if isinstance(energia_inicial, bool) or not isinstance(energia_inicial, int) or energia_inicial < 0:
            raise ValueError("energia_inicial deve ser um inteiro não negativo.")

        self._origem: str = origem
        self._destino: str = destino
        self._energia_inicial: int = energia_inicial

        self._estado_atual: Estado = self.criar_estado_inicial()
        self._historico_estados: list[Estado] = [self._estado_atual]
        self._movimentos_validos: int = 0
        self._tentativas_invalidas: int = 0

    @property
    def grafo(self) -> Grafo:
        """Retorna o grafo da fase."""
        return self._grafo

    @property
    def origem(self) -> str:
        """Retorna o identificador do vértice inicial."""
        return self._origem

    @property
    def destino(self) -> str:
        """Retorna o identificador do vértice objetivo."""
        return self._destino

    @property
    def energia_inicial(self) -> int:
        """Retorna a energia inicial configurada para a fase."""
        return self._energia_inicial

    @property
    def estado_atual(self) -> Estado:
        """Retorna o `Estado` atual do jogador no modo manual."""
        return self._estado_atual

    def criar_estado_inicial(self) -> Estado:
        """Cria o `Estado` inicial da fase (coletando pista inicial se existir na origem)."""
        vertice_origem = self._grafo.obter_vertice(self._origem)
        pistas_iniciais = (
            (vertice_origem.pista_disponivel,)
            if vertice_origem is not None and vertice_origem.pista_disponivel is not None
            else ()
        )
        return Estado(
            posicao_atual=self._origem,
            pistas_coletadas=pistas_iniciais,
            portas_liberadas=(),
            energia_restante=self._energia_inicial,
            custo_acumulado=0,
        )

    def eh_objetivo(self, estado: Estado) -> bool:
        """Retorna True se `estado` atingiu o vértice objetivo da fase."""
        return estado.posicao_atual == self._destino

    def esta_concluida(self) -> bool:
        """Indica se o modo manual atingiu o objetivo."""
        return self.eh_objetivo(self._estado_atual)

    def gerar_sucessores(self, estado: Estado) -> list[tuple[str, Estado]]:
        """Gera os sucessores válidos de `estado` usando as regras formais da fase."""
        return gerar_sucessores(estado, self._grafo)

    def _diagnosticar_falha(self, estado: Estado, destino: str) -> str:
        """Retorna explicação clara do motivo pelo qual o movimento para `destino` falhou."""
        if not self._grafo.existe_vertice(destino):
            return (
                f"Movimento inválido (sem conexão): destino '{destino}' não existe no mapa."
            )

        aresta = self._grafo.obter_aresta(estado.posicao_atual, destino)
        if aresta is None:
            return (
                f"Movimento inválido (sem conexão): não há ligação direta de "
                f"'{estado.posicao_atual}' para '{destino}'."
            )

        if not _transicao_permitida_por_porta(estado, aresta):
            return (
                f"Movimento bloqueado (porta bloqueada): acesso a '{destino}' exige a "
                f"pista '{aresta.condicao_pista}'."
            )

        if estado.energia_restante < aresta.custo_energia:
            return (
                f"Movimento recusado (energia insuficiente): ir de '{estado.posicao_atual}' "
                f"para '{destino}' custa {aresta.custo_energia}, mas há apenas "
                f"{estado.energia_restante} de energia restante."
            )

        return f"Movimento indisponível de '{estado.posicao_atual}' para '{destino}'."

    def mover_manual(self, destino: str) -> tuple[bool, str]:
        """Tenta mover o agente manualmente para `destino` usando `gerar_sucessores`.

        Retorna `(sucesso, mensagem)` com feedback explícito (aceito, porta bloqueada,
        energia insuficiente ou sem conexão) sem corromper o estado em caso de recusa.
        """
        estado_anterior = self._estado_atual
        proximo_encontrado: Estado | None = None

        for _, candidato in self.gerar_sucessores(estado_anterior):
            if candidato.posicao_atual == destino:
                proximo_encontrado = candidato
                break

        if proximo_encontrado is None:
            self._tentativas_invalidas += 1
            return (False, self._diagnosticar_falha(estado_anterior, destino))

        aresta = self._grafo.obter_aresta(estado_anterior.posicao_atual, destino)
        custo = aresta.custo_energia if aresta is not None else 0

        self._estado_atual = proximo_encontrado
        self._historico_estados.append(proximo_encontrado)
        self._movimentos_validos += 1

        partes_msg: list[str] = [
            f"Movimento aceito: '{estado_anterior.posicao_atual}' -> '{destino}' "
            f"(custo: {custo}, energia restante: {proximo_encontrado.energia_restante})."
        ]

        for pista in proximo_encontrado.pistas_coletadas:
            if not estado_anterior.possui_pista(pista):
                partes_msg.append(f"Pista coletada: '{pista}'.")

        for porta in proximo_encontrado.portas_liberadas:
            if not estado_anterior.porta_esta_liberada(porta):
                partes_msg.append(f"Porta liberada: '{porta}'.")

        if self.esta_concluida():
            vertice_final = self._grafo.obter_vertice(self._destino)
            nome_final = vertice_final.nome if vertice_final is not None else self._destino
            partes_msg.append(f"Destino final alcançado: {nome_final}!")

        return (True, " ".join(partes_msg))

    def reiniciar(self) -> tuple[bool, str]:
        """Restaura a Fase 3 ao estado inicial, limpando histórico e contadores."""
        self._estado_atual = self.criar_estado_inicial()
        self._historico_estados = [self._estado_atual]
        self._movimentos_validos = 0
        self._tentativas_invalidas = 0
        return (True, "Fase 3 reiniciada para o estado inicial.")

    def obter_resumo(self) -> dict[str, Any]:
        """Retorna um resumo estruturado do estado atual e métricas da Fase 3."""
        return {
            "estado_atual": self._estado_atual,
            "posicao_atual": self._estado_atual.posicao_atual,
            "pistas_coletadas": list(self._estado_atual.pistas_coletadas),
            "portas_liberadas": list(self._estado_atual.portas_liberadas),
            "energia_restante": self._estado_atual.energia_restante,
            "custo_acumulado": self._estado_atual.custo_acumulado,
            "concluida": self.esta_concluida(),
            "historico_vertices": [e.posicao_atual for e in self._historico_estados],
            "metricas": {
                "movimentos_validos": self._movimentos_validos,
                "tentativas_invalidas": self._tentativas_invalidas,
            },
        }
