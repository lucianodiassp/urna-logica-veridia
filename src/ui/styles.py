"""Estilos CSS centralizados e componentes HTML do Terminal Forense — Verídia (2042).

Responsabilidade estrita de apresentação (`src/ui/`):
- Injetar CSS tático 100% local (sem fontes ou URLs externas, em conformidade com RULES.md),
  adaptado dinamicamente aos modos Escuro (padrão) e Claro.
- Fornecer componentes visuais forenses reutilizáveis: HUD de progresso dos 5 Selos no topo,
  painel de telemetria simultânea da Fase 1, destaque do critério de desempate e painel de
  abertura do Cofre de Verificação da Fase 5.
"""

from __future__ import annotations

from html import escape
from typing import Any, Sequence

import streamlit as st

from src.ui.visualizacoes import obter_paleta


def gerar_css_terminal(modo_escuro: bool) -> str:
    """Gera folha de estilos CSS 100% local com tokens adaptados ao modo escuro/claro."""
    p = obter_paleta(modo_escuro)
    cor_btn_primary_txt = "#061322" if modo_escuro else "#FFFFFF"
    cor_btn_hover_bg = "rgba(0, 229, 255, 0.14)" if modo_escuro else "rgba(2, 132, 199, 0.10)"
    sombra_ciano = "0 0 14px rgba(0, 229, 255, 0.22)" if modo_escuro else "0 2px 10px rgba(2, 132, 199, 0.16)"
    sombra_verde = "0 0 18px rgba(0, 230, 118, 0.24)" if modo_escuro else "0 2px 12px rgba(5, 150, 105, 0.18)"

    return f"""
    <style>
      :root {{
        --vrd-bg: {p['bg']};
        --vrd-surface: {p['surface']};
        --vrd-surface-alt: {p['surface_alt']};
        --vrd-border: {p['border']};
        --vrd-text: {p['text']};
        --vrd-muted: {p['muted']};
        --vrd-cyan: {p['cyan']};
        --vrd-cyan-bg: {p['cyan_bg']};
        --vrd-ok: {p['emerald']};
        --vrd-ok-bg: {p['emerald_bg']};
        --vrd-warn: {p['amber']};
        --vrd-warn-bg: {p['amber_bg']};
        --vrd-err: {p['red']};
        --vrd-err-bg: {p['red_bg']};
      }}

      /* Containers e métricas com bordas sutis estilo console forense */
      [data-testid="stVerticalBlockBorderWrapper"] {{
        border-color: var(--vrd-border) !important;
        border-radius: 8px !important;
      }}

      [data-testid="stMetric"] {{
        background: var(--vrd-surface);
        border: 1px solid var(--vrd-border);
        border-radius: 8px;
        padding: 10px 14px;
      }}

      [data-testid="stMetricValue"] {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace !important;
        letter-spacing: -0.02em;
      }}

      [data-testid="stMetricLabel"] {{
        text-transform: uppercase;
        letter-spacing: 0.05em;
        font-size: 0.74rem !important;
        color: var(--vrd-muted) !important;
      }}

      /* Botões com estética de comando de terminal */
      .stButton > button {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
        font-weight: 600;
        letter-spacing: 0.02em;
        border: 1px solid var(--vrd-border);
        transition: border-color 0.18s ease, box-shadow 0.18s ease, background-color 0.18s ease;
      }}

      .stButton > button:hover {{
        border-color: var(--vrd-cyan) !important;
        box-shadow: {sombra_ciano};
        background-color: {cor_btn_hover_bg};
      }}

      .stButton > button[kind="primary"] {{
        background-color: var(--vrd-cyan) !important;
        color: {cor_btn_primary_txt} !important;
        border: 1px solid var(--vrd-cyan) !important;
        font-weight: 700;
      }}

      .stButton > button[kind="primary"]:hover {{
        filter: brightness(1.08);
        box-shadow: {sombra_ciano};
      }}

      /* Códigos forenses (VR-xxxx) em fonte monoespaçada */
      code, .vrd-code {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace !important;
        letter-spacing: 0.02em;
      }}

      /* Badges forenses */
      .vrd-badge {{
        display: inline-flex;
        align-items: center;
        gap: 5px;
        padding: 3px 9px;
        border-radius: 999px;
        font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.03em;
        white-space: nowrap;
      }}

      .vrd-badge-ok {{
        background: var(--vrd-ok-bg);
        color: var(--vrd-ok);
        border: 1px solid var(--vrd-ok);
      }}

      .vrd-badge-warn {{
        background: var(--vrd-warn-bg);
        color: var(--vrd-warn);
        border: 1px solid var(--vrd-warn);
      }}

      .vrd-badge-err {{
        background: var(--vrd-err-bg);
        color: var(--vrd-err);
        border: 1px solid var(--vrd-err);
      }}

      .vrd-badge-cyan {{
        background: var(--vrd-cyan-bg);
        color: var(--vrd-cyan);
        border: 1px solid var(--vrd-cyan);
      }}

      .vrd-badge-muted {{
        background: var(--vrd-surface-alt);
        color: var(--vrd-muted);
        border: 1px solid var(--vrd-border);
      }}

      /* HUD compacto de progresso dos 5 Selos no topo */
      .vrd-hud {{
        background: var(--vrd-surface);
        border: 1px solid var(--vrd-border);
        border-left: 4px solid var(--vrd-cyan);
        border-radius: 10px;
        padding: 12px 16px;
        margin-bottom: 14px;
        font-family: sans-serif;
        color: var(--vrd-text);
      }}

      .vrd-hud-top {{
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 10px;
        margin-bottom: 10px;
      }}

      .vrd-hud-title {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: var(--vrd-cyan);
      }}

      .vrd-hud-progress-track {{
        width: 100%;
        height: 7px;
        background: var(--vrd-surface-alt);
        border: 1px solid var(--vrd-border);
        border-radius: 999px;
        overflow: hidden;
        margin-bottom: 10px;
      }}

      .vrd-hud-progress-fill {{
        height: 100%;
        background: linear-gradient(90deg, var(--vrd-cyan), var(--vrd-ok));
        border-radius: 999px;
        transition: width 0.35s ease;
      }}

      .vrd-hud-selos {{
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(145px, 1fr));
        gap: 8px;
      }}

      .vrd-selo-pill {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 6px;
        padding: 6px 10px;
        border-radius: 7px;
        font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
        font-size: 11px;
        font-weight: 700;
      }}

      .vrd-selo-ativo {{
        background: var(--vrd-ok-bg);
        border: 1px solid var(--vrd-ok);
        color: var(--vrd-ok);
        box-shadow: {sombra_verde};
      }}

      .vrd-selo-bloqueado {{
        background: var(--vrd-surface-alt);
        border: 1px dashed var(--vrd-border);
        color: var(--vrd-muted);
        opacity: 0.78;
      }}

      /* Telemetria simultânea Fase 1 */
      .vrd-telemetria-grid {{
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
        gap: 12px;
        margin: 10px 0 14px 0;
        font-family: sans-serif;
      }}

      .vrd-telemetria-card {{
        background: var(--vrd-surface);
        border: 1px solid var(--vrd-border);
        border-radius: 10px;
        padding: 12px 14px;
        color: var(--vrd-text);
      }}

      .vrd-telemetria-card-ativo {{
        border-color: var(--vrd-cyan);
        box-shadow: {sombra_ciano};
      }}

      .vrd-telemetria-card-vencedor {{
        border-color: var(--vrd-ok);
        box-shadow: {sombra_verde};
      }}

      .vrd-telemetria-head {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
        margin-bottom: 10px;
      }}

      .vrd-telemetria-nome {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
        font-weight: 700;
        font-size: 13px;
        color: var(--vrd-text);
      }}

      .vrd-telemetria-nums {{
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 8px;
      }}

      .vrd-telemetria-kpi {{
        background: var(--vrd-surface-alt);
        border: 1px solid var(--vrd-border);
        border-radius: 7px;
        padding: 7px 8px;
        text-align: center;
      }}

      .vrd-telemetria-kpi-label {{
        font-size: 10px;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: var(--vrd-muted);
        margin-bottom: 3px;
      }}

      .vrd-telemetria-kpi-val {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
        font-size: 14px;
        font-weight: 700;
        color: var(--vrd-text);
      }}

      /* Banner de desempate da Fase 1 */
      .vrd-desempate-banner {{
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        background: var(--vrd-surface);
        border: 1px solid var(--vrd-cyan);
        border-left: 4px solid var(--vrd-cyan);
        border-radius: 8px;
        padding: 9px 14px;
        margin: 8px 0 12px 0;
        font-family: sans-serif;
        font-size: 13px;
        color: var(--vrd-text);
      }}

      /* Painel "Cofre de Verificação Aberto" na Fase 5 */
      .vrd-cofre-aberto {{
        background: linear-gradient(135deg, var(--vrd-surface) 0%, var(--vrd-surface-alt) 100%);
        border: 2px solid var(--vrd-ok);
        border-radius: 12px;
        padding: 16px 20px;
        margin: 10px 0 14px 0;
        box-shadow: {sombra_verde};
        font-family: sans-serif;
        color: var(--vrd-text);
      }}

      .vrd-cofre-header {{
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 10px;
        margin-bottom: 10px;
      }}

      .vrd-cofre-titulo {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
        font-size: 16px;
        font-weight: 800;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        color: var(--vrd-ok);
      }}

      .vrd-cofre-sub {{
        font-size: 13px;
        color: var(--vrd-text);
        line-height: 1.5;
        margin-bottom: 10px;
      }}

      .vrd-cofre-meta {{
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
      }}

      /* Guia Narrativo — Avatar A.R.I.A. (NPC) */
      @keyframes vrd-aria-pulse-ok {{
        0%, 100% {{ box-shadow: 0 0 0 0 rgba(0, 230, 118, 0.30); }}
        50% {{ box-shadow: 0 0 18px 2px rgba(0, 230, 118, 0.42); }}
      }}

      .vrd-aria-card {{
        display: flex;
        align-items: center;
        gap: 16px;
        background: var(--vrd-surface);
        border: 1px solid var(--vrd-border);
        border-radius: 12px;
        padding: 12px 16px;
        margin: 8px 0 14px 0;
        font-family: sans-serif;
        color: var(--vrd-text);
      }}

      .vrd-aria-intro {{
        background: linear-gradient(135deg, var(--vrd-surface) 0%, var(--vrd-surface-alt) 100%);
        border-width: 1.5px;
        padding: 14px 18px;
      }}

      .vrd-aria-briefing {{
        border-color: var(--vrd-cyan);
        border-left: 4px solid var(--vrd-cyan);
        box-shadow: {sombra_ciano};
      }}

      .vrd-aria-alerta {{
        border-color: var(--vrd-warn);
        border-left: 4px solid var(--vrd-warn);
      }}

      .vrd-aria-comemorando {{
        border-color: var(--vrd-ok);
        border-left: 4px solid var(--vrd-ok);
        box-shadow: {sombra_verde};
      }}

      .vrd-aria-avatar-wrap {{
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 4px;
        flex-shrink: 0;
      }}

      .vrd-aria-avatar {{
        width: 82px;
        height: 82px;
        border-radius: 12px;
        object-fit: cover;
        border: 2px solid var(--vrd-cyan);
        background: #0B1020;
        display: block;
      }}

      .vrd-aria-intro .vrd-aria-avatar {{
        width: 96px;
        height: 96px;
      }}

      .vrd-aria-alerta .vrd-aria-avatar {{
        border-color: var(--vrd-warn);
      }}

      .vrd-aria-comemorando .vrd-aria-avatar {{
        border-color: var(--vrd-ok);
        animation: vrd-aria-pulse-ok 2.2s ease-in-out infinite;
      }}

      .vrd-aria-tag {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 0.08em;
        color: var(--vrd-muted);
      }}

      .vrd-aria-body {{
        flex: 1;
        min-width: 0;
      }}

      .vrd-aria-head {{
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
        margin-bottom: 6px;
      }}

      .vrd-aria-titulo {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
        font-size: 13px;
        font-weight: 700;
        letter-spacing: 0.03em;
        color: var(--vrd-text);
      }}

      .vrd-aria-comemorando .vrd-aria-titulo {{
        color: var(--vrd-ok);
      }}

      .vrd-aria-alerta .vrd-aria-titulo {{
        color: var(--vrd-warn);
      }}

      .vrd-aria-fala {{
        font-size: 13.5px;
        line-height: 1.5;
        color: var(--vrd-text);
      }}

      .vrd-aria-rodape {{
        margin-top: 6px;
        font-size: 11.5px;
        color: var(--vrd-muted);
      }}

      @keyframes vrd-blink {{
        0%, 49% {{ opacity: 1; }}
        50%, 100% {{ opacity: 0; }}
      }}

      @keyframes vrd-tw-reveal {{
        0% {{ opacity: 0; }}
        100% {{ opacity: 1; }}
      }}

      .vrd-tw-seg {{
        opacity: 0;
        animation: vrd-tw-reveal 0.06s linear forwards;
      }}

      .vrd-aria-modal-card {{
        background: linear-gradient(135deg, var(--vrd-surface) 0%, var(--vrd-surface-alt) 100%);
        border: 1.5px solid var(--vrd-border);
        border-radius: 12px;
        padding: 16px 18px;
        margin: 4px 0 12px 0;
        font-family: sans-serif;
        color: var(--vrd-text);
        user-select: text;
      }}

      .vrd-aria-modal-top {{
        display: flex;
        align-items: flex-start;
        gap: 18px;
      }}

      .vrd-aria-avatar-lg {{
        width: 112px;
        height: 112px;
        border-radius: 14px;
      }}

      .vrd-aria-fala-modal {{
        min-height: 86px;
        font-size: 14.5px;
        line-height: 1.6;
      }}

      .vrd-aria-cursor {{
        display: inline-block;
        margin-left: 2px;
        font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
        font-weight: 700;
        animation: vrd-blink 0.85s step-end infinite;
      }}

      @media (max-width: 640px) {{
        .vrd-aria-card, .vrd-aria-modal-top {{
          flex-direction: column;
          align-items: flex-start;
        }}
      }}
    </style>
    """


def injetar_estilo_terminal(modo_escuro: bool) -> None:
    """Injeta a folha de estilos centralizada do Terminal Forense na página Streamlit."""
    st.html(gerar_css_terminal(modo_escuro))


def renderizar_hud_selos_html(
    selos: Sequence[dict[str, Any]],
    total_conquistados: int,
    modo_escuro: bool,
) -> str:
    """Renderiza o HUD compacto no topo da área principal com os 5 Selos e barra de progresso."""
    _ = modo_escuro  # Tokens CSS são resolvidos pelas variáveis --vrd-* injetadas na página
    total = max(1, len(selos))
    pct = max(0.0, min(100.0, (total_conquistados / total) * 100.0))

    rotulos_curtos = [
        "S1 · ARQUIVO",
        "S2 · CUSTÓDIA",
        "S3 · MAPA",
        "S4 · COFRE AVL",
        "S5 · AUDITORIA",
    ]

    pills: list[str] = []
    for idx, item in enumerate(selos):
        conquistado = bool(item.get("conquistado", False))
        rotulo = rotulos_curtos[idx] if idx < len(rotulos_curtos) else str(item.get("selo", f"S{idx + 1}"))
        classe = "vrd-selo-ativo" if conquistado else "vrd-selo-bloqueado"
        status_txt = "ON" if conquistado else "LOCK"
        titulo_full = escape(str(item.get("selo", rotulo)))
        pills.append(
            f"<div class='vrd-selo-pill {classe}' title='{titulo_full}'>"
            f"<span>{escape(rotulo)}</span>"
            f"<span>{status_txt}</span>"
            f"</div>"
        )

    classe_badge_geral = "vrd-badge-ok" if total_conquistados == total else "vrd-badge-cyan"
    estado_geral = "AUDITORIA COMPLETA" if total_conquistados == total else f"{total_conquistados}/{total} SELOS ATIVOS"

    return (
        "<div class='vrd-hud'>"
        "<div class='vrd-hud-top'>"
        "<span class='vrd-hud-title'>TERMINAL DE INVESTIGAÇÃO FORENSE · VERÍDIA 2042</span>"
        f"<span class='vrd-badge {classe_badge_geral}'>{estado_geral} ({pct:.0f}%)</span>"
        "</div>"
        "<div class='vrd-hud-progress-track'>"
        f"<div class='vrd-hud-progress-fill' style='width:{pct:.1f}%;'></div>"
        "</div>"
        f"<div class='vrd-hud-selos'>{''.join(pills)}</div>"
        "</div>"
    )


def renderizar_banner_desempate_html(
    criterio_atual: str,
    nome_criterio: str,
    modo_escuro: bool,
) -> str:
    """Destaca visualmente o critério de ordenação e a cadeia de desempate da Fase 1."""
    _ = modo_escuro
    if criterio_atual == "composta":
        cadeia = (
            "<span class='vrd-badge vrd-badge-cyan'>1º zona</span>"
            " → <span class='vrd-badge vrd-badge-cyan'>2º seção</span>"
            " → <span class='vrd-badge vrd-badge-ok'>3º timestamp</span>"
        )
        nota = "Critério oficial de desempate ativo na auditoria de lotes."
    else:
        cadeia = (
            f"<span class='vrd-badge vrd-badge-warn'>Chave ativa: {escape(criterio_atual)}</span>"
            " · <span class='vrd-badge vrd-badge-muted'>Desempate composto: zona → seção → timestamp</span>"
        )
        nota = f"Visualizando ordenação por {escape(nome_criterio)}."

    return (
        "<div class='vrd-desempate-banner'>"
        f"<div><strong>Critério de ordenação e desempate:</strong> {cadeia}</div>"
        f"<div style='font-size:12px;color:var(--vrd-muted);'>{nota}</div>"
        "</div>"
    )


def renderizar_telemetria_fase1_html(
    historico_execucoes: Sequence[dict[str, Any]],
    seed_atual: int,
    quantidade_atual: int,
    criterio_atual: str,
    modo_escuro: bool,
) -> str:
    """Renderiza painel de telemetria simultânea lado a lado para Bubble, Merge e Quick Sort."""
    _ = modo_escuro
    ordem_algs: tuple[tuple[str, str, str], ...] = (
        ("bubble_sort", "Bubble Sort", "O(n²)"),
        ("merge_sort", "Merge Sort", "O(n log n) estável"),
        ("quick_sort", "Quick Sort", "O(n log n) médio"),
    )

    # Captura a execução mais recente de cada algoritmo (priorizando o lote/critério atual)
    recentes_mesmo_lote: dict[str, dict[str, Any]] = {}
    recentes_geral: dict[str, dict[str, Any]] = {}
    for item in historico_execucoes:
        alg = str(item.get("algoritmo", ""))
        recentes_geral[alg] = item
        if (
            int(item.get("seed", -1)) == seed_atual
            and int(item.get("quantidade", -1)) == quantidade_atual
            and str(item.get("criterio", "")) == criterio_atual
        ):
            recentes_mesmo_lote[alg] = item

    dados_exibicao: dict[str, dict[str, Any] | None] = {}
    for chave_alg, _, _ in ordem_algs:
        dados_exibicao[chave_alg] = recentes_mesmo_lote.get(chave_alg) or recentes_geral.get(chave_alg)

    executados = [d for d in dados_exibicao.values() if d is not None]
    if not executados:
        return ""

    min_comp: int | None = None
    min_tempo: float | None = None
    if len(executados) >= 2:
        min_comp = min(int(d["comparacoes"]) for d in executados)
        min_tempo = min(float(d["tempo_ms"]) for d in executados)

    cards: list[str] = []
    for chave_alg, nome_alg, complexidade in ordem_algs:
        dado = dados_exibicao[chave_alg]
        if dado is None:
            cards.append(
                "<div class='vrd-telemetria-card'>"
                "<div class='vrd-telemetria-head'>"
                f"<span class='vrd-telemetria-nome'>{escape(nome_alg)}</span>"
                f"<span class='vrd-badge vrd-badge-muted'>{escape(complexidade)}</span>"
                "</div>"
                "<div style='font-size:12px;color:var(--vrd-muted);padding:10px 0;'>"
                "Aguardando execução — clique em <strong>Ordenar lote</strong> ou "
                "<strong>Comparar Bubble × Merge × Quick</strong>."
                "</div></div>"
            )
            continue

        comp = int(dado["comparacoes"])
        movs = int(dado["movimentacoes"])
        tempo = float(dado["tempo_ms"])
        eh_menor_comp = (min_comp is not None) and (comp == min_comp)
        eh_menor_tempo = (min_tempo is not None) and (tempo == min_tempo)

        if eh_menor_comp:
            classe_card = "vrd-telemetria-card vrd-telemetria-card-vencedor"
            badge = "<span class='vrd-badge vrd-badge-ok'>MENOS COMPARAÇÕES</span>"
        elif eh_menor_tempo:
            classe_card = "vrd-telemetria-card vrd-telemetria-card-ativo"
            badge = "<span class='vrd-badge vrd-badge-cyan'>MENOR TEMPO</span>"
        else:
            classe_card = "vrd-telemetria-card"
            badge = f"<span class='vrd-badge vrd-badge-muted'>{escape(complexidade)}</span>"

        cor_comp = "var(--vrd-ok)" if eh_menor_comp else "var(--vrd-text)"
        cor_tempo = "var(--vrd-cyan)" if eh_menor_tempo else "var(--vrd-text)"
        rodape_lote = (
            f"seed={int(dado['seed'])} · n={int(dado['quantidade'])} · critério={escape(str(dado['criterio']))}"
        )

        cards.append(
            f"<div class='{classe_card}'>"
            "<div class='vrd-telemetria-head'>"
            f"<span class='vrd-telemetria-nome'>{escape(nome_alg)}</span>"
            f"{badge}"
            "</div>"
            "<div class='vrd-telemetria-nums'>"
            "<div class='vrd-telemetria-kpi'>"
            "<div class='vrd-telemetria-kpi-label'>Tempo (ms)</div>"
            f"<div class='vrd-telemetria-kpi-val' style='color:{cor_tempo};'>{tempo:.3f}</div>"
            "</div>"
            "<div class='vrd-telemetria-kpi'>"
            "<div class='vrd-telemetria-kpi-label'>Comparações</div>"
            f"<div class='vrd-telemetria-kpi-val' style='color:{cor_comp};'>{comp}</div>"
            "</div>"
            "<div class='vrd-telemetria-kpi'>"
            "<div class='vrd-telemetria-kpi-label'>Movimentações</div>"
            f"<div class='vrd-telemetria-kpi-val'>{movs}</div>"
            "</div>"
            "</div>"
            f"<div style='font-size:11px;color:var(--vrd-muted);margin-top:8px;font-family:monospace;'>"
            f"{rodape_lote}</div>"
            "</div>"
        )

    return f"<div class='vrd-telemetria-grid'>{''.join(cards)}</div>"


def renderizar_cofre_aberto_html(
    *,
    resumo_executivo: str,
    trilha_validada: Sequence[str],
    custo_energia: int,
    avl_altura: int,
    avl_rotacoes: int,
    tempo_ms: float,
    algoritmo_relatorio: str,
    modo_escuro: bool,
) -> str:
    """Renderiza painel comemorativo de abertura do Cofre de Verificação na Fase 5."""
    _ = modo_escuro
    trilha_txt = " → ".join(trilha_validada)
    return (
        "<div class='vrd-cofre-aberto'>"
        "<div class='vrd-cofre-header'>"
        "<span class='vrd-cofre-titulo'>[COFRE DE VERIFICAÇÃO ABERTO · VERÍDIA 2042]</span>"
        "<span class='vrd-badge vrd-badge-ok'>INTEGRIDADE 100% VALIDADA</span>"
        "</div>"
        f"<div class='vrd-cofre-sub'>{escape(resumo_executivo)}</div>"
        "<div class='vrd-cofre-meta'>"
        f"<span class='vrd-badge vrd-badge-cyan'>TRILHA: {escape(trilha_txt)}</span>"
        f"<span class='vrd-badge vrd-badge-ok'>ENERGIA EXPANDIDO: {int(custo_energia)}</span>"
        f"<span class='vrd-badge vrd-badge-cyan'>AVL h={int(avl_altura)} · {int(avl_rotacoes)} ROTAÇÕES</span>"
        f"<span class='vrd-badge vrd-badge-warn'>RELATÓRIO: {escape(algoritmo_relatorio)} · {tempo_ms:.2f} ms</span>"
        "</div>"
        "</div>"
    )
