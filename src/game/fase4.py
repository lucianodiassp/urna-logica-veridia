"""Regras da Fase 4: O Cofre dos Estados ("O estado que parece igual") — Verídia (2042).

Esta fase consolida o uso da Árvore AVL própria como índice canônico de estados
visitados e oferece duas capacidades verificáveis:
1. Desafio interativo e verificável (`Fase4CofreEstados`):
   - Demonstra que duas configurações no mesmo vértice (`F`, Posto Intermediário),
     uma sem `pista_autenticacao` e outra com `pista_autenticacao`, geram chaves
     canônicas distintas na AVL e habilitam ações diferentes (`F->H` bloqueada vs.
     `F->H` liberada).
   - Demonstra que duas configurações equivalentes (mesma posição, mesmas pistas e
     portas, ainda que com energia/custo distintos por caminhos alternativos)
     produzem a mesma chave canônica e são barradas como repetidas via `avl.contem`.
   - Comprova no solver real (BFS e DFS com `ControladorVisitadosAVL`) que a AVL
     permite revisitar o mesmo vértice com pistas diferentes e bloqueia repetições.
2. Rotina de demonstração/evidência técnica (`gerar_demonstracao_tecnica_avl`):
   - Executa sequências curtas de inserção provocando cada uma das 4 rotações
     (LL, RR, LR, RL), capturando o desenho ASCII da árvore antes e depois da
     rotação, além de uma busca por chave existente e uma por chave inexistente.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from src.algorithms.busca import (
    ControladorVisitadosAVL,
    ResultadoBusca,
    buscar_bfs,
    buscar_dfs_recursiva,
)
from src.game.fase3 import (
    DESTINO_PADRAO,
    PISTA_AUTENTICACAO,
    Fase3MapaSecoes,
    criar_mapa_veridia,
    gerar_sucessores,
)
from src.models.estado import ChaveEstado, Estado
from src.structures.avl import ArvoreAVL, RegistroRotacao
from src.structures.grafo import Grafo

VERTICE_DESAFIO_PADRAO = "F"
ACAO_ALVO_DESAFIO = "F->H"

SEQUENCIAS_ROTACOES_AVL: tuple[tuple[str, tuple[int, int, int], str], ...] = (
    ("LL", (30, 20, 10), "Inserção decrescente à esquerda -> Rotação simples à direita (LL)."),
    ("RR", (10, 20, 30), "Inserção crescente à direita -> Rotação simples à esquerda (RR)."),
    ("LR", (30, 10, 20), "Inserção em joelho esquerda-direita -> Rotação dupla à direita (LR)."),
    ("RL", (10, 30, 20), "Inserção em joelho direita-esquerda -> Rotação dupla à esquerda (RL)."),
)


def _formatar_chave_estado_ascii(chave: ChaveEstado) -> str:
    """Formata uma `ChaveEstado` de forma compacta para exibição na árvore ASCII."""
    posicao, pistas, portas = chave
    pistas_txt = ",".join(pistas) if pistas else "-"
    portas_txt = ",".join(portas) if portas else "-"
    return f"{posicao}|pistas:{pistas_txt}|portas:{portas_txt}"


@dataclass(frozen=True)
class ResultadoRegistroEstado:
    """Resultado de tentar registrar um `Estado` no Cofre de Estados (AVL)."""

    aceito: bool
    duplicado: bool
    chave: ChaveEstado
    chave_textual: str
    acoes_permitidas: tuple[str, ...]
    permite_acesso_destino: bool
    mensagem: str
    avl_nos: int
    avl_altura: int
    avl_total_rotacoes: int

    def to_dict(self) -> dict[str, Any]:
        """Serializa o resultado do registro para relatórios e UI."""
        return {
            "aceito": self.aceito,
            "duplicado": self.duplicado,
            "chave": self.chave,
            "chave_textual": self.chave_textual,
            "acoes_permitidas": list(self.acoes_permitidas),
            "permite_acesso_destino": self.permite_acesso_destino,
            "mensagem": self.mensagem,
            "avl_nos": self.avl_nos,
            "avl_altura": self.avl_altura,
            "avl_total_rotacoes": self.avl_total_rotacoes,
        }


@dataclass(frozen=True)
class ComparacaoEstados:
    """Comparação formal entre duas configurações de estado no mapa de Verídia."""

    estado_a: Estado
    estado_b: Estado
    mesmo_vertice: bool
    chave_a: ChaveEstado
    chave_b: ChaveEstado
    chaves_distintas: bool
    acoes_a: tuple[str, ...]
    acoes_b: tuple[str, ...]
    acoes_exclusivas_a: tuple[str, ...]
    acoes_exclusivas_b: tuple[str, ...]
    permitem_acoes_diferentes: bool
    resumo: str

    def to_dict(self) -> dict[str, Any]:
        """Serializa a comparação entre os dois estados."""
        return {
            "mesmo_vertice": self.mesmo_vertice,
            "chave_a": self.chave_a,
            "chave_b": self.chave_b,
            "chaves_distintas": self.chaves_distintas,
            "acoes_a": list(self.acoes_a),
            "acoes_b": list(self.acoes_b),
            "acoes_exclusivas_a": list(self.acoes_exclusivas_a),
            "acoes_exclusivas_b": list(self.acoes_exclusivas_b),
            "permitem_acoes_diferentes": self.permitem_acoes_diferentes,
            "resumo": self.resumo,
        }


@dataclass(frozen=True)
class ResultadoProvaCofre:
    """Evidência completa da prova do desafio da Fase 4 (modo verificável + solver)."""

    registro_sem_pista: ResultadoRegistroEstado
    registro_com_pista: ResultadoRegistroEstado
    registro_equivalente: ResultadoRegistroEstado
    comparacao_distintos: ComparacaoEstados
    comparacao_equivalentes: ComparacaoEstados
    resultado_bfs: ResultadoBusca
    resultado_dfs: ResultadoBusca
    prova_chaves_distintas: bool
    prova_acoes_diferentes: bool
    prova_duplicado_barrado: bool
    prova_solver_bfs: bool
    prova_solver_dfs: bool
    aprovado: bool
    avl_ascii: str

    def to_dict(self) -> dict[str, Any]:
        """Serializa o relatório da prova completa da Fase 4."""
        return {
            "registro_sem_pista": self.registro_sem_pista.to_dict(),
            "registro_com_pista": self.registro_com_pista.to_dict(),
            "registro_equivalente": self.registro_equivalente.to_dict(),
            "comparacao_distintos": self.comparacao_distintos.to_dict(),
            "comparacao_equivalentes": self.comparacao_equivalentes.to_dict(),
            "resultado_bfs": self.resultado_bfs.to_dict(),
            "resultado_dfs": self.resultado_dfs.to_dict(),
            "prova_chaves_distintas": self.prova_chaves_distintas,
            "prova_acoes_diferentes": self.prova_acoes_diferentes,
            "prova_duplicado_barrado": self.prova_duplicado_barrado,
            "prova_solver_bfs": self.prova_solver_bfs,
            "prova_solver_dfs": self.prova_solver_dfs,
            "aprovado": self.aprovado,
            "avl_ascii": self.avl_ascii,
        }


@dataclass(frozen=True)
class EvidenciaRotacao:
    """Captura técnica de uma sequência curta que provoca uma rotação AVL específica."""

    tipo: str
    descricao_cenario: str
    sequencia_insercao: tuple[int, ...]
    chave_gatilho: int
    ascii_antes_insercao: str
    ascii_antes_rotacao: str
    ascii_depois_rotacao: str
    altura_final: int
    total_rotacoes: int
    rotacoes_por_tipo: dict[str, int]
    historico_rotacoes: tuple[RegistroRotacao, ...]

    def to_dict(self) -> dict[str, Any]:
        """Serializa a evidência de rotação para relatório técnico e UI."""
        return {
            "tipo": self.tipo,
            "descricao_cenario": self.descricao_cenario,
            "sequencia_insercao": list(self.sequencia_insercao),
            "chave_gatilho": self.chave_gatilho,
            "ascii_antes_insercao": self.ascii_antes_insercao,
            "ascii_antes_rotacao": self.ascii_antes_rotacao,
            "ascii_depois_rotacao": self.ascii_depois_rotacao,
            "altura_final": self.altura_final,
            "total_rotacoes": self.total_rotacoes,
            "rotacoes_por_tipo": dict(self.rotacoes_por_tipo),
            "historico_rotacoes": [r.to_dict() for r in self.historico_rotacoes],
        }


@dataclass(frozen=True)
class EvidenciaBuscaAVL:
    """Resultado verificável de uma consulta pontual na Árvore AVL."""

    chave_buscada: Any
    encontrada: bool
    valor_encontrado: Any
    altura_no: int | None
    fator_balanceamento_no: int | None

    def to_dict(self) -> dict[str, Any]:
        """Serializa a evidência de busca."""
        return {
            "chave_buscada": self.chave_buscada,
            "encontrada": self.encontrada,
            "valor_encontrado": self.valor_encontrado,
            "altura_no": self.altura_no,
            "fator_balanceamento_no": self.fator_balanceamento_no,
        }


@dataclass(frozen=True)
class DemonstracaoTecnicaAVL:
    """Conjunto de evidências técnicas das 4 rotações (LL, RR, LR, RL) e buscas na AVL."""

    rotacoes: dict[str, EvidenciaRotacao]
    arvore_consulta_ascii: str
    busca_existente: EvidenciaBuscaAVL
    busca_inexistente: EvidenciaBuscaAVL

    def to_dict(self) -> dict[str, Any]:
        """Serializa todas as evidências técnicas para o relatório final e UI."""
        return {
            "rotacoes": {tipo: ev.to_dict() for tipo, ev in self.rotacoes.items()},
            "arvore_consulta_ascii": self.arvore_consulta_ascii,
            "busca_existente": self.busca_existente.to_dict(),
            "busca_inexistente": self.busca_inexistente.to_dict(),
        }


def criar_configuracoes_desafio_fase4(
    vertice: str = VERTICE_DESAFIO_PADRAO,
) -> tuple[Estado, Estado, Estado]:
    """Cria as três configurações canônicas do desafio 'O estado que parece igual'.

    Retorna `(estado_sem_pista, estado_com_pista, estado_equivalente)`:
    - `estado_sem_pista`: agente em `vertice` sem `pista_autenticacao` (ex.: `A -> F`).
    - `estado_com_pista`: agente no mesmo `vertice` COM `pista_autenticacao` (ex.: `A -> F -> D -> F`).
    - `estado_equivalente`: agente no mesmo `vertice` sem `pista_autenticacao`, com
      energia/custo diferentes (ex.: rota mais longa `A -> B -> F`), gerando a
      mesma chave canônica de `estado_sem_pista` para ser barrado pela AVL.
    """
    estado_sem_pista = Estado(
        posicao_atual=vertice,
        pistas_coletadas=(),
        portas_liberadas=(),
        energia_restante=23,
        custo_acumulado=2,
    )
    estado_com_pista = Estado(
        posicao_atual=vertice,
        pistas_coletadas=(PISTA_AUTENTICACAO,),
        portas_liberadas=(),
        energia_restante=19,
        custo_acumulado=6,
    )
    estado_equivalente = Estado(
        posicao_atual=vertice,
        pistas_coletadas=(),
        portas_liberadas=(),
        energia_restante=19,
        custo_acumulado=6,
    )
    return (estado_sem_pista, estado_com_pista, estado_equivalente)


class Fase4CofreEstados:
    """Controlador da Fase 4 (O Cofre dos Estados — 'O estado que parece igual')."""

    def __init__(
        self,
        grafo: Grafo | None = None,
        vertice_foco: str = VERTICE_DESAFIO_PADRAO,
        destino_final: str = DESTINO_PADRAO,
    ) -> None:
        self._grafo: Grafo = grafo if grafo is not None else criar_mapa_veridia()
        if not self._grafo.existe_vertice(vertice_foco):
            raise ValueError(f"Vértice foco '{vertice_foco}' não existe no grafo.")
        if not self._grafo.existe_vertice(destino_final):
            raise ValueError(f"Destino final '{destino_final}' não existe no grafo.")

        self._vertice_foco: str = vertice_foco
        self._destino_final: str = destino_final
        self._acao_acesso_destino: str = f"{vertice_foco}->{destino_final}"

        self._avl: ArvoreAVL[ChaveEstado, Estado] = ArvoreAVL(
            registrar_snapshots_rotacao=True
        )
        self._estados_registrados: list[Estado] = []
        self._tentativas_totais: int = 0
        self._duplicados_bloqueados: int = 0

        # Marcos de comprovação interativa do enigma da Fase 4
        self._provou_foco_sem_pista: bool = False
        self._provou_foco_com_pista: bool = False
        self._provou_bloqueio_duplicado: bool = False

    @property
    def grafo(self) -> Grafo:
        """Retorna o grafo utilizado nas regras de transição da Fase 4."""
        return self._grafo

    @property
    def avl(self) -> ArvoreAVL[ChaveEstado, Estado]:
        """Retorna a Árvore AVL de estados registrados no cofre."""
        return self._avl

    @property
    def vertice_foco(self) -> str:
        """Retorna o vértice central do enigma (por padrão `F`)."""
        return self._vertice_foco

    @property
    def destino_final(self) -> str:
        """Retorna o vértice de destino protegido por porta (por padrão `H`)."""
        return self._destino_final

    def acoes_permitidas(self, estado: Estado) -> list[str]:
        """Lista as ações válidas a partir de `estado` segundo `gerar_sucessores`."""
        return [acao for acao, _ in gerar_sucessores(estado, self._grafo)]

    def registrar_estado(self, estado: Estado) -> ResultadoRegistroEstado:
        """Tenta registrar `estado` no Cofre AVL usando `estado.chave_estado()`.

        Se a chave ainda não existir, insere na AVL e avalia os marcos de distinção
        entre configurações com e sem `pista_autenticacao`. Se a chave já existir,
        barra o estado como repetido sem duplicar na árvore.
        """
        self._tentativas_totais += 1
        chave = estado.chave_estado()
        acoes = tuple(self.acoes_permitidas(estado))
        permite_destino = self._acao_acesso_destino in acoes

        ja_existia = self._avl.contem(chave)
        inseriu = self._avl.inserir(chave, estado)

        if ja_existia or not inseriu:
            self._duplicados_bloqueados += 1
            self._provou_bloqueio_duplicado = True
            mensagem = (
                f"Estado repetido barrado pela AVL: chave '{estado.chave_textual()}' "
                f"já está registrada no cofre (nenhuma duplicação permitida)."
            )
            return ResultadoRegistroEstado(
                aceito=False,
                duplicado=True,
                chave=chave,
                chave_textual=estado.chave_textual(),
                acoes_permitidas=acoes,
                permite_acesso_destino=permite_destino,
                mensagem=mensagem,
                avl_nos=self._avl.total_nos,
                avl_altura=self._avl.altura(),
                avl_total_rotacoes=self._avl.total_rotacoes,
            )

        self._estados_registrados.append(estado)
        if estado.posicao_atual == self._vertice_foco:
            if estado.possui_pista(PISTA_AUTENTICACAO) and permite_destino:
                self._provou_foco_com_pista = True
            elif not estado.possui_pista(PISTA_AUTENTICACAO) and not permite_destino:
                self._provou_foco_sem_pista = True

        status_porta = (
            f"ação '{self._acao_acesso_destino}' LIBERADA"
            if permite_destino
            else f"ação '{self._acao_acesso_destino}' BLOQUEADA"
        )
        mensagem = (
            f"Estado novo aceito na AVL: chave '{estado.chave_textual()}' "
            f"({status_porta}; {len(acoes)} ações válidas)."
        )
        return ResultadoRegistroEstado(
            aceito=True,
            duplicado=False,
            chave=chave,
            chave_textual=estado.chave_textual(),
            acoes_permitidas=acoes,
            permite_acesso_destino=permite_destino,
            mensagem=mensagem,
            avl_nos=self._avl.total_nos,
            avl_altura=self._avl.altura(),
            avl_total_rotacoes=self._avl.total_rotacoes,
        )

    def comparar_configuracoes(
        self,
        estado_a: Estado,
        estado_b: Estado,
    ) -> ComparacaoEstados:
        """Compara formalmente duas configurações de estado quanto a chaves e ações."""
        mesmo_vertice = estado_a.posicao_atual == estado_b.posicao_atual
        chave_a = estado_a.chave_estado()
        chave_b = estado_b.chave_estado()
        chaves_distintas = chave_a != chave_b

        acoes_a = tuple(self.acoes_permitidas(estado_a))
        acoes_b = tuple(self.acoes_permitidas(estado_b))
        acoes_exclusivas_a = tuple(a for a in acoes_a if a not in acoes_b)
        acoes_exclusivas_b = tuple(b for b in acoes_b if b not in acoes_a)
        permitem_acoes_diferentes = bool(acoes_exclusivas_a or acoes_exclusivas_b)

        if mesmo_vertice and chaves_distintas:
            resumo = (
                f"Mesmo vértice '{estado_a.posicao_atual}', mas chaves canônicas DISTINTAS "
                f"na AVL ('{estado_a.chave_textual()}' vs '{estado_b.chave_textual()}'). "
                f"Diferença de ações: exclusivas A={list(acoes_exclusivas_a)}, "
                f"exclusivas B={list(acoes_exclusivas_b)}."
            )
        elif not chaves_distintas:
            resumo = (
                f"Configurações EQUIVALENTES no vértice '{estado_a.posicao_atual}': "
                f"geram exatamente a mesma chave canônica '{estado_a.chave_textual()}' "
                f"e devem ser barradas como repetidas pela AVL."
            )
        else:
            resumo = (
                f"Configurações em vértices distintos ('{estado_a.posicao_atual}' vs "
                f"'{estado_b.posicao_atual}') com chaves distintas na AVL."
            )

        return ComparacaoEstados(
            estado_a=estado_a,
            estado_b=estado_b,
            mesmo_vertice=mesmo_vertice,
            chave_a=chave_a,
            chave_b=chave_b,
            chaves_distintas=chaves_distintas,
            acoes_a=acoes_a,
            acoes_b=acoes_b,
            acoes_exclusivas_a=acoes_exclusivas_a,
            acoes_exclusivas_b=acoes_exclusivas_b,
            permitem_acoes_diferentes=permitem_acoes_diferentes,
            resumo=resumo,
        )

    def esta_concluida(self) -> bool:
        """Retorna True quando os 3 marcos do desafio do Cofre dos Estados foram provados."""
        return (
            self._provou_foco_sem_pista
            and self._provou_foco_com_pista
            and self._provou_bloqueio_duplicado
        )

    def executar_prova_cofre(self) -> ResultadoProvaCofre:
        """Executa a verificação completa da Fase 4 (cofre interativo + BFS/DFS com AVL)."""
        self.reiniciar()
        estado_sem_pista, estado_com_pista, estado_equivalente = (
            criar_configuracoes_desafio_fase4(self._vertice_foco)
        )

        reg_sem_pista = self.registrar_estado(estado_sem_pista)
        reg_com_pista = self.registrar_estado(estado_com_pista)
        reg_equivalente = self.registrar_estado(estado_equivalente)

        comp_distintos = self.comparar_configuracoes(estado_sem_pista, estado_com_pista)
        comp_equivalentes = self.comparar_configuracoes(estado_sem_pista, estado_equivalente)

        # Valida com o solver real da Fase 3 conectado à Árvore AVL
        fase3 = Fase3MapaSecoes(grafo=self._grafo, destino=self._destino_final)
        estado_inicial = fase3.criar_estado_inicial()

        ctrl_bfs = ControladorVisitadosAVL()
        res_bfs = buscar_bfs(
            estado_inicial,
            fase3.eh_objetivo,
            fase3.gerar_sucessores,
            controlador_visitados=ctrl_bfs,
        )

        ctrl_dfs = ControladorVisitadosAVL()
        res_dfs = buscar_dfs_recursiva(
            estado_inicial,
            fase3.eh_objetivo,
            fase3.gerar_sucessores,
            controlador_visitados=ctrl_dfs,
        )

        # Verifica se BFS e DFS encontraram o destino evitando duplicados via AVL
        chaves_f_bfs = [
            e.chave_estado() for e in res_bfs.ordem_visita if e.posicao_atual == self._vertice_foco
        ]
        prova_solver_bfs = (
            res_bfs.encontrou
            and res_bfs.avl_nos > 0
            and res_bfs.avl_altura > 0
            and res_bfs.estados_repetidos_evitados > 0
            and len(chaves_f_bfs) >= 2
            and ctrl_bfs.arvore.validar_invariantes()
        )
        prova_solver_dfs = (
            res_dfs.encontrou
            and res_dfs.avl_nos > 0
            and res_dfs.avl_altura > 0
            and res_dfs.estados_repetidos_evitados > 0
            and ctrl_dfs.arvore.validar_invariantes()
        )

        prova_chaves_distintas = (
            reg_sem_pista.aceito
            and reg_com_pista.aceito
            and comp_distintos.mesmo_vertice
            and comp_distintos.chaves_distintas
        )
        prova_acoes_diferentes = (
            not reg_sem_pista.permite_acesso_destino
            and reg_com_pista.permite_acesso_destino
            and comp_distintos.permitem_acoes_diferentes
            and self._acao_acesso_destino in comp_distintos.acoes_exclusivas_b
        )
        prova_duplicado_barrado = (
            not reg_equivalente.aceito
            and reg_equivalente.duplicado
            and not comp_equivalentes.chaves_distintas
        )
        aprovado = (
            prova_chaves_distintas
            and prova_acoes_diferentes
            and prova_duplicado_barrado
            and prova_solver_bfs
            and prova_solver_dfs
            and self.esta_concluida()
        )

        return ResultadoProvaCofre(
            registro_sem_pista=reg_sem_pista,
            registro_com_pista=reg_com_pista,
            registro_equivalente=reg_equivalente,
            comparacao_distintos=comp_distintos,
            comparacao_equivalentes=comp_equivalentes,
            resultado_bfs=res_bfs,
            resultado_dfs=res_dfs,
            prova_chaves_distintas=prova_chaves_distintas,
            prova_acoes_diferentes=prova_acoes_diferentes,
            prova_duplicado_barrado=prova_duplicado_barrado,
            prova_solver_bfs=prova_solver_bfs,
            prova_solver_dfs=prova_solver_dfs,
            aprovado=aprovado,
            avl_ascii=self.renderizar_avl_ascii(),
        )

    def renderizar_avl_ascii(self) -> str:
        """Retorna a visualização ASCII da Árvore AVL atual do Cofre de Estados."""
        return self._avl.renderizar_ascii(formatar_chave=_formatar_chave_estado_ascii)

    def reiniciar(self) -> tuple[bool, str]:
        """Limpa o Cofre dos Estados e reinicia os marcos e métricas da Fase 4."""
        self._avl = ArvoreAVL(registrar_snapshots_rotacao=True)
        self._estados_registrados = []
        self._tentativas_totais = 0
        self._duplicados_bloqueados = 0
        self._provou_foco_sem_pista = False
        self._provou_foco_com_pista = False
        self._provou_bloqueio_duplicado = False
        return (True, "Fase 4 reiniciada: Cofre dos Estados (AVL) esvaziado.")

    def obter_resumo(self) -> dict[str, Any]:
        """Retorna um resumo estruturado do estado atual da Fase 4 para relatórios e UI."""
        return {
            "vertice_foco": self._vertice_foco,
            "destino_final": self._destino_final,
            "concluida": self.esta_concluida(),
            "marcos": {
                "provou_foco_sem_pista": self._provou_foco_sem_pista,
                "provou_foco_com_pista": self._provou_foco_com_pista,
                "provou_bloqueio_duplicado": self._provou_bloqueio_duplicado,
            },
            "metricas": {
                "tentativas_totais": self._tentativas_totais,
                "estados_distintos_avl": self._avl.total_nos,
                "duplicados_bloqueados": self._duplicados_bloqueados,
                "avl_altura": self._avl.altura(),
                "avl_total_rotacoes": self._avl.total_rotacoes,
                "avl_rotacoes_por_tipo": self._avl.rotacoes_por_tipo,
            },
            "avl_ascii": self.renderizar_avl_ascii(),
        }


def gerar_demonstracao_tecnica_avl() -> DemonstracaoTecnicaAVL:
    """Executa evidências técnicas das 4 rotações AVL (LL, RR, LR, RL) e de busca.

    Para cada tipo de rotação, insere uma sequência curta de 3 chaves capturando:
    - O desenho ASCII antes da inserção gatilho;
    - O desenho ASCII imediatamente antes da rotação (evidenciando `|FB| = 2`);
    - O desenho ASCII imediatamente após a rotação (evidenciando rebalanceamento).

    Em seguida, constrói uma AVL de consulta com 5 chaves e executa uma busca
    por chave existente (`30`) e uma busca por chave inexistente (`99`).
    """
    evidencias_rotacoes: dict[str, EvidenciaRotacao] = {}

    for tipo, sequencia, descricao in SEQUENCIAS_ROTACOES_AVL:
        avl: ArvoreAVL[int, str] = ArvoreAVL(registrar_snapshots_rotacao=True)
        for chave in sequencia[:-1]:
            avl.inserir(chave, f"VRD-ESTADO-{chave}")

        ascii_antes_insercao = avl.renderizar_ascii()
        chave_gatilho = sequencia[-1]
        avl.inserir(chave_gatilho, f"VRD-ESTADO-{chave_gatilho}")

        historico = tuple(avl.historico_rotacoes)
        ascii_antes_rotacao = (
            historico[-1].subarvore_antes_ascii
            if historico and historico[-1].subarvore_antes_ascii is not None
            else ascii_antes_insercao
        )
        ascii_depois_rotacao = avl.renderizar_ascii()

        evidencias_rotacoes[tipo] = EvidenciaRotacao(
            tipo=tipo,
            descricao_cenario=descricao,
            sequencia_insercao=sequencia,
            chave_gatilho=chave_gatilho,
            ascii_antes_insercao=ascii_antes_insercao,
            ascii_antes_rotacao=ascii_antes_rotacao,
            ascii_depois_rotacao=ascii_depois_rotacao,
            altura_final=avl.altura(),
            total_rotacoes=avl.total_rotacoes,
            rotacoes_por_tipo=avl.rotacoes_por_tipo,
            historico_rotacoes=historico,
        )

    # Evidência de buscas (chave existente e chave inexistente)
    avl_consulta: ArvoreAVL[int, str] = ArvoreAVL()
    amostras = (
        (10, "VRD-SEC-010"),
        (20, "VRD-SEC-020"),
        (30, "VRD-SEC-030"),
        (40, "VRD-SEC-040"),
        (50, "VRD-SEC-050"),
    )
    for chave, valor in amostras:
        avl_consulta.inserir(chave, valor)

    no_existente = avl_consulta.buscar(30)
    busca_existente = EvidenciaBuscaAVL(
        chave_buscada=30,
        encontrada=no_existente is not None,
        valor_encontrado=no_existente.valor if no_existente is not None else None,
        altura_no=no_existente.altura if no_existente is not None else None,
        fator_balanceamento_no=(
            avl_consulta.fator_balanceamento(no_existente)
            if no_existente is not None
            else None
        ),
    )

    no_inexistente = avl_consulta.buscar(99)
    busca_inexistente = EvidenciaBuscaAVL(
        chave_buscada=99,
        encontrada=no_inexistente is not None,
        valor_encontrado=no_inexistente.valor if no_inexistente is not None else None,
        altura_no=no_inexistente.altura if no_inexistente is not None else None,
        fator_balanceamento_no=(
            avl_consulta.fator_balanceamento(no_inexistente)
            if no_inexistente is not None
            else None
        ),
    )

    return DemonstracaoTecnicaAVL(
        rotacoes=evidencias_rotacoes,
        arvore_consulta_ascii=avl_consulta.renderizar_ascii(),
        busca_existente=busca_existente,
        busca_inexistente=busca_inexistente,
    )
