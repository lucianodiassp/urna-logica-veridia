"""Guia narrativo e Avatar A.R.I.A. em janela popup com efeito máquina de escrever — Verídia (2042).

Responsabilidade estrita de apresentação (`src/ui/`):
- Carregar 100% localmente as expressões da assistente forense fictícia A.R.I.A.
  (`briefing`, `alerta`, `comemorando`) com cache em memória e fallback SVG.
- Montar a transmissão modal da A.R.I.A. (história inicial, objetivo de cada fase,
  orientação em caso de bloqueio e comemoração de conquista de cada Selo) com efeito
  dinâmico de digitação em tempo real (client-side, sem travar o fechamento).
- Manter conformidade total com RULES.md (100% offline, fictício e neutro).
"""

from __future__ import annotations

import base64
from dataclasses import dataclass
from functools import lru_cache
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from typing import Literal

ExpressaoARIA = Literal["briefing", "alerta", "comemorando"]

_DIR_ASSETS = Path(__file__).resolve().parent / "assets"

_ARQUIVOS_EXPRESSAO: dict[ExpressaoARIA, str] = {
    "briefing": "aria_briefing.jpg",
    "alerta": "aria_alerta.jpg",
    "comemorando": "aria_comemorando.jpg",
}

PROXIMA_FASE: dict[str, tuple[str, str]] = {
    "fase1": ("fase2", "Fase 2 · Triagem"),
    "fase2": ("fase3", "Fase 3 · Mapa"),
    "fase3": ("fase4", "Fase 4 · Cofre AVL"),
    "fase4": ("fase5", "Fase 5 · Auditoria"),
}


@dataclass(frozen=True)
class TransmissaoARIA:
    """Payload imutável de uma transmissão popup da assistente A.R.I.A."""

    evento_id: str
    expressao: ExpressaoARIA
    titulo_modal: str
    titulo_fala: str
    badge: str
    fala_html: str
    rodape: str = ""
    codigo_fase: str | None = None
    eh_intro: bool = False
    eh_conquista: bool = False


HISTORIA_INICIAL_ARIA: dict[str, str] = {
    "titulo": "Bem-vindo ao Terminal Forense de Verídia (2042)",
    "badge": "TRANSMISSÃO INICIAL",
    "fala": (
        "Olá, Auditor! Eu sou <strong>A.R.I.A.</strong> — Assistente de Rastreamento e Integridade "
        "de Auditoria. Na madrugada de hoje, uma falha de sincronização embaralhou os lotes "
        "fictícios da eleição comunitária de <strong>Verídia (2042)</strong> e ativou travas de "
        "segurança entre as seções. Sua missão é conquistar os <strong>5 Selos de Auditoria</strong> "
        "usando exclusivamente nossas estruturas de dados e algoritmos próprios — da ordenação dos "
        "registros até a abertura do Cofre de Verificação. Estarei com você em cada etapa!"
    ),
    "rodape": "Feche esta janela a qualquer momento (X, Esc ou clique fora) para seguir jogando.",
}

ROTEIRO_FASES_ARIA: dict[str, dict[str, str]] = {
    "fase1": {
        "briefing_titulo": "Objetivo da Fase 1 — Restaurar o Arquivo Embaralhado",
        "briefing_fala": (
            "Os registros fictícios chegaram fora de ordem no terminal. Gere um lote determinístico "
            "e ordene-o com <strong>Bubble Sort</strong>, <strong>Merge Sort</strong> ou "
            "<strong>Quick Sort</strong> próprios — de preferência comparando os três na chave composta "
            "(<code>zona → seção → timestamp</code>) — para conquistar o <strong>Selo 1</strong>!"
        ),
        "alerta_titulo": "Atenção nos parâmetros do lote",
        "alerta_fala": (
            "Algo impediu a operação neste lote. Verifique a <code>seed</code> e a quantidade de "
            "registros configurados e execute a ordenação novamente."
        ),
        "comemorando_titulo": "Selo 1 Conquistado! Arquivo Restaurado",
        "comemorando_fala": (
            "Parabéns, Auditor! Você restaurou a integridade dos registros fictícios e comprovou "
            "na telemetria a diferença entre O(n²) e O(n log n). Nossa próxima parada é a "
            "<strong>Fase 2 · Triagem</strong>, onde vamos selar a trilha de custódia!"
        ),
    },
    "fase2": {
        "briefing_titulo": "Objetivo da Fase 2 — Selar a Trilha de Custódia",
        "briefing_fala": (
            "As evidências <code>E1</code> a <code>E6</code> entraram fora da ordem oficial. "
            "Combine nossa <strong>Fila (FIFO)</strong>, <strong>Pilha temporária (LIFO)</strong> "
            "e <strong>Lista Ligada</strong> para montar exatamente a sequência "
            "<code>E2 → E4 → E1 → E6</code> e conquistar o <strong>Selo 2</strong>!"
        ),
        "alerta_titulo": "Operação bloqueada pela regra de custódia",
        "alerta_fala": (
            "Nenhum dado foi corrompido! Lembre-se: só sai quem está na <strong>FRENTE</strong> "
            "da Fila ou no <strong>TOPO</strong> da Pilha, e a Lista Ligada só aceita a peça marcada "
            "como <strong>PRÓXIMA</strong>. Estacione peças na Pilha ou use <strong>Desfazer</strong>."
        ),
        "comemorando_titulo": "Selo 2 Conquistado! Trilha de Custódia Validada",
        "comemorando_fala": (
            "Excelente manobra, Auditor! A sequência <code>E2 → E4 → E1 → E6</code> foi encadeada "
            "com perfeição na Lista Ligada. Vamos avançar para a <strong>Fase 3 · Mapa</strong> "
            "para atravessar as seções bloqueadas de Verídia!"
        ),
    },
    "fase3": {
        "briefing_titulo": "Objetivo da Fase 3 — Alcançar o Centro de Validação (H)",
        "briefing_fala": (
            "O atalho <code>F → H</code> está trancado! Clique nas estações vizinhas (ou nos botões "
            "ao lado) gerenciando sua <strong>Energia</strong> para coletar "
            "<code>pista_autenticacao</code> em <strong>D</strong>, destravar a porta e chegar em "
            "<strong>H</strong> para conquistar o <strong>Selo 3</strong>. Depois, assista à "
            "exploração animada da <strong>BFS</strong> e da <strong>DFS</strong>!"
        ),
        "alerta_titulo": "Deslocamento interceptado no mapa",
        "alerta_fala": (
            "Essa conexão está bloqueada, fora de alcance direto ou sem energia suficiente. "
            "Visite as estações em <strong>âmbar</strong> para coletar pistas pendentes e "
            "escolha uma estação vizinha conectada à sua posição atual."
        ),
        "comemorando_titulo": "Selo 3 Conquistado! Centro de Validação Alcançado",
        "comemorando_fala": (
            "Rota impecável, Auditor! Você coletou a pista necessária, liberou a passagem e chegou "
            "em <strong>H</strong> com segurança. Aproveite para assistir à animação da "
            "<strong>BFS × DFS</strong> e siga para a <strong>Fase 4 · Cofre AVL</strong>!"
        ),
    },
    "fase4": {
        "briefing_titulo": "Objetivo da Fase 4 — Resolver 'O estado que parece igual'",
        "briefing_fala": (
            "Estar no vértice <code>F</code> sem pista não é o mesmo que estar em <code>F</code> "
            "com pista! Execute os 3 passos numerados (ou clique em <strong>Prova completa</strong>) "
            "para comprovar na nossa <strong>Árvore AVL própria</strong> que as chaves são distintas, "
            "duplicados são barrados e a árvore se auto-balanceia — conquistando o <strong>Selo 4</strong>!"
        ),
        "alerta_titulo": "Verifique os marcos da Árvore AVL",
        "alerta_fala": (
            "Um estado repetido foi barrado ou o registro ainda não completou todos os marcos. "
            "Acompanhe o checklist (<code>F sem pista</code>, <code>F com pista</code> e "
            "<code>duplicado barrado</code>) para selar o Cofre AVL."
        ),
        "comemorando_titulo": "Selo 4 Conquistado! Cofre dos Estados Comprovado",
        "comemorando_fala": (
            "Demonstração brilhante, Auditor! Nossa Árvore AVL própria provou que o espaço de estados "
            "distingue contexto no mesmo vértice e mantém o balanceamento com rotações "
            "<code>LL / RR / LR / RL</code>. Só falta a <strong>Fase 5 · Auditoria Final</strong>!"
        ),
    },
    "fase5": {
        "briefing_titulo": "Objetivo da Fase 5 — Abrir o Cofre de Verificação Final",
        "briefing_fala": (
            "Chegamos ao ato final em Verídia (2042)! Configure os parâmetros e clique em "
            "<strong>Executar auditoria final completa</strong> para integrar todas as fases, "
            "comparar <strong>BFS × DFS</strong> nos Cenários Padrão (8v) e Expandido (14v), "
            "ordenar o dossiê com algoritmo próprio e conquistar o <strong>Selo 5</strong>!"
        ),
        "alerta_titulo": "Inconsistência detectada na auditoria",
        "alerta_fala": (
            "A verificação integrada sinalizou uma pendência antes de abrir o Cofre. "
            "Revise os parâmetros configurados e execute a auditoria novamente."
        ),
        "comemorando_titulo": "Selo 5 Conquistado! Cofre de Verificação Aberto!",
        "comemorando_fala": (
            "Parabéns, Auditor! A Auditoria Final foi aprovada com 100% de consistência entre "
            "modo manual, BFS, DFS, Árvore AVL e ordenação própria do dossiê oficial de Verídia (2042)!"
        ),
    },
}


def _svg_fallback_aria(expressao: ExpressaoARIA) -> str:
    """Fallback SVG vetorial 100% local caso o arquivo de imagem não esteja presente."""
    cor = {
        "briefing": "#00E5FF",
        "alerta": "#FFB300",
        "comemorando": "#00E676",
    }[expressao]
    if expressao == "comemorando":
        olhos = (
            f"<path d='M34 52 Q42 42 50 52' fill='none' stroke='{cor}' stroke-width='4.5' stroke-linecap='round'/>"
            f"<path d='M70 52 Q78 42 86 52' fill='none' stroke='{cor}' stroke-width='4.5' stroke-linecap='round'/>"
        )
    elif expressao == "alerta":
        olhos = (
            f"<ellipse cx='42' cy='52' rx='8' ry='5' fill='{cor}'/>"
            f"<ellipse cx='78' cy='52' rx='8' ry='5' fill='{cor}'/>"
            f"<line x1='32' y1='40' x2='52' y2='45' stroke='{cor}' stroke-width='3' stroke-linecap='round'/>"
            f"<line x1='88' y1='40' x2='68' y2='45' stroke='{cor}' stroke-width='3' stroke-linecap='round'/>"
        )
    else:
        olhos = (
            f"<ellipse cx='42' cy='52' rx='8' ry='6' fill='{cor}'/>"
            f"<ellipse cx='78' cy='52' rx='8' ry='6' fill='{cor}'/>"
        )
    svg = (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 120 120'>"
        "<rect width='120' height='120' rx='18' fill='#0B1020'/>"
        f"<circle cx='60' cy='58' r='38' fill='#131B31' stroke='{cor}' stroke-width='3'/>"
        "<rect x='26' y='34' width='68' height='46' rx='18' fill='#080D1A'/>"
        f"{olhos}"
        "</svg>"
    )
    codificado = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{codificado}"


@lru_cache(maxsize=8)
def obter_avatar_data_uri(expressao: ExpressaoARIA) -> str:
    """Retorna a imagem local da A.R.I.A. em data URI (base64), 100% offline e cacheada."""
    caminho = _DIR_ASSETS / _ARQUIVOS_EXPRESSAO[expressao]
    if caminho.exists():
        dados = base64.b64encode(caminho.read_bytes()).decode("ascii")
        return f"data:image/jpeg;base64,{dados}"
    return _svg_fallback_aria(expressao)


def criar_transmissao_intro() -> TransmissaoARIA:
    """Cria a transmissão modal de abertura com a história de Verídia (2042)."""
    return TransmissaoARIA(
        evento_id="intro",
        expressao="briefing",
        titulo_modal="A.R.I.A. · Transmissão Inicial (Verídia 2042)",
        titulo_fala=HISTORIA_INICIAL_ARIA["titulo"],
        badge=HISTORIA_INICIAL_ARIA["badge"],
        fala_html=HISTORIA_INICIAL_ARIA["fala"],
        rodape=HISTORIA_INICIAL_ARIA["rodape"],
        codigo_fase="fase1",
        eh_intro=True,
        eh_conquista=False,
    )


def criar_transmissao_fase(
    codigo_fase: str,
    *,
    concluida: bool,
    ultimo_sucesso: bool | None,
    total_selos: int = 0,
    forcar_briefing: bool = False,
) -> TransmissaoARIA:
    """Cria a transmissão modal da A.R.I.A. adequada ao estado da fase."""
    roteiro = ROTEIRO_FASES_ARIA[codigo_fase]
    rodape_padrao = "Feche esta janela a qualquer momento (X, Esc ou clique fora) para continuar no jogo."

    if concluida and not forcar_briefing:
        if total_selos >= 5:
            badge = "5/5 SELOS · CAMPANHA COMPLETA"
            fala = (
                roteiro["comemorando_fala"]
                + " <strong>Todos os 5 Selos de Auditoria de Verídia (2042) foram conquistados!</strong> "
                "Missão cumprida com excelência!"
            )
        else:
            badge = f"SELO CONQUISTADO ({total_selos}/5)"
            fala = roteiro["comemorando_fala"]
        return TransmissaoARIA(
            evento_id=f"conquista_{codigo_fase}",
            expressao="comemorando",
            titulo_modal="A.R.I.A. · Conquista Desbloqueada!",
            titulo_fala=roteiro["comemorando_titulo"],
            badge=badge,
            fala_html=fala,
            rodape=rodape_padrao,
            codigo_fase=codigo_fase,
            eh_intro=False,
            eh_conquista=True,
        )

    if (ultimo_sucesso is False) and not forcar_briefing:
        return TransmissaoARIA(
            evento_id=f"alerta_{codigo_fase}",
            expressao="alerta",
            titulo_modal="A.R.I.A. · Orientação Tática",
            titulo_fala=roteiro["alerta_titulo"],
            badge="ALERTA TÁTICO",
            fala_html=roteiro["alerta_fala"],
            rodape=rodape_padrao,
            codigo_fase=codigo_fase,
            eh_intro=False,
            eh_conquista=False,
        )

    return TransmissaoARIA(
        evento_id=f"briefing_{codigo_fase}",
        expressao="briefing",
        titulo_modal="A.R.I.A. · Briefing da Missão",
        titulo_fala=roteiro["briefing_titulo"],
        badge="OBJETIVO DA FASE",
        fala_html=roteiro["briefing_fala"],
        rodape=rodape_padrao,
        codigo_fase=codigo_fase,
        eh_intro=False,
        eh_conquista=False,
    )


class _TokenizadorTypewriterHTML(HTMLParser):
    """Divide texto HTML simples em spans sequenciais com animation-delay CSS (zero JS)."""

    def __init__(self, passo_s: float = 0.022, chars_por_bloco: int = 2) -> None:
        super().__init__(convert_charrefs=False)
        self._passo_s = passo_s
        self._chars_por_bloco = max(1, chars_por_bloco)
        self._atraso = 0.05
        self._partes: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in ("strong", "code", "em", "br"):
            self._partes.append(f"<{tag}>")

    def handle_endtag(self, tag: str) -> None:
        if tag in ("strong", "code", "em"):
            self._partes.append(f"</{tag}>")

    def handle_data(self, data: str) -> None:
        idx = 0
        n = len(data)
        while idx < n:
            fim = min(n, idx + self._chars_por_bloco)
            # Evita juntar pontuação forte no meio de um bloco para pausar naturalmente
            trecho = data[idx:fim]
            self._partes.append(
                f"<span class='vrd-tw-seg' style='animation-delay:{self._atraso:.3f}s;'>"
                f"{escape(trecho)}</span>"
            )
            self._atraso += self._passo_s
            ultimo = trecho[-1]
            if ultimo in ".!?—":
                self._atraso += self._passo_s * 4.0
            elif ultimo in ",:;":
                self._atraso += self._passo_s * 2.0
            idx = fim

    def resultado(self) -> str:
        return "".join(self._partes)


def _formatar_fala_typewriter_css(fala_html: str, passo_s: float = 0.022) -> str:
    """Converte a fala HTML em sequência animada por CSS puro (compatível com DOMPurify)."""
    parser = _TokenizadorTypewriterHTML(passo_s=passo_s, chars_por_bloco=2)
    parser.feed(fala_html)
    parser.close()
    return parser.resultado()


def renderizar_popup_aria_typewriter_html(
    transmissao: TransmissaoARIA,
    *,
    uid: str,
    velocidade_ms: int = 22,
) -> str:
    """Monta HTML + CSS puro 100% local para o modal da A.R.I.A. com efeito de digitação."""
    _ = uid
    data_uri = obter_avatar_data_uri(transmissao.expressao)
    mapa_tema = {
        "briefing": ("vrd-aria-briefing", "vrd-badge-cyan", "var(--vrd-cyan)"),
        "alerta": ("vrd-aria-alerta", "vrd-badge-warn", "var(--vrd-warn)"),
        "comemorando": ("vrd-aria-comemorando", "vrd-badge-ok", "var(--vrd-ok)"),
    }
    classe_card, classe_badge, cor_cursor = mapa_tema[transmissao.expressao]
    fala_animada = _formatar_fala_typewriter_css(
        transmissao.fala_html,
        passo_s=max(0.010, float(velocidade_ms) / 1000.0),
    )

    rodape_html = (
        f"<div class='vrd-aria-rodape'>{escape(transmissao.rodape)}</div>"
        if transmissao.rodape
        else ""
    )

    return f"""
    <div class="vrd-aria-modal-card {classe_card}">
      <div class="vrd-aria-modal-top">
        <div class="vrd-aria-avatar-wrap">
          <img src="{data_uri}" alt="Avatar da assistente forense A.R.I.A. ({escape(transmissao.expressao)})"
               class="vrd-aria-avatar vrd-aria-avatar-lg" />
          <span class="vrd-aria-tag">A.R.I.A. · ONLINE</span>
        </div>
        <div class="vrd-aria-body">
          <div class="vrd-aria-head">
            <span class="vrd-aria-titulo">{escape(transmissao.titulo_fala)}</span>
            <span class="vrd-badge {classe_badge}">{escape(transmissao.badge)}</span>
          </div>
          <div class="vrd-aria-fala vrd-aria-fala-modal">
            {fala_animada}<span class="vrd-aria-cursor" style="color:{cor_cursor};">▌</span>
          </div>
          {rodape_html}
        </div>
      </div>
    </div>
    """
