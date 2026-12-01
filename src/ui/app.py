"""Interface Web em Streamlit — Urna Lógica: O Enigma da Eleição de Verídia (2042).

Responsabilidades desta camada (estritamente apresentação):
- Renderizar o Menu Inicial obrigatório (RF01): Jogar, Resolver (Solver),
  Instruções, Resultados/Métricas e Sair.
- Exibir o progresso dos 5 Selos de Auditoria e permitir navegar ou reiniciar
  qualquer fase individualmente sem reiniciar o jogo inteiro (RF02).
- Visualizar em tempo real as estruturas próprias (registros, Fila, Pilha,
  Lista Ligada, Grafo, Árvore AVL) acionando exclusivamente os controladores
  em `src/game/`.
"""

from __future__ import annotations

from pathlib import Path
import sys
from typing import Any

# Garante que a raiz do projeto esteja no sys.path ao executar `streamlit run src/ui/app.py`
_RAIZ_PROJETO = Path(__file__).resolve().parents[2]
if str(_RAIZ_PROJETO) not in sys.path:
    sys.path.insert(0, str(_RAIZ_PROJETO))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import streamlit as st

from src.algorithms.busca import ControladorVisitadosAVL, ResultadoBusca
from src.game.fase1 import ALGORITMOS_ORDENACAO, CRITERIOS_ORDENACAO
from src.game.fase4 import (
    criar_configuracoes_desafio_fase4,
    gerar_demonstracao_tecnica_avl,
)
from src.game.fase5 import (
    CENARIO_EXPANDIDO_ID,
    CENARIO_PADRAO_ID,
    CRITERIOS_RELATORIO_FASE5,
    GerenciadorSessaoJogo,
    RelatorioAuditoriaFinal,
)
from src.models.estado import Estado
from src.structures.grafo import Grafo

POSICOES_MAPA_PADRAO: dict[str, tuple[float, float]] = {
    "A": (0.0, 1.0),
    "B": (1.5, 2.0),
    "C": (1.5, 0.0),
    "D": (3.2, 2.2),
    "E": (3.2, -0.2),
    "F": (2.5, 1.0),
    "G": (4.7, 0.2),
    "H": (4.7, 1.8),
}

POSICOES_MAPA_EXPANDIDO: dict[str, tuple[float, float]] = {
    "A": (0.0, 1.5),
    "B": (1.4, 2.5),
    "C": (1.4, 0.5),
    "I": (2.7, 3.2),
    "D": (3.6, 2.2),
    "F": (2.7, 1.5),
    "E": (3.6, 0.8),
    "J": (2.7, -0.2),
    "G": (5.0, 0.6),
    "K": (6.3, 0.0),
    "H": (5.2, 1.7),
    "L": (5.2, 2.9),
    "M": (6.7, 2.3),
    "N": (8.1, 1.5),
}

FASES_JOGO: tuple[tuple[str, str], ...] = (
    ("fase1", "Fase 1 — O Arquivo Embaralhado (Ordenação)"),
    ("fase2", "Fase 2 — A Central de Triagem (Fila, Pilha, Lista Ligada)"),
    ("fase3", "Fase 3 — O Mapa das Seções (Grafo + BFS/DFS)"),
    ("fase4", "Fase 4 — O Cofre dos Estados (Árvore AVL)"),
    ("fase5", "Fase 5 — A Auditoria Final (Integração e Cenários)"),
)


# ---------------------------------------------------------------------------
# Inicialização de Sessão e Feedback Visual
# ---------------------------------------------------------------------------


def _obter_motor() -> GerenciadorSessaoJogo:
    """Obtém ou inicializa o motor do jogo na sessão do Streamlit."""
    if "motor_veridia" not in st.session_state:
        st.session_state["motor_veridia"] = GerenciadorSessaoJogo(seed_padrao=2042)
    if "feedback_fase" not in st.session_state:
        st.session_state["feedback_fase"] = {}
    if "sessao_encerrada" not in st.session_state:
        st.session_state["sessao_encerrada"] = False
    return st.session_state["motor_veridia"]


def _definir_feedback(chave: str, sucesso: bool, mensagem: str) -> None:
    st.session_state["feedback_fase"][chave] = (sucesso, mensagem)


def _exibir_feedback(chave: str) -> None:
    feedback = st.session_state.get("feedback_fase", {}).get(chave)
    if feedback is None:
        return
    sucesso, mensagem = feedback
    if sucesso:
        st.success(mensagem)
    else:
        st.error(mensagem)


# ---------------------------------------------------------------------------
# Utilitários Visuais (Grafo em Matplotlib sem networkx + Árvore de Busca)
# ---------------------------------------------------------------------------


def _desenhar_grafo_veridia(
    grafo: Grafo,
    posicoes: dict[str, tuple[float, float]],
    posicao_atual: str | None = None,
    caminho_destaque: list[str] | None = None,
    destino_final: str | None = None,
    titulo: str = "Mapa das Seções de Verídia (2042)",
) -> Any:
    """Desenha o grafo próprio de Verídia com matplotlib (sem usar networkx)."""
    fig, ax = plt.subplots(figsize=(8.4, 4.4), dpi=130)
    fig.patch.set_facecolor("#F8FAFC")
    ax.set_facecolor("#F8FAFC")

    pares_caminho: list[tuple[str, str]] = []
    if caminho_destaque and len(caminho_destaque) >= 2:
        for idx in range(len(caminho_destaque) - 1):
            pares_caminho.append((caminho_destaque[idx], caminho_destaque[idx + 1]))

    arestas_desenhadas: list[tuple[str, str]] = []
    for aresta in grafo.listar_arestas():
        if aresta.origem not in posicoes or aresta.destino not in posicoes:
            continue
        par_ordenado = (
            (aresta.origem, aresta.destino)
            if aresta.origem <= aresta.destino
            else (aresta.destino, aresta.origem)
        )
        eh_no_caminho = (
            (aresta.origem, aresta.destino) in pares_caminho
            or (aresta.destino, aresta.origem) in pares_caminho
        )
        if par_ordenado in arestas_desenhadas and not eh_no_caminho:
            continue
        arestas_desenhadas.append(par_ordenado)

        x1, y1 = posicoes[aresta.origem]
        x2, y2 = posicoes[aresta.destino]
        bloqueada = aresta.condicao_pista is not None

        if eh_no_caminho:
            cor = "#16A34A"
            estilo = "-"
            largura = 3.0
            zorder = 3
        elif bloqueada:
            cor = "#DC2626"
            estilo = "--"
            largura = 1.8
            zorder = 2
        else:
            cor = "#64748B"
            estilo = "-"
            largura = 1.4
            zorder = 1

        ax.plot([x1, x2], [y1, y2], color=cor, linestyle=estilo, linewidth=largura, zorder=zorder)
        mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
        rotulo_aresta = f"{aresta.custo_energia}" + (" [P]" if bloqueada else "")
        ax.text(
            mx,
            my,
            rotulo_aresta,
            fontsize=7.5,
            color="#991B1B" if bloqueada else "#334155",
            ha="center",
            va="center",
            bbox={"boxstyle": "round,pad=0.15", "facecolor": "#FFFFFF", "edgecolor": "none", "alpha": 0.85},
            zorder=4,
        )

    for vid in grafo.listar_vertices():
        if vid not in posicoes:
            continue
        vertice = grafo.obter_vertice(vid)
        x, y = posicoes[vid]
        tem_pista = vertice is not None and vertice.pista_disponivel is not None

        if vid == posicao_atual:
            cor_no = "#2563EB"
            borda = "#1E3A8A"
        elif vid == destino_final:
            cor_no = "#0F766E"
            borda = "#134E4A"
        elif tem_pista:
            cor_no = "#D97706"
            borda = "#92400E"
        elif caminho_destaque and vid in caminho_destaque:
            cor_no = "#22C55E"
            borda = "#166534"
        else:
            cor_no = "#334155"
            borda = "#0F172A"

        ax.scatter([x], [y], s=540, color=cor_no, edgecolors=borda, linewidths=2.0, zorder=5)
        ax.text(
            x,
            y,
            vid,
            color="#FFFFFF",
            fontsize=10.5,
            fontweight="bold",
            ha="center",
            va="center",
            zorder=6,
        )
        nome_curto = vertice.nome if vertice is not None else vid
        sub = f"\n({vertice.pista_disponivel})" if tem_pista and vertice is not None else ""
        ax.text(
            x,
            y - 0.30,
            f"{nome_curto}{sub}",
            fontsize=7.0,
            color="#1E293B",
            ha="center",
            va="top",
            zorder=6,
        )

    ax.set_title(titulo, fontsize=11, fontweight="bold", color="#0F172A", pad=10)
    ax.set_xlabel(
        "Legenda: Azul=Posição Atual | Âmbar=Vértice com Pista | Verde-Escuro=Destino | "
        "Linha Tracejada [P]=Porta com Condição | Linha Verde=Caminho",
        fontsize=7.5,
        color="#475569",
    )
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.margins(0.14)
    fig.tight_layout()
    return fig


def _renderizar_detalhes_busca(
    titulo: str,
    resultado: ResultadoBusca,
    ctrl_avl: ControladorVisitadosAVL,
) -> None:
    """Exibe métricas, caminho, ordem de visita e árvore de busca de BFS/DFS."""
    st.markdown(f"#### {titulo}")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Solução", "Encontrada" if resultado.encontrou else "Não encontrada")
    c2.metric("Passos / Custo", f"{max(0, len(resultado.caminho_vertices) - 1)} / {resultado.custo_total}")
    c3.metric("Estados Visitados", resultado.estados_visitados)
    c4.metric("Tempo (ms)", f"{resultado.tempo_ms:.3f}")

    c5, c6, c7, c8 = st.columns(4)
    c5.metric("Máx. Fila / Pilha", resultado.tamanho_max_estrutura)
    c6.metric("Repetidos Evitados", resultado.estados_repetidos_evitados)
    c7.metric("Altura da AVL", resultado.avl_altura)
    c8.metric("Rotações da AVL", resultado.avl_total_rotacoes)

    if resultado.encontrou:
        st.info(f"**Caminho encontrado:** `{' -> '.join(resultado.caminho_vertices)}`")
    else:
        st.warning("Nenhum caminho válido foi encontrado com a energia atual.")

    with st.expander("Ver Ordem de Visita e Árvore de Busca", expanded=False):
        st.markdown("**Ordem de visita dos estados:**")
        linhas_ordem = [
            f"{idx + 1:02d}. {est.chave_textual()} (energia={est.energia_restante}, custo={est.custo_acumulado})"
            for idx, est in enumerate(resultado.ordem_visita)
        ]
        st.code("\n".join(linhas_ordem), language="text")

        st.markdown("**Árvore de Busca (estado <- pai [ação]):**")
        linhas_arvore: list[str] = []
        for est, (pai, acao) in resultado.arvore_busca.items():
            if pai is None:
                linhas_arvore.append(f"RAIZ: {est.chave_textual()}")
            else:
                linhas_arvore.append(f"{est.chave_textual()}  <-  {pai.chave_textual()}  [{acao}]")
        st.code("\n".join(linhas_arvore), language="text")

        st.markdown("**Árvore AVL de Estados Visitados (ASCII):**")
        st.code(ctrl_avl.renderizar_ascii(), language="text")


# ---------------------------------------------------------------------------
# Barra Lateral — Menu Inicial (RF01) e 5 Selos de Auditoria
# ---------------------------------------------------------------------------


def _renderizar_barra_lateral(motor: GerenciadorSessaoJogo) -> str:
    with st.sidebar:
        st.title("Urna Lógica")
        st.caption("O Enigma da Eleição de Verídia (2042)")
        st.divider()

        st.subheader("Menu Inicial")
        menu_escolhido = st.radio(
            "Navegação principal",
            options=[
                "Jogar",
                "Resolver (Solver)",
                "Instruções",
                "Resultados/Métricas",
                "Sair",
            ],
            label_visibility="collapsed",
        )

        st.divider()
        selos = motor.obter_selos()
        conquistados = motor.total_selos_conquistados()
        st.subheader(f"Selos de Auditoria ({conquistados}/5)")
        st.progress(conquistados / 5.0)
        for item in selos:
            icone = "[OK]" if item["conquistado"] else "[  ]"
            st.markdown(f"`{icone}` **{item['selo']}**")

        st.divider()
        if st.button("Reiniciar Jogo Completo", use_container_width=True):
            ok, msg = motor.reiniciar_jogo_completo()
            st.session_state["feedback_fase"] = {}
            st.session_state["sessao_encerrada"] = False
            st.toast(msg if ok else "Falha ao reiniciar.")
            st.rerun()

    return menu_escolhido


# ---------------------------------------------------------------------------
# Renderização das 5 Fases (Modo Jogar)
# ---------------------------------------------------------------------------


def _renderizar_fase1(motor: GerenciadorSessaoJogo) -> None:
    fase1 = motor.fase1
    col_tit, col_btn = st.columns([4, 1])
    with col_tit:
        st.header("Fase 1: O Arquivo Embaralhado")
        st.caption(
            "Gere lotes determinísticos com `seed` fixa e ordene os registros fictícios "
            "utilizando Bubble Sort, Merge Sort ou Quick Sort próprios."
        )
    with col_btn:
        if st.button("Reiniciar Fase 1", key="reset_f1", use_container_width=True):
            ok, msg = motor.reiniciar_fase("fase1")
            _definir_feedback("fase1", ok, msg)
            st.rerun()

    _exibir_feedback("fase1")

    with st.container(border=True):
        c1, c2, c3, c4 = st.columns(4)
        seed_input = c1.number_input("Seed determinística", value=int(fase1.seed), step=1)
        qtd_input = c2.number_input(
            "Registros no lote",
            min_value=5,
            max_value=500,
            value=int(fase1.quantidade),
            step=5,
        )
        criterio_keys = list(CRITERIOS_ORDENACAO.keys())
        criterio_sel = c3.selectbox(
            "Critério de ordenação",
            options=criterio_keys,
            index=criterio_keys.index(fase1.criterio_atual),
            format_func=lambda k: CRITERIOS_ORDENACAO[k][0],
        )
        alg_keys = list(ALGORITMOS_ORDENACAO.keys())
        alg_sel = c4.selectbox(
            "Algoritmo próprio",
            options=alg_keys,
            index=alg_keys.index(fase1.algoritmo_atual),
            format_func=lambda k: ALGORITMOS_ORDENACAO[k][0],
        )

        b1, b2, b3 = st.columns(3)
        if b1.button("Gerar / Embaralhar Lote", use_container_width=True):
            ok, msg = fase1.gerar_novo_lote(int(qtd_input), int(seed_input))
            _definir_feedback("fase1", ok, msg)
            st.rerun()
        if b2.button("Ordenar Lote", type="primary", use_container_width=True):
            if int(qtd_input) != fase1.quantidade or int(seed_input) != fase1.seed:
                fase1.gerar_novo_lote(int(qtd_input), int(seed_input))
            ok, msg, _ = fase1.ordenar(algoritmo=alg_sel, criterio=criterio_sel)
            _definir_feedback("fase1", ok, msg)
            st.rerun()
        if b3.button("Comparar Bubble x Merge x Quick", use_container_width=True):
            if int(qtd_input) != fase1.quantidade or int(seed_input) != fase1.seed:
                fase1.gerar_novo_lote(int(qtd_input), int(seed_input))
            ok, msg, _ = fase1.comparar_todos_algoritmos(criterio=criterio_sel)
            _definir_feedback("fase1", ok, msg)
            st.rerun()

    resumo = fase1.obter_resumo()
    ultimo = resumo["ultimo_resultado"]
    if ultimo is not None:
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Algoritmo", ALGORITMOS_ORDENACAO[ultimo["algoritmo"]][0])
        m2.metric("Tempo (ms)", f"{ultimo['tempo_ms']:.3f}")
        m3.metric("Comparações", ultimo["comparacoes"])
        m4.metric("Movimentações", ultimo["movimentacoes"])

    col_emb, col_ord = st.columns(2)
    with col_emb:
        st.subheader(f"Lote Embaralhado (seed={resumo['seed']})")
        st.dataframe(resumo["lote_original_tabela"], use_container_width=True, height=320)
    with col_ord:
        st.subheader("Lote Ordenado")
        if resumo["lote_ordenado_tabela"]:
            st.dataframe(resumo["lote_ordenado_tabela"], use_container_width=True, height=320)
        else:
            st.info("Clique em **Ordenar Lote** para executar o algoritmo selecionado.")

    if resumo["historico_execucoes"]:
        st.subheader("Histórico de Execuções de Ordenação")
        tabela_hist = [
            {
                "Seed": h["seed"],
                "Qtd": h["quantidade"],
                "Algoritmo": h["algoritmo_nome"],
                "Critério": h["criterio"],
                "Tempo (ms)": round(h["tempo_ms"], 4),
                "Comparações": h["comparacoes"],
                "Movimentações": h["movimentacoes"],
            }
            for h in resumo["historico_execucoes"]
        ]
        st.dataframe(tabela_hist, use_container_width=True)


def _renderizar_fase2(motor: GerenciadorSessaoJogo) -> None:
    fase2 = motor.fase2
    col_tit, col_btn = st.columns([4, 1])
    with col_tit:
        st.header("Fase 2: A Central de Triagem")
        st.caption(
            "Organize as evidências fictícias na trilha de custódia usando exclusivamente "
            "Fila (FIFO), Pilha (LIFO) e Lista Ligada próprias, com histórico de Desfazer."
        )
    with col_btn:
        if st.button("Reiniciar Fase 2", key="reset_f2", use_container_width=True):
            ok, msg = motor.reiniciar_fase("fase2")
            _definir_feedback("fase2", ok, msg)
            st.rerun()

    _exibir_feedback("fase2")

    estado = fase2.obter_estado()
    alvo_txt = " -> ".join(estado["sequencia_alvo"])
    proxima = estado["proxima_esperada"] or "Concluída!"

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Trilha Alvo", alvo_txt)
    m2.metric("Próxima Esperada", proxima)
    m3.metric("Movimentos Válidos", estado["metricas"]["movimentacoes_validas"])
    m4.metric("Histórico (Desfazer)", estado["qtd_acoes_historico"])

    if estado["concluida"]:
        st.success("Selo 2 conquistado! A trilha de custódia foi montada na sequência exata.")

    b1, b2, b3, b4, b5 = st.columns(5)
    if b1.button("Fila -> Pilha", use_container_width=True):
        ok, msg = fase2.mover_fila_para_pilha()
        _definir_feedback("fase2", ok, msg)
        st.rerun()
    if b2.button("Fila -> Lista", type="primary", use_container_width=True):
        ok, msg = fase2.mover_fila_para_lista()
        _definir_feedback("fase2", ok, msg)
        st.rerun()
    if b3.button("Pilha -> Lista", type="primary", use_container_width=True):
        ok, msg = fase2.mover_pilha_para_lista()
        _definir_feedback("fase2", ok, msg)
        st.rerun()
    if b4.button("Pilha -> Fila", use_container_width=True):
        ok, msg = fase2.mover_pilha_para_fila()
        _definir_feedback("fase2", ok, msg)
        st.rerun()
    if b5.button("Desfazer (Pilha)", use_container_width=True):
        ok, msg = fase2.desfazer()
        _definir_feedback("fase2", ok, msg)
        st.rerun()

    c_fila, c_pilha, c_lista = st.columns(3)
    with c_fila:
        with st.container(border=True):
            st.subheader("Fila de Entrada (FIFO)")
            st.caption("Frente à esquerda -> Fim à direita")
            fila = estado["fila_entrada"]
            if fila:
                for idx, item in enumerate(fila):
                    marcador = " <- FRENTE (próximo)" if idx == 0 else ""
                    st.markdown(f"- `{item}`{marcador}")
            else:
                st.info("(fila vazia)")

    with c_pilha:
        with st.container(border=True):
            st.subheader("Pilha Temporária (LIFO)")
            st.caption("Topo no primeiro item")
            pilha = estado["pilha_temporaria"]
            if pilha:
                for idx, item in enumerate(pilha):
                    marcador = " <- TOPO" if idx == 0 else ""
                    st.markdown(f"- `{item}`{marcador}")
            else:
                st.info("(pilha vazia)")

    with c_lista:
        with st.container(border=True):
            st.subheader("Lista Ligada de Custódia")
            st.caption("Ordem validada de custódia")
            lista = estado["lista_custodia"]
            if lista:
                st.markdown("**" + "  ->  ".join(f"`{e}`" for e in lista) + "**")
            else:
                st.info("(lista vazia)")


def _renderizar_fase3(motor: GerenciadorSessaoJogo) -> None:
    fase3 = motor.fase3
    col_tit, col_btn = st.columns([4, 1])
    with col_tit:
        st.header("Fase 3: O Mapa das Seções de Verídia")
        st.caption(
            "Percorra o grafo de Verídia coletando pistas para desbloquear portas restritas "
            "até alcançar o Centro de Validação (H), ou acione o Solver real (BFS / DFS)."
        )
    with col_btn:
        if st.button("Reiniciar Fase 3", key="reset_f3", use_container_width=True):
            ok, msg = motor.reiniciar_fase("fase3")
            _definir_feedback("fase3", ok, msg)
            st.rerun()

    _exibir_feedback("fase3")

    resumo = fase3.obter_resumo()
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Posição Atual", resumo["posicao_atual"])
    m2.metric("Energia Restante", resumo["energia_restante"])
    m3.metric("Custo Acumulado", resumo["custo_acumulado"])
    m4.metric("Movimentos Válidos", resumo["metricas"]["movimentos_validos"])

    pistas_txt = ", ".join(resumo["pistas_coletadas"]) if resumo["pistas_coletadas"] else "nenhuma"
    portas_txt = ", ".join(resumo["portas_liberadas"]) if resumo["portas_liberadas"] else "nenhuma"
    st.markdown(
        f"**Pistas coletadas:** `{pistas_txt}` | **Portas liberadas:** `{portas_txt}` | "
        f"**Trajeto percorrido:** `{' -> '.join(resumo['historico_vertices'])}`"
    )

    if resumo["concluida"]:
        st.success("Selo 3 conquistado! Você alcançou o Centro de Validação (H) respeitando todas as regras.")

    col_mapa, col_ctrl = st.columns([3, 2])
    with col_mapa:
        fig = _desenhar_grafo_veridia(
            grafo=fase3.grafo,
            posicoes=POSICOES_MAPA_PADRAO,
            posicao_atual=resumo["posicao_atual"],
            caminho_destaque=resumo["historico_vertices"],
            destino_final=fase3.destino,
            titulo="Mapa Oficial das Seções de Verídia (8 vértices)",
        )
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    with col_ctrl:
        st.subheader("Movimentação Manual")
        vizinhos = fase3.grafo.obter_vizinhos(resumo["posicao_atual"])
        st.caption(f"Conexões a partir de {resumo['posicao_atual']}:")
        for aresta in vizinhos:
            vert = fase3.grafo.obter_vertice(aresta.destino)
            nome_dest = vert.nome if vert is not None else aresta.destino
            tag_porta = f" [exige {aresta.condicao_pista}]" if aresta.condicao_pista else ""
            rotulo = f"Ir para {aresta.destino} — {nome_dest} (custo {aresta.custo_energia}){tag_porta}"
            if st.button(rotulo, key=f"f3_move_{aresta.destino}", use_container_width=True):
                ok, msg = fase3.mover_manual(aresta.destino)
                _definir_feedback("fase3", ok, msg)
                st.rerun()

        st.divider()
        st.caption("Testar movimento para qualquer vértice (validação de bloqueio / sem conexão):")
        todos_vertices = fase3.grafo.listar_vertices()
        alvo_teste = st.selectbox("Vértice destino", options=todos_vertices, key="f3_alvo_qualquer")
        if st.button("Tentar Mover para Vértice Selecionado", use_container_width=True):
            ok, msg = fase3.mover_manual(alvo_teste)
            _definir_feedback("fase3", ok, msg)
            st.rerun()

    st.divider()
    st.subheader("Solver Automático na Fase 3 (mesmas regras `gerar_sucessores` + AVL)")
    s1, s2 = st.columns(2)
    if s1.button("Executar Solver BFS (Fila + AVL)", type="primary", use_container_width=True):
        motor.executar_solver_fase3("bfs")
        st.rerun()
    if s2.button("Executar Solver DFS Recursiva (+ AVL)", type="primary", use_container_width=True):
        motor.executar_solver_fase3("dfs_recursiva")
        st.rerun()

    if "bfs" in motor.ultimo_solver_fase3:
        res_bfs, ctrl_bfs = motor.ultimo_solver_fase3["bfs"]
        _renderizar_detalhes_busca("Resultado BFS (Largura)", res_bfs, ctrl_bfs)
    if "dfs_recursiva" in motor.ultimo_solver_fase3:
        res_dfs, ctrl_dfs = motor.ultimo_solver_fase3["dfs_recursiva"]
        _renderizar_detalhes_busca("Resultado DFS (Profundidade Recursiva)", res_dfs, ctrl_dfs)


def _renderizar_fase4(motor: GerenciadorSessaoJogo) -> None:
    fase4 = motor.fase4
    col_tit, col_btn = st.columns([4, 1])
    with col_tit:
        st.header('Fase 4: O Cofre dos Estados ("O estado que parece igual")')
        st.caption(
            "Inspecione a Árvore AVL própria em tempo real, comprove que duas configurações no "
            "mesmo vértice F com pistas distintas geram chaves diferentes e veja duplicados serem barrados."
        )
    with col_btn:
        if st.button("Reiniciar Fase 4", key="reset_f4", use_container_width=True):
            ok, msg = motor.reiniciar_fase("fase4")
            _definir_feedback("fase4", ok, msg)
            st.rerun()

    _exibir_feedback("fase4")

    est_sem, est_com, est_eq = criar_configuracoes_desafio_fase4()

    st.subheader('Desafio Interativo: "O Estado que Parece Igual"')
    b1, b2, b3, b4 = st.columns(4)
    if b1.button("1. Registrar F (sem pista)", use_container_width=True):
        r = fase4.registrar_estado(est_sem)
        _definir_feedback("fase4", r.aceito, r.mensagem)
        st.rerun()
    if b2.button("2. Registrar F (com pista_autenticacao)", use_container_width=True):
        r = fase4.registrar_estado(est_com)
        _definir_feedback("fase4", r.aceito, r.mensagem)
        st.rerun()
    if b3.button("3. Registrar F equivalente (duplicado)", use_container_width=True):
        r = fase4.registrar_estado(est_eq)
        _definir_feedback("fase4", r.duplicado, r.mensagem)
        st.rerun()
    if b4.button("Executar Prova Completa (Cofre + Solver)", type="primary", use_container_width=True):
        prova = fase4.executar_prova_cofre()
        motor.ultima_prova_fase4 = prova
        _definir_feedback(
            "fase4",
            prova.aprovado,
            "Prova completa do Cofre AVL aprovada (chaves distintas, ações distintas, duplicado barrado e BFS/DFS validados)."
            if prova.aprovado
            else "A prova do Cofre apresentou pendências.",
        )
        st.rerun()

    resumo = fase4.obter_resumo()
    met = resumo["metricas"]
    rot = met["avl_rotacoes_por_tipo"]

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Nós na AVL", met["estados_distintos_avl"])
    c2.metric("Altura AVL", met["avl_altura"])
    c3.metric("Rotações Total", met["avl_total_rotacoes"])
    c4.metric("LL / RR", f"{rot['LL']} / {rot['RR']}")
    c5.metric("LR / RL", f"{rot['LR']} / {rot['RL']}")
    c6.metric("Duplicados Barrados", met["duplicados_bloqueados"])

    if resumo["concluida"]:
        st.success("Selo 4 conquistado! O Cofre dos Estados (AVL) foi comprovado integralmente.")

    col_avl, col_comp = st.columns([3, 2])
    with col_avl:
        st.markdown("**Árvore AVL Atual do Cofre (`renderizar_ascii()`):**")
        st.code(resumo["avl_ascii"], language="text")

        with st.expander("Testar inserção de estado customizado na AVL"):
            vert_c = st.selectbox("Vértice", options=fase4.grafo.listar_vertices(), index=5)
            pistas_c = st.multiselect(
                "Pistas coletadas",
                options=["pista_autenticacao", "pista_sequencia"],
                default=[],
            )
            energia_c = st.slider("Energia restante", min_value=1, max_value=25, value=15)
            if st.button("Inserir Estado Customizado na AVL"):
                est_custom = Estado(
                    posicao_atual=vert_c,
                    pistas_coletadas=tuple(pistas_c),
                    portas_liberadas=(),
                    energia_restante=energia_c,
                    custo_acumulado=25 - energia_c,
                )
                reg_c = fase4.registrar_estado(est_custom)
                _definir_feedback("fase4", reg_c.aceito, reg_c.mensagem)
                st.rerun()

    with col_comp:
        st.markdown("**Comparação Formal no Vértice `F`:**")
        comp = fase4.comparar_configuracoes(est_sem, est_com)
        st.info(comp.resumo)
        st.markdown(f"- Ações em `F` **sem pista**: `{', '.join(comp.acoes_a)}`")
        st.markdown(f"- Ações em `F` **com pista**: `{', '.join(comp.acoes_b)}`")
        st.markdown(f"- Ação exclusiva com pista: `{', '.join(comp.acoes_exclusivas_b)}`")

        marcos = resumo["marcos"]
        st.markdown("**Marcos do Desafio:**")
        st.markdown(f"- `{'[OK]' if marcos['provou_foco_sem_pista'] else '[  ]'}` `F` sem pista registrado (`F->H` bloqueada)")
        st.markdown(f"- `{'[OK]' if marcos['provou_foco_com_pista'] else '[  ]'}` `F` com pista registrado (`F->H` liberada)")
        st.markdown(f"- `{'[OK]' if marcos['provou_bloqueio_duplicado'] else '[  ]'}` Estado equivalente barrado pela AVL")

    st.divider()
    st.subheader("Evidência Técnica da AVL: 4 Rotações (LL, RR, LR, RL) e Buscas")
    if st.button("Gerar / Exibir Demonstração Técnica das 4 Rotações AVL"):
        motor.ultima_demo_avl = gerar_demonstracao_tecnica_avl()

    if motor.ultima_demo_avl is not None:
        demo = motor.ultima_demo_avl
        abas = st.tabs(["Rotação LL", "Rotação RR", "Rotação LR", "Rotação RL", "Buscas AVL"])
        for idx, tipo in enumerate(("LL", "RR", "LR", "RL")):
            ev = demo.rotacoes[tipo]
            with abas[idx]:
                st.markdown(f"**{ev.descricao_cenario}** | Sequência: `{list(ev.sequencia_insercao)}`")
                ca, cb = st.columns(2)
                with ca:
                    st.caption("Antes da rotação (desbalanceada, |FB|=2):")
                    st.code(ev.ascii_antes_rotacao, language="text")
                with cb:
                    st.caption("Depois da rotação (balanceada):")
                    st.code(ev.ascii_depois_rotacao, language="text")
        with abas[4]:
            st.code(demo.arvore_consulta_ascii, language="text")
            st.success(
                f"Busca existente ({demo.busca_existente.chave_buscada}): "
                f"encontrada={demo.busca_existente.encontrada}, "
                f"valor={demo.busca_existente.valor_encontrado}, "
                f"altura={demo.busca_existente.altura_no}, "
                f"FB={demo.busca_existente.fator_balanceamento_no}"
            )
            st.warning(
                f"Busca inexistente ({demo.busca_inexistente.chave_buscada}): "
                f"encontrada={demo.busca_inexistente.encontrada}, "
                f"valor={demo.busca_inexistente.valor_encontrado}"
            )


def _renderizar_relatorio_fase5(relatorio: RelatorioAuditoriaFinal, motor: GerenciadorSessaoJogo) -> None:
    if relatorio.consistencia_aprovada:
        st.success(relatorio.resumo_executivo)
    else:
        st.error(relatorio.resumo_executivo)

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Trilha Validada", " -> ".join(relatorio.trilha_validada))
    k2.metric("Energia (Expandido BFS)", relatorio.custo_energia_consumida)
    k3.metric("AVL Altura / Rotações", f"{relatorio.avl_altura} / {relatorio.avl_rotacoes}")
    k4.metric("Tempo Auditoria (ms)", f"{relatorio.tempo_ms:.2f}")

    st.subheader("Comparativo BFS vs DFS nos Dois Cenários")
    linhas_comp: list[dict[str, Any]] = []
    for item in relatorio.relatorio_ordenado:
        linhas_comp.append(
            {
                "Código": item.codigo,
                "Cenário": item.cenario_nome,
                "Algoritmo": item.algoritmo,
                "Passos": item.passos,
                "Custo Energia": item.custo_energia,
                "Estados Explorados": item.estados_explorados,
                "Repetidos Evitados": item.estados_repetidos_evitados,
                "Máx. Fila/Pilha": item.tamanho_max_estrutura,
                "AVL Nós": item.avl_nos,
                "AVL Altura": item.avl_altura,
                "AVL Rotações": item.avl_total_rotacoes,
                "Tempo (ms)": round(item.tempo_ms, 4),
                "Manual OK": "Sim" if item.validado_modo_manual else "Não",
                "Caminho": " -> ".join(item.caminho),
            }
        )

    met_ord = relatorio.metricas_ordenacao_relatorio
    st.caption(
        f"Relatório ordenado com algoritmo próprio **{met_ord['algoritmo']}** "
        f"(critério: `{met_ord['criterio']}`, comparações: {met_ord['comparacoes']}, "
        f"movimentações: {met_ord['movimentacoes']}, tempo: {met_ord['tempo_ms']:.4f} ms)."
    )
    st.dataframe(linhas_comp, use_container_width=True)

    c_pad, c_exp = st.columns(2)
    with c_pad:
        cen_pad = motor.fase5.obter_cenario(CENARIO_PADRAO_ID)
        item_pad_bfs = relatorio.resultados_cenarios[CENARIO_PADRAO_ID]["bfs"]
        fig_p = _desenhar_grafo_veridia(
            grafo=cen_pad.grafo,
            posicoes=POSICOES_MAPA_PADRAO,
            caminho_destaque=list(item_pad_bfs.caminho),
            destino_final=cen_pad.destino,
            titulo=f"Cenário Padrão (BFS: {' -> '.join(item_pad_bfs.caminho)})",
        )
        st.pyplot(fig_p, use_container_width=True)
        plt.close(fig_p)

    with c_exp:
        cen_exp = motor.fase5.obter_cenario(CENARIO_EXPANDIDO_ID)
        item_exp_bfs = relatorio.resultados_cenarios[CENARIO_EXPANDIDO_ID]["bfs"]
        fig_e = _desenhar_grafo_veridia(
            grafo=cen_exp.grafo,
            posicoes=POSICOES_MAPA_EXPANDIDO,
            caminho_destaque=list(item_exp_bfs.caminho),
            destino_final=cen_exp.destino,
            titulo=f"Cenário Expandido (BFS: {' -> '.join(item_exp_bfs.caminho)})",
        )
        st.pyplot(fig_e, use_container_width=True)
        plt.close(fig_e)


def _renderizar_fase5(motor: GerenciadorSessaoJogo) -> None:
    fase5 = motor.fase5
    col_tit, col_btn = st.columns([4, 1])
    with col_tit:
        st.header("Fase 5: A Auditoria Final")
        st.caption(
            "Integra todas as etapas anteriores (lote com seed, ordenação, triagem, mapa + AVL), "
            "compara BFS vs DFS nos Cenários Padrão (8 vértices) e Expandido (14 vértices) e "
            "ordena o relatório final de consistência com `merge_sort` ou `quick_sort` próprio."
        )
    with col_btn:
        if st.button("Reiniciar Fase 5", key="reset_f5", use_container_width=True):
            ok, msg = motor.reiniciar_fase("fase5")
            _definir_feedback("fase5", ok, msg)
            st.rerun()

    _exibir_feedback("fase5")

    with st.container(border=True):
        c1, c2, c3, c4, c5 = st.columns(5)
        seed_f5 = c1.number_input("Seed da Auditoria", value=2042, step=1, key="f5_seed")
        qtd_f5 = c2.number_input("Registros do Lote", min_value=10, max_value=300, value=40, step=10, key="f5_qtd")
        alg_lote = c3.selectbox(
            "Ordenação do Lote",
            options=["merge_sort", "quick_sort", "bubble_sort"],
            key="f5_alg_lote",
        )
        alg_rel = c4.selectbox(
            "Ordenação do Relatório (9.3)",
            options=["merge_sort", "quick_sort"],
            key="f5_alg_rel",
        )
        crit_keys = list(CRITERIOS_RELATORIO_FASE5.keys())
        crit_rel = c5.selectbox(
            "Critério do Relatório",
            options=crit_keys,
            format_func=lambda k: CRITERIOS_RELATORIO_FASE5[k][0],
            key="f5_crit_rel",
        )

        if st.button("Executar Auditoria Final Completa", type="primary", use_container_width=True):
            rel = fase5.executar_auditoria_completa(
                seed=int(seed_f5),
                quantidade_registros=int(qtd_f5),
                algoritmo_ordenacao_lote=alg_lote,
                algoritmo_ordenacao_relatorio=alg_rel,
                criterio_ordenacao_relatorio=crit_rel,
                fase2_externa=motor.fase2 if motor.fase2.esta_concluida() else None,
            )
            _definir_feedback(
                "fase5",
                rel.consistencia_aprovada,
                "Selo 5 conquistado! Auditoria Final concluída com consistência total."
                if rel.consistencia_aprovada
                else "Auditoria Final encontrou inconsistências.",
            )
            st.rerun()

    if fase5.ultimo_relatorio is not None:
        _renderizar_relatorio_fase5(fase5.ultimo_relatorio, motor)
    else:
        st.info("Configure os parâmetros acima e clique em **Executar Auditoria Final Completa**.")


# ---------------------------------------------------------------------------
# Demais Telas do Menu Inicial (RF01)
# ---------------------------------------------------------------------------


def _renderizar_tela_jogar(motor: GerenciadorSessaoJogo) -> None:
    chaves_fases = [codigo for codigo, _ in FASES_JOGO]
    rotulos_fases = {codigo: nome for codigo, nome in FASES_JOGO}

    fase_escolhida = st.selectbox(
        "Escolha a fase que deseja jogar (RF02 — livre navegação e reinício independente):",
        options=chaves_fases,
        format_func=lambda k: rotulos_fases[k],
    )

    if fase_escolhida == "fase1":
        _renderizar_fase1(motor)
    elif fase_escolhida == "fase2":
        _renderizar_fase2(motor)
    elif fase_escolhida == "fase3":
        _renderizar_fase3(motor)
    elif fase_escolhida == "fase4":
        _renderizar_fase4(motor)
    elif fase_escolhida == "fase5":
        _renderizar_fase5(motor)


def _renderizar_tela_solver(motor: GerenciadorSessaoJogo) -> None:
    st.header("Resolver (Solver Automático — BFS e DFS com AVL)")
    st.caption(
        "Executa o solver real consumindo exatamente as mesmas regras `gerar_sucessores` do modo "
        "manual, com controle de estados visitados pela Árvore AVL própria."
    )

    cenarios = motor.fase5.listar_cenarios()
    mapa_nomes = {c.id_cenario: c.nome for c in cenarios}
    c1, c2 = st.columns(2)
    cenario_id = c1.selectbox(
        "Cenário de Mapa",
        options=[c.id_cenario for c in cenarios],
        format_func=lambda cid: mapa_nomes[cid],
    )
    alg_solver = c2.selectbox(
        "Algoritmo de Busca",
        options=["ambos", "bfs", "dfs_recursiva"],
        format_func=lambda a: {
            "ambos": "Comparar BFS e DFS Recursiva",
            "bfs": "BFS (Busca em Largura — Fila própria + AVL)",
            "dfs_recursiva": "DFS (Busca em Profundidade Recursiva + AVL)",
        }[a],
    )

    if st.button("Executar Solver Agora", type="primary", use_container_width=True):
        if alg_solver in ("ambos", "bfs"):
            motor.fase5.executar_solver_cenario(cenario_id, "bfs")
        if alg_solver in ("ambos", "dfs_recursiva"):
            motor.fase5.executar_solver_cenario(cenario_id, "dfs_recursiva")
        st.success("Solver executado com validação de equivalência no modo manual!")

    cenario_obj = motor.fase5.obter_cenario(cenario_id)
    pos = POSICOES_MAPA_PADRAO if cenario_id == CENARIO_PADRAO_ID else POSICOES_MAPA_EXPANDIDO

    res_bfs, ctrl_bfs = motor.fase5.obter_ultimo_resultado_busca(cenario_id, "bfs")
    res_dfs, ctrl_dfs = motor.fase5.obter_ultimo_resultado_busca(cenario_id, "dfs_recursiva")

    if res_bfs is not None and ctrl_bfs is not None:
        fig_b = _desenhar_grafo_veridia(
            grafo=cenario_obj.grafo,
            posicoes=pos,
            caminho_destaque=res_bfs.caminho_vertices,
            destino_final=cenario_obj.destino,
            titulo=f"{cenario_obj.nome} — Caminho BFS",
        )
        st.pyplot(fig_b, use_container_width=True)
        plt.close(fig_b)
        _renderizar_detalhes_busca("BFS (Busca em Largura)", res_bfs, ctrl_bfs)

    if res_dfs is not None and ctrl_dfs is not None:
        fig_d = _desenhar_grafo_veridia(
            grafo=cenario_obj.grafo,
            posicoes=pos,
            caminho_destaque=res_dfs.caminho_vertices,
            destino_final=cenario_obj.destino,
            titulo=f"{cenario_obj.nome} — Caminho DFS Recursiva",
        )
        st.pyplot(fig_d, use_container_width=True)
        plt.close(fig_d)
        _renderizar_detalhes_busca("DFS (Busca em Profundidade Recursiva)", res_dfs, ctrl_dfs)

    if res_bfs is None and res_dfs is None:
        st.info("Selecione o cenário e clique em **Executar Solver Agora** para visualizar o grafo, ordem de visita e árvore de busca.")


def _renderizar_tela_instrucoes() -> None:
    st.header("Instruções — Urna Lógica: O Enigma da Eleição de Verídia (2042)")
    st.markdown(
        """
### Narrativa (Universo 100% Fictício)
Na cidade fictícia de **Verídia (2042)**, após o encerramento da votação comunitária, os
arquivos de auditoria foram embaralhados e bloqueios de segurança foram acionados nas seções.
Sua missão como auditor lógico é conquistar os **5 Selos de Auditoria**:

1. **Fase 1 — O Arquivo Embaralhado (`Selo 1`)**:
   Gere um lote determinístico com `seed` fixa e ordene os registros usando **Bubble Sort**,
   **Merge Sort** ou **Quick Sort** implementados do zero, analisando tempo, comparações e movimentações.
2. **Fase 2 — A Central de Triagem (`Selo 2`)**:
   Utilize **Fila (FIFO)**, **Pilha (LIFO)** e **Lista Ligada** próprias para montar a trilha
   de custódia `E2 -> E4 -> E1 -> E6`. Você pode desfazer qualquer passo usando a Pilha de histórico.
3. **Fase 3 — O Mapa das Seções (`Selo 3`)**:
   Navegue pelo grafo próprio de 8 vértices (`A..H`) respeitando limites de energia e portas
   condicionais (`D` contém `pista_autenticacao` para abrir `H`; `E` contém `pista_sequencia`
   para abrir `G`). Compare sua rota manual com o **Solver real (BFS e DFS Recursiva)**.
4. **Fase 4 — O Cofre dos Estados (`Selo 4`)**:
   Comprove o enigma **"O estado que parece igual"** usando a **Árvore AVL própria**: o mesmo
   vértice `F` sem pista e com pista gera chaves canônicas distintas e ações diferentes, enquanto
   configurações equivalentes são barradas sem duplicação.
5. **Fase 5 — A Auditoria Final (`Selo 5`)**:
   Integre todas as fases, compare **BFS vs. DFS** no **Cenário Padrão (8 vértices)** e no
   **Cenário Expandido (14 vértices)** e gere o relatório de consistência ordenado com `merge_sort`
   ou `quick_sort` próprio.
        """
    )


def _renderizar_tela_resultados(motor: GerenciadorSessaoJogo) -> None:
    st.header("Resultados e Métricas")

    selos = motor.obter_selos()
    st.subheader(f"Progresso da Sessão Atual ({motor.total_selos_conquistados()}/5 Selos)")
    st.dataframe(
        [
            {
                "Selo": s["selo"],
                "Fase": s["fase"],
                "Status": "Conquistado" if s["conquistado"] else "Pendente",
            }
            for s in selos
        ],
        use_container_width=True,
    )

    if motor.fase5.ultimo_relatorio is not None:
        st.subheader("Último Relatório da Fase 5 (Sessão Atual)")
        _renderizar_relatorio_fase5(motor.fase5.ultimo_relatorio, motor)

    st.divider()
    st.subheader("Benchmarks Experimentais (`docs/resultados/`)")
    dir_res = _RAIZ_PROJETO / "docs" / "resultados"

    if st.button("Executar / Atualizar Benchmarks em docs/resultados/", type="primary"):
        from src.game.benchmarks import executar_todos_benchmarks

        executar_todos_benchmarks(diretorio_saida=dir_res)
        st.success("Benchmarks executados e salvos em `docs/resultados/`!")
        st.rerun()

    img_ord = dir_res / "benchmark_ordenacao.png"
    img_busca = dir_res / "benchmark_busca_bfs_dfs.png"
    md_resumo = dir_res / "resumo_benchmarks.md"
    txt_avl = dir_res / "evidencia_avl.txt"

    if img_ord.exists():
        st.image(str(img_ord), caption="Comparativo de Algoritmos de Ordenação (Bubble, Merge, Quick)")
    if img_busca.exists():
        st.image(str(img_busca), caption="Comparativo BFS vs DFS nos Cenários Padrão e Expandido")
    if md_resumo.exists():
        with st.expander("Resumo dos Benchmarks (Markdown)", expanded=True):
            st.markdown(md_resumo.read_text(encoding="utf-8"))
    if txt_avl.exists():
        with st.expander("Evidência Técnica da AVL (evidencia_avl.txt)", expanded=False):
            st.code(txt_avl.read_text(encoding="utf-8"), language="text")
    if not (img_ord.exists() or img_busca.exists() or md_resumo.exists()):
        st.info(
            "Nenhum arquivo encontrado em `docs/resultados/`. Clique no botão acima ou execute "
            "`python -m src.game.benchmarks` no terminal."
        )


def _renderizar_tela_sair(motor: GerenciadorSessaoJogo) -> None:
    st.header("Encerrar Sessão / Sair")
    st.markdown(
        "Ao encerrar a sessão, todos os estados em memória serão limpos com segurança "
        "e o jogo poderá ser reiniciado do zero a qualquer momento."
    )
    c1, c2 = st.columns(2)
    if c1.button("Confirmar Encerramento e Resetar Sessão", type="primary", use_container_width=True):
        motor.reiniciar_jogo_completo()
        st.session_state["feedback_fase"] = {}
        st.session_state["sessao_encerrada"] = True
        st.rerun()
    if c2.button("Apenas Limpar Feedbacks", use_container_width=True):
        st.session_state["feedback_fase"] = {}
        st.success("Mensagens de feedback limpas.")


# ---------------------------------------------------------------------------
# Ponto de Entrada Principal
# ---------------------------------------------------------------------------


def main() -> None:
    st.set_page_config(
        page_title="Urna Lógica — Verídia (2042)",
        page_icon="VL",
        layout="wide",
    )

    motor = _obter_motor()

    if st.session_state.get("sessao_encerrada", False):
        st.title("Urna Lógica — Sessão Encerrada")
        st.info("Sua sessão de auditoria em Verídia (2042) foi encerrada e reiniciada com segurança.")
        if st.button("Iniciar Nova Sessão", type="primary"):
            st.session_state["sessao_encerrada"] = False
            st.rerun()
        return

    menu = _renderizar_barra_lateral(motor)

    if menu == "Jogar":
        _renderizar_tela_jogar(motor)
    elif menu == "Resolver (Solver)":
        _renderizar_tela_solver(motor)
    elif menu == "Instruções":
        _renderizar_tela_instrucoes()
    elif menu == "Resultados/Métricas":
        _renderizar_tela_resultados(motor)
    elif menu == "Sair":
        _renderizar_tela_sair(motor)


if __name__ == "__main__":
    main()
