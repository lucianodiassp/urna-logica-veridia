"""Componentes visuais e gráficos interativos para a UI — Urna Lógica (Verídia, 2042).

Responsabilidade estrita de apresentação (`src/ui/`):
- Adaptar cores dinamicamente ao tema Claro/Escuro do Streamlit (`st.context.theme`).
- Gerar opções de grafos e gráficos interativos para `st.echarts_chart` (100% local,
  sem `networkx`, sem `sorted()`/`.sort()` e sem APIs externas).
- Renderizar o tabuleiro visual da Fase 2 (Fila, Pilha, Lista Ligada), a Árvore AVL
  em SVG (Fase 4), a barra de energia (Fase 3) e o comparador "Raio-X do Estado".
"""

from __future__ import annotations

from dataclasses import dataclass
from html import escape
from typing import Any, Sequence

from src.structures.grafo import Grafo


# ---------------------------------------------------------------------------
# Paleta adaptativa (Claro / Escuro) alinhada a .streamlit/config.toml
# ---------------------------------------------------------------------------


def obter_paleta(modo_escuro: bool) -> dict[str, str]:
    """Retorna tokens de cor táticos consistentes para os modos escuro (padrão) e claro."""
    if modo_escuro:
        return {
            "bg": "#0B1020",
            "surface": "#131B31",
            "surface_alt": "#0E162B",
            "border": "#24324D",
            "text": "#E6EDF3",
            "muted": "#8B9BB4",
            "cyan": "#00E5FF",
            "cyan_bg": "rgba(0, 229, 255, 0.16)",
            "emerald": "#00E676",
            "emerald_bg": "rgba(0, 230, 118, 0.16)",
            "blue": "#00E5FF",
            "blue_bg": "rgba(0, 229, 255, 0.16)",
            "amber": "#FFB300",
            "amber_bg": "rgba(255, 179, 0, 0.18)",
            "red": "#FF5252",
            "red_bg": "rgba(255, 82, 82, 0.18)",
            "teal": "#00E676",
            "violet": "#B388FF",
            "node_default": "#1E2B45",
            "node_border": "#3B527A",
            "edge_default": "#3B527A",
            "edge_label_bg": "#0B1020",
            "tooltip_bg": "#0B1020",
            "tooltip_border": "#00E5FF",
        }
    return {
        "bg": "#F4F7FB",
        "surface": "#FFFFFF",
        "surface_alt": "#E9EFF7",
        "border": "#CBD5E1",
        "text": "#0F172A",
        "muted": "#475569",
        "cyan": "#0284C7",
        "cyan_bg": "rgba(2, 132, 199, 0.12)",
        "emerald": "#059669",
        "emerald_bg": "rgba(5, 150, 105, 0.12)",
        "blue": "#0284C7",
        "blue_bg": "rgba(2, 132, 199, 0.12)",
        "amber": "#D97706",
        "amber_bg": "rgba(217, 119, 6, 0.12)",
        "red": "#DC2626",
        "red_bg": "rgba(220, 38, 38, 0.12)",
        "teal": "#059669",
        "violet": "#7C3AED",
        "node_default": "#475569",
        "node_border": "#1E293B",
        "edge_default": "#94A3B8",
        "edge_label_bg": "#FFFFFF",
        "tooltip_bg": "#FFFFFF",
        "tooltip_border": "#0284C7",
    }


# ---------------------------------------------------------------------------
# Fase 2: Tabuleiro Visual (Fila FIFO, Pilha LIFO, Lista Ligada)
# ---------------------------------------------------------------------------


def renderizar_tabuleiro_fase2_html(
    estado: dict[str, Any],
    modo_escuro: bool,
) -> str:
    """Gera HTML/CSS 100% local para o tabuleiro visual da Central de Triagem."""
    p = obter_paleta(modo_escuro)
    alvo: list[str] = list(estado["sequencia_alvo"])
    lista: list[str] = list(estado["lista_custodia"])
    fila: list[str] = list(estado["fila_entrada"])
    pilha: list[str] = list(estado["pilha_temporaria"])
    proxima: str | None = estado["proxima_esperada"]
    concluida: bool = bool(estado["concluida"])

    # 1. Slots da meta de custódia
    slots_html: list[str] = []
    for idx, codigo in enumerate(alvo):
        preenchido = idx < len(lista) and lista[idx] == codigo
        eh_proxima = (not concluida) and (idx == len(lista)) and (codigo == proxima)
        if preenchido:
            estilo_slot = (
                f"background:{p['emerald_bg']};border:2px solid {p['emerald']};"
                f"color:{p['emerald']};"
            )
            sub_txt = "VALIDADA"
        elif eh_proxima:
            estilo_slot = (
                f"background:{p['amber_bg']};border:2px dashed {p['amber']};"
                f"color:{p['amber']};box-shadow:0 0 0 3px {p['amber_bg']};"
            )
            sub_txt = "PRÓXIMA"
        else:
            estilo_slot = (
                f"background:{p['surface_alt']};border:1px solid {p['border']};"
                f"color:{p['muted']};"
            )
            sub_txt = f"SLOT {idx + 1}"

        slots_html.append(
            f"<div style='min-width:86px;padding:8px 12px;border-radius:10px;"
            f"text-align:center;{estilo_slot}'>"
            f"<div style='font-size:16px;font-weight:700;font-family:monospace;'>"
            f"{escape(codigo)}</div>"
            f"<div style='font-size:10px;font-weight:600;letter-spacing:0.05em;'>"
            f"{sub_txt}</div>"
            f"</div>"
        )
        if idx < len(alvo) - 1:
            slots_html.append(
                f"<div style='color:{p['muted']};font-weight:700;font-size:18px;'>→</div>"
            )

    # 2. Fila de Entrada (FIFO — esteira horizontal)
    if fila:
        itens_fila: list[str] = []
        for idx, item in enumerate(fila):
            eh_frente = idx == 0
            eh_esperada = item == proxima
            if eh_frente and eh_esperada:
                cor_borda = p["emerald"]
                cor_bg = p["emerald_bg"]
                tag = "FRENTE • PRONTA"
            elif eh_frente:
                cor_borda = p["blue"]
                cor_bg = p["blue_bg"]
                tag = "FRENTE"
            elif eh_esperada:
                cor_borda = p["amber"]
                cor_bg = p["amber_bg"]
                tag = "ALVO"
            else:
                cor_borda = p["border"]
                cor_bg = p["surface_alt"]
                tag = f"#{idx + 1}"

            itens_fila.append(
                f"<div style='min-width:68px;padding:8px 10px;border-radius:8px;"
                f"border:2px solid {cor_borda};background:{cor_bg};text-align:center;'>"
                f"<div style='font-weight:700;font-size:15px;font-family:monospace;"
                f"color:{p['text']};'>{escape(item)}</div>"
                f"<div style='font-size:9px;font-weight:700;color:{cor_borda};"
                f"margin-top:2px;'>{tag}</div>"
                f"</div>"
            )
        conteudo_fila = (
            "<div style='display:flex;flex-wrap:wrap;align-items:center;gap:8px;'>"
            + f"<span style='font-size:11px;font-weight:700;color:{p['blue']};'>SAÍDA ◂</span>"
            + "".join(itens_fila)
            + f"<span style='font-size:11px;font-weight:700;color:{p['muted']};'>◂ ENTRADA</span>"
            + "</div>"
        )
    else:
        conteudo_fila = (
            f"<div style='padding:16px;text-align:center;color:{p['muted']};"
            f"border:1px dashed {p['border']};border-radius:8px;font-size:13px;'>"
            "Fila vazia</div>"
        )

    # 3. Pilha Temporária (LIFO — torre vertical)
    if pilha:
        itens_pilha: list[str] = []
        for idx, item in enumerate(pilha):
            eh_topo = idx == 0
            eh_esperada = item == proxima
            if eh_topo and eh_esperada:
                cor_borda = p["emerald"]
                cor_bg = p["emerald_bg"]
                tag = "TOPO • PRONTA"
            elif eh_topo:
                cor_borda = p["violet"]
                cor_bg = p["surface_alt"]
                tag = "TOPO (LIFO)"
            else:
                cor_borda = p["border"]
                cor_bg = p["surface_alt"]
                tag = f"NÍVEL {len(pilha) - idx}"

            itens_pilha.append(
                f"<div style='display:flex;justify-content:space-between;align-items:center;"
                f"padding:8px 12px;border-radius:8px;border:2px solid {cor_borda};"
                f"background:{cor_bg};'>"
                f"<span style='font-weight:700;font-size:15px;font-family:monospace;"
                f"color:{p['text']};'>{escape(item)}</span>"
                f"<span style='font-size:10px;font-weight:700;color:{cor_borda};'>{tag}</span>"
                f"</div>"
            )
        conteudo_pilha = (
            "<div style='display:flex;flex-direction:column;gap:6px;'>"
            + "".join(itens_pilha)
            + "</div>"
        )
    else:
        conteudo_pilha = (
            f"<div style='padding:16px;text-align:center;color:{p['muted']};"
            f"border:1px dashed {p['border']};border-radius:8px;font-size:13px;'>"
            "Pilha vazia</div>"
        )

    # 4. Lista Duplamente Ligada de Custódia
    if lista:
        nos_lista: list[str] = []
        for idx, item in enumerate(lista):
            nos_lista.append(
                f"<div style='padding:8px 12px;border-radius:8px;border:2px solid {p['emerald']};"
                f"background:{p['emerald_bg']};text-align:center;min-width:64px;'>"
                f"<div style='font-weight:700;font-size:15px;font-family:monospace;"
                f"color:{p['text']};'>{escape(item)}</div>"
                f"<div style='font-size:9px;font-weight:700;color:{p['emerald']};'>"
                f"{'HEAD' if idx == 0 else ('TAIL' if idx == len(lista) - 1 else f'NÓ {idx}')}"
                f"</div></div>"
            )
            if idx < len(lista) - 1:
                nos_lista.append(
                    f"<span style='color:{p['emerald']};font-weight:700;font-size:16px;'>⇄</span>"
                )
        conteudo_lista = (
            "<div style='display:flex;flex-wrap:wrap;align-items:center;gap:6px;'>"
            + "".join(nos_lista)
            + "</div>"
        )
    else:
        conteudo_lista = (
            f"<div style='padding:16px;text-align:center;color:{p['muted']};"
            f"border:1px dashed {p['border']};border-radius:8px;font-size:13px;'>"
            "Nenhum nó inserido na trilha</div>"
        )

    return f"""
    <div style="font-family:sans-serif;color:{p['text']};">
      <div style="background:{p['surface']};border:1px solid {p['border']};border-radius:12px;
                  padding:14px 16px;margin-bottom:14px;">
        <div style="font-size:12px;font-weight:700;text-transform:uppercase;
                    letter-spacing:0.06em;color:{p['muted']};margin-bottom:10px;">
          Meta da Trilha de Custódia (Sequência Obrigatória)
        </div>
        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;">
          {''.join(slots_html)}
        </div>
      </div>

      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;">
        <div style="background:{p['surface']};border:1px solid {p['border']};
                    border-radius:12px;padding:14px;">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
            <span style="font-weight:700;font-size:14px;">Fila de Entrada (FIFO)</span>
            <span style="font-size:11px;padding:2px 8px;border-radius:999px;
                         background:{p['blue_bg']};color:{p['blue']};font-weight:600;">
              {len(fila)} itens
            </span>
          </div>
          {conteudo_fila}
        </div>

        <div style="background:{p['surface']};border:1px solid {p['border']};
                    border-radius:12px;padding:14px;">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
            <span style="font-weight:700;font-size:14px;">Pilha Temporária (LIFO)</span>
            <span style="font-size:11px;padding:2px 8px;border-radius:999px;
                         background:{p['surface_alt']};color:{p['violet']};font-weight:600;">
              {len(pilha)} itens
            </span>
          </div>
          {conteudo_pilha}
        </div>

        <div style="background:{p['surface']};border:1px solid {p['border']};
                    border-radius:12px;padding:14px;">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;">
            <span style="font-weight:700;font-size:14px;">Lista Ligada de Custódia</span>
            <span style="font-size:11px;padding:2px 8px;border-radius:999px;
                         background:{p['emerald_bg']};color:{p['emerald']};font-weight:600;">
              {len(lista)}/{len(alvo)}
            </span>
          </div>
          {conteudo_lista}
        </div>
      </div>
    </div>
    """


# ---------------------------------------------------------------------------
# Fase 3 & Solver: Barra de Energia e Mapa Interativo (ECharts Graph)
# ---------------------------------------------------------------------------


def renderizar_barra_energia_html(
    energia_atual: int,
    energia_max: int,
    modo_escuro: bool,
) -> str:
    """Renderiza medidor visual de energia restante do auditor."""
    p = obter_paleta(modo_escuro)
    max_seguro = max(1, energia_max)
    pct = max(0.0, min(100.0, (energia_atual / max_seguro) * 100.0))
    if pct > 50.0:
        cor = p["emerald"]
        status = "Energia estável"
    elif pct > 25.0:
        cor = p["amber"]
        status = "Atenção: energia moderada"
    else:
        cor = p["red"]
        status = "Crítico: energia baixa"

    return f"""
    <div style="background:{p['surface']};border:1px solid {p['border']};
                border-radius:10px;padding:10px 14px;font-family:sans-serif;">
      <div style="display:flex;justify-content:space-between;align-items:center;
                  margin-bottom:6px;font-size:13px;">
        <span style="font-weight:700;color:{p['text']};">
          Reserva de Energia do Auditor
        </span>
        <span style="font-weight:700;color:{cor};font-family:monospace;">
          {energia_atual} / {max_seguro} ({status})
        </span>
      </div>
      <div style="width:100%;height:10px;background:{p['surface_alt']};
                  border-radius:999px;overflow:hidden;border:1px solid {p['border']};">
        <div style="width:{pct:.1f}%;height:100%;background:{cor};
                    border-radius:999px;transition:width 0.3s ease;"></div>
      </div>
    </div>
    """


def construir_opcao_mapa_veridia(
    grafo: Grafo,
    posicoes: dict[str, tuple[float, float]],
    *,
    modo_escuro: bool,
    posicao_atual: str | None = None,
    caminho_destaque: Sequence[str] | None = None,
    destino_final: str | None = None,
    pistas_coletadas: Sequence[str] = (),
    vertices_visitados_replay: Sequence[str] | None = None,
    selecionavel: bool = False,
) -> tuple[dict[str, Any], list[str]]:
    """Constrói especificação Apache ECharts `graph` do mapa próprio (sem networkx).

    Retorna `(option_echarts, ordem_vertices)` onde `ordem_vertices[i]` corresponde
    ao `data_index` retornado por `on_select` quando o usuário clica no nó `i`.
    """
    p = obter_paleta(modo_escuro)
    pistas_atuais = list(pistas_coletadas)
    visitados_replay = list(vertices_visitados_replay) if vertices_visitados_replay else []

    pares_caminho: list[tuple[str, str]] = []
    if caminho_destaque and len(caminho_destaque) >= 2:
        for idx in range(len(caminho_destaque) - 1):
            pares_caminho.append((caminho_destaque[idx], caminho_destaque[idx + 1]))

    vizinhos_atuais: list[str] = []
    if posicao_atual is not None:
        for aresta in grafo.obter_vizinhos(posicao_atual):
            vizinhos_atuais.append(aresta.destino)

    ordem_vertices: list[str] = []
    nodes_echarts: list[dict[str, Any]] = []

    for vid in grafo.listar_vertices():
        if vid not in posicoes:
            continue
        ordem_vertices.append(vid)
        vert = grafo.obter_vertice(vid)
        x_raw, y_raw = posicoes[vid]
        # Inverte eixo Y para manter a mesma orientação visual (norte em cima)
        x_coord = round(x_raw * 145.0, 2)
        y_coord = round(-y_raw * 115.0, 2)

        nome = vert.nome if vert is not None else vid
        desc = vert.descricao if vert is not None else ""
        pista = vert.pista_disponivel if vert is not None else None
        pista_pendente = pista is not None and (pista not in pistas_atuais)
        eh_vizinho = vid in vizinhos_atuais

        if vid == posicao_atual:
            cor_no = p["blue"]
            borda = p["text"]
            largura_borda = 4
            tamanho = 46
            papel = "Posição atual do auditor"
        elif vid == destino_final:
            cor_no = p["emerald"]
            borda = p["text"] if eh_vizinho else p["emerald"]
            largura_borda = 3 if eh_vizinho else 2
            tamanho = 44
            papel = "Destino final"
        elif pista_pendente:
            cor_no = p["amber"]
            borda = p["text"] if eh_vizinho else p["amber"]
            largura_borda = 3 if eh_vizinho else 2
            tamanho = 42
            papel = f"Contém pista: {pista}"
        elif caminho_destaque and vid in caminho_destaque:
            cor_no = p["teal"]
            borda = p["emerald"]
            largura_borda = 2.5
            tamanho = 38
            papel = "Estação no trajeto"
        elif vid in visitados_replay:
            cor_no = p["violet"]
            borda = p["violet"]
            largura_borda = 2
            tamanho = 38
            papel = "Explorada na busca"
        else:
            cor_no = p["node_default"]
            borda = p["blue"] if eh_vizinho else p["node_border"]
            largura_borda = 3 if eh_vizinho else 1.5
            tamanho = 36
            papel = "Estação alcançável (clique para mover)" if eh_vizinho else "Estação de seção"

        rotulo_baixo = f"{vid}\n{nome}"
        if pista_pendente:
            rotulo_baixo = f"{vid} [PISTA]\n{nome}"

        dica_linhas = [f"{vid} — {nome}", papel]
        if desc:
            dica_linhas.append(desc)
        if pista is not None:
            estado_pista = "já coletada" if pista in pistas_atuais else "disponível neste local"
            dica_linhas.append(f"Pista: {pista} ({estado_pista})")
        if selecionavel and eh_vizinho:
            dica_linhas.append("Clique neste vértice para mover o auditor.")

        nodes_echarts.append(
            {
                "name": vid,
                "x": x_coord,
                "y": y_coord,
                "symbolSize": tamanho,
                "itemStyle": {
                    "color": cor_no,
                    "borderColor": borda,
                    "borderWidth": largura_borda,
                    "shadowBlur": 12 if vid == posicao_atual else (8 if eh_vizinho else 0),
                    "shadowColor": cor_no,
                },
                "label": {
                    "show": True,
                    "formatter": rotulo_baixo,
                    "position": "bottom",
                    "distance": 6,
                    "color": p["text"],
                    "fontSize": 11,
                    "fontWeight": "bold" if vid in (posicao_atual, destino_final) else "normal",
                },
                "tooltip": {
                    "formatter": "<br/>".join(escape(linha) for linha in dica_linhas),
                },
            }
        )

    links_echarts: list[dict[str, Any]] = []
    pares_desenhados: list[tuple[str, str]] = []
    for aresta in grafo.listar_arestas():
        if aresta.origem not in posicoes or aresta.destino not in posicoes:
            continue

        # Evita duplicar arestas bidirecionais com mesma condição
        par_chave = (
            (aresta.origem, aresta.destino)
            if aresta.origem <= aresta.destino
            else (aresta.destino, aresta.origem)
        )
        eh_no_caminho = (
            (aresta.origem, aresta.destino) in pares_caminho
            or (aresta.destino, aresta.origem) in pares_caminho
        )
        eh_assimetrica = (aresta.origem, aresta.destino) in (("G", "H"), ("H", "G"))
        if (not eh_assimetrica) and (par_chave in pares_desenhados):
            continue
        pares_desenhados.append(par_chave)

        exige_pista = aresta.condicao_pista
        porta_liberada = (exige_pista is None) or (exige_pista in pistas_atuais)
        eh_adjacente_atual = posicao_atual is not None and (
            aresta.origem == posicao_atual or aresta.destino == posicao_atual
        )

        if eh_no_caminho:
            cor_linha = p["emerald"]
            tipo_linha = "solid"
            largura = 4.0
        elif exige_pista is not None and not porta_liberada:
            cor_linha = p["red"]
            tipo_linha = "dashed"
            largura = 2.4
        elif exige_pista is not None and porta_liberada:
            cor_linha = p["teal"]
            tipo_linha = "solid"
            largura = 2.6
        elif eh_adjacente_atual:
            cor_linha = p["blue"]
            tipo_linha = "solid"
            largura = 2.6
        else:
            cor_linha = p["edge_default"]
            tipo_linha = "solid"
            largura = 1.6

        marcador_porta = ""
        if exige_pista is not None:
            marcador_porta = " [OK]" if porta_liberada else " [BLOQ]"

        rotulo_aresta = f"{aresta.custo_energia}E{marcador_porta}"
        info_aresta = f"Conexão {aresta.origem} ↔ {aresta.destino} | Custo: {aresta.custo_energia} energia"
        if exige_pista is not None:
            info_aresta += (
                f"<br/>Condição: {exige_pista} "
                f"({'liberada' if porta_liberada else 'bloqueada'})"
            )

        links_echarts.append(
            {
                "source": aresta.origem,
                "target": aresta.destino,
                "lineStyle": {
                    "color": cor_linha,
                    "type": tipo_linha,
                    "width": largura,
                    "curveness": 0.14 if eh_assimetrica else 0.0,
                    "opacity": 0.95 if (eh_no_caminho or eh_adjacente_atual) else 0.78,
                },
                "label": {
                    "show": True,
                    "formatter": rotulo_aresta,
                    "fontSize": 10,
                    "color": p["red"] if (exige_pista and not porta_liberada) else p["text"],
                    "backgroundColor": p["edge_label_bg"],
                    "padding": [2, 4],
                    "borderRadius": 4,
                },
                "tooltip": {"formatter": info_aresta},
            }
        )

    serie: dict[str, Any] = {
        "type": "graph",
        "layout": "none",
        "roam": False,
        "draggable": False,
        "edgeSymbol": ["none", "none"],
        "emphasis": {
            "focus": "adjacency",
            "scale": 1.12,
        },
        "data": nodes_echarts,
        "links": links_echarts,
    }
    if selecionavel:
        serie["selectedMode"] = "single"
        serie["select"] = {
            "itemStyle": {
                "borderColor": p["amber"],
                "borderWidth": 4,
            }
        }

    option: dict[str, Any] = {
        "backgroundColor": "transparent",
        "animation": True,
        "animationDuration": 0,
        "animationDurationUpdate": 180,
        "tooltip": {
            "trigger": "item",
            "backgroundColor": p["tooltip_bg"],
            "borderColor": p["tooltip_border"],
            "textStyle": {"color": p["text"], "fontSize": 12},
        },
        "series": [serie],
    }
    return option, ordem_vertices


# ---------------------------------------------------------------------------
# Fase 4: Renderização SVG da Árvore AVL e Raio-X do Estado
# ---------------------------------------------------------------------------


@dataclass
class _NoVisual:
    """Nó auxiliar exclusivamente visual para ilustrar a árvore antes da rotação (|FB|=2)."""

    chave: Any
    esquerda: _NoVisual | None = None
    direita: _NoVisual | None = None
    altura: int = 1


def construir_arvore_desbalanceada_visual(sequencia: Sequence[Any]) -> _NoVisual | None:
    """Monta uma árvore binária visual sem balanceamento para ilustrar o instante |FB|=2."""

    def _altura(no: _NoVisual | None) -> int:
        return 0 if no is None else no.altura

    def _inserir(no: _NoVisual | None, chave: Any) -> _NoVisual:
        if no is None:
            return _NoVisual(chave=chave, altura=1)
        if chave < no.chave:
            no.esquerda = _inserir(no.esquerda, chave)
        elif chave > no.chave:
            no.direita = _inserir(no.direita, chave)
        no.altura = 1 + max(_altura(no.esquerda), _altura(no.direita))
        return no

    raiz: _NoVisual | None = None
    for item in sequencia:
        raiz = _inserir(raiz, item)
    return raiz


def _formatar_rotulo_chave_avl(chave: Any) -> tuple[str, str]:
    """Formata uma chave de nó AVL (tupla de Estado ou escalar) em (linha1, linha2)."""
    if isinstance(chave, tuple) and len(chave) == 3:
        pos = str(chave[0])
        pistas = chave[1]
        if pistas:
            nomes_curtos: list[str] = []
            for p_item in pistas:
                texto = str(p_item).replace("pista_", "")
                nomes_curtos.append(texto[:8])
            return f"Est. {pos}", "+".join(nomes_curtos)
        return f"Est. {pos}", "sem pista"
    return str(chave), ""


def renderizar_arvore_avl_svg(
    raiz: Any,
    modo_escuro: bool,
    titulo: str = "",
) -> str:
    """Desenha uma Árvore AVL (ou snapshot visual de rotação) em SVG 100% local."""
    p = obter_paleta(modo_escuro)

    if raiz is None:
        return (
            f"<div style='background:{p['surface']};border:1px dashed {p['border']};"
            f"border-radius:12px;padding:24px;text-align:center;color:{p['muted']};"
            f"font-family:sans-serif;font-size:13px;'>"
            "Árvore AVL vazia — registre estados acima para visualizar o balanceamento."
            "</div>"
        )

    def _alt(no: Any) -> int:
        if no is None:
            return 0
        return int(getattr(no, "altura", 1))

    # Calcula posições via percurso em-ordem (sem sobreposição horizontal)
    posicoes: dict[int, tuple[float, float, Any, int]] = {}
    arestas: list[tuple[int, int]] = []
    contador = [0]
    profundidade_max = [0]

    def _mapear(no: Any, prof: int) -> None:
        if no is None:
            return
        if prof > profundidade_max[0]:
            profundidade_max[0] = prof
        if no.esquerda is not None:
            _mapear(no.esquerda, prof + 1)
            arestas.append((id(no), id(no.esquerda)))
        idx_x = contador[0]
        contador[0] += 1
        fb = _alt(no.esquerda) - _alt(no.direita)
        posicoes[id(no)] = (float(idx_x), float(prof), no, fb)
        if no.direita is not None:
            _mapear(no.direita, prof + 1)
            arestas.append((id(no), id(no.direita)))

    _mapear(raiz, 0)

    total_nos = max(1, contador[0])
    passo_x = 128.0 if total_nos <= 6 else 108.0
    passo_y = 88.0
    margem_x = 76.0
    margem_y = 48.0

    largura_svg = max(360.0, margem_x * 2 + max(0, total_nos - 1) * passo_x)
    altura_svg = max(170.0, margem_y * 2 + profundidade_max[0] * passo_y + 24.0)

    def _coord(nid: int) -> tuple[float, float]:
        ix, iy, _, _ = posicoes[nid]
        return margem_x + ix * passo_x, margem_y + iy * passo_y

    svg_linhas: list[str] = []
    for pai_id, filho_id in arestas:
        x1, y1 = _coord(pai_id)
        x2, y2 = _coord(filho_id)
        svg_linhas.append(
            f"<line x1='{x1:.1f}' y1='{y1:.1f}' x2='{x2:.1f}' y2='{y2:.1f}' "
            f"stroke='{p['border']}' stroke-width='2.2' />"
        )

    svg_nos: list[str] = []
    for nid, (_, _, no, fb) in posicoes.items():
        cx, cy = _coord(nid)
        linha1, linha2 = _formatar_rotulo_chave_avl(no.chave)
        alt_no = _alt(no)

        if abs(fb) >= 2:
            cor_borda = p["red"]
            cor_fill = p["red_bg"]
            cor_badge = p["red"]
        elif fb == 0:
            cor_borda = p["emerald"]
            cor_fill = p["surface"]
            cor_badge = p["emerald"]
        else:
            cor_borda = p["blue"]
            cor_fill = p["surface"]
            cor_badge = p["blue"]

        w_box = 104.0 if linha2 else 82.0
        h_box = 54.0 if linha2 else 46.0
        rx = cx - w_box / 2.0
        ry = cy - h_box / 2.0

        textos_no = (
            f"<text x='{cx:.1f}' y='{cy - 8:.1f}' text-anchor='middle' "
            f"fill='{p['text']}' font-size='12' font-weight='700' font-family='monospace'>"
            f"{escape(linha1)}</text>"
        )
        if linha2:
            textos_no += (
                f"<text x='{cx:.1f}' y='{cy + 6:.1f}' text-anchor='middle' "
                f"fill='{p['muted']}' font-size='10' font-family='sans-serif'>"
                f"{escape(linha2)}</text>"
            )
            y_meta = cy + 20.0
        else:
            y_meta = cy + 12.0

        textos_no += (
            f"<text x='{cx:.1f}' y='{y_meta:.1f}' text-anchor='middle' "
            f"fill='{cor_badge}' font-size='10' font-weight='700' font-family='monospace'>"
            f"h={alt_no} | FB={fb:+d}</text>"
        )

        svg_nos.append(
            f"<g>"
            f"<rect x='{rx:.1f}' y='{ry:.1f}' width='{w_box:.1f}' height='{h_box:.1f}' "
            f"rx='10' fill='{cor_fill}' stroke='{cor_borda}' stroke-width='2.2' />"
            f"{textos_no}</g>"
        )

    cabecalho = ""
    if titulo:
        cabecalho = (
            f"<div style='font-size:12px;font-weight:700;color:{p['muted']};"
            f"margin-bottom:8px;font-family:sans-serif;'>{escape(titulo)}</div>"
        )

    return (
        f"<div style='background:{p['surface']};border:1px solid {p['border']};"
        f"border-radius:12px;padding:12px;overflow-x:auto;'>"
        f"{cabecalho}"
        f"<svg viewBox='0 0 {largura_svg:.0f} {altura_svg:.0f}' "
        f"style='width:100%;max-height:360px;display:block;'>"
        + "".join(svg_linhas)
        + "".join(svg_nos)
        + "</svg></div>"
    )


def renderizar_raio_x_estado_html(
    chave_sem: str,
    chave_com: str,
    acoes_sem: Sequence[str],
    acoes_com: Sequence[str],
    exclusivas: Sequence[str],
    modo_escuro: bool,
) -> str:
    """Card comparativo lado a lado para o enigma 'O estado que parece igual' (Fase 4)."""
    p = obter_paleta(modo_escuro)
    exclusivas_txt = ", ".join(exclusivas) if exclusivas else "nenhuma"
    return f"""
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));
                gap:12px;font-family:sans-serif;">
      <div style="background:{p['surface']};border:2px solid {p['red']};
                  border-radius:12px;padding:14px;">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
          <span style="font-weight:700;color:{p['text']};">Vértice F (sem pista)</span>
          <span style="font-size:10px;font-weight:700;padding:2px 8px;border-radius:999px;
                       background:{p['red_bg']};color:{p['red']};">F→H BLOQUEADA</span>
        </div>
        <div style="font-size:11px;color:{p['muted']};margin-bottom:4px;">Chave canônica na AVL:</div>
        <div style="font-family:monospace;font-size:12px;padding:6px 8px;border-radius:6px;
                    background:{p['surface_alt']};color:{p['text']};margin-bottom:8px;word-break:break-all;">
          {escape(chave_sem)}
        </div>
        <div style="font-size:12px;color:{p['muted']};">
          Ações permitidas: <strong style="color:{p['text']};">{escape(', '.join(acoes_sem))}</strong>
        </div>
      </div>

      <div style="background:{p['surface']};border:2px solid {p['emerald']};
                  border-radius:12px;padding:14px;">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
          <span style="font-weight:700;color:{p['text']};">Vértice F (com pista_autenticacao)</span>
          <span style="font-size:10px;font-weight:700;padding:2px 8px;border-radius:999px;
                       background:{p['emerald_bg']};color:{p['emerald']};">F→H LIBERADA</span>
        </div>
        <div style="font-size:11px;color:{p['muted']};margin-bottom:4px;">Chave canônica na AVL:</div>
        <div style="font-family:monospace;font-size:12px;padding:6px 8px;border-radius:6px;
                    background:{p['surface_alt']};color:{p['text']};margin-bottom:8px;word-break:break-all;">
          {escape(chave_com)}
        </div>
        <div style="font-size:12px;color:{p['muted']};">
          Ações permitidas: <strong style="color:{p['text']};">{escape(', '.join(acoes_com))}</strong>
          <br/>Ação exclusiva desbloqueada:
          <strong style="color:{p['emerald']};">{escape(exclusivas_txt)}</strong>
        </div>
      </div>
    </div>
    """


# ---------------------------------------------------------------------------
# Fases 1 e 5: Gráficos Comparativos Interativos (ECharts)
# ---------------------------------------------------------------------------


def construir_graficos_ordenacao_echarts(
    historico: Sequence[dict[str, Any]],
    modo_escuro: bool,
) -> tuple[dict[str, Any], dict[str, Any]] | None:
    """Monta 2 gráficos ECharts (Comparações/Movimentações e Tempo ms) para os últimos runs."""
    if not historico:
        return None
    p = obter_paleta(modo_escuro)

    # Pega a execução mais recente de cada algoritmo na lista sem usar sorted()
    por_alg: dict[str, dict[str, Any]] = {}
    ordem_algs: list[str] = []
    for item in historico:
        nome = str(item["algoritmo_nome"])
        if nome not in por_alg:
            ordem_algs.append(nome)
        por_alg[nome] = item

    nomes = ordem_algs
    comparacoes = [int(por_alg[n]["comparacoes"]) for n in nomes]
    movimentacoes = [int(por_alg[n]["movimentacoes"]) for n in nomes]
    tempos = [round(float(por_alg[n]["tempo_ms"]), 4) for n in nomes]

    opt_ops: dict[str, Any] = {
        "backgroundColor": "transparent",
        "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
        "legend": {"top": 4, "textStyle": {"color": p["text"]}},
        "grid": {"left": "4%", "right": "4%", "bottom": "8%", "top": "18%", "containLabel": True},
        "xAxis": {
            "type": "category",
            "data": nomes,
            "axisLabel": {"color": p["text"]},
        },
        "yAxis": {
            "type": "value",
            "axisLabel": {"color": p["muted"]},
            "splitLine": {"lineStyle": {"color": p["border"], "opacity": 0.4}},
        },
        "series": [
            {
                "name": "Comparações",
                "type": "bar",
                "data": comparacoes,
                "itemStyle": {"color": p["blue"], "borderRadius": [6, 6, 0, 0]},
            },
            {
                "name": "Movimentações",
                "type": "bar",
                "data": movimentacoes,
                "itemStyle": {"color": p["amber"], "borderRadius": [6, 6, 0, 0]},
            },
        ],
    }

    opt_tempo: dict[str, Any] = {
        "backgroundColor": "transparent",
        "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
        "grid": {"left": "4%", "right": "4%", "bottom": "8%", "top": "16%", "containLabel": True},
        "xAxis": {
            "type": "category",
            "data": nomes,
            "axisLabel": {"color": p["text"]},
        },
        "yAxis": {
            "type": "value",
            "name": "ms",
            "nameTextStyle": {"color": p["muted"]},
            "axisLabel": {"color": p["muted"]},
            "splitLine": {"lineStyle": {"color": p["border"], "opacity": 0.4}},
        },
        "series": [
            {
                "name": "Tempo (ms)",
                "type": "bar",
                "barMaxWidth": 56,
                "data": tempos,
                "itemStyle": {"color": p["emerald"], "borderRadius": [6, 6, 0, 0]},
            }
        ],
    }

    return opt_ops, opt_tempo


def construir_graficos_busca_echarts(
    itens_relatorio: Sequence[Any],
    modo_escuro: bool,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Monta gráficos ECharts comparando BFS vs DFS nos Cenários Padrão e Expandido."""
    p = obter_paleta(modo_escuro)

    rotulos: list[str] = []
    estados: list[int] = []
    passos: list[int] = []
    energia: list[int] = []
    rotacoes: list[int] = []

    for item in itens_relatorio:
        cenario_curto = "Padrão (8v)" if "padrao" in str(item.cenario_id) else "Expandido (14v)"
        alg_curto = "BFS" if "bfs" in str(item.algoritmo).lower() else "DFS"
        rotulos.append(f"{cenario_curto}\n{alg_curto}")
        estados.append(int(item.estados_explorados))
        passos.append(int(item.passos))
        energia.append(int(item.custo_energia))
        rotacoes.append(int(item.avl_total_rotacoes))

    opt_exploracao: dict[str, Any] = {
        "backgroundColor": "transparent",
        "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
        "legend": {"top": 4, "textStyle": {"color": p["text"]}},
        "grid": {"left": "4%", "right": "4%", "bottom": "10%", "top": "18%", "containLabel": True},
        "xAxis": {
            "type": "category",
            "data": rotulos,
            "axisLabel": {"color": p["text"], "fontSize": 11},
        },
        "yAxis": {
            "type": "value",
            "axisLabel": {"color": p["muted"]},
            "splitLine": {"lineStyle": {"color": p["border"], "opacity": 0.4}},
        },
        "series": [
            {
                "name": "Estados Explorados",
                "type": "bar",
                "data": estados,
                "itemStyle": {"color": p["blue"], "borderRadius": [6, 6, 0, 0]},
            },
            {
                "name": "Rotações AVL",
                "type": "bar",
                "data": rotacoes,
                "itemStyle": {"color": p["violet"], "borderRadius": [6, 6, 0, 0]},
            },
        ],
    }

    opt_eficiencia: dict[str, Any] = {
        "backgroundColor": "transparent",
        "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
        "legend": {"top": 4, "textStyle": {"color": p["text"]}},
        "grid": {"left": "4%", "right": "4%", "bottom": "10%", "top": "18%", "containLabel": True},
        "xAxis": {
            "type": "category",
            "data": rotulos,
            "axisLabel": {"color": p["text"], "fontSize": 11},
        },
        "yAxis": {
            "type": "value",
            "axisLabel": {"color": p["muted"]},
            "splitLine": {"lineStyle": {"color": p["border"], "opacity": 0.4}},
        },
        "series": [
            {
                "name": "Passos no Caminho",
                "type": "bar",
                "data": passos,
                "itemStyle": {"color": p["emerald"], "borderRadius": [6, 6, 0, 0]},
            },
            {
                "name": "Custo de Energia",
                "type": "bar",
                "data": energia,
                "itemStyle": {"color": p["amber"], "borderRadius": [6, 6, 0, 0]},
            },
        ],
    }

    return opt_exploracao, opt_eficiencia
