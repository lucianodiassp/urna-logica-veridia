"""Testes unitários e de integração da camada de interface (`src/ui/`)."""

from __future__ import annotations

from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest

from src.game.fase2 import Fase2Triagem
from src.game.fase3 import PISTA_AUTENTICACAO, criar_mapa_veridia
from src.game.fase5 import CENARIO_EXPANDIDO_ID, obter_cenarios_fase5
from src.structures.avl import ArvoreAVL
from src.ui.app import POSICOES_MAPA_EXPANDIDO, POSICOES_MAPA_PADRAO
from src.ui.visualizacoes import (
    construir_arvore_desbalanceada_visual,
    construir_graficos_ordenacao_echarts,
    construir_opcao_mapa_veridia,
    obter_paleta,
    renderizar_arvore_avl_svg,
    renderizar_barra_energia_html,
    renderizar_raio_x_estado_html,
    renderizar_tabuleiro_fase2_html,
)

APP_PATH = str(Path(__file__).resolve().parent.parent / "src" / "ui" / "app.py")


# ---------------------------------------------------------------------------
# Testes dos helpers puros de visualização (Claro e Escuro + casos-limite)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("modo_escuro", [False, True])
def test_visualizacoes_tema_claro_e_escuro(modo_escuro: bool) -> None:
    paleta = obter_paleta(modo_escuro)
    assert paleta["bg"] != paleta["text"]

    # Tabuleiro Fase 2 (estado inicial + fila/pilha vazias)
    fase2 = Fase2Triagem()
    html_f2 = renderizar_tabuleiro_fase2_html(fase2.obter_estado(), modo_escuro=modo_escuro)
    assert "Fila de Entrada (FIFO)" in html_f2
    assert "Pilha Temporária (LIFO)" in html_f2
    assert "E2" in html_f2

    estado_vazio = {
        "sequencia_alvo": ["E2", "E4"],
        "lista_custodia": [],
        "fila_entrada": [],
        "pilha_temporaria": [],
        "proxima_esperada": "E2",
        "concluida": False,
    }
    html_vazio = renderizar_tabuleiro_fase2_html(estado_vazio, modo_escuro=modo_escuro)
    assert "Fila vazia" in html_vazio
    assert "Pilha vazia" in html_vazio

    # Barra de energia (estável, moderada, baixa, limite zero)
    for energia in (25, 10, 3, 0):
        html_en = renderizar_barra_energia_html(energia, 25, modo_escuro=modo_escuro)
        assert f"{energia} / 25" in html_en

    # Árvore AVL vazia, populada e snapshot desbalanceado (|FB|=2)
    svg_vazia = renderizar_arvore_avl_svg(None, modo_escuro=modo_escuro)
    assert "Árvore AVL vazia" in svg_vazia

    avl: ArvoreAVL[int, str] = ArvoreAVL()
    for chave in (30, 20, 10, 40, 50):
        avl.inserir(chave, f"v-{chave}")
    svg_avl = renderizar_arvore_avl_svg(avl.raiz, modo_escuro=modo_escuro, titulo="Teste AVL")
    assert "<svg" in svg_avl
    assert "Teste AVL" in svg_avl

    desbal = construir_arvore_desbalanceada_visual((30, 20, 10))
    svg_desbal = renderizar_arvore_avl_svg(desbal, modo_escuro=modo_escuro)
    assert "FB=+2" in svg_desbal

    # Raio-X do Estado
    html_rx = renderizar_raio_x_estado_html(
        chave_sem="F|pistas:-|portas:-",
        chave_com="F|pistas:pista_autenticacao|portas:-",
        acoes_sem=("F->A", "F->D"),
        acoes_com=("F->A", "F->D", "F->H"),
        exclusivas=("F->H",),
        modo_escuro=modo_escuro,
    )
    assert "F→H BLOQUEADA" in html_rx
    assert "F→H LIBERADA" in html_rx


def test_mapa_echarts_padrao_e_expandido_selecionavel() -> None:
    grafo_padrao = criar_mapa_veridia()
    opt_p, ordem_p = construir_opcao_mapa_veridia(
        grafo=grafo_padrao,
        posicoes=POSICOES_MAPA_PADRAO,
        modo_escuro=False,
        posicao_atual="F",
        caminho_destaque=["A", "F"],
        destino_final="H",
        pistas_coletadas=(PISTA_AUTENTICACAO,),
        selecionavel=True,
    )
    assert len(ordem_p) == 8
    assert opt_p["series"][0]["type"] == "graph"
    assert opt_p["series"][0]["selectedMode"] == "single"
    assert len(opt_p["series"][0]["data"]) == 8
    assert len(opt_p["series"][0]["links"]) >= 10

    cen_exp = obter_cenarios_fase5()[CENARIO_EXPANDIDO_ID]
    opt_e, ordem_e = construir_opcao_mapa_veridia(
        grafo=cen_exp.grafo,
        posicoes=POSICOES_MAPA_EXPANDIDO,
        modo_escuro=True,
        destino_final=cen_exp.destino,
    )
    assert len(ordem_e) == 14
    assert len(opt_e["series"][0]["data"]) == 14


def test_graficos_ordenacao_echarts_vazio_e_populado() -> None:
    assert construir_graficos_ordenacao_echarts([], modo_escuro=False) is None
    hist = [
        {"algoritmo_nome": "Bubble Sort", "comparacoes": 100, "movimentacoes": 50, "tempo_ms": 0.4},
        {"algoritmo_nome": "Merge Sort", "comparacoes": 40, "movimentacoes": 35, "tempo_ms": 0.2},
    ]
    res = construir_graficos_ordenacao_echarts(hist, modo_escuro=True)
    assert res is not None
    opt_ops, opt_tempo = res
    assert opt_ops["xAxis"]["data"] == ["Bubble Sort", "Merge Sort"]
    assert opt_tempo["series"][0]["data"] == [0.4, 0.2]


# ---------------------------------------------------------------------------
# Testes de integração da interface via Streamlit AppTest
# ---------------------------------------------------------------------------


def test_apptest_navegacao_completa_menu_e_fases() -> None:
    at = AppTest.from_file(APP_PATH, default_timeout=15).run()
    assert not at.exception
    assert at.sidebar.radio[0].value == "Instruções"

    # Inicia a campanha a partir da tela inicial de Instruções
    at.button(key="btn_iniciar_campanha_instrucoes").click().run()
    assert not at.exception
    assert at.sidebar.radio[0].value == "Jogar"

    # Fase 1: ordenação e comparativo
    at.button(key="reset_f1").click().run()
    assert not at.exception

    # Navega pelas 5 fases via session_state / segmented_control sem exceções
    for fase in ("fase2", "fase3", "fase4", "fase5"):
        at.session_state["seletor_fase_jogar"] = fase
        at.session_state["fase_ativa"] = fase
        at.run()
        assert not at.exception

    # Na Fase 5, executa a auditoria completa
    at.button(key="f5_btn_executar").click().run()
    assert not at.exception
    assert at.session_state["motor_veridia"].fase5.esta_concluida() is True

    # Volta para Fase 2 e testa movimentação + desfazer
    at.session_state["seletor_fase_jogar"] = "fase2"
    at.session_state["fase_ativa"] = "fase2"
    at.run()
    at.button(key="f2_fila_pilha").click().run()
    assert not at.exception
    assert at.session_state["motor_veridia"].fase2.obter_estado()["pilha_temporaria"] == ["E1"]
    at.button(key="f2_desfazer").click().run()
    assert not at.exception
    assert at.session_state["motor_veridia"].fase2.obter_estado()["pilha_temporaria"] == []

    # Na Fase 4, executa a prova completa e gera demonstração das 4 rotações
    at.session_state["seletor_fase_jogar"] = "fase4"
    at.session_state["fase_ativa"] = "fase4"
    at.run()
    at.button(key="f4_btn_prova").click().run()
    assert not at.exception
    assert at.session_state["motor_veridia"].fase4.esta_concluida() is True
    at.button(key="f4_btn_demo").click().run()
    assert not at.exception

    # Navega pelas demais telas do Menu Inicial (RF01)
    for tela in ("Resolver (Solver)", "Instruções", "Resultados/Métricas", "Sair"):
        at.sidebar.radio[0].set_value(tela).run()
        assert not at.exception
