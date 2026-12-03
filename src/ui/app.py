"""Interface Web em Streamlit — Urna Lógica: O Enigma da Eleição de Verídia (2042).

Responsabilidades desta camada (estritamente apresentação):
- Renderizar o Menu Inicial obrigatório (RF01): Jogar, Resolver (Solver),
  Instruções, Resultados/Métricas e Sair.
- Exibir o progresso dos 5 Selos de Auditoria com feedback visual e permitir
  navegar ou reiniciar qualquer fase individualmente sem reiniciar o jogo inteiro (RF02).
- Visualizar em tempo real as estruturas próprias (registros, Fila, Pilha,
  Lista Ligada, Grafo interativo, Árvore AVL em SVG/ASCII) acionando exclusivamente
  os controladores em `src/game/`.
- Operar 100% localmente, adaptando-se automaticamente ao tema claro/escuro nativo.
"""

from __future__ import annotations

from pathlib import Path
import sys
from typing import Any

# Garante que a raiz do projeto esteja no sys.path ao executar `streamlit run src/ui/app.py`
_RAIZ_PROJETO = Path(__file__).resolve().parents[2]
if str(_RAIZ_PROJETO) not in sys.path:
    sys.path.insert(0, str(_RAIZ_PROJETO))

import streamlit as st

from src.algorithms.busca import ControladorVisitadosAVL, ResultadoBusca
from src.game.fase1 import ALGORITMOS_ORDENACAO, CRITERIOS_ORDENACAO
from src.game.fase3 import ENERGIA_INICIAL_PADRAO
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
from src.structures.avl import ArvoreAVL
from src.structures.grafo import Grafo
from src.ui.narrador import (
    PROXIMA_FASE,
    TransmissaoARIA,
    criar_transmissao_fase,
    criar_transmissao_intro,
    renderizar_popup_aria_typewriter_html,
)
from src.ui.styles import (
    injetar_estilo_terminal,
    renderizar_banner_desempate_html,
    renderizar_cofre_aberto_html,
    renderizar_hud_selos_html,
    renderizar_telemetria_fase1_html,
)
from src.ui.visualizacoes import (
    construir_arvore_desbalanceada_visual,
    construir_graficos_busca_echarts,
    construir_graficos_ordenacao_echarts,
    construir_opcao_mapa_veridia,
    renderizar_arvore_avl_svg,
    renderizar_barra_energia_html,
    renderizar_raio_x_estado_html,
    renderizar_tabuleiro_fase2_html,
)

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

FASES_JOGO: tuple[tuple[str, str, str], ...] = (
    ("fase1", "F1 · Arquivo", "Fase 1 — O Arquivo Embaralhado (Ordenação)"),
    ("fase2", "F2 · Triagem", "Fase 2 — A Central de Triagem (Fila, Pilha, Lista Ligada)"),
    ("fase3", "F3 · Mapa", "Fase 3 — O Mapa das Seções (Grafo + BFS/DFS)"),
    ("fase4", "F4 · Cofre AVL", "Fase 4 — O Cofre dos Estados (Árvore AVL)"),
    ("fase5", "F5 · Auditoria", "Fase 5 — A Auditoria Final (Integração e Cenários)"),
)

OPCOES_MENU: tuple[tuple[str, str], ...] = (
    ("Jogar", ":material/sports_esports: Jogar"),
    ("Resolver (Solver)", ":material/hub: Resolver (Solver)"),
    ("Instruções", ":material/menu_book: Instruções"),
    ("Resultados/Métricas", ":material/analytics: Resultados e Métricas"),
    ("Sair", ":material/logout: Sair"),
)


# ---------------------------------------------------------------------------
# Inicialização de Sessão, Tema e Feedback Gamificado
# ---------------------------------------------------------------------------


def _eh_modo_escuro() -> bool:
    """Detecta o tema ativo (padrão escuro tático, com alternância nativa para claro)."""
    try:
        tipo = st.context.theme.type
        if tipo in ("dark", "light"):
            return tipo == "dark"
        return True
    except Exception:
        return True


def _obter_motor() -> GerenciadorSessaoJogo:
    """Obtém ou inicializa o motor do jogo e metadados de apresentação na sessão."""
    if "motor_veridia" not in st.session_state:
        st.session_state["motor_veridia"] = GerenciadorSessaoJogo(seed_padrao=2042)
    if "feedback_fase" not in st.session_state:
        st.session_state["feedback_fase"] = {}
    if "toast_pendente" not in st.session_state:
        st.session_state["toast_pendente"] = None
    if "sessao_encerrada" not in st.session_state:
        st.session_state["sessao_encerrada"] = False
    if "fase_ativa" not in st.session_state:
        st.session_state["fase_ativa"] = "fase1"
    if "menu_principal_veridia" not in st.session_state:
        st.session_state["menu_principal_veridia"] = "Instruções"
    if "menu_destino_pendente" not in st.session_state:
        st.session_state["menu_destino_pendente"] = None
    if "selos_celebrados" not in st.session_state:
        st.session_state["selos_celebrados"] = []
    if "f3_mapa_rev" not in st.session_state:
        st.session_state["f3_mapa_rev"] = 0
    if "f1_palpite_resultado" not in st.session_state:
        st.session_state["f1_palpite_resultado"] = None
    if "aria_ativa" not in st.session_state:
        st.session_state["aria_ativa"] = True
    if "aria_eventos_vistos" not in st.session_state:
        st.session_state["aria_eventos_vistos"] = []
    if "aria_popup_solicitado" not in st.session_state:
        st.session_state["aria_popup_solicitado"] = None
    if "aria_popup_seq" not in st.session_state:
        st.session_state["aria_popup_seq"] = 0
    return st.session_state["motor_veridia"]


def _resumir_mensagem_toast(mensagem: str, limite: int = 110) -> str:
    """Mantém a notificação de toast curta e direta."""
    limpa = " ".join(mensagem.split())
    if len(limpa) <= limite:
        return limpa
    return limpa[: limite - 1].rstrip() + "…"


def _definir_feedback(
    chave: str,
    sucesso: bool,
    mensagem: str,
    *,
    icone_toast: str | None = None,
) -> None:
    st.session_state["feedback_fase"][chave] = (sucesso, mensagem)
    icone = icone_toast or (":material/check_circle:" if sucesso else ":material/block:")
    st.session_state["toast_pendente"] = (_resumir_mensagem_toast(mensagem), icone)


def _consumir_toast_pendente() -> None:
    """Exibe o toast enfileirado após `st.rerun()` para feedback tátil instantâneo."""
    pendente = st.session_state.get("toast_pendente")
    if pendente is not None:
        msg_toast, icone = pendente
        st.session_state["toast_pendente"] = None
        st.toast(msg_toast, icon=icone)


def _exibir_feedback(chave: str) -> None:
    feedback = st.session_state.get("feedback_fase", {}).get(chave)
    if feedback is None:
        return
    sucesso, mensagem = feedback
    if sucesso:
        st.success(mensagem, icon=":material/check_circle:")
    else:
        st.error(mensagem, icon=":material/error:")


def _abrir_popup_aria(transmissao: TransmissaoARIA) -> None:
    """Abre janela popup centralizada da A.R.I.A. com texto digitado em tempo real."""
    icone_modal = {
        "briefing": ":material/smart_toy:",
        "alerta": ":material/warning:",
        "comemorando": ":material/verified:",
    }[transmissao.expressao]

    st.session_state["aria_popup_seq"] = int(st.session_state.get("aria_popup_seq", 0)) + 1
    uid = f"{transmissao.evento_id}_{st.session_state['aria_popup_seq']}"

    @st.dialog(
        transmissao.titulo_modal,
        width="medium",
        position="center",
        dismissible=True,
        icon=icone_modal,
    )
    def _dialog_aria() -> None:
        st.html(renderizar_popup_aria_typewriter_html(transmissao, uid=uid))

        if transmissao.eh_intro:
            c1, c2 = st.columns(2)
            if c1.button(
                "Começar Investigação (Fase 1) →",
                icon=":material/play_arrow:",
                type="primary",
                width="stretch",
                key="aria_dlg_ir_f1",
            ):
                st.session_state["menu_destino_pendente"] = "Jogar"
                st.session_state["fase_ativa"] = "fase1"
                st.session_state["seletor_fase_jogar"] = "fase1"
                st.rerun()
            if c2.button(
                "Ler as Instruções primeiro",
                icon=":material/menu_book:",
                width="stretch",
                key="aria_dlg_fechar_intro",
            ):
                st.rerun()
        elif transmissao.eh_conquista and transmissao.codigo_fase in PROXIMA_FASE:
            prox_codigo, prox_nome = PROXIMA_FASE[transmissao.codigo_fase]
            c1, c2 = st.columns(2)
            if c1.button(
                f"Avançar para {prox_nome}",
                icon=":material/arrow_forward:",
                type="primary",
                width="stretch",
                key="aria_dlg_prox_fase",
            ):
                st.session_state["fase_ativa"] = prox_codigo
                st.session_state["seletor_fase_jogar"] = prox_codigo
                st.rerun()
            if c2.button(
                "Continuar nesta fase",
                icon=":material/close:",
                width="stretch",
                key="aria_dlg_ficar",
            ):
                st.rerun()
        else:
            if st.button(
                "Entendi — Continuar no jogo",
                icon=":material/check:",
                type="primary",
                width="stretch",
                key="aria_dlg_ok",
            ):
                st.rerun()

    _dialog_aria()


def _solicitar_popup_fase_aria(
    motor: GerenciadorSessaoJogo,
    codigo_fase: str,
    *,
    concluida: bool,
) -> None:
    """Enfileira abertura manual do popup da A.R.I.A. para a fase atual."""
    feedback = st.session_state.get("feedback_fase", {}).get(codigo_fase)
    ultimo_sucesso: bool | None = feedback[0] if feedback is not None else None
    st.session_state["aria_popup_solicitado"] = criar_transmissao_fase(
        codigo_fase,
        concluida=concluida,
        ultimo_sucesso=ultimo_sucesso,
        total_selos=motor.total_selos_conquistados(),
    )


def _processar_popup_aria(motor: GerenciadorSessaoJogo, menu_ativo: str) -> None:
    """Decide se um único popup da A.R.I.A. deve ser exibido neste rerun."""
    solicitado = st.session_state.get("aria_popup_solicitado")
    if isinstance(solicitado, TransmissaoARIA):
        st.session_state["aria_popup_solicitado"] = None
        _abrir_popup_aria(solicitado)
        return

    if not st.session_state.get("aria_ativa", True):
        return

    vistos: list[str] = st.session_state.setdefault("aria_eventos_vistos", [])

    # 1. Abertura da campanha (página inicial Instruções ou entrada direta em Jogar)
    if menu_ativo in ("Instruções", "Jogar") and "intro" not in vistos:
        vistos.append("intro")
        _abrir_popup_aria(criar_transmissao_intro())
        return

    if menu_ativo != "Jogar":
        return

    fase_ativa = str(st.session_state.get("fase_ativa", "fase1"))
    concluidas = {
        "fase1": motor.fase1.esta_concluida(),
        "fase2": motor.fase2.esta_concluida(),
        "fase3": motor.fase3.esta_concluida(),
        "fase4": motor.fase4.esta_concluida(),
        "fase5": motor.fase5.esta_concluida(),
    }

    # 2. Prioridade máxima na fase: comemorar conquista do Selo da fase ativa
    chave_conquista = f"conquista_{fase_ativa}"
    if concluidas.get(fase_ativa, False) and chave_conquista not in vistos:
        vistos.append(chave_conquista)
        if f"briefing_{fase_ativa}" not in vistos:
            vistos.append(f"briefing_{fase_ativa}")
        _abrir_popup_aria(
            criar_transmissao_fase(
                fase_ativa,
                concluida=True,
                ultimo_sucesso=True,
                total_selos=motor.total_selos_conquistados(),
            )
        )
        return

    # 3. Primeira visita a cada fase (1 a 5) ainda não concluída: briefing do objetivo
    chave_briefing = f"briefing_{fase_ativa}"
    if (not concluidas.get(fase_ativa, False)) and chave_briefing not in vistos:
        vistos.append(chave_briefing)
        _abrir_popup_aria(
            criar_transmissao_fase(
                fase_ativa,
                concluida=False,
                ultimo_sucesso=None,
                total_selos=motor.total_selos_conquistados(),
                forcar_briefing=True,
            )
        )


def _celebrar_novos_selos(motor: GerenciadorSessaoJogo) -> None:
    """Dispara notificações (toast/balloons) na primeira conquista de cada selo e na Auditoria Final."""
    celebrados: list[str] = st.session_state.setdefault("selos_celebrados", [])
    baloes_disparados = False

    for item in motor.obter_selos():
        chave_selo = str(item["selo"])
        if item["conquistado"] and chave_selo not in celebrados:
            celebrados.append(chave_selo)
            st.toast(
                f"Selo conquistado: {chave_selo} ({item['fase']})!",
                icon=":material/verified:",
            )

    if motor.fase5.esta_concluida() and "SELO5_BALOES" not in celebrados:
        celebrados.append("SELO5_BALOES")
        st.balloons()
        baloes_disparados = True

    if motor.total_selos_conquistados() == 5 and "CAMPANHA_COMPLETA" not in celebrados:
        celebrados.append("CAMPANHA_COMPLETA")
        if not baloes_disparados:
            st.balloons()
        st.toast(
            "Auditoria completa! Você conquistou todos os 5 Selos de Verídia (2042)!",
            icon=":material/workspace_premium:",
        )


def _limpar_celebracao_fase(codigo_fase: str) -> None:
    """Permite celebrar novamente o selo de uma fase caso ela seja reiniciada."""
    mapa_selo = {
        "fase1": "Selo 1 — Integridade dos Registros",
        "fase2": "Selo 2 — Trilha de Custódia",
        "fase3": "Selo 3 — Navegação das Seções",
        "fase4": "Selo 4 — Cofre dos Estados (AVL)",
        "fase5": "Selo 5 — Auditoria Final de Verídia",
    }
    celebrados: list[str] = st.session_state.get("selos_celebrados", [])
    alvo = mapa_selo.get(codigo_fase)
    if alvo and alvo in celebrados:
        celebrados.remove(alvo)
    if codigo_fase == "fase5" and "SELO5_BALOES" in celebrados:
        celebrados.remove("SELO5_BALOES")
    if "CAMPANHA_COMPLETA" in celebrados:
        celebrados.remove("CAMPANHA_COMPLETA")
    vistos: list[str] = st.session_state.get("aria_eventos_vistos", [])
    chave_conquista = f"conquista_{codigo_fase}"
    if chave_conquista in vistos:
        vistos.remove(chave_conquista)


# ---------------------------------------------------------------------------
# Utilitários de Apresentação (Replay de Busca + Detalhes BFS/DFS)
# ---------------------------------------------------------------------------


def _reconstruir_caminho_ate_estado(
    estado_alvo: Estado,
    arvore_busca: dict[Estado, tuple[Estado | None, str]],
) -> list[str]:
    """Reconstrói a sequência de vértices da origem até `estado_alvo` na árvore de busca."""
    caminho_reverso: list[str] = []
    atual: Estado | None = estado_alvo
    passos_restantes = len(arvore_busca) + 1
    while atual is not None and passos_restantes > 0:
        caminho_reverso.append(atual.posicao_atual)
        entrada = arvore_busca.get(atual)
        if entrada is None:
            break
        atual = entrada[0]
        passos_restantes -= 1
    caminho_reverso.reverse()
    return caminho_reverso


def _renderizar_replay_busca(
    chave_unica: str,
    titulo: str,
    grafo: Grafo,
    posicoes: dict[str, tuple[float, float]],
    destino_final: str,
    resultado: ResultadoBusca,
    ctrl_avl: ControladorVisitadosAVL,
) -> None:
    """Exibe mapa com replay fluido (sem piscar), métricas e inspeção técnica."""
    modo_escuro = _eh_modo_escuro()
    ordem = resultado.ordem_visita
    total_passos = max(1, len(ordem))

    with st.container(border=True):
        c_head, c_badge = st.columns([4, 1], vertical_alignment="center")
        with c_head:
            st.subheader(titulo)
        with c_badge:
            if resultado.encontrou:
                st.badge("Solução encontrada", icon=":material/check_circle:", color="green")
            else:
                st.badge("Sem solução", icon=":material/cancel:", color="red")

        with st.grid(4):
            st.metric(
                "Passos / Custo",
                f"{max(0, len(resultado.caminho_vertices) - 1)} / {resultado.custo_total}",
                border=True,
            )
            st.metric("Estados visitados", resultado.estados_visitados, border=True)
            st.metric("Repetidos evitados", resultado.estados_repetidos_evitados, border=True)
            st.metric("Tempo (ms)", f"{resultado.tempo_ms:.3f}", border=True)
            st.metric("Máx. Fila / Pilha", resultado.tamanho_max_estrutura, border=True)
            st.metric("Nós na AVL", resultado.avl_nos, border=True)
            st.metric("Altura da AVL", resultado.avl_altura, border=True)
            st.metric("Rotações da AVL", resultado.avl_total_rotacoes, border=True)

        if resultado.encontrou:
            st.info(
                f"Rota validada: `{' → '.join(resultado.caminho_vertices)}`",
                title="Caminho encontrado pelo solver real",
                icon=":material/route:",
            )
        else:
            st.warning(
                "Nenhum caminho válido foi encontrado com a energia atual.",
                icon=":material/warning:",
            )

        # Replay interativo passo a passo + animação fluida via fragmento (key fixa no ECharts)
        if ordem:
            chave_passo = f"replay_passo_{chave_unica}"
            chave_anim = f"replay_animando_{chave_unica}"
            chave_tick0 = f"replay_tick0_{chave_unica}"

            if chave_passo not in st.session_state:
                st.session_state[chave_passo] = total_passos
            if st.session_state[chave_passo] > total_passos:
                st.session_state[chave_passo] = total_passos
            if chave_anim not in st.session_state:
                st.session_state[chave_anim] = False

            c_tit_rep, c_vel_rep = st.columns([3, 2], vertical_alignment="center")
            with c_tit_rep:
                st.markdown("##### :material/play_circle: Replay e animação da exploração")
            with c_vel_rep:
                velocidade_seg = st.slider(
                    "Velocidade (s/passo)",
                    min_value=0.15,
                    max_value=1.0,
                    value=0.35,
                    step=0.05,
                    format="%.2fs",
                    key=f"vel_anim_{chave_unica}",
                )

            animando_agora = bool(st.session_state.get(chave_anim, False))
            intervalo_fragmento = float(velocidade_seg) if animando_agora else None

            @st.fragment(run_every=intervalo_fragmento)
            def _palco_replay_fluido() -> None:
                esta_animando = bool(st.session_state.get(chave_anim, False))
                if esta_animando:
                    if st.session_state.get(chave_tick0, False):
                        st.session_state[chave_tick0] = False
                    elif int(st.session_state[chave_passo]) < total_passos:
                        st.session_state[chave_passo] = int(st.session_state[chave_passo]) + 1
                    else:
                        st.session_state[chave_anim] = False
                        st.toast(
                            f"Exploração concluída: {total_passos} estados visitados.",
                            icon=":material/play_circle:",
                        )
                        st.rerun()

                col_ctrl1, col_ctrl2, col_ctrl3, col_anim = st.columns(
                    [1, 1, 1, 2.2],
                    vertical_alignment="bottom",
                )
                if col_ctrl1.button(
                    "Início",
                    icon=":material/first_page:",
                    key=f"btn_ini_{chave_unica}",
                    width="stretch",
                ):
                    st.session_state[chave_passo] = 1
                    if st.session_state.get(chave_anim, False):
                        st.session_state[chave_anim] = False
                        st.rerun()
                if col_ctrl2.button(
                    "Anterior",
                    icon=":material/chevron_left:",
                    key=f"btn_ant_{chave_unica}",
                    width="stretch",
                ):
                    st.session_state[chave_passo] = max(1, int(st.session_state[chave_passo]) - 1)
                    if st.session_state.get(chave_anim, False):
                        st.session_state[chave_anim] = False
                        st.rerun()
                if col_ctrl3.button(
                    "Próximo",
                    icon=":material/chevron_right:",
                    key=f"btn_prox_{chave_unica}",
                    width="stretch",
                ):
                    st.session_state[chave_passo] = min(
                        total_passos,
                        int(st.session_state[chave_passo]) + 1,
                    )
                    if st.session_state.get(chave_anim, False):
                        st.session_state[chave_anim] = False
                        st.rerun()

                if st.session_state.get(chave_anim, False):
                    if col_anim.button(
                        "⏹ Pausar Exploração",
                        key=f"btn_anim_{chave_unica}",
                        width="stretch",
                    ):
                        st.session_state[chave_anim] = False
                        st.rerun()
                else:
                    if col_anim.button(
                        "▶ Assistir Exploração",
                        type="primary",
                        key=f"btn_anim_{chave_unica}",
                        width="stretch",
                    ):
                        if int(st.session_state[chave_passo]) >= total_passos:
                            st.session_state[chave_passo] = 1
                        st.session_state[chave_anim] = True
                        st.session_state[chave_tick0] = True
                        st.rerun()

                passo_atual = st.slider(
                    "Passo da busca (ordem de expansão real)",
                    min_value=1,
                    max_value=total_passos,
                    key=chave_passo,
                )

                estado_foco = ordem[passo_atual - 1]
                visitados_ate_passo = [e.posicao_atual for e in ordem[:passo_atual]]
                mostrar_caminho_final = (passo_atual == total_passos) and resultado.encontrou
                caminho_ate_foco = (
                    resultado.caminho_vertices
                    if mostrar_caminho_final
                    else _reconstruir_caminho_ate_estado(estado_foco, resultado.arvore_busca)
                )
                pistas_foco = ", ".join(estado_foco.pistas_coletadas) or "nenhuma"
                trajeto_txt = " → ".join(caminho_ate_foco) if caminho_ate_foco else estado_foco.posicao_atual

                st.caption(
                    f"Passo **{passo_atual}/{total_passos}** — Expandindo vértice "
                    f"`{estado_foco.posicao_atual}` | Trajeto até aqui: `{trajeto_txt}` | "
                    f"Pistas: `{pistas_foco}` | Energia: `{estado_foco.energia_restante}` | "
                    f"Custo: `{estado_foco.custo_acumulado}`"
                )
                opt_mapa, _ = construir_opcao_mapa_veridia(
                    grafo=grafo,
                    posicoes=posicoes,
                    modo_escuro=modo_escuro,
                    posicao_atual=estado_foco.posicao_atual,
                    caminho_destaque=caminho_ate_foco,
                    destino_final=destino_final,
                    pistas_coletadas=estado_foco.pistas_coletadas,
                    vertices_visitados_replay=visitados_ate_passo,
                    selecionavel=False,
                )
                st.echarts_chart(
                    opt_mapa,
                    height=380,
                    key=f"echarts_replay_{chave_unica}",
                    alt=f"Mapa interativo da exploração de {titulo}",
                )

            _palco_replay_fluido()

        with st.expander("Inspecionar ordem de visita, árvore de busca e AVL", icon=":material/account_tree:"):
            aba_ordem, aba_arvore, aba_avl_svg, aba_avl_txt = st.tabs(
                ["Ordem de visita", "Árvore de busca", "AVL (Gráfica)", "AVL (ASCII)"]
            )
            with aba_ordem:
                linhas_ordem = [
                    f"{idx + 1:02d}. {est.chave_textual()} "
                    f"(energia={est.energia_restante}, custo={est.custo_acumulado})"
                    for idx, est in enumerate(resultado.ordem_visita)
                ]
                st.code("\n".join(linhas_ordem), language="text")
            with aba_arvore:
                linhas_arvore: list[str] = []
                for est, (pai, acao) in resultado.arvore_busca.items():
                    if pai is None:
                        linhas_arvore.append(f"RAIZ: {est.chave_textual()}")
                    else:
                        linhas_arvore.append(
                            f"{est.chave_textual()}  <-  {pai.chave_textual()}  [{acao}]"
                        )
                st.code("\n".join(linhas_arvore), language="text")
            with aba_avl_svg:
                st.html(
                    renderizar_arvore_avl_svg(
                        ctrl_avl.arvore.raiz,
                        modo_escuro=modo_escuro,
                        titulo=f"Árvore AVL de estados visitados ({ctrl_avl.tamanho} nós, h={ctrl_avl.altura})",
                    )
                )
            with aba_avl_txt:
                st.code(ctrl_avl.renderizar_ascii(), language="text")


# ---------------------------------------------------------------------------
# Barra Lateral — Menu Inicial (RF01) e HUD dos 5 Selos de Auditoria
# ---------------------------------------------------------------------------


def _renderizar_barra_lateral(motor: GerenciadorSessaoJogo) -> str:
    with st.sidebar:
        st.title(":material/how_to_vote: Urna Lógica")
        st.caption("Terminal de Investigação Forense · Verídia (2042)")

        st.subheader("Menu inicial")
        mapa_rotulos = {chave: rotulo for chave, rotulo in OPCOES_MENU}
        menu_escolhido = st.radio(
            "Navegação principal",
            options=[chave for chave, _ in OPCOES_MENU],
            format_func=lambda k: mapa_rotulos[k],
            label_visibility="collapsed",
            key="menu_principal_veridia",
        )

        selos = motor.obter_selos()
        conquistados = motor.total_selos_conquistados()

        with st.container(border=True):
            st.markdown(f"**Selos de auditoria ({conquistados}/5)**")
            st.progress(conquistados / 5.0)
            for item in selos:
                if item["conquistado"]:
                    st.badge(
                        item["selo"],
                        icon=":material/verified:",
                        color="green",
                    )
                else:
                    st.badge(
                        item["selo"],
                        icon=":material/lock:",
                        color="gray",
                    )

        st.toggle(
            "Popups automáticos A.R.I.A.",
            key="aria_ativa",
            help="Abre automaticamente a janela da A.R.I.A. na história inicial, entrada das fases e conquistas.",
        )
        if st.button(
            "Rever história (A.R.I.A.)",
            icon=":material/smart_toy:",
            width="stretch",
            key="btn_rever_intro_aria",
        ):
            st.session_state["aria_popup_solicitado"] = criar_transmissao_intro()
            st.rerun()

        st.caption(
            ":material/contrast: Alterne entre **Claro** e **Escuro** no menu "
            "superior direito (`⋮` → *Settings* → *Theme*)."
        )

        if st.button(
            "Reiniciar jogo completo",
            icon=":material/restart_alt:",
            width="stretch",
            key="btn_reset_global",
        ):
            ok, msg = motor.reiniciar_jogo_completo()
            st.session_state["feedback_fase"] = {}
            st.session_state["sessao_encerrada"] = False
            st.session_state["selos_celebrados"] = []
            st.session_state["f3_mapa_rev"] = st.session_state.get("f3_mapa_rev", 0) + 1
            st.session_state["f1_palpite_resultado"] = None
            st.session_state["aria_eventos_vistos"] = []
            st.session_state["aria_popup_solicitado"] = None
            st.session_state["menu_destino_pendente"] = "Instruções"
            st.toast(msg if ok else "Falha ao reiniciar.", icon=":material/restart_alt:")
            st.rerun()

    return menu_escolhido


# ---------------------------------------------------------------------------
# Renderização das 5 Fases (Modo Jogar)
# ---------------------------------------------------------------------------


def _formatar_tabela_registros_com_badges(
    linhas: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Converte o campo Status em lista de 1 elemento para renderização em badges coloridos."""
    return [
        {
            "ID": linha["ID"],
            "Zona": linha["Zona"],
            "Seção": linha["Seção"],
            "Opção": linha["Opção"],
            "Horário": linha["Horário"],
            "Status": [linha["Status"]],
        }
        for linha in linhas
    ]


def _renderizar_fase1(motor: GerenciadorSessaoJogo) -> None:
    fase1 = motor.fase1
    modo_escuro = _eh_modo_escuro()

    col_tit, col_aria, col_dica, col_btn = st.columns([4.4, 1.3, 1.2, 1.3], vertical_alignment="center")
    with col_tit:
        st.header(":material/sort: Fase 1: O Arquivo Embaralhado")
        st.caption(
            "Gere lotes determinísticos com `seed` fixa e ordene os registros fictícios "
            "com Bubble Sort, Merge Sort ou Quick Sort próprios."
        )
    with col_aria:
        if st.button("A.R.I.A.", icon=":material/smart_toy:", key="aria_btn_f1", width="stretch"):
            _solicitar_popup_fase_aria(motor, "fase1", concluida=fase1.esta_concluida())
            st.rerun()
    with col_dica:
        with st.popover("Dica", icon=":material/lightbulb:", width="stretch"):
            st.markdown(
                "- **Bubble Sort**: $O(n^2)$, simples mas cresce rápido em comparações.\n"
                "- **Merge Sort**: $O(n \\log n)$ garantido e estável em empates.\n"
                "- **Quick Sort**: muito rápido na prática com poucas movimentações.\n\n"
                "Experimente aumentar o tamanho do lote para `200` ou `500` e comparar os três!"
            )
    with col_btn:
        if st.button(
            "Reiniciar",
            icon=":material/refresh:",
            key="reset_f1",
            width="stretch",
        ):
            ok, msg = motor.reiniciar_fase("fase1")
            _limpar_celebracao_fase("fase1")
            st.session_state["f1_palpite_resultado"] = None
            _definir_feedback("fase1", ok, msg)
            st.rerun()

    _exibir_feedback("fase1")

    with st.container(border=True):
        c1, c2, c3, c4 = st.columns(4, vertical_alignment="bottom")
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

        # Mini-desafio lúdico: palpite antes do comparativo
        palpite = st.segmented_control(
            "Palpite do auditor (opcional): qual algoritmo fará menos comparações ao comparar os 3?",
            options=["Bubble Sort", "Merge Sort", "Quick Sort"],
            key="f1_palpite_alg",
        )

        b1, b2, b3 = st.columns(3)
        if b1.button(
            "Gerar / embaralhar lote",
            icon=":material/shuffle:",
            width="stretch",
        ):
            ok, msg = fase1.gerar_novo_lote(int(qtd_input), int(seed_input))
            st.session_state["f1_palpite_resultado"] = None
            _definir_feedback("fase1", ok, msg)
            st.rerun()
        if b2.button(
            "Ordenar lote",
            icon=":material/play_arrow:",
            type="primary",
            width="stretch",
        ):
            if int(qtd_input) != fase1.quantidade or int(seed_input) != fase1.seed:
                fase1.gerar_novo_lote(int(qtd_input), int(seed_input))
            ok, msg, _ = fase1.ordenar(algoritmo=alg_sel, criterio=criterio_sel)
            _definir_feedback("fase1", ok, msg)
            st.rerun()
        if b3.button(
            "Comparar Bubble × Merge × Quick",
            icon=":material/leaderboard:",
            width="stretch",
        ):
            if int(qtd_input) != fase1.quantidade or int(seed_input) != fase1.seed:
                fase1.gerar_novo_lote(int(qtd_input), int(seed_input))
            ok, msg, resultados = fase1.comparar_todos_algoritmos(criterio=criterio_sel)
            if ok and palpite and resultados:
                melhor = resultados[0]
                for r in resultados[1:]:
                    if r.comparacoes < melhor.comparacoes:
                        melhor = r
                nome_melhor = ALGORITMOS_ORDENACAO[melhor.algoritmo][0]
                acertou = palpite == nome_melhor
                st.session_state["f1_palpite_resultado"] = (
                    acertou,
                    palpite,
                    nome_melhor,
                    melhor.comparacoes,
                )
            _definir_feedback("fase1", ok, msg)
            st.rerun()

    palpite_res = st.session_state.get("f1_palpite_resultado")
    if palpite_res is not None:
        acertou, palpite_dado, nome_vencedor, min_comp = palpite_res
        if acertou:
            st.success(
                f"Acertou o palpite! **{nome_vencedor}** venceu com apenas **{min_comp}** comparações.",
                icon=":material/emoji_events:",
            )
        else:
            st.info(
                f"Seu palpite foi **{palpite_dado}**, mas neste lote quem fez menos comparações "
                f"foi **{nome_vencedor}** (**{min_comp}** comparações).",
                icon=":material/insights:",
            )

    resumo = fase1.obter_resumo()
    st.html(
        renderizar_banner_desempate_html(
            criterio_atual=str(criterio_sel),
            nome_criterio=CRITERIOS_ORDENACAO[criterio_sel][0],
            modo_escuro=modo_escuro,
        )
    )

    html_telemetria = renderizar_telemetria_fase1_html(
        resumo["historico_execucoes"],
        seed_atual=int(resumo["seed"]),
        quantidade_atual=int(resumo["quantidade"]),
        criterio_atual=str(criterio_sel),
        modo_escuro=modo_escuro,
    )
    if html_telemetria:
        st.markdown("##### :material/monitoring: Telemetria simultânea (Bubble × Merge × Quick)")
        st.html(html_telemetria)

    graficos_ord = construir_graficos_ordenacao_echarts(
        resumo["historico_execucoes"],
        modo_escuro=modo_escuro,
    )
    if graficos_ord is not None:
        opt_ops, opt_tempo = graficos_ord
        g1, g2 = st.columns(2)
        with g1:
            with st.container(border=True):
                st.markdown("**Comparações × Movimentações (último lote por algoritmo)**")
                st.echarts_chart(
                    opt_ops,
                    height=260,
                    alt="Gráfico de barras comparando comparações e movimentações entre os algoritmos de ordenação",
                )
        with g2:
            with st.container(border=True):
                st.markdown("**Tempo de execução (ms)**")
                st.echarts_chart(
                    opt_tempo,
                    height=260,
                    alt="Gráfico de barras comparando o tempo em milissegundos dos algoritmos de ordenação",
                )

    eh_composta = criterio_sel == "composta"
    col_cfg_reg: dict[str, Any] = {
        "ID": st.column_config.TextColumn(
            "ID",
            help="Identificador forense do registro (VR-xxxx)",
        ),
        "Zona": st.column_config.NumberColumn(
            "Zona · [1º]" if eh_composta else "Zona",
            help="1º critério de ordenação na chave composta (zona → seção → timestamp)",
        ),
        "Seção": st.column_config.NumberColumn(
            "Seção · [2º]" if eh_composta else "Seção",
            help="2º critério de desempate na chave composta (zona → seção → timestamp)",
        ),
        "Horário": st.column_config.TextColumn(
            "Horário · [3º]" if eh_composta else "Horário",
            help="3º critério de desempate na chave composta (zona → seção → timestamp)",
        ),
        "Status": st.column_config.MultiselectColumn(
            "Status",
            options=["CONFERIDO", "PENDENTE", "DIVERGENTE"],
            color=["green", "orange", "red"],
        ),
    }

    col_emb, col_ord = st.columns(2)
    with col_emb:
        st.subheader(f"Lote embaralhado (`seed={resumo['seed']}`)")
        st.dataframe(
            _formatar_tabela_registros_com_badges(resumo["lote_original_tabela"]),
            column_config=col_cfg_reg,
            hide_index=True,
            height=300,
            alt="Tabela de registros eleitorais fictícios embaralhados de Verídia",
        )
    with col_ord:
        st.subheader("Lote ordenado")
        if resumo["lote_ordenado_tabela"]:
            st.dataframe(
                _formatar_tabela_registros_com_badges(resumo["lote_ordenado_tabela"]),
                column_config=col_cfg_reg,
                hide_index=True,
                height=300,
                alt="Tabela de registros eleitorais fictícios após a ordenação",
            )
        else:
            st.info(
                "Clique em **Ordenar lote** ou **Comparar Bubble × Merge × Quick** para executar a ordenação.",
                icon=":material/info:",
            )

    if resumo["historico_execucoes"]:
        with st.expander(
            f"Histórico completo de execuções ({len(resumo['historico_execucoes'])})",
            icon=":material/history:",
        ):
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
            st.dataframe(
                tabela_hist,
                hide_index=True,
                alt="Histórico de métricas das execuções de ordenação da Fase 1",
            )


def _renderizar_fase2(motor: GerenciadorSessaoJogo) -> None:
    fase2 = motor.fase2
    modo_escuro = _eh_modo_escuro()

    col_tit, col_aria, col_dica, col_btn = st.columns([4.4, 1.3, 1.2, 1.3], vertical_alignment="center")
    with col_tit:
        st.header(":material/view_kanban: Fase 2: A Central de Triagem")
        st.caption(
            "Organize as evidências fictícias na trilha de custódia usando exclusivamente "
            "Fila (FIFO), Pilha (LIFO) e Lista Ligada próprias, com histórico de Desfazer."
        )
    with col_aria:
        if st.button("A.R.I.A.", icon=":material/smart_toy:", key="aria_btn_f2", width="stretch"):
            _solicitar_popup_fase_aria(motor, "fase2", concluida=fase2.esta_concluida())
            st.rerun()
    with col_dica:
        with st.popover("Dica", icon=":material/lightbulb:", width="stretch"):
            st.markdown(
                "- Na **Fila (FIFO)** só sai quem está na **FRENTE**.\n"
                "- Na **Pilha (LIFO)** só sai quem está no **TOPO**.\n"
                "- Use a Pilha como área de estacionamento temporário para revelar a evidência "
                "destacada como **PRÓXIMA**, e devolva da Pilha para o fim da Fila quando precisar "
                "acessar um item mais abaixo!\n"
                "- **Meta de eficiência:** é possível concluir em **8 movimentos**."
            )
    with col_btn:
        if st.button(
            "Reiniciar",
            icon=":material/refresh:",
            key="reset_f2",
            width="stretch",
        ):
            ok, msg = motor.reiniciar_fase("fase2")
            _limpar_celebracao_fase("fase2")
            _definir_feedback("fase2", ok, msg)
            st.rerun()

    _exibir_feedback("fase2")

    estado = fase2.obter_estado()
    proxima = estado["proxima_esperada"] or "Concluída!"
    movs = int(estado["metricas"]["movimentacoes_validas"])
    frente_fila = estado["fila_entrada"][0] if estado["fila_entrada"] else "vazia"
    topo_pilha = estado["pilha_temporaria"][0] if estado["pilha_temporaria"] else "vazia"

    with st.grid(4):
        st.metric("Próxima esperada", proxima, border=True)
        st.metric(
            "Movimentos válidos",
            movs,
            delta="Ótimo (8 mov.)" if estado["concluida"] and movs <= 8 else None,
            border=True,
        )
        st.metric("Tentativas bloqueadas", estado["metricas"]["tentativas_invalidas"], border=True)
        st.metric("Histórico (Desfazer)", estado["qtd_acoes_historico"], border=True)

    if estado["concluida"]:
        st.success(
            "Selo 2 conquistado! A trilha de custódia foi montada na sequência exata.",
            icon=":material/verified:",
        )

    # Tabuleiro visual (Meta + Esteira FIFO + Torre LIFO + Lista Duplamente Ligada)
    st.html(renderizar_tabuleiro_fase2_html(estado, modo_escuro=modo_escuro))

    # Painel de controles com rótulo dinâmico da peça que será movida
    st.markdown("##### :material/touch_app: Operações de triagem")
    b1, b2, b3, b4, b5 = st.columns(5)
    if b1.button(
        f"Fila ({frente_fila}) → Pilha",
        icon=":material/move_down:",
        width="stretch",
        key="f2_fila_pilha",
    ):
        ok, msg = fase2.mover_fila_para_pilha()
        _definir_feedback("fase2", ok, msg)
        st.rerun()
    if b2.button(
        f"Fila ({frente_fila}) → Lista",
        icon=":material/check:",
        type="primary" if frente_fila == proxima else "secondary",
        width="stretch",
        key="f2_fila_lista",
    ):
        ok, msg = fase2.mover_fila_para_lista()
        _definir_feedback("fase2", ok, msg)
        st.rerun()
    if b3.button(
        f"Pilha ({topo_pilha}) → Lista",
        icon=":material/check:",
        type="primary" if topo_pilha == proxima else "secondary",
        width="stretch",
        key="f2_pilha_lista",
    ):
        ok, msg = fase2.mover_pilha_para_lista()
        _definir_feedback("fase2", ok, msg)
        st.rerun()
    if b4.button(
        f"Pilha ({topo_pilha}) → Fila",
        icon=":material/move_up:",
        width="stretch",
        key="f2_pilha_fila",
    ):
        ok, msg = fase2.mover_pilha_para_fila()
        _definir_feedback("fase2", ok, msg)
        st.rerun()
    if b5.button(
        "Desfazer (Pilha)",
        icon=":material/undo:",
        width="stretch",
        key="f2_desfazer",
    ):
        ok, msg = fase2.desfazer()
        _definir_feedback("fase2", ok, msg, icone_toast=":material/undo:" if ok else ":material/block:")
        st.rerun()


def _renderizar_fase3(motor: GerenciadorSessaoJogo) -> None:
    fase3 = motor.fase3
    modo_escuro = _eh_modo_escuro()

    col_tit, col_aria, col_dica, col_btn = st.columns([4.4, 1.3, 1.2, 1.3], vertical_alignment="center")
    with col_tit:
        st.header(":material/map: Fase 3: O Mapa das Seções de Verídia")
        st.caption(
            "Clique diretamente em uma estação vizinha no mapa (ou use os botões laterais) "
            "para coletar pistas, desbloquear portas e alcançar o Centro de Validação (H)."
        )
    with col_aria:
        if st.button("A.R.I.A.", icon=":material/smart_toy:", key="aria_btn_f3", width="stretch"):
            _solicitar_popup_fase_aria(motor, "fase3", concluida=fase3.esta_concluida())
            st.rerun()
    with col_dica:
        with st.popover("Dica", icon=":material/lightbulb:", width="stretch"):
            st.markdown(
                "- O atalho `A → F → H` está **trancado** até você coletar `pista_autenticacao` "
                "na **Unidade Leste (D)**.\n"
                "- A entrada para `G` exige `pista_sequencia` (na **Unidade Oeste E**).\n"
                "- Você pode revisitar `F` depois de coletar a pista: no espaço de estados, "
                "estar em `F` **com pista** é um estado diferente de `F` **sem pista**!"
            )
    with col_btn:
        if st.button(
            "Reiniciar",
            icon=":material/refresh:",
            key="reset_f3",
            width="stretch",
        ):
            ok, msg = motor.reiniciar_fase("fase3")
            _limpar_celebracao_fase("fase3")
            st.session_state["f3_mapa_rev"] = st.session_state.get("f3_mapa_rev", 0) + 1
            _definir_feedback("fase3", ok, msg)
            st.rerun()

    _exibir_feedback("fase3")

    resumo = fase3.obter_resumo()
    pos_atual = str(resumo["posicao_atual"])
    energia_atual = int(resumo["energia_restante"])
    pistas_coletadas = list(resumo["pistas_coletadas"])
    portas_liberadas = list(resumo["portas_liberadas"])

    st.html(
        renderizar_barra_energia_html(
            energia_atual=energia_atual,
            energia_max=ENERGIA_INICIAL_PADRAO,
            modo_escuro=modo_escuro,
        )
    )

    with st.grid(4):
        st.metric("Posição atual", pos_atual, border=True)
        st.metric("Custo acumulado", resumo["custo_acumulado"], border=True)
        st.metric("Movimentos válidos", resumo["metricas"]["movimentos_validos"], border=True)
        st.metric("Tentativas bloqueadas", resumo["metricas"]["tentativas_invalidas"], border=True)

    # Inventário de pistas e portas com badges
    with st.container(horizontal=True, vertical_alignment="center"):
        st.markdown("**Inventário:**")
        if pistas_coletadas:
            for p_item in pistas_coletadas:
                st.badge(p_item, icon=":material/key:", color="orange")
        else:
            st.badge("Nenhuma pista coletada", icon=":material/key_off:", color="gray")
        if portas_liberadas:
            for porta in portas_liberadas:
                st.badge(porta, icon=":material/lock_open:", color="green")
        st.caption(f"Trajeto: `{' → '.join(resumo['historico_vertices'])}`")

    if resumo["concluida"]:
        st.success(
            "Selo 3 conquistado! Você alcançou o Centro de Validação (H) respeitando todas as regras.",
            icon=":material/verified:",
        )

    col_mapa, col_ctrl = st.columns([3, 2])
    with col_mapa:
        with st.container(border=True):
            st.markdown("**Mapa interativo das seções (clique em um vértice para mover)**")
            opt_mapa, ordem_vertices = construir_opcao_mapa_veridia(
                grafo=fase3.grafo,
                posicoes=POSICOES_MAPA_PADRAO,
                modo_escuro=modo_escuro,
                posicao_atual=pos_atual,
                caminho_destaque=resumo["historico_vertices"],
                destino_final=fase3.destino,
                pistas_coletadas=pistas_coletadas,
                selecionavel=True,
            )
            rev = int(st.session_state.get("f3_mapa_rev", 0))
            evento = st.echarts_chart(
                opt_mapa,
                height=420,
                on_select="rerun",
                key=f"f3_mapa_interativo_{rev}",
                alt="Mapa interativo das 8 seções eleitorais fictícias de Verídia; clique em uma estação para mover",
            )

            # Processa clique direto em um vértice no mapa
            if evento and hasattr(evento, "selection") and evento.selection:
                grupos_sel = evento.selection.get("selected", [])
                for grupo in grupos_sel:
                    if grupo.get("data_type") == "node":
                        indices = grupo.get("data_indices", [])
                        if indices:
                            idx_clicado = int(indices[0])
                            if 0 <= idx_clicado < len(ordem_vertices):
                                vid_clicado = ordem_vertices[idx_clicado]
                                if vid_clicado != pos_atual:
                                    st.session_state["f3_mapa_rev"] = rev + 1
                                    ok, msg = fase3.mover_manual(vid_clicado)
                                    _definir_feedback("fase3", ok, msg)
                                    st.rerun()

            st.caption(
                "Ciano: posição atual · Âmbar: pista disponível · Verde: destino (H) / trajeto / porta liberada · "
                "Linha tracejada vermelha `[BLOQ]`: porta condicional bloqueada"
            )

    with col_ctrl:
        vert_atual = fase3.grafo.obter_vertice(pos_atual)
        with st.container(border=True):
            st.markdown(f"**Estação atual: `{pos_atual}` — {vert_atual.nome if vert_atual else pos_atual}**")
            if vert_atual and vert_atual.descricao:
                st.caption(vert_atual.descricao)

        st.markdown("**Movimentação manual rápida**")
        vizinhos = fase3.grafo.obter_vizinhos(pos_atual)
        for aresta in vizinhos:
            vert = fase3.grafo.obter_vertice(aresta.destino)
            nome_dest = vert.nome if vert is not None else aresta.destino
            exige = aresta.condicao_pista
            bloqueada = (exige is not None) and (exige not in pistas_coletadas)
            icone_btn = ":material/lock:" if bloqueada else ":material/arrow_forward:"
            tag_porta = (
                f" · exige {exige}" if bloqueada else (f" · liberada" if exige else "")
            )
            rotulo = f"{aresta.destino} — {nome_dest} ({aresta.custo_energia}E{tag_porta})"
            if st.button(
                rotulo,
                icon=icone_btn,
                type="primary" if (aresta.destino == fase3.destino and not bloqueada) else "secondary",
                key=f"f3_move_{aresta.destino}",
                width="stretch",
            ):
                st.session_state["f3_mapa_rev"] = int(st.session_state.get("f3_mapa_rev", 0)) + 1
                ok, msg = fase3.mover_manual(aresta.destino)
                _definir_feedback("fase3", ok, msg)
                st.rerun()

        with st.expander("Testar bloqueio / vértice arbitrário", icon=":material/science:"):
            todos_vertices = fase3.grafo.listar_vertices()
            alvo_teste = st.selectbox(
                "Vértice destino",
                options=todos_vertices,
                key="f3_alvo_qualquer",
            )
            if st.button(
                "Tentar mover para vértice selecionado",
                icon=":material/directions_walk:",
                width="stretch",
                key="f3_btn_teste_qualquer",
            ):
                st.session_state["f3_mapa_rev"] = int(st.session_state.get("f3_mapa_rev", 0)) + 1
                ok, msg = fase3.mover_manual(alvo_teste)
                _definir_feedback("fase3", ok, msg)
                st.rerun()

    st.subheader(":material/hub: Solver automático na Fase 3 (BFS e DFS com AVL)")
    st.caption("Consome exatamente `gerar_sucessores` do modo manual e permite replay passo a passo.")
    s1, s2 = st.columns(2)
    if s1.button(
        "Executar Solver BFS (Fila própria + AVL)",
        icon=":material/waves:",
        type="primary",
        width="stretch",
        key="f3_btn_bfs",
    ):
        motor.executar_solver_fase3("bfs")
        st.session_state.pop("replay_passo_f3_bfs", None)
        st.session_state["replay_animando_f3_bfs"] = False
        st.rerun()
    if s2.button(
        "Executar Solver DFS Recursiva (+ AVL)",
        icon=":material/account_tree:",
        type="primary",
        width="stretch",
        key="f3_btn_dfs",
    ):
        motor.executar_solver_fase3("dfs_recursiva")
        st.session_state.pop("replay_passo_f3_dfs", None)
        st.session_state["replay_animando_f3_dfs"] = False
        st.rerun()

    if "bfs" in motor.ultimo_solver_fase3:
        res_bfs, ctrl_bfs = motor.ultimo_solver_fase3["bfs"]
        _renderizar_replay_busca(
            chave_unica="f3_bfs",
            titulo="BFS — Busca em Largura (Fila própria + AVL)",
            grafo=fase3.grafo,
            posicoes=POSICOES_MAPA_PADRAO,
            destino_final=fase3.destino,
            resultado=res_bfs,
            ctrl_avl=ctrl_bfs,
        )
    if "dfs_recursiva" in motor.ultimo_solver_fase3:
        res_dfs, ctrl_dfs = motor.ultimo_solver_fase3["dfs_recursiva"]
        _renderizar_replay_busca(
            chave_unica="f3_dfs",
            titulo="DFS — Busca em Profundidade Recursiva (+ AVL)",
            grafo=fase3.grafo,
            posicoes=POSICOES_MAPA_PADRAO,
            destino_final=fase3.destino,
            resultado=res_dfs,
            ctrl_avl=ctrl_dfs,
        )


def _renderizar_fase4(motor: GerenciadorSessaoJogo) -> None:
    fase4 = motor.fase4
    modo_escuro = _eh_modo_escuro()

    col_tit, col_aria, col_dica, col_btn = st.columns([4.4, 1.3, 1.2, 1.3], vertical_alignment="center")
    with col_tit:
        st.header(':material/account_tree: Fase 4: O Cofre dos Estados ("O estado que parece igual")')
        st.caption(
            "Inspecione a Árvore AVL própria graficamente e em ASCII, comprove chaves distintas "
            "no mesmo vértice F e veja duplicados barrados sem desbalancear a árvore."
        )
    with col_aria:
        if st.button("A.R.I.A.", icon=":material/smart_toy:", key="aria_btn_f4", width="stretch"):
            _solicitar_popup_fase_aria(motor, "fase4", concluida=fase4.esta_concluida())
            st.rerun()
    with col_dica:
        with st.popover("Dica", icon=":material/lightbulb:", width="stretch"):
            st.markdown(
                "Siga os 3 passos numerados (ou execute a **Prova Completa**) para demonstrar:\n"
                "1. `F` sem pista é aceito, mas mantém `F → H` trancada.\n"
                "2. `F` com `pista_autenticacao` gera outra chave na AVL e libera `F → H`.\n"
                "3. Um estado equivalente ao passo 1 é barrado pela AVL sem duplicar nós."
            )
    with col_btn:
        if st.button(
            "Reiniciar",
            icon=":material/refresh:",
            key="reset_f4",
            width="stretch",
        ):
            ok, msg = motor.reiniciar_fase("fase4")
            _limpar_celebracao_fase("fase4")
            _definir_feedback("fase4", ok, msg)
            st.rerun()

    _exibir_feedback("fase4")

    est_sem, est_com, est_eq = criar_configuracoes_desafio_fase4()
    resumo = fase4.obter_resumo()
    marcos = resumo["marcos"]

    st.subheader(':material/fingerprint: Desafio interativo: "O estado que parece igual"')
    b1, b2, b3, b4 = st.columns(4)
    if b1.button(
        "1. Registrar F (sem pista)",
        icon=":material/looks_one:",
        width="stretch",
        key="f4_btn_1",
    ):
        r = fase4.registrar_estado(est_sem)
        _definir_feedback("fase4", r.aceito, r.mensagem)
        st.rerun()
    if b2.button(
        "2. Registrar F (com pista)",
        icon=":material/looks_two:",
        width="stretch",
        key="f4_btn_2",
    ):
        r = fase4.registrar_estado(est_com)
        _definir_feedback("fase4", r.aceito, r.mensagem)
        st.rerun()
    if b3.button(
        "3. Registrar F duplicado",
        icon=":material/looks_3:",
        width="stretch",
        key="f4_btn_3",
    ):
        r = fase4.registrar_estado(est_eq)
        _definir_feedback("fase4", r.duplicado, r.mensagem)
        st.rerun()
    if b4.button(
        "Prova completa (+ Solver)",
        icon=":material/verified_user:",
        type="primary",
        width="stretch",
        key="f4_btn_prova",
    ):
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

    # Checklist de marcos em linha
    with st.container(horizontal=True, vertical_alignment="center"):
        st.markdown("**Marcos do desafio:**")
        st.badge(
            "F sem pista registrado",
            icon=":material/check_circle:" if marcos["provou_foco_sem_pista"] else ":material/radio_button_unchecked:",
            color="green" if marcos["provou_foco_sem_pista"] else "gray",
        )
        st.badge(
            "F com pista registrado",
            icon=":material/check_circle:" if marcos["provou_foco_com_pista"] else ":material/radio_button_unchecked:",
            color="green" if marcos["provou_foco_com_pista"] else "gray",
        )
        st.badge(
            "Duplicado barrado na AVL",
            icon=":material/check_circle:" if marcos["provou_bloqueio_duplicado"] else ":material/radio_button_unchecked:",
            color="green" if marcos["provou_bloqueio_duplicado"] else "gray",
        )

    if resumo["concluida"]:
        st.success(
            "Selo 4 conquistado! O Cofre dos Estados (AVL) foi comprovado integralmente.",
            icon=":material/verified:",
        )

    met = resumo["metricas"]
    rot = met["avl_rotacoes_por_tipo"]
    with st.grid(3):
        st.metric("Nós na AVL", met["estados_distintos_avl"], border=True)
        st.metric("Altura da AVL", met["avl_altura"], border=True)
        st.metric("Duplicados barrados", met["duplicados_bloqueados"], border=True)
        st.metric("Rotações total", met["avl_total_rotacoes"], border=True)
        st.metric("Simples (LL / RR)", f"{rot['LL']} / {rot['RR']}", border=True)
        st.metric("Duplas (LR / RL)", f"{rot['LR']} / {rot['RL']}", border=True)

    # Raio-X comparativo do enigma
    comp = fase4.comparar_configuracoes(est_sem, est_com)
    st.html(
        renderizar_raio_x_estado_html(
            chave_sem=est_sem.chave_textual(),
            chave_com=est_com.chave_textual(),
            acoes_sem=comp.acoes_a,
            acoes_com=comp.acoes_b,
            exclusivas=comp.acoes_exclusivas_b,
            modo_escuro=modo_escuro,
        )
    )

    # Árvore AVL ao vivo (SVG + ASCII + inserção customizada)
    aba_svg, aba_ascii, aba_custom = st.tabs(
        ["Árvore AVL do cofre (Visual)", "Árvore AVL (ASCII)", "Inserir estado customizado"]
    )
    with aba_svg:
        st.html(
            renderizar_arvore_avl_svg(
                fase4.avl.raiz,
                modo_escuro=modo_escuro,
                titulo="Estrutura balanceada da ArvoreAVL própria (verde: FB=0 | ciano: |FB|=1)",
            )
        )
    with aba_ascii:
        st.code(resumo["avl_ascii"], language="text")
    with aba_custom:
        c_v, c_p, c_e, c_b = st.columns([1.2, 2, 1.5, 1.3], vertical_alignment="bottom")
        vert_c = c_v.selectbox("Vértice", options=fase4.grafo.listar_vertices(), index=5)
        pistas_c = c_p.pills(
            "Pistas coletadas",
            options=["pista_autenticacao", "pista_sequencia"],
            selection_mode="multi",
            key="f4_pills_pistas",
        )
        energia_c = c_e.slider("Energia restante", min_value=1, max_value=25, value=15)
        if c_b.button(
            "Inserir na AVL",
            icon=":material/add_circle:",
            type="primary",
            width="stretch",
        ):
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

    st.subheader(":material/rotate_right: Evidência técnica: 4 rotações AVL (LL, RR, LR, RL) e buscas")
    if st.button(
        "Gerar / exibir demonstração visual das 4 rotações AVL",
        icon=":material/auto_graph:",
        key="f4_btn_demo",
    ):
        motor.ultima_demo_avl = gerar_demonstracao_tecnica_avl()

    if motor.ultima_demo_avl is not None:
        demo = motor.ultima_demo_avl
        abas = st.tabs(["Rotação LL", "Rotação RR", "Rotação LR", "Rotação RL", "Buscas AVL"])
        for idx, tipo in enumerate(("LL", "RR", "LR", "RL")):
            ev = demo.rotacoes[tipo]
            with abas[idx]:
                st.markdown(f"**{ev.descricao_cenario}** · Inserção: `{list(ev.sequencia_insercao)}`")
                raiz_antes = construir_arvore_desbalanceada_visual(ev.sequencia_insercao)
                avl_depois: ArvoreAVL[int, str] = ArvoreAVL()
                for chave_int in ev.sequencia_insercao:
                    avl_depois.inserir(int(chave_int), f"no-{chave_int}")

                ca, cb = st.columns(2)
                with ca:
                    st.html(
                        renderizar_arvore_avl_svg(
                            raiz_antes,
                            modo_escuro=modo_escuro,
                            titulo="Antes da rotação (desbalanceada: |FB| = 2 em vermelho)",
                        )
                    )
                with cb:
                    st.html(
                        renderizar_arvore_avl_svg(
                            avl_depois.raiz,
                            modo_escuro=modo_escuro,
                            titulo=f"Depois da rotação {tipo} (balanceada: |FB| ≤ 1)",
                        )
                    )
                with st.expander("Ver saída ASCII técnica (antes × depois)"):
                    ta, tb = st.columns(2)
                    with ta:
                        st.caption("Antes (ASCII):")
                        st.code(ev.ascii_antes_rotacao, language="text")
                    with tb:
                        st.caption("Depois (ASCII):")
                        st.code(ev.ascii_depois_rotacao, language="text")
        with abas[4]:
            avl_consulta: ArvoreAVL[int, str] = ArvoreAVL()
            for chave_c in (40, 20, 60, 10, 30, 50, 70):
                avl_consulta.inserir(chave_c, f"VRD-SEC-{chave_c:03d}")
            st.html(
                renderizar_arvore_avl_svg(
                    avl_consulta.raiz,
                    modo_escuro=modo_escuro,
                    titulo="Árvore AVL de consulta (7 nós balanceados)",
                )
            )
            c_ok, c_miss = st.columns(2)
            with c_ok:
                st.success(
                    f"Chave `{demo.busca_existente.chave_buscada}` encontrada → "
                    f"valor `{demo.busca_existente.valor_encontrado}`, "
                    f"altura `{demo.busca_existente.altura_no}`, "
                    f"FB `{demo.busca_existente.fator_balanceamento_no}`",
                    title="Busca existente",
                    icon=":material/search:",
                )
            with c_miss:
                st.warning(
                    f"Chave `{demo.busca_inexistente.chave_buscada}` não encontrada → "
                    f"retorno `{demo.busca_inexistente.valor_encontrado}` (sem erro)",
                    title="Busca inexistente",
                    icon=":material/search_off:",
                )
            with st.expander("Ver árvore de consulta em ASCII"):
                st.code(demo.arvore_consulta_ascii, language="text")


def _renderizar_relatorio_fase5(
    relatorio: RelatorioAuditoriaFinal,
    motor: GerenciadorSessaoJogo,
    prefixo_chave: str = "f5",
) -> None:
    modo_escuro = _eh_modo_escuro()

    if relatorio.consistencia_aprovada:
        st.html(
            renderizar_cofre_aberto_html(
                resumo_executivo=relatorio.resumo_executivo,
                trilha_validada=relatorio.trilha_validada,
                custo_energia=relatorio.custo_energia_consumida,
                avl_altura=relatorio.avl_altura,
                avl_rotacoes=relatorio.avl_rotacoes,
                tempo_ms=relatorio.tempo_ms,
                algoritmo_relatorio=relatorio.algoritmo_ordenacao_relatorio,
                modo_escuro=modo_escuro,
            )
        )
    else:
        st.error(
            relatorio.resumo_executivo,
            title="Auditoria Final — Inconsistência Detectada",
            icon=":material/error:",
        )

    # Checklist visual de verificação das etapas integradas
    with st.container(horizontal=True, vertical_alignment="center"):
        st.markdown("**Verificação integrada:**")
        st.badge(
            "Lote ordenado",
            icon=":material/check_circle:" if relatorio.etapa1_lote_ordenado else ":material/cancel:",
            color="green" if relatorio.etapa1_lote_ordenado else "red",
        )
        st.badge(
            "Trilha de custódia",
            icon=":material/check_circle:" if relatorio.etapa2_concluida else ":material/cancel:",
            color="green" if relatorio.etapa2_concluida else "red",
        )
        st.badge(
            "Cofre AVL",
            icon=":material/check_circle:" if relatorio.etapa4_cofre_aprovado else ":material/cancel:",
            color="green" if relatorio.etapa4_cofre_aprovado else "red",
        )
        st.badge(
            f"Relatório via {relatorio.algoritmo_ordenacao_relatorio}",
            icon=":material/sort:",
            color="blue",
        )

    with st.grid(4):
        st.metric("Trilha validada", " → ".join(relatorio.trilha_validada), border=True)
        st.metric("Energia (Expandido BFS)", relatorio.custo_energia_consumida, border=True)
        st.metric("AVL Altura / Rotações", f"{relatorio.avl_altura} / {relatorio.avl_rotacoes}", border=True)
        st.metric("Tempo auditoria (ms)", f"{relatorio.tempo_ms:.2f}", border=True)

    # Gráficos comparativos interativos BFS vs DFS nos 2 cenários
    opt_exp, opt_efi = construir_graficos_busca_echarts(
        relatorio.relatorio_ordenado,
        modo_escuro=modo_escuro,
    )
    g1, g2 = st.columns(2)
    with g1:
        with st.container(border=True):
            st.markdown("**Estados explorados e rotações AVL (BFS × DFS)**")
            st.echarts_chart(
                opt_exp,
                height=280,
                alt="Gráfico comparando estados explorados e rotações AVL entre BFS e DFS nos cenários padrão e expandido",
            )
    with g2:
        with st.container(border=True):
            st.markdown("**Passos no caminho e custo de energia (BFS × DFS)**")
            st.echarts_chart(
                opt_efi,
                height=280,
                alt="Gráfico comparando passos e custo de energia entre BFS e DFS nos cenários padrão e expandido",
            )

    st.subheader("Tabela comparativa ordenada com algoritmo próprio")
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
                "Caminho": " → ".join(item.caminho),
            }
        )

    met_ord = relatorio.metricas_ordenacao_relatorio
    st.caption(
        f"Ordenado com **{met_ord['algoritmo']}** (critério: `{met_ord['criterio']}`, "
        f"comparações: {met_ord['comparacoes']}, movimentações: {met_ord['movimentacoes']}, "
        f"tempo: {met_ord['tempo_ms']:.4f} ms)."
    )
    st.dataframe(
        linhas_comp,
        hide_index=True,
        alt="Tabela comparativa de métricas de BFS e DFS nos cenários padrão e expandido",
    )

    alg_mapa = st.segmented_control(
        "Rota destacada nos mapas dos cenários:",
        options=["bfs", "dfs_recursiva"],
        default="bfs",
        format_func=lambda a: "BFS (Largura)" if a == "bfs" else "DFS Recursiva (Profundidade)",
        key=f"{prefixo_chave}_alg_mapa_vis",
    )
    alg_vis = alg_mapa or "bfs"

    c_pad, c_exp = st.columns(2)
    with c_pad:
        with st.container(border=True):
            cen_pad = motor.fase5.obter_cenario(CENARIO_PADRAO_ID)
            item_pad = relatorio.resultados_cenarios[CENARIO_PADRAO_ID][alg_vis]
            st.markdown(f"**Cenário Padrão (8 vértices) — `{' → '.join(item_pad.caminho)}`**")
            opt_p, _ = construir_opcao_mapa_veridia(
                grafo=cen_pad.grafo,
                posicoes=POSICOES_MAPA_PADRAO,
                modo_escuro=modo_escuro,
                caminho_destaque=item_pad.caminho,
                destino_final=cen_pad.destino,
                pistas_coletadas=item_pad.pistas_coletadas_finais,
            )
            st.echarts_chart(
                opt_p,
                height=340,
                alt="Mapa do Cenário Padrão com o caminho da auditoria destacado",
            )

    with c_exp:
        with st.container(border=True):
            cen_exp = motor.fase5.obter_cenario(CENARIO_EXPANDIDO_ID)
            item_exp = relatorio.resultados_cenarios[CENARIO_EXPANDIDO_ID][alg_vis]
            st.markdown(f"**Cenário Expandido (14 vértices) — `{' → '.join(item_exp.caminho)}`**")
            opt_e, _ = construir_opcao_mapa_veridia(
                grafo=cen_exp.grafo,
                posicoes=POSICOES_MAPA_EXPANDIDO,
                modo_escuro=modo_escuro,
                caminho_destaque=item_exp.caminho,
                destino_final=cen_exp.destino,
                pistas_coletadas=item_exp.pistas_coletadas_finais,
            )
            st.echarts_chart(
                opt_e,
                height=340,
                alt="Mapa do Cenário Expandido com o caminho da auditoria destacado",
            )


def _renderizar_fase5(motor: GerenciadorSessaoJogo) -> None:
    fase5 = motor.fase5

    col_tit, col_aria, col_btn = st.columns([4.8, 1.3, 1.4], vertical_alignment="center")
    with col_tit:
        st.header(":material/fact_check: Fase 5: A Auditoria Final")
        st.caption(
            "Integra todas as etapas anteriores, compara BFS × DFS nos Cenários Padrão (8 vértices) "
            "e Expandido (14 vértices) e ordena o dossiê final com `merge_sort` ou `quick_sort` próprio."
        )
    with col_aria:
        if st.button("A.R.I.A.", icon=":material/smart_toy:", key="aria_btn_f5", width="stretch"):
            _solicitar_popup_fase_aria(motor, "fase5", concluida=fase5.esta_concluida())
            st.rerun()
    with col_btn:
        if st.button(
            "Reiniciar",
            icon=":material/refresh:",
            key="reset_f5",
            width="stretch",
        ):
            ok, msg = motor.reiniciar_fase("fase5")
            _limpar_celebracao_fase("fase5")
            _definir_feedback("fase5", ok, msg)
            st.rerun()

    _exibir_feedback("fase5")

    with st.container(border=True):
        c1, c2, c3, c4, c5 = st.columns(5, vertical_alignment="bottom")
        seed_f5 = c1.number_input("Seed da auditoria", value=2042, step=1, key="f5_seed")
        qtd_f5 = c2.number_input(
            "Registros do lote",
            min_value=10,
            max_value=300,
            value=40,
            step=10,
            key="f5_qtd",
        )
        alg_lote = c3.selectbox(
            "Ordenação do lote",
            options=["merge_sort", "quick_sort", "bubble_sort"],
            key="f5_alg_lote",
        )
        alg_rel = c4.selectbox(
            "Ordenação do relatório",
            options=["merge_sort", "quick_sort"],
            key="f5_alg_rel",
        )
        crit_keys = list(CRITERIOS_RELATORIO_FASE5.keys())
        crit_rel = c5.selectbox(
            "Critério do relatório",
            options=crit_keys,
            format_func=lambda k: CRITERIOS_RELATORIO_FASE5[k][0],
            key="f5_crit_rel",
        )

        if st.button(
            "Executar auditoria final completa",
            icon=":material/gavel:",
            type="primary",
            width="stretch",
            key="f5_btn_executar",
        ):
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
        _renderizar_relatorio_fase5(fase5.ultimo_relatorio, motor, prefixo_chave="f5_main")
    else:
        st.info(
            "Configure os parâmetros acima e clique em **Executar auditoria final completa** para emitir o dossiê.",
            icon=":material/info:",
        )


# ---------------------------------------------------------------------------
# Demais Telas do Menu Inicial (RF01)
# ---------------------------------------------------------------------------


def _renderizar_tela_jogar(motor: GerenciadorSessaoJogo) -> None:
    selos_por_fase = {
        "fase1": motor.fase1.esta_concluida(),
        "fase2": motor.fase2.esta_concluida(),
        "fase3": motor.fase3.esta_concluida(),
        "fase4": motor.fase4.esta_concluida(),
        "fase5": motor.fase5.esta_concluida(),
    }
    chaves_fases = [codigo for codigo, _, _ in FASES_JOGO]
    rotulos_curtos = {codigo: curto for codigo, curto, _ in FASES_JOGO}

    fase_selecionada = st.segmented_control(
        "Selecione a fase (RF02 — livre navegação e reinício independente):",
        options=chaves_fases,
        default=st.session_state.get("fase_ativa", "fase1"),
        format_func=lambda k: (
            f":material/verified: {rotulos_curtos[k]}"
            if selos_por_fase[k]
            else f":material/radio_button_unchecked: {rotulos_curtos[k]}"
        ),
        key="seletor_fase_jogar",
    )
    if fase_selecionada is None:
        fase_selecionada = st.session_state.get("fase_ativa", "fase1")
    st.session_state["fase_ativa"] = fase_selecionada

    if fase_selecionada == "fase1":
        _renderizar_fase1(motor)
    elif fase_selecionada == "fase2":
        _renderizar_fase2(motor)
    elif fase_selecionada == "fase3":
        _renderizar_fase3(motor)
    elif fase_selecionada == "fase4":
        _renderizar_fase4(motor)
    elif fase_selecionada == "fase5":
        _renderizar_fase5(motor)


def _renderizar_tela_solver(motor: GerenciadorSessaoJogo) -> None:
    st.header(":material/hub: Resolver (Solver automático — BFS e DFS com AVL)")
    st.caption(
        "Executa o solver real consumindo exatamente `gerar_sucessores` do modo manual, "
        "com controle de estados visitados pela Árvore AVL própria e replay passo a passo."
    )

    cenarios = motor.fase5.listar_cenarios()
    mapa_nomes = {c.id_cenario: c.nome for c in cenarios}

    with st.container(border=True):
        c1, c2, c3 = st.columns([2, 2, 1.4], vertical_alignment="bottom")
        cenario_id = c1.selectbox(
            "Cenário de mapa",
            options=[c.id_cenario for c in cenarios],
            format_func=lambda cid: mapa_nomes[cid],
            key="solver_cenario_sel",
        )
        alg_solver = c2.segmented_control(
            "Algoritmo de busca",
            options=["ambos", "bfs", "dfs_recursiva"],
            default="ambos",
            format_func=lambda a: {
                "ambos": "BFS + DFS",
                "bfs": "BFS (Largura)",
                "dfs_recursiva": "DFS Recursiva",
            }[a],
            key="solver_alg_sel",
        )
        alg_efetivo = alg_solver or "ambos"

        if c3.button(
            "Executar solver",
            icon=":material/play_arrow:",
            type="primary",
            width="stretch",
            key="solver_btn_exec",
        ):
            if alg_efetivo in ("ambos", "bfs"):
                motor.fase5.executar_solver_cenario(cenario_id, "bfs")
                st.session_state.pop(f"replay_passo_solver_{cenario_id}_bfs", None)
                st.session_state[f"replay_animando_solver_{cenario_id}_bfs"] = False
            if alg_efetivo in ("ambos", "dfs_recursiva"):
                motor.fase5.executar_solver_cenario(cenario_id, "dfs_recursiva")
                st.session_state.pop(f"replay_passo_solver_{cenario_id}_dfs", None)
                st.session_state[f"replay_animando_solver_{cenario_id}_dfs"] = False
            st.toast(
                "Solver executado com equivalência validada no modo manual!",
                icon=":material/check_circle:",
            )

    cenario_obj = motor.fase5.obter_cenario(cenario_id)
    pos = POSICOES_MAPA_PADRAO if cenario_id == CENARIO_PADRAO_ID else POSICOES_MAPA_EXPANDIDO

    res_bfs, ctrl_bfs = motor.fase5.obter_ultimo_resultado_busca(cenario_id, "bfs")
    res_dfs, ctrl_dfs = motor.fase5.obter_ultimo_resultado_busca(cenario_id, "dfs_recursiva")

    if res_bfs is not None and ctrl_bfs is not None:
        _renderizar_replay_busca(
            chave_unica=f"solver_{cenario_id}_bfs",
            titulo=f"{cenario_obj.nome} — BFS (Busca em Largura)",
            grafo=cenario_obj.grafo,
            posicoes=pos,
            destino_final=cenario_obj.destino,
            resultado=res_bfs,
            ctrl_avl=ctrl_bfs,
        )

    if res_dfs is not None and ctrl_dfs is not None:
        _renderizar_replay_busca(
            chave_unica=f"solver_{cenario_id}_dfs",
            titulo=f"{cenario_obj.nome} — DFS (Profundidade Recursiva)",
            grafo=cenario_obj.grafo,
            posicoes=pos,
            destino_final=cenario_obj.destino,
            resultado=res_dfs,
            ctrl_avl=ctrl_dfs,
        )

    if res_bfs is None and res_dfs is None:
        st.info(
            "Selecione o cenário e clique em **Executar solver** para explorar o grafo, "
            "assistir ao replay passo a passo e inspecionar a AVL.",
            icon=":material/info:",
        )


def _renderizar_tela_instrucoes() -> None:
    col_tit, col_aria, col_play = st.columns([4.4, 1.5, 2.1], vertical_alignment="center")
    with col_tit:
        st.header(":material/menu_book: Instruções — Urna Lógica: Verídia (2042)")
    with col_aria:
        if st.button(
            "Ouvir A.R.I.A.",
            icon=":material/smart_toy:",
            width="stretch",
            key="btn_aria_instrucoes",
        ):
            st.session_state["aria_popup_solicitado"] = criar_transmissao_intro()
            st.rerun()
    with col_play:
        if st.button(
            "Começar Investigação (Fase 1)",
            icon=":material/play_arrow:",
            type="primary",
            width="stretch",
            key="btn_iniciar_campanha_instrucoes",
        ):
            st.session_state["menu_destino_pendente"] = "Jogar"
            st.session_state["fase_ativa"] = "fase1"
            st.session_state["seletor_fase_jogar"] = "fase1"
            st.rerun()

    st.info(
        "Na cidade 100% fictícia de **Verídia (2042)**, os arquivos de auditoria comunitária foram "
        "embaralhados e bloqueios de segurança isolaram as seções. Sua missão é conquistar os "
        "**5 Selos de Auditoria** usando estruturas de dados e algoritmos construídos do zero.",
        title="Narrativa da campanha",
        icon=":material/shield:",
    )

    cartoes = [
        (
            ":material/sort: Fase 1 — O Arquivo Embaralhado",
            "Selo 1",
            "Gere lotes determinísticos com `seed` fixa, dê seu palpite e compare **Bubble Sort**, "
            "**Merge Sort** e **Quick Sort** próprios medindo tempo, comparações e movimentações.",
        ),
        (
            ":material/view_kanban: Fase 2 — A Central de Triagem",
            "Selo 2",
            "Manobre as evidências entre **Fila (FIFO)**, **Pilha (LIFO)** e **Lista Duplamente Ligada** "
            "para montar a sequência exata `E2 → E4 → E1 → E6` com suporte completo a **Desfazer**.",
        ),
        (
            ":material/map: Fase 3 — O Mapa das Seções",
            "Selo 3",
            "Clique nas estações do mapa de Verídia (8 vértices) gerenciando sua **Energia** e coletando "
            "`pista_autenticacao` (em `D`) para abrir o Centro de Validação (`H`). Compare sua rota com **BFS/DFS**.",
        ),
        (
            ":material/account_tree: Fase 4 — O Cofre dos Estados",
            "Selo 4",
            "Resolva o enigma *'O estado que parece igual'* na **Árvore AVL própria**: prove que `F` sem pista "
            "e `F` com pista têm chaves distintas, enquanto duplicados são barrados. Inspecione as 4 rotações (`LL`, `RR`, `LR`, `RL`).",
        ),
        (
            ":material/fact_check: Fase 5 — A Auditoria Final",
            "Selo 5",
            "Integre todas as fases, compare **BFS × DFS** no **Cenário Padrão (8v)** e no **Cenário Expandido (14v)** "
            "e emita o dossiê ordenado com `merge_sort` ou `quick_sort` próprio.",
        ),
    ]

    with st.grid(2):
        for titulo, selo, descricao in cartoes:
            with st.container(border=True):
                c_t, c_b = st.columns([4, 1], vertical_alignment="center")
                c_t.markdown(f"**{titulo}**")
                c_b.badge(selo, color="green")
                st.markdown(descricao)


def _renderizar_tela_resultados(motor: GerenciadorSessaoJogo) -> None:
    st.header(":material/analytics: Resultados e Métricas")

    selos = motor.obter_selos()
    st.subheader(f"Progresso da sessão atual ({motor.total_selos_conquistados()}/5 selos)")
    st.dataframe(
        [
            {
                "Selo": s["selo"],
                "Fase": s["fase"],
                "Status": ["Conquistado"] if s["conquistado"] else ["Pendente"],
            }
            for s in selos
        ],
        column_config={
            "Status": st.column_config.MultiselectColumn(
                "Status",
                options=["Conquistado", "Pendente"],
                color=["green", "gray"],
            )
        },
        hide_index=True,
        alt="Tabela de progresso dos 5 selos de auditoria na sessão atual",
    )

    if motor.fase5.ultimo_relatorio is not None:
        st.subheader("Último dossiê da Fase 5 (sessão atual)")
        _renderizar_relatorio_fase5(motor.fase5.ultimo_relatorio, motor, prefixo_chave="res_f5")

    st.subheader("Benchmarks experimentais (`docs/resultados/`)")
    dir_res = _RAIZ_PROJETO / "docs" / "resultados"

    if st.button(
        "Executar / atualizar benchmarks em docs/resultados/",
        icon=":material/speed:",
        type="primary",
        key="btn_run_benchmarks",
    ):
        from src.game.benchmarks import executar_todos_benchmarks

        with st.spinner("Executando benchmarks determinísticos (seed=2042)..."):
            executar_todos_benchmarks(diretorio_saida=dir_res)
        st.toast("Benchmarks atualizados em docs/resultados/!", icon=":material/check_circle:")
        st.rerun()

    img_ord = dir_res / "benchmark_ordenacao.png"
    img_busca = dir_res / "benchmark_busca_bfs_dfs.png"
    md_resumo = dir_res / "resumo_benchmarks.md"
    txt_avl = dir_res / "evidencia_avl.txt"

    if img_ord.exists() or img_busca.exists():
        i1, i2 = st.columns(2)
        if img_ord.exists():
            i1.image(
                str(img_ord),
                caption="Comparativo de Algoritmos de Ordenação (Bubble, Merge, Quick)",
                alt="Gráfico de benchmark comparando tempo, comparações e movimentações de Bubble, Merge e Quick Sort",
            )
        if img_busca.exists():
            i2.image(
                str(img_busca),
                caption="Comparativo BFS vs DFS nos Cenários Padrão e Expandido",
                alt="Gráfico de benchmark comparando BFS e DFS nos cenários padrão e expandido",
            )
    if md_resumo.exists():
        with st.expander("Resumo dos benchmarks (Markdown)", expanded=False):
            st.markdown(md_resumo.read_text(encoding="utf-8"))
    if txt_avl.exists():
        with st.expander("Evidência técnica da AVL (evidencia_avl.txt)", expanded=False):
            st.code(txt_avl.read_text(encoding="utf-8"), language="text")
    if not (img_ord.exists() or img_busca.exists() or md_resumo.exists()):
        st.info(
            "Nenhum arquivo encontrado em `docs/resultados/`. Clique no botão acima ou execute "
            "`python -m src.game.benchmarks` no terminal.",
            icon=":material/info:",
        )


def _renderizar_tela_sair(motor: GerenciadorSessaoJogo) -> None:
    st.header(":material/logout: Encerrar sessão / Sair")
    with st.container(border=True):
        st.markdown(
            "Ao encerrar a sessão, todos os estados em memória serão limpos com segurança "
            "e o jogo poderá ser reiniciado do zero a qualquer momento."
        )
        c1, c2 = st.columns(2)
        if c1.button(
            "Confirmar encerramento e resetar sessão",
            icon=":material/power_settings_new:",
            type="primary",
            width="stretch",
            key="sair_confirmar",
        ):
            motor.reiniciar_jogo_completo()
            st.session_state["feedback_fase"] = {}
            st.session_state["selos_celebrados"] = []
            st.session_state["f1_palpite_resultado"] = None
            st.session_state["aria_eventos_vistos"] = []
            st.session_state["aria_popup_solicitado"] = None
            st.session_state["menu_destino_pendente"] = "Instruções"
            st.session_state["sessao_encerrada"] = True
            st.rerun()
        if c2.button(
            "Apenas limpar mensagens de feedback",
            icon=":material/cleaning_services:",
            width="stretch",
            key="sair_limpar",
        ):
            st.session_state["feedback_fase"] = {}
            st.toast("Mensagens de feedback limpas.", icon=":material/check:")


# ---------------------------------------------------------------------------
# Ponto de Entrada Principal
# ---------------------------------------------------------------------------


def main() -> None:
    st.set_page_config(
        page_title="Urna Lógica — Verídia (2042)",
        page_icon=":material/how_to_vote:",
        layout="wide",
    )

    modo_escuro = _eh_modo_escuro()
    injetar_estilo_terminal(modo_escuro)

    motor = _obter_motor()
    _consumir_toast_pendente()

    if st.session_state.get("sessao_encerrada", False):
        st.title(":material/how_to_vote: Urna Lógica — Sessão encerrada")
        st.info(
            "Sua sessão de auditoria em Verídia (2042) foi encerrada e reiniciada com segurança.",
            icon=":material/verified_user:",
        )
        if st.button(
            "Iniciar nova sessão",
            icon=":material/play_arrow:",
            type="primary",
            key="btn_nova_sessao",
        ):
            st.session_state["sessao_encerrada"] = False
            st.rerun()
        return

    _celebrar_novos_selos(motor)
    destino_menu = st.session_state.pop("menu_destino_pendente", None)
    if destino_menu is not None:
        st.session_state["menu_principal_veridia"] = destino_menu
    menu = _renderizar_barra_lateral(motor)

    st.html(
        renderizar_hud_selos_html(
            motor.obter_selos(),
            motor.total_selos_conquistados(),
            modo_escuro=modo_escuro,
        )
    )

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

    _processar_popup_aria(motor, menu)


if __name__ == "__main__":
    main()
