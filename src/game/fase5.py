"""Regras da Fase 5: A Auditoria Final e Motor Integrado de Sessão (Verídia, 2042).

Integra todo o fluxo do jogo Urna Lógica:
- Etapa 1: Geração determinística de lote com `seed` e ordenação própria.
- Etapa 2: Triagem de evidências com `Fila`, `Pilha` e `ListaDuplamenteLigada`.
- Etapa 3 e 4: Percurso no mapa com regras formais (`gerar_sucessores`) e
  indexação de estados visitados na Árvore AVL (`ControladorVisitadosAVL`).
- Etapa 5: Comparativo BFS vs. DFS Recursiva em dois cenários distintos
  (**Cenário Padrão — 8 vértices** e **Cenário Expandido — 14 vértices**),
  com verificação de equivalência frente ao modo manual e ordenação obrigatória
  do relatório final via `merge_sort` ou `quick_sort` de `src/algorithms/ordenacao.py`.

Também disponibiliza `GerenciadorSessaoJogo`, responsável pelos **5 Selos de
Auditoria** e pelo controle independente de cada fase (RF02), garantindo que a
camada `src/ui/app.py` apenas renderize e acione métodos do motor do jogo.
"""

from __future__ import annotations

from dataclasses import dataclass
import time
from typing import Any, Callable, Sequence

from src.algorithms.busca import (
    ControladorVisitadosAVL,
    ResultadoBusca,
    buscar_bfs,
    buscar_dfs_recursiva,
)
from src.algorithms.ordenacao import (
    ResultadoOrdenacao,
    bubble_sort,
    merge_sort,
    quick_sort,
)
from src.game.fase1 import Fase1ArquivoEmbaralhado
from src.game.fase2 import (
    EVIDENCIAS_INICIAIS,
    SEQUENCIA_ALVO_PADRAO,
    Fase2Triagem,
)
from src.game.fase3 import (
    DESTINO_PADRAO,
    ENERGIA_INICIAL_PADRAO,
    ORIGEM_PADRAO,
    PISTA_AUTENTICACAO,
    PISTA_SEQUENCIA,
    PORTA_ARQUIVO_OESTE,
    PORTA_CENTRO_VALIDACAO,
    Fase3MapaSecoes,
    criar_mapa_veridia,
)
from src.game.fase4 import Fase4CofreEstados
from src.game.gerador import gerar_registros
from src.structures.grafo import Grafo

CENARIO_PADRAO_ID = "padrao"
CENARIO_EXPANDIDO_ID = "expandido"

DESTINO_EXPANDIDO = "N"
ENERGIA_INICIAL_EXPANDIDO = 55

PISTA_SELO_COFRE = "pista_selo_cofre"
PORTA_CAMARA_LACRES = "porta_camara_lacres"
PORTA_CORREDOR_CONFERENCIA = "porta_corredor_conferencia"
PORTA_COFRE_VERIFICACAO = "porta_cofre_verificacao"

ALGORITMOS_ORDENACAO_RELATORIO: dict[str, Callable[..., ResultadoOrdenacao[Any]]] = {
    "merge_sort": merge_sort,
    "quick_sort": quick_sort,
}

ALGORITMOS_ORDENACAO_LOTE: dict[str, Callable[..., ResultadoOrdenacao[Any]]] = {
    "bubble_sort": bubble_sort,
    "merge_sort": merge_sort,
    "quick_sort": quick_sort,
}

SELOS_AUDITORIA_DEFINICAO: tuple[tuple[str, str, str], ...] = (
    ("fase1", "Selo 1 — Arquivo Ordenado", "Fase 1: O Arquivo Embaralhado"),
    ("fase2", "Selo 2 — Custódia Validada", "Fase 2: A Central de Triagem"),
    ("fase3", "Selo 3 — Rota Autenticada", "Fase 3: O Mapa das Seções"),
    ("fase4", "Selo 4 — Cofre Balanceado", "Fase 4: O Cofre dos Estados (AVL)"),
    ("fase5", "Selo 5 — Auditoria Certificada", "Fase 5: A Auditoria Final"),
)


@dataclass(frozen=True)
class CenarioMapa:
    """Definição imutável de um cenário de mapa para auditoria e comparação BFS/DFS."""

    id_cenario: str
    nome: str
    descricao: str
    grafo: Grafo
    origem: str
    destino: str
    energia_inicial: int
    pistas_disponiveis: tuple[str, ...]

    @property
    def total_vertices(self) -> int:
        """Retorna a quantidade de vértices do mapa."""
        return self.grafo.total_vertices

    @property
    def total_arestas(self) -> int:
        """Retorna a quantidade de conexões cadastradas no mapa."""
        return self.grafo.total_arestas

    def to_dict(self) -> dict[str, Any]:
        """Serializa metadados do cenário para relatórios e interface."""
        return {
            "id_cenario": self.id_cenario,
            "nome": self.nome,
            "descricao": self.descricao,
            "origem": self.origem,
            "destino": self.destino,
            "energia_inicial": self.energia_inicial,
            "total_vertices": self.total_vertices,
            "total_arestas": self.total_arestas,
            "pistas_disponiveis": list(self.pistas_disponiveis),
        }


def criar_mapa_veridia_expandido() -> Grafo:
    """Constrói o Cenário Expandido de Verídia (14 vértices `A..N`, 3 pistas e múltiplos bloqueios).

    Regras topológicas verificáveis:
    1. A entrada em `G` (Arquivo Oeste) e `K` (Câmara de Lacres) exige `pista_sequencia`
       (obtida em `E`, Unidade Oeste). Em `K` obtém-se `pista_selo_cofre`.
    2. A entrada em `H` (Centro de Validação) e `L` (Corredor de Conferência) exige
       `pista_autenticacao` (obtida em `D`, Unidade Leste).
    3. A entrada em `M` (Antecâmara do Cofre) exige `pista_autenticacao` e a entrada
       final em `N` (Cofre de Verificação Final) exige `pista_selo_cofre`.
    4. Atalhos diretos (`A -> F -> H -> N` ou `A -> F -> M -> N`) permanecem bloqueados
       até que o agente obtenha as credenciais exigidas pelas portas.
    """
    grafo = Grafo(direcionado=False)

    # 14 vértices fictícios do Complexo Metropolitano de Verídia (2042)
    grafo.adicionar_vertice(
        "A",
        nome="Central de Auditoria",
        descricao="Ponto inicial da auditoria geral de Verídia.",
    )
    grafo.adicionar_vertice(
        "B",
        nome="Arquivo Norte",
        descricao="Ala norte de conferência de lotes e boletins.",
    )
    grafo.adicionar_vertice(
        "C",
        nome="Arquivo Sul",
        descricao="Ala sul de triagem de registros de seção.",
    )
    grafo.adicionar_vertice(
        "D",
        nome="Unidade Leste",
        descricao="Estação técnica leste com a credencial de autenticação.",
        pista_disponivel=PISTA_AUTENTICACAO,
    )
    grafo.adicionar_vertice(
        "E",
        nome="Unidade Oeste",
        descricao="Estação oeste com a credencial de sequência de custódia.",
        pista_disponivel=PISTA_SEQUENCIA,
    )
    grafo.adicionar_vertice(
        "F",
        nome="Posto Intermediário",
        descricao="Entroncamento central que liga as alas norte, sul e restritas.",
    )
    grafo.adicionar_vertice(
        "G",
        nome="Arquivo Oeste",
        descricao="Setor restrito oeste (exige pista_sequencia).",
    )
    grafo.adicionar_vertice(
        "H",
        nome="Centro de Validação",
        descricao="Centro regional de validação (exige pista_autenticacao).",
    )
    grafo.adicionar_vertice(
        "I",
        nome="Galeria de Lacres Norte",
        descricao="Passagem técnica norte com rota alternativa para Unidade Leste.",
    )
    grafo.adicionar_vertice(
        "J",
        nome="Setor de Protocolos Sul",
        descricao="Passagem técnica sul com acesso à Unidade Oeste e à Câmara de Lacres.",
    )
    grafo.adicionar_vertice(
        "K",
        nome="Câmara de Lacres",
        descricao="Sala restrita que guarda a credencial do cofre final (exige pista_sequencia).",
        pista_disponivel=PISTA_SELO_COFRE,
    )
    grafo.adicionar_vertice(
        "L",
        nome="Corredor de Conferência",
        descricao="Corredor protegido de auditoria rumo à Antecâmara (exige pista_autenticacao).",
    )
    grafo.adicionar_vertice(
        "M",
        nome="Antecâmara do Cofre",
        descricao="Sala de contenção antes do Cofre de Verificação Final (exige pista_autenticacao).",
    )
    grafo.adicionar_vertice(
        "N",
        nome="Cofre de Verificação Final",
        descricao="Destino final da auditoria geral de Verídia (exige pista_selo_cofre).",
    )

    # Conexões livres (bifurcações, rotas alternativas e ciclos)
    grafo.adicionar_aresta("A", "B", custo_energia=2)
    grafo.adicionar_aresta("A", "C", custo_energia=2)
    grafo.adicionar_aresta("A", "F", custo_energia=2)
    grafo.adicionar_aresta("B", "I", custo_energia=2)
    grafo.adicionar_aresta("B", "D", custo_energia=3)
    grafo.adicionar_aresta("B", "F", custo_energia=2)
    grafo.adicionar_aresta("I", "D", custo_energia=2)
    grafo.adicionar_aresta("C", "J", custo_energia=2)
    grafo.adicionar_aresta("C", "E", custo_energia=2)
    grafo.adicionar_aresta("C", "F", custo_energia=2)
    grafo.adicionar_aresta("J", "E", custo_energia=2)
    grafo.adicionar_aresta("D", "F", custo_energia=2)
    grafo.adicionar_aresta("E", "F", custo_energia=2)

    # Camada 1 de bloqueio (exige pista_sequencia): acesso a G e K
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
    grafo.adicionar_aresta(
        "G",
        "K",
        custo_energia=2,
        condicao_pista=PISTA_SEQUENCIA,
        porta_id=PORTA_CAMARA_LACRES,
    )
    grafo.adicionar_aresta(
        "J",
        "K",
        custo_energia=3,
        condicao_pista=PISTA_SEQUENCIA,
        porta_id=PORTA_CAMARA_LACRES,
    )

    # Camada 2 de bloqueio (exige pista_autenticacao): acesso a H, L e M
    grafo.adicionar_aresta(
        "F",
        "H",
        custo_energia=2,
        condicao_pista=PISTA_AUTENTICACAO,
        porta_id=PORTA_CENTRO_VALIDACAO,
    )
    grafo.adicionar_aresta(
        "D",
        "L",
        custo_energia=2,
        condicao_pista=PISTA_AUTENTICACAO,
        porta_id=PORTA_CORREDOR_CONFERENCIA,
    )
    grafo.adicionar_aresta(
        "I",
        "L",
        custo_energia=3,
        condicao_pista=PISTA_AUTENTICACAO,
        porta_id=PORTA_CORREDOR_CONFERENCIA,
    )
    grafo.adicionar_aresta(
        "H",
        "L",
        custo_energia=2,
        condicao_pista=PISTA_AUTENTICACAO,
        porta_id=PORTA_CORREDOR_CONFERENCIA,
    )
    grafo.adicionar_aresta(
        "H",
        "M",
        custo_energia=2,
        condicao_pista=PISTA_AUTENTICACAO,
        porta_id=PORTA_CENTRO_VALIDACAO,
    )
    grafo.adicionar_aresta(
        "L",
        "M",
        custo_energia=2,
        condicao_pista=PISTA_AUTENTICACAO,
        porta_id=PORTA_CORREDOR_CONFERENCIA,
    )

    # Ligação controlada entre alas restritas G <-> H (direções assimétricas)
    grafo.adicionar_aresta(
        "G",
        "H",
        custo_energia=2,
        condicao_pista=PISTA_AUTENTICACAO,
        bidirecional=False,
        porta_id=PORTA_CENTRO_VALIDACAO,
    )
    grafo.adicionar_aresta(
        "H",
        "G",
        custo_energia=2,
        condicao_pista=PISTA_SEQUENCIA,
        bidirecional=False,
        porta_id=PORTA_ARQUIVO_OESTE,
    )

    # Camada 3 de bloqueio (exige pista_selo_cofre): entrada final em N (Cofre de Verificação)
    grafo.adicionar_aresta(
        "M",
        "N",
        custo_energia=2,
        condicao_pista=PISTA_SELO_COFRE,
        porta_id=PORTA_COFRE_VERIFICACAO,
    )
    grafo.adicionar_aresta(
        "H",
        "N",
        custo_energia=3,
        condicao_pista=PISTA_SELO_COFRE,
        porta_id=PORTA_COFRE_VERIFICACAO,
    )

    return grafo


def obter_cenarios_fase5() -> dict[str, CenarioMapa]:
    """Retorna os dois cenários oficiais da Fase 5 (Padrão 8 vértices e Expandido 14 vértices)."""
    mapa_padrao = criar_mapa_veridia()
    mapa_expandido = criar_mapa_veridia_expandido()
    return {
        CENARIO_PADRAO_ID: CenarioMapa(
            id_cenario=CENARIO_PADRAO_ID,
            nome="Cenário Padrão — Rede Central (8 vértices)",
            descricao=(
                "Mapa oficial de 8 vértices (A..H) e 13 conexões com 2 pistas e bloqueio "
                "no Centro de Validação (H) e Arquivo Oeste (G)."
            ),
            grafo=mapa_padrao,
            origem=ORIGEM_PADRAO,
            destino=DESTINO_PADRAO,
            energia_inicial=ENERGIA_INICIAL_PADRAO,
            pistas_disponiveis=(PISTA_AUTENTICACAO, PISTA_SEQUENCIA),
        ),
        CENARIO_EXPANDIDO_ID: CenarioMapa(
            id_cenario=CENARIO_EXPANDIDO_ID,
            nome="Cenário Expandido — Complexo Metropolitano (14 vértices)",
            descricao=(
                "Mapa ampliado de 14 vértices (A..N) com 3 camadas encadeadas de bloqueios "
                "(pista_sequencia -> pista_selo_cofre + pista_autenticacao) até o Cofre Final (N)."
            ),
            grafo=mapa_expandido,
            origem=ORIGEM_PADRAO,
            destino=DESTINO_EXPANDIDO,
            energia_inicial=ENERGIA_INICIAL_EXPANDIDO,
            pistas_disponiveis=(PISTA_AUTENTICACAO, PISTA_SEQUENCIA, PISTA_SELO_COFRE),
        ),
    }


@dataclass(frozen=True)
class ItemEvidenciaRelatorio:
    """Registro de evidência de execução de solver em um cenário da Fase 5."""

    codigo: str
    cenario_id: str
    cenario_nome: str
    algoritmo: str
    encontrou: bool
    caminho: tuple[str, ...]
    passos: int
    custo_energia: int
    energia_restante: int
    estados_explorados: int
    estados_repetidos_evitados: int
    tamanho_max_estrutura: int
    avl_nos: int
    avl_altura: int
    avl_total_rotacoes: int
    avl_rotacoes_por_tipo: dict[str, int]
    tempo_ms: float
    avl_valida: bool
    validado_modo_manual: bool
    pistas_coletadas_finais: tuple[str, ...]
    portas_liberadas_finais: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        """Serializa o item de evidência para tabelas, relatórios e UI."""
        return {
            "codigo": self.codigo,
            "cenario_id": self.cenario_id,
            "cenario_nome": self.cenario_nome,
            "algoritmo": self.algoritmo,
            "encontrou": self.encontrou,
            "caminho": list(self.caminho),
            "caminho_texto": " -> ".join(self.caminho),
            "passos": self.passos,
            "custo_energia": self.custo_energia,
            "energia_restante": self.energia_restante,
            "estados_explorados": self.estados_explorados,
            "estados_repetidos_evitados": self.estados_repetidos_evitados,
            "tamanho_max_estrutura": self.tamanho_max_estrutura,
            "avl_nos": self.avl_nos,
            "avl_altura": self.avl_altura,
            "avl_total_rotacoes": self.avl_total_rotacoes,
            "avl_rotacoes_por_tipo": dict(self.avl_rotacoes_por_tipo),
            "tempo_ms": self.tempo_ms,
            "avl_valida": self.avl_valida,
            "validado_modo_manual": self.validado_modo_manual,
            "pistas_coletadas_finais": list(self.pistas_coletadas_finais),
            "portas_liberadas_finais": list(self.portas_liberadas_finais),
        }


CRITERIOS_RELATORIO_FASE5: dict[str, tuple[str, Callable[[ItemEvidenciaRelatorio], Any]]] = {
    "custo_energia": (
        "Custo de Energia (crescente)",
        lambda item: (item.custo_energia, item.passos, item.tempo_ms, item.codigo),
    ),
    "tempo_ms": (
        "Tempo de Execução em ms (crescente)",
        lambda item: (item.tempo_ms, item.estados_explorados, item.codigo),
    ),
    "estados_explorados": (
        "Estados Explorados (crescente)",
        lambda item: (item.estados_explorados, item.custo_energia, item.codigo),
    ),
    "passos": (
        "Quantidade de Passos no Caminho (crescente)",
        lambda item: (item.passos, item.custo_energia, item.codigo),
    ),
    "avl_total_rotacoes": (
        "Rotações da AVL (crescente)",
        lambda item: (item.avl_total_rotacoes, item.avl_altura, item.codigo),
    ),
}


@dataclass(frozen=True)
class RelatorioAuditoriaFinal:
    """Relatório estruturado de consistência produzido pela Fase 5 (A Auditoria Final)."""

    seed: int
    quantidade_registros: int
    algoritmo_ordenacao_lote: str
    algoritmo_ordenacao_relatorio: str
    criterio_ordenacao_relatorio: str
    etapa1_lote_ordenado: bool
    etapa1_metricas: dict[str, Any]
    trilha_validada: tuple[str, ...]
    etapa2_concluida: bool
    etapa4_cofre_aprovado: bool
    etapa4_avl_altura: int
    etapa4_avl_rotacoes: int
    resultados_cenarios: dict[str, dict[str, ItemEvidenciaRelatorio]]
    relatorio_ordenado: tuple[ItemEvidenciaRelatorio, ...]
    metricas_ordenacao_relatorio: dict[str, Any]
    caminho_encontrado: tuple[str, ...]
    custo_energia_consumida: int
    estados_explorados: int
    tamanho_max_estrutura: int
    avl_altura: int
    avl_rotacoes: int
    tempo_ms: float
    consistencia_aprovada: bool
    resumo_executivo: str

    def to_dict(self) -> dict[str, Any]:
        """Serializa o relatório completo de consistência da Fase 5."""
        return {
            "seed": self.seed,
            "quantidade_registros": self.quantidade_registros,
            "algoritmo_ordenacao_lote": self.algoritmo_ordenacao_lote,
            "algoritmo_ordenacao_relatorio": self.algoritmo_ordenacao_relatorio,
            "criterio_ordenacao_relatorio": self.criterio_ordenacao_relatorio,
            "etapa1_lote_ordenado": self.etapa1_lote_ordenado,
            "etapa1_metricas": dict(self.etapa1_metricas),
            "trilha_validada": list(self.trilha_validada),
            "etapa2_concluida": self.etapa2_concluida,
            "etapa4_cofre_aprovado": self.etapa4_cofre_aprovado,
            "etapa4_avl_altura": self.etapa4_avl_altura,
            "etapa4_avl_rotacoes": self.etapa4_avl_rotacoes,
            "resultados_cenarios": {
                cid: {alg: item.to_dict() for alg, item in mapa_alg.items()}
                for cid, mapa_alg in self.resultados_cenarios.items()
            },
            "relatorio_ordenado": [item.to_dict() for item in self.relatorio_ordenado],
            "metricas_ordenacao_relatorio": dict(self.metricas_ordenacao_relatorio),
            "caminho_encontrado": list(self.caminho_encontrado),
            "custo_energia_consumida": self.custo_energia_consumida,
            "estados_explorados": self.estados_explorados,
            "tamanho_max_estrutura": self.tamanho_max_estrutura,
            "avl_altura": self.avl_altura,
            "avl_rotacoes": self.avl_rotacoes,
            "tempo_ms": self.tempo_ms,
            "consistencia_aprovada": self.consistencia_aprovada,
            "resumo_executivo": self.resumo_executivo,
        }


def _validar_caminho_em_modo_manual(
    cenario: CenarioMapa,
    resultado: ResultadoBusca,
) -> bool:
    """Reproduz o caminho do solver no modo manual (`Fase3MapaSecoes.mover_manual`).

    Garante que o solver e o modo manual obedecem exatamente às mesmas regras.
    """
    if not resultado.encontrou or not resultado.caminho:
        return False

    fase_manual = Fase3MapaSecoes(
        grafo=cenario.grafo,
        origem=cenario.origem,
        destino=cenario.destino,
        energia_inicial=cenario.energia_inicial,
    )
    if fase_manual.estado_atual != resultado.caminho[0]:
        return False

    for passo in resultado.caminho_vertices[1:]:
        ok, _ = fase_manual.mover_manual(passo)
        if not ok:
            return False

    return fase_manual.esta_concluida() and fase_manual.estado_atual == resultado.caminho[-1]


def _executar_triagem_padrao() -> Fase2Triagem:
    """Executa uma sequência válida de operações reais na `Fase2Triagem` (sem atalho hardcoded)."""
    fase2 = Fase2Triagem(
        evidencias_iniciais=EVIDENCIAS_INICIAIS,
        sequencia_alvo=SEQUENCIA_ALVO_PADRAO,
    )
    sequencia_operacoes = (
        fase2.mover_fila_para_pilha,   # E1 -> pilha
        fase2.mover_fila_para_lista,   # E2 -> lista
        fase2.mover_fila_para_pilha,   # E3 -> pilha
        fase2.mover_fila_para_lista,   # E4 -> lista
        fase2.mover_pilha_para_fila,   # E3 -> fim da fila
        fase2.mover_pilha_para_lista,  # E1 -> lista
        fase2.mover_fila_para_pilha,   # E5 -> pilha
        fase2.mover_fila_para_lista,   # E6 -> lista
    )
    for operacao in sequencia_operacoes:
        ok, msg = operacao()
        if not ok:  # pragma: no cover - proteção defensiva
            raise RuntimeError(f"Falha inesperada na triagem integrada da Fase 5: {msg}")
    return fase2


def _verificar_ordenacao_lote_registros(registros: Sequence[Any]) -> bool:
    """Verifica manualmente se os registros estão ordenados por `chave_composta()`."""
    for i in range(len(registros) - 1):
        if registros[i].chave_composta() > registros[i + 1].chave_composta():
            return False
    return True


class Fase5AuditoriaFinal:
    """Controlador da Fase 5 (A Auditoria Final — integração, cenários e relatório ordenado)."""

    def __init__(self) -> None:
        self._cenarios: dict[str, CenarioMapa] = obter_cenarios_fase5()
        self._ultimo_relatorio: RelatorioAuditoriaFinal | None = None
        self._ultimos_resultados_busca: dict[tuple[str, str], ResultadoBusca] = {}
        self._ultimos_controladores_avl: dict[tuple[str, str], ControladorVisitadosAVL] = {}
        self._concluida: bool = False

    @property
    def ultimo_relatorio(self) -> RelatorioAuditoriaFinal | None:
        """Retorna o último `RelatorioAuditoriaFinal` gerado, ou None."""
        return self._ultimo_relatorio

    def listar_cenarios(self) -> list[CenarioMapa]:
        """Retorna os cenários configurados da Fase 5 em ordem de definição."""
        return list(self._cenarios.values())

    def obter_cenario(self, id_cenario: str) -> CenarioMapa:
        """Obtém um cenário pelo identificador (`padrao` ou `expandido`)."""
        if id_cenario not in self._cenarios:
            raise ValueError(
                f"Cenário desconhecido: '{id_cenario}'. "
                f"Opções disponíveis: {', '.join(self._cenarios.keys())}."
            )
        return self._cenarios[id_cenario]

    def criar_fase_mapa(self, id_cenario: str) -> Fase3MapaSecoes:
        """Instancia `Fase3MapaSecoes` para jogar ou validar manualmente um cenário."""
        cenario = self.obter_cenario(id_cenario)
        return Fase3MapaSecoes(
            grafo=cenario.grafo,
            origem=cenario.origem,
            destino=cenario.destino,
            energia_inicial=cenario.energia_inicial,
        )

    def executar_solver_cenario(
        self,
        id_cenario: str,
        algoritmo: str = "bfs",
    ) -> tuple[ItemEvidenciaRelatorio, ResultadoBusca, ControladorVisitadosAVL]:
        """Executa BFS ou DFS Recursiva com AVL no cenário escolhido e valida no modo manual."""
        cenario = self.obter_cenario(id_cenario)
        alg_norm = algoritmo.strip().lower()
        if alg_norm not in ("bfs", "dfs", "dfs_recursiva"):
            raise ValueError(
                f"Algoritmo de busca inválido: '{algoritmo}'. Use 'bfs' ou 'dfs_recursiva'."
            )

        fase_mapa = self.criar_fase_mapa(id_cenario)
        estado_inicial = fase_mapa.criar_estado_inicial()
        controlador_avl = ControladorVisitadosAVL()

        if alg_norm == "bfs":
            resultado = buscar_bfs(
                estado_inicial,
                fase_mapa.eh_objetivo,
                fase_mapa.gerar_sucessores,
                controlador_visitados=controlador_avl,
            )
            chave_alg = "bfs"
            sigla_alg = "BFS"
        else:
            resultado = buscar_dfs_recursiva(
                estado_inicial,
                fase_mapa.eh_objetivo,
                fase_mapa.gerar_sucessores,
                controlador_visitados=controlador_avl,
            )
            chave_alg = "dfs_recursiva"
            sigla_alg = "DFS"

        avl_valida = controlador_avl.arvore.validar_invariantes()
        validado_manual = _validar_caminho_em_modo_manual(cenario, resultado)
        estado_final = resultado.caminho[-1] if resultado.caminho else None
        passos = max(0, len(resultado.caminho_vertices) - 1)

        item = ItemEvidenciaRelatorio(
            codigo=f"AUD-{id_cenario.upper()}-{sigla_alg}",
            cenario_id=cenario.id_cenario,
            cenario_nome=cenario.nome,
            algoritmo=resultado.algoritmo,
            encontrou=resultado.encontrou,
            caminho=tuple(resultado.caminho_vertices),
            passos=passos,
            custo_energia=resultado.custo_total,
            energia_restante=estado_final.energia_restante if estado_final is not None else 0,
            estados_explorados=resultado.estados_visitados,
            estados_repetidos_evitados=resultado.estados_repetidos_evitados,
            tamanho_max_estrutura=resultado.tamanho_max_estrutura,
            avl_nos=resultado.avl_nos,
            avl_altura=resultado.avl_altura,
            avl_total_rotacoes=resultado.avl_total_rotacoes,
            avl_rotacoes_por_tipo=controlador_avl.rotacoes_por_tipo,
            tempo_ms=resultado.tempo_ms,
            avl_valida=avl_valida,
            validado_modo_manual=validado_manual,
            pistas_coletadas_finais=(
                estado_final.pistas_coletadas if estado_final is not None else ()
            ),
            portas_liberadas_finais=(
                estado_final.portas_liberadas if estado_final is not None else ()
            ),
        )

        self._ultimos_resultados_busca[(id_cenario, chave_alg)] = resultado
        self._ultimos_controladores_avl[(id_cenario, chave_alg)] = controlador_avl
        return item, resultado, controlador_avl

    def comparar_bfs_dfs_cenario(self, id_cenario: str) -> dict[str, ItemEvidenciaRelatorio]:
        """Executa e retorna o comparativo entre BFS e DFS Recursiva em um cenário."""
        item_bfs, _, _ = self.executar_solver_cenario(id_cenario, "bfs")
        item_dfs, _, _ = self.executar_solver_cenario(id_cenario, "dfs_recursiva")
        return {
            "bfs": item_bfs,
            "dfs_recursiva": item_dfs,
        }

    def obter_ultimo_resultado_busca(
        self,
        id_cenario: str,
        algoritmo: str,
    ) -> tuple[ResultadoBusca | None, ControladorVisitadosAVL | None]:
        """Recupera o último `ResultadoBusca` e `ControladorVisitadosAVL` de um cenário/algoritmo."""
        chave = (id_cenario, "bfs" if algoritmo == "bfs" else "dfs_recursiva")
        return (
            self._ultimos_resultados_busca.get(chave),
            self._ultimos_controladores_avl.get(chave),
        )

    def executar_auditoria_completa(
        self,
        seed: int = 2042,
        quantidade_registros: int = 40,
        algoritmo_ordenacao_lote: str = "merge_sort",
        algoritmo_ordenacao_relatorio: str = "merge_sort",
        criterio_ordenacao_relatorio: str = "custo_energia",
        fase2_externa: Fase2Triagem | None = None,
    ) -> RelatorioAuditoriaFinal:
        """Executa o pipeline completo de auditoria das Fases 1 a 5 e ordena o relatório final.

        Obrigatoriamente utiliza `merge_sort` ou `quick_sort` de `src/algorithms/ordenacao.py`
        para ordenar os resultados/evidências do relatório final (requisito 9.3 do EP).
        """
        if isinstance(seed, bool) or not isinstance(seed, int):
            raise ValueError("seed deve ser um inteiro.")
        if isinstance(quantidade_registros, bool) or not isinstance(quantidade_registros, int) or quantidade_registros < 1:
            raise ValueError("quantidade_registros deve ser um inteiro positivo.")
        if algoritmo_ordenacao_lote not in ALGORITMOS_ORDENACAO_LOTE:
            raise ValueError(
                f"algoritmo_ordenacao_lote inválido: '{algoritmo_ordenacao_lote}'. "
                "Use bubble_sort, merge_sort ou quick_sort."
            )
        if algoritmo_ordenacao_relatorio not in ALGORITMOS_ORDENACAO_RELATORIO:
            raise ValueError(
                f"algoritmo_ordenacao_relatorio inválido: '{algoritmo_ordenacao_relatorio}'. "
                "Use merge_sort ou quick_sort."
            )
        if criterio_ordenacao_relatorio not in CRITERIOS_RELATORIO_FASE5:
            raise ValueError(
                f"criterio_ordenacao_relatorio inválido: '{criterio_ordenacao_relatorio}'. "
                f"Opções: {', '.join(CRITERIOS_RELATORIO_FASE5.keys())}."
            )

        inicio_auditoria = time.perf_counter()

        # Etapa 1: Lote determinístico (seed) + ordenação própria pela chave composta
        lote = gerar_registros(quantidade_registros, seed=seed, embaralhar=True)
        fn_ord_lote = ALGORITMOS_ORDENACAO_LOTE[algoritmo_ordenacao_lote]
        res_lote = fn_ord_lote(lote, key=lambda r: r.chave_composta())
        etapa1_ok = (
            len(res_lote.dados_ordenados) == len(lote)
            and _verificar_ordenacao_lote_registros(res_lote.dados_ordenados)
        )
        etapa1_metricas = {
            "algoritmo": res_lote.algoritmo,
            "quantidade_registros": quantidade_registros,
            "seed": seed,
            "tempo_ms": res_lote.tempo_ms,
            "comparacoes": res_lote.comparacoes,
            "movimentacoes": res_lote.movimentacoes,
        }

        # Etapa 2: Triagem de custódia com Fila, Pilha e Lista Ligada próprias
        if fase2_externa is not None and fase2_externa.esta_concluida():
            fase2_usada = fase2_externa
        else:
            fase2_usada = _executar_triagem_padrao()
        estado_f2 = fase2_usada.obter_estado()
        trilha_validada = tuple(estado_f2["lista_custodia"])
        etapa2_ok = bool(estado_f2["concluida"])

        # Etapa 4: Verificação formal do Cofre dos Estados (AVL)
        fase4 = Fase4CofreEstados()
        prova_f4 = fase4.executar_prova_cofre()
        etapa4_ok = prova_f4.aprovado

        # Etapa 3 & 5: Comparativo BFS vs DFS nos dois cenários de mapa com AVL
        resultados_cenarios: dict[str, dict[str, ItemEvidenciaRelatorio]] = {}
        todos_itens: list[ItemEvidenciaRelatorio] = []
        for id_cenario in (CENARIO_PADRAO_ID, CENARIO_EXPANDIDO_ID):
            comp = self.comparar_bfs_dfs_cenario(id_cenario)
            resultados_cenarios[id_cenario] = comp
            todos_itens.append(comp["bfs"])
            todos_itens.append(comp["dfs_recursiva"])

        # Requisito 9.3: Ordenar o relatório final usando merge_sort ou quick_sort próprio
        _, fn_chave_relatorio = CRITERIOS_RELATORIO_FASE5[criterio_ordenacao_relatorio]
        fn_ord_relatorio = ALGORITMOS_ORDENACAO_RELATORIO[algoritmo_ordenacao_relatorio]
        res_ord_relatorio: ResultadoOrdenacao[ItemEvidenciaRelatorio] = fn_ord_relatorio(
            todos_itens,
            key=fn_chave_relatorio,
        )
        relatorio_ordenado = tuple(res_ord_relatorio.dados_ordenados)
        metricas_ord_relatorio = {
            "algoritmo": res_ord_relatorio.algoritmo,
            "criterio": criterio_ordenacao_relatorio,
            "tempo_ms": res_ord_relatorio.tempo_ms,
            "comparacoes": res_ord_relatorio.comparacoes,
            "movimentacoes": res_ord_relatorio.movimentacoes,
        }

        todos_cenarios_ok = all(
            item.encontrou and item.avl_valida and item.validado_modo_manual
            for item in relatorio_ordenado
        )
        consistencia_aprovada = bool(
            etapa1_ok and etapa2_ok and etapa4_ok and todos_cenarios_ok
        )

        # Destaque principal: solução BFS no Cenário Expandido (Cofre de Verificação Final N)
        destaque = resultados_cenarios[CENARIO_EXPANDIDO_ID]["bfs"]
        tempo_total_ms = (time.perf_counter() - inicio_auditoria) * 1000.0

        status_txt = "APROVADA" if consistencia_aprovada else "PENDENTE/INCONSISTENTE"
        resumo_executivo = (
            f"Auditoria Final {status_txt} (seed={seed}): lote de {quantidade_registros} registros "
            f"ordenado via {res_lote.algoritmo}; trilha de custódia "
            f"{' -> '.join(trilha_validada)} validada; Cofre AVL verificado; "
            f"Cenário Padrão (8 vértices) e Cenário Expandido (14 vértices) resolvidos por BFS e DFS "
            f"com 100% de equivalência ao modo manual; relatório ordenado via {res_ord_relatorio.algoritmo}."
        )

        relatorio = RelatorioAuditoriaFinal(
            seed=seed,
            quantidade_registros=quantidade_registros,
            algoritmo_ordenacao_lote=res_lote.algoritmo,
            algoritmo_ordenacao_relatorio=res_ord_relatorio.algoritmo,
            criterio_ordenacao_relatorio=criterio_ordenacao_relatorio,
            etapa1_lote_ordenado=etapa1_ok,
            etapa1_metricas=etapa1_metricas,
            trilha_validada=trilha_validada,
            etapa2_concluida=etapa2_ok,
            etapa4_cofre_aprovado=etapa4_ok,
            etapa4_avl_altura=prova_f4.resultado_bfs.avl_altura,
            etapa4_avl_rotacoes=prova_f4.resultado_bfs.avl_total_rotacoes,
            resultados_cenarios=resultados_cenarios,
            relatorio_ordenado=relatorio_ordenado,
            metricas_ordenacao_relatorio=metricas_ord_relatorio,
            caminho_encontrado=destaque.caminho,
            custo_energia_consumida=destaque.custo_energia,
            estados_explorados=destaque.estados_explorados,
            tamanho_max_estrutura=destaque.tamanho_max_estrutura,
            avl_altura=destaque.avl_altura,
            avl_rotacoes=destaque.avl_total_rotacoes,
            tempo_ms=tempo_total_ms,
            consistencia_aprovada=consistencia_aprovada,
            resumo_executivo=resumo_executivo,
        )

        self._ultimo_relatorio = relatorio
        self._concluida = consistencia_aprovada
        return relatorio

    def esta_concluida(self) -> bool:
        """Indica se a Auditoria Final foi executada e aprovada."""
        return self._concluida

    def reiniciar(self) -> tuple[bool, str]:
        """Limpa o último relatório e reinicia o estado da Fase 5."""
        self._ultimo_relatorio = None
        self._ultimos_resultados_busca = {}
        self._ultimos_controladores_avl = {}
        self._concluida = False
        return (True, "Fase 5 reiniciada com sucesso.")

    def obter_resumo(self) -> dict[str, Any]:
        """Retorna resumo estruturado do estado atual da Fase 5."""
        return {
            "concluida": self._concluida,
            "cenarios": [c.to_dict() for c in self.listar_cenarios()],
            "ultimo_relatorio": (
                self._ultimo_relatorio.to_dict() if self._ultimo_relatorio is not None else None
            ),
        }


class GerenciadorSessaoJogo:
    """Motor unificado da sessão do jogo Urna Lógica — controla as 5 Fases e os 5 Selos.

    Atende ao RF02 permitindo navegar e reiniciar qualquer fase individualmente sem
    perder o progresso das demais fases, além de permitir reiniciar toda a sessão.
    """

    def __init__(self, seed_padrao: int = 2042) -> None:
        self._seed_padrao: int = seed_padrao
        self.fase1: Fase1ArquivoEmbaralhado = Fase1ArquivoEmbaralhado(seed=seed_padrao)
        self.fase2: Fase2Triagem = Fase2Triagem()
        self.fase3: Fase3MapaSecoes = Fase3MapaSecoes()
        self.fase4: Fase4CofreEstados = Fase4CofreEstados()
        self.fase5: Fase5AuditoriaFinal = Fase5AuditoriaFinal()

        self.ultimo_solver_fase3: dict[str, tuple[ResultadoBusca, ControladorVisitadosAVL]] = {}
        self.ultima_prova_fase4: Any = None
        self.ultima_demo_avl: Any = None

    def obter_selos(self) -> list[dict[str, Any]]:
        """Retorna o progresso atualizado dos 5 Selos de Auditoria."""
        estados_conclusao = {
            "fase1": self.fase1.esta_concluida(),
            "fase2": self.fase2.esta_concluida(),
            "fase3": self.fase3.esta_concluida(),
            "fase4": self.fase4.esta_concluida(),
            "fase5": self.fase5.esta_concluida(),
        }
        return [
            {
                "id": codigo,
                "selo": titulo_selo,
                "fase": titulo_fase,
                "conquistado": estados_conclusao[codigo],
            }
            for codigo, titulo_selo, titulo_fase in SELOS_AUDITORIA_DEFINICAO
        ]

    def total_selos_conquistados(self) -> int:
        """Retorna quantos dos 5 Selos de Auditoria foram conquistados."""
        return sum(1 for item in self.obter_selos() if item["conquistado"])

    def executar_solver_fase3(
        self,
        algoritmo: str = "bfs",
    ) -> tuple[ResultadoBusca, ControladorVisitadosAVL]:
        """Executa o solver real (BFS ou DFS Recursiva com AVL) sobre o mapa da Fase 3."""
        alg_norm = algoritmo.strip().lower()
        if alg_norm not in ("bfs", "dfs", "dfs_recursiva"):
            raise ValueError("Algoritmo deve ser 'bfs' ou 'dfs_recursiva'.")

        estado_inicial = self.fase3.criar_estado_inicial()
        ctrl = ControladorVisitadosAVL()
        if alg_norm == "bfs":
            resultado = buscar_bfs(
                estado_inicial,
                self.fase3.eh_objetivo,
                self.fase3.gerar_sucessores,
                controlador_visitados=ctrl,
            )
            chave = "bfs"
        else:
            resultado = buscar_dfs_recursiva(
                estado_inicial,
                self.fase3.eh_objetivo,
                self.fase3.gerar_sucessores,
                controlador_visitados=ctrl,
            )
            chave = "dfs_recursiva"

        self.ultimo_solver_fase3[chave] = (resultado, ctrl)
        return resultado, ctrl

    def reiniciar_fase(self, id_fase: str) -> tuple[bool, str]:
        """Reinicia apenas a fase solicitada (RF02), preservando todas as demais."""
        if id_fase == "fase1":
            return self.fase1.reiniciar()
        if id_fase == "fase2":
            return self.fase2.reiniciar()
        if id_fase == "fase3":
            self.ultimo_solver_fase3.clear()
            return self.fase3.reiniciar()
        if id_fase == "fase4":
            self.ultima_prova_fase4 = None
            return self.fase4.reiniciar()
        if id_fase == "fase5":
            return self.fase5.reiniciar()
        return (False, f"Fase desconhecida: '{id_fase}'.")

    def reiniciar_jogo_completo(self) -> tuple[bool, str]:
        """Reinicia todas as 5 fases e limpa todos os selos e métricas da sessão."""
        self.fase1 = Fase1ArquivoEmbaralhado(seed=self._seed_padrao)
        self.fase2 = Fase2Triagem()
        self.fase3 = Fase3MapaSecoes()
        self.fase4 = Fase4CofreEstados()
        self.fase5 = Fase5AuditoriaFinal()
        self.ultimo_solver_fase3.clear()
        self.ultima_prova_fase4 = None
        self.ultima_demo_avl = None
        return (True, "Sessão reiniciada: todas as 5 fases e selos foram restaurados.")
