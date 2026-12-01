"""Testes de Integração da Sprint 5: Fase 1, Fase 5 (Auditoria Final), Benchmarks e Conformidade."""

from __future__ import annotations

import ast
from pathlib import Path
from typing import Any

import pytest

from src.game.benchmarks import executar_todos_benchmarks
from src.game.fase1 import Fase1ArquivoEmbaralhado
from src.game.fase2 import SEQUENCIA_ALVO_PADRAO
from src.game.fase3 import PISTA_AUTENTICACAO, PISTA_SEQUENCIA, Fase3MapaSecoes
from src.game.fase5 import (
    CENARIO_EXPANDIDO_ID,
    CENARIO_PADRAO_ID,
    CRITERIOS_RELATORIO_FASE5,
    PISTA_SELO_COFRE,
    Fase5AuditoriaFinal,
    GerenciadorSessaoJogo,
    obter_cenarios_fase5,
)


def _verificar_ordem_manual(itens: Any, key_fn: Any) -> bool:
    """Verifica manualmente se `itens` está ordenado para `key_fn` sem usar `sorted()`."""
    for i in range(len(itens) - 1):
        if key_fn(itens[i]) > key_fn(itens[i + 1]):
            return False
    return True


# ---------------------------------------------------------------------------
# Testes do Controlador da Fase 1
# ---------------------------------------------------------------------------


def test_fase1_controlador_reprodutibilidade_ordenacao_e_erros() -> None:
    f1_a = Fase1ArquivoEmbaralhado(quantidade=20, seed=2042)
    f1_b = Fase1ArquivoEmbaralhado(quantidade=20, seed=2042)
    assert f1_a.lote_original == f1_b.lote_original
    assert f1_a.esta_concluida() is False

    # Algoritmo e critério inválidos retornam feedback sem corromper o estado
    ok, msg, res = f1_a.ordenar(algoritmo="algoritmo_inexistente", criterio="composta")
    assert ok is False
    assert res is None
    assert "inválido" in msg.lower()
    assert f1_a.esta_concluida() is False

    ok, msg, res = f1_a.ordenar(algoritmo="merge_sort", criterio="criterio_inexistente")
    assert ok is False
    assert res is None
    assert "inválido" in msg.lower()

    # Comparativo Bubble x Merge x Quick sobre o mesmo lote
    ok, msg, resultados = f1_a.comparar_todos_algoritmos(criterio="composta")
    assert ok is True
    assert len(resultados) == 3
    assert resultados[0].dados_ordenados == resultados[1].dados_ordenados
    assert resultados[1].dados_ordenados == resultados[2].dados_ordenados
    assert f1_a.esta_concluida() is True

    # Reinício limpa conclusão e histórico
    ok_r, _ = f1_a.reiniciar()
    assert ok_r is True
    assert f1_a.esta_concluida() is False
    assert f1_a.lote_ordenado == []


# ---------------------------------------------------------------------------
# Testes dos Dois Cenários da Fase 5 e Regras de Bloqueio
# ---------------------------------------------------------------------------


def test_fase5_dois_cenarios_topologia_e_bloqueios() -> None:
    cenarios = obter_cenarios_fase5()
    assert set(cenarios.keys()) == {CENARIO_PADRAO_ID, CENARIO_EXPANDIDO_ID}

    padrao = cenarios[CENARIO_PADRAO_ID]
    expandido = cenarios[CENARIO_EXPANDIDO_ID]

    assert padrao.total_vertices == 8
    assert expandido.total_vertices >= 12
    assert expandido.total_vertices > padrao.total_vertices
    assert expandido.total_arestas > padrao.total_arestas

    # No Cenário Padrão, atalho A -> F -> H deve estar bloqueado sem pista_autenticacao
    fase_p = Fase3MapaSecoes(
        grafo=padrao.grafo,
        origem=padrao.origem,
        destino=padrao.destino,
        energia_inicial=padrao.energia_inicial,
    )
    assert fase_p.mover_manual("F")[0] is True
    ok_h, msg_h = fase_p.mover_manual("H")
    assert ok_h is False
    assert "bloquead" in msg_h.lower()

    # No Cenário Expandido, atalho A -> F -> H e entrada em K/N sem pistas devem bloquear
    fase_e = Fase3MapaSecoes(
        grafo=expandido.grafo,
        origem=expandido.origem,
        destino=expandido.destino,
        energia_inicial=expandido.energia_inicial,
    )
    assert fase_e.mover_manual("F")[0] is True
    ok_h2, msg_h2 = fase_e.mover_manual("H")
    assert ok_h2 is False
    assert "bloquead" in msg_h2.lower()

    # Mesmo indo a D e coletando pista_autenticacao para abrir H, entrar em N exige pista_selo_cofre
    assert fase_e.mover_manual("D")[0] is True
    assert fase_e.estado_atual.possui_pista(PISTA_AUTENTICACAO)
    assert fase_e.mover_manual("F")[0] is True
    assert fase_e.mover_manual("H")[0] is True
    ok_n, msg_n = fase_e.mover_manual("N")
    assert ok_n is False
    assert PISTA_SELO_COFRE in msg_n


# ---------------------------------------------------------------------------
# Testes de Integração: Modo Manual vs. Solver (BFS e DFS) com Mesmas Regras
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("id_cenario", [CENARIO_PADRAO_ID, CENARIO_EXPANDIDO_ID])
def test_integracao_modo_manual_vs_solver_bfs_e_dfs(id_cenario: str) -> None:
    """Joga a fase manualmente e resolve a mesma fase com BFS e DFS, validando consistência total."""
    fase5 = Fase5AuditoriaFinal()

    # 1. Execução manual válida + verificação de jogada inválida sem corrupção
    fase_manual = fase5.criar_fase_mapa(id_cenario)
    estado_antes_invalida = fase_manual.estado_atual
    ok_inv, msg_inv = fase_manual.mover_manual("Z_INEXISTENTE")
    assert ok_inv is False
    assert "não existe" in msg_inv.lower()
    assert fase_manual.estado_atual == estado_antes_invalida

    if id_cenario == CENARIO_PADRAO_ID:
        rota_manual = ["F", "D", "F", "H"]
    else:
        # Coleta pista_sequencia em E -> vai a G -> coleta pista_selo_cofre em K ->
        # volta via G -> E -> F -> coleta pista_autenticacao em D -> F -> H -> N
        rota_manual = ["C", "E", "G", "K", "G", "E", "F", "D", "F", "H", "N"]

    for proximo in rota_manual:
        ok, msg = fase_manual.mover_manual(proximo)
        assert ok is True, f"Passo manual '{proximo}' falhou no cenário '{id_cenario}': {msg}"

    assert fase_manual.esta_concluida() is True
    estado_final_manual = fase_manual.estado_atual

    # 2. Execução dos solvers reais (BFS e DFS Recursiva com AVL)
    item_bfs, res_bfs, ctrl_bfs = fase5.executar_solver_cenario(id_cenario, "bfs")
    item_dfs, res_dfs, ctrl_dfs = fase5.executar_solver_cenario(id_cenario, "dfs_recursiva")

    assert item_bfs.encontrou is True
    assert item_dfs.encontrou is True
    assert item_bfs.validado_modo_manual is True
    assert item_dfs.validado_modo_manual is True
    assert item_bfs.avl_valida is True
    assert item_dfs.avl_valida is True
    assert ctrl_bfs.arvore.validar_invariantes() is True
    assert ctrl_dfs.arvore.validar_invariantes() is True

    # BFS garante menor ou igual número de transições em relação ao modo manual e à DFS
    assert item_bfs.passos <= item_dfs.passos
    assert item_bfs.passos <= len(rota_manual)

    # 3. Reproduz cada passo de BFS e DFS no modo manual e valida equivalência exata de Estado
    for res_solver in (res_bfs, res_dfs):
        validador = fase5.criar_fase_mapa(id_cenario)
        for passo in res_solver.caminho_vertices[1:]:
            ok, msg = validador.mover_manual(passo)
            assert ok is True, f"Passo do solver '{passo}' recusado no modo manual: {msg}"
        assert validador.esta_concluida() is True
        assert validador.estado_atual == res_solver.caminho[-1]
        assert validador.estado_atual.posicao_atual == estado_final_manual.posicao_atual

    # No cenário expandido, tanto manual quanto solvers precisam ter obtido pista_selo_cofre
    if id_cenario == CENARIO_EXPANDIDO_ID:
        assert PISTA_SELO_COFRE in item_bfs.pistas_coletadas_finais
        assert PISTA_SEQUENCIA in item_bfs.pistas_coletadas_finais
        assert PISTA_AUTENTICACAO in item_bfs.pistas_coletadas_finais
        assert PISTA_SELO_COFRE in item_dfs.pistas_coletadas_finais


# ---------------------------------------------------------------------------
# Testes da Auditoria Final Integrada e Ordenação Própria do Relatório (9.3)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("algoritmo_relatorio", ["merge_sort", "quick_sort"])
@pytest.mark.parametrize("criterio_relatorio", ["custo_energia", "estados_explorados", "passos"])
def test_fase5_auditoria_completa_e_ordenacao_propria_relatorio(
    algoritmo_relatorio: str,
    criterio_relatorio: str,
) -> None:
    fase5 = Fase5AuditoriaFinal()
    rel = fase5.executar_auditoria_completa(
        seed=2042,
        quantidade_registros=30,
        algoritmo_ordenacao_lote="quick_sort",
        algoritmo_ordenacao_relatorio=algoritmo_relatorio,
        criterio_ordenacao_relatorio=criterio_relatorio,
    )

    assert rel.consistencia_aprovada is True
    assert fase5.esta_concluida() is True
    assert rel.etapa1_lote_ordenado is True
    assert rel.etapa2_concluida is True
    assert rel.trilha_validada == SEQUENCIA_ALVO_PADRAO
    assert rel.etapa4_cofre_aprovado is True

    # Verifica presença dos 2 cenários e dos 2 algoritmos (4 execuções no relatório)
    assert set(rel.resultados_cenarios.keys()) == {CENARIO_PADRAO_ID, CENARIO_EXPANDIDO_ID}
    for cid in (CENARIO_PADRAO_ID, CENARIO_EXPANDIDO_ID):
        assert set(rel.resultados_cenarios[cid].keys()) == {"bfs", "dfs_recursiva"}
    assert len(rel.relatorio_ordenado) == 4

    # Valida que a ordenação do relatório usou o algoritmo próprio solicitado
    assert rel.algoritmo_ordenacao_relatorio == algoritmo_relatorio
    assert rel.metricas_ordenacao_relatorio["algoritmo"] == algoritmo_relatorio
    assert rel.metricas_ordenacao_relatorio["comparacoes"] > 0
    assert rel.metricas_ordenacao_relatorio["movimentacoes"] > 0
    assert rel.metricas_ordenacao_relatorio["tempo_ms"] >= 0.0

    _, fn_chave = CRITERIOS_RELATORIO_FASE5[criterio_relatorio]
    assert _verificar_ordem_manual(rel.relatorio_ordenado, fn_chave) is True

    # Valida campos estruturados obrigatórios do relatório de consistência
    assert len(rel.caminho_encontrado) >= 4
    assert rel.custo_energia_consumida > 0
    assert rel.estados_explorados > 0
    assert rel.tamanho_max_estrutura > 0
    assert rel.avl_altura > 0
    assert rel.avl_rotacoes >= 0
    assert rel.tempo_ms >= 0.0

    dados = rel.to_dict()
    assert dados["consistencia_aprovada"] is True
    assert dados["trilha_validada"] == list(SEQUENCIA_ALVO_PADRAO)
    assert len(dados["relatorio_ordenado"]) == 4


def test_gerenciador_sessao_5_selos_e_reinicio_independente_rf02() -> None:
    """Valida conquista dos 5 Selos e reinício independente de fase sem resetar o jogo todo."""
    motor = GerenciadorSessaoJogo(seed_padrao=2042)
    assert motor.total_selos_conquistados() == 0

    # Conquista Selo 1
    assert motor.fase1.ordenar("merge_sort", "composta")[0] is True
    # Conquista Selo 2
    for acao in (
        motor.fase2.mover_fila_para_pilha,
        motor.fase2.mover_fila_para_lista,
        motor.fase2.mover_fila_para_pilha,
        motor.fase2.mover_fila_para_lista,
        motor.fase2.mover_pilha_para_fila,
        motor.fase2.mover_pilha_para_lista,
        motor.fase2.mover_fila_para_pilha,
        motor.fase2.mover_fila_para_lista,
    ):
        assert acao()[0] is True
    # Conquista Selo 3
    for passo in ("F", "D", "F", "H"):
        assert motor.fase3.mover_manual(passo)[0] is True
    # Conquista Selo 4
    assert motor.fase4.executar_prova_cofre().aprovado is True
    # Conquista Selo 5
    assert motor.fase5.executar_auditoria_completa(seed=2042, quantidade_registros=20).consistencia_aprovada is True

    assert motor.total_selos_conquistados() == 5

    # RF02: Reinicia apenas a Fase 2 sem perder os selos das Fases 1, 3, 4 e 5
    ok, _ = motor.reiniciar_fase("fase2")
    assert ok is True
    assert motor.fase2.esta_concluida() is False
    assert motor.total_selos_conquistados() == 4
    assert motor.fase1.esta_concluida() is True
    assert motor.fase3.esta_concluida() is True
    assert motor.fase4.esta_concluida() is True
    assert motor.fase5.esta_concluida() is True

    # Reset completo limpa tudo
    ok_all, _ = motor.reiniciar_jogo_completo()
    assert ok_all is True
    assert motor.total_selos_conquistados() == 0


# ---------------------------------------------------------------------------
# Teste do Script de Benchmarks e Conformidade AST da Sprint 5
# ---------------------------------------------------------------------------


def test_benchmarks_gera_graficos_resumo_e_evidencia_avl(tmp_path: Path) -> None:
    saida = executar_todos_benchmarks(
        diretorio_saida=tmp_path,
        tamanhos_ordenacao=(10, 25),
        seed=2042,
    )

    arq_ord = Path(saida["arquivos_gerados"]["grafico_ordenacao"])
    arq_busca = Path(saida["arquivos_gerados"]["grafico_busca"])
    arq_md = Path(saida["arquivos_gerados"]["resumo_markdown"])
    arq_avl = Path(saida["arquivos_gerados"]["evidencia_avl"])

    for arq in (arq_ord, arq_busca, arq_md, arq_avl):
        assert arq.exists(), f"Arquivo esperado não foi gerado: {arq}"
        assert arq.stat().st_size > 0

    conteudo_avl = arq_avl.read_text(encoding="utf-8")
    for marcador in ("CASO LL", "CASO RR", "CASO LR", "CASO RL", "EXISTENTE", "INEXISTENTE"):
        assert marcador in conteudo_avl

    conteudo_md = arq_md.read_text(encoding="utf-8")
    assert "Bubble Sort" in conteudo_md
    assert "Merge Sort" in conteudo_md
    assert "Quick Sort" in conteudo_md
    assert "Cenário Padrão" in conteudo_md
    assert "Cenário Expandido" in conteudo_md


def test_conformidade_sprint5_ast_ordenacao_propria_e_arquivos_novos() -> None:
    """Garante via AST que fase5 usa merge_sort/quick_sort próprios e app.py/benchmarks.py são limpos."""
    raiz_src = Path(__file__).resolve().parent.parent / "src"
    fase5_path = raiz_src / "game" / "fase5.py"
    app_path = raiz_src / "ui" / "app.py"
    bench_path = raiz_src / "game" / "benchmarks.py"

    for caminho in (fase5_path, app_path, bench_path):
        assert caminho.exists(), f"Arquivo obrigatório ausente: {caminho}"
        arvore = ast.parse(caminho.read_text(encoding="utf-8"), filename=str(caminho))
        for no in ast.walk(arvore):
            if isinstance(no, ast.Call):
                if isinstance(no.func, ast.Name) and no.func.id == "sorted":
                    pytest.fail(f"Uso proibido de sorted() em {caminho}")
                if isinstance(no.func, ast.Attribute) and no.func.attr == "sort":
                    pytest.fail(f"Uso proibido de .sort() em {caminho}")

    fase5_ast = ast.parse(fase5_path.read_text(encoding="utf-8"), filename=str(fase5_path))
    nomes_importados_ord: set[str] = set()
    for no in ast.walk(fase5_ast):
        if isinstance(no, ast.ImportFrom) and no.module == "src.algorithms.ordenacao":
            for alias in no.names:
                nomes_importados_ord.add(alias.name)

    assert "merge_sort" in nomes_importados_ord
    assert "quick_sort" in nomes_importados_ord
