"""Script executável de benchmarks reproduzíveis para o Relatório PDF (Verídia, 2042).

Executa experimentos determinísticos (seed fixa) e salva os resultados em
`docs/resultados/`:
1. `benchmark_ordenacao.png`: Comparativo de Bubble, Merge e Quick Sort (tempo em ms,
   comparações e movimentações) para conjuntos de 50, 200 e 500 registros.
2. `benchmark_busca_bfs_dfs.png`: Comparativo de BFS vs. DFS Recursiva nos dois
   cenários da Fase 5 (Cenário Padrão 8 vértices e Cenário Expandido 14 vértices).
3. `resumo_benchmarks.md`: Tabelas e análise quantitativa completa de ordenação,
   busca em espaço de estados (com AVL) e relatório ordenado da Fase 5.
4. `evidencia_avl.txt`: Evidência técnica da Árvore AVL (desenho ASCII antes e depois
   de cada uma das 4 rotações LL, RR, LR, RL + busca existente e inexistente).

Uso:
    python -m src.game.benchmarks
    python src/game/benchmarks.py
"""

from __future__ import annotations

from pathlib import Path
import sys
from typing import Any, Sequence

_RAIZ_PROJETO = Path(__file__).resolve().parents[2]
if str(_RAIZ_PROJETO) not in sys.path:
    sys.path.insert(0, str(_RAIZ_PROJETO))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.algorithms.ordenacao import bubble_sort, merge_sort, quick_sort
from src.game.fase4 import gerar_demonstracao_tecnica_avl
from src.game.fase5 import (
    CENARIO_EXPANDIDO_ID,
    CENARIO_PADRAO_ID,
    Fase5AuditoriaFinal,
    RelatorioAuditoriaFinal,
)
from src.game.gerador import gerar_registros

SEED_BENCHMARK_PADRAO = 2042
TAMANHOS_ORDENACAO_PADRAO: tuple[int, ...] = (50, 200, 500)
DIRETORIO_RESULTADOS_PADRAO = _RAIZ_PROJETO / "docs" / "resultados"


def executar_benchmark_ordenacao(
    tamanhos: Sequence[int] = TAMANHOS_ORDENACAO_PADRAO,
    seed: int = SEED_BENCHMARK_PADRAO,
) -> list[dict[str, Any]]:
    """Executa Bubble, Merge e Quick Sort para cada tamanho de lote com seed fixa."""
    resultados: list[dict[str, Any]] = []
    algoritmos = (
        ("Bubble Sort", bubble_sort),
        ("Merge Sort", merge_sort),
        ("Quick Sort", quick_sort),
    )

    for tamanho in tamanhos:
        lote = gerar_registros(tamanho, seed=seed, embaralhar=True)
        for nome_alg, fn_alg in algoritmos:
            res = fn_alg(lote, key=lambda r: r.chave_composta())
            resultados.append(
                {
                    "tamanho": tamanho,
                    "seed": seed,
                    "algoritmo_codigo": res.algoritmo,
                    "algoritmo_nome": nome_alg,
                    "tempo_ms": res.tempo_ms,
                    "comparacoes": res.comparacoes,
                    "movimentacoes": res.movimentacoes,
                }
            )

    return resultados


def gerar_grafico_ordenacao(
    resultados_ordenacao: Sequence[dict[str, Any]],
    tamanhos: Sequence[int],
    caminho_png: Path,
) -> Path:
    """Gera e salva o gráfico comparativo `.png` de Bubble, Merge e Quick Sort."""
    nomes_algs = ("Bubble Sort", "Merge Sort", "Quick Sort")
    cores = {
        "Bubble Sort": "#DC2626",
        "Merge Sort": "#2563EB",
        "Quick Sort": "#16A34A",
    }

    metricas = (
        ("tempo_ms", "Tempo de Execução (ms)"),
        ("comparacoes", "Número de Comparações"),
        ("movimentacoes", "Número de Movimentações"),
    )

    fig, eixos = plt.subplots(1, 3, figsize=(15.5, 4.8), dpi=150)
    fig.patch.set_facecolor("#FFFFFF")

    indices_x = list(range(len(tamanhos)))
    largura = 0.25
    deslocamentos = (-largura, 0.0, largura)

    for ax, (campo, titulo) in zip(eixos, metricas):
        ax.set_facecolor("#F8FAFC")
        for idx_alg, nome_alg in enumerate(nomes_algs):
            valores: list[float] = []
            for tam in tamanhos:
                valor_encontrado = 0.0
                for item in resultados_ordenacao:
                    if item["tamanho"] == tam and item["algoritmo_nome"] == nome_alg:
                        valor_encontrado = float(item[campo])
                        break
                valores.append(valor_encontrado)

            posicoes = [x + deslocamentos[idx_alg] for x in indices_x]
            barras = ax.bar(
                posicoes,
                valores,
                width=largura,
                label=nome_alg,
                color=cores[nome_alg],
                edgecolor="#0F172A",
                linewidth=0.5,
            )
            for barra, val in zip(barras, valores):
                rotulo = f"{val:.2f}" if campo == "tempo_ms" else f"{int(val)}"
                ax.text(
                    barra.get_x() + barra.get_width() / 2.0,
                    barra.get_height(),
                    rotulo,
                    ha="center",
                    va="bottom",
                    fontsize=7.0,
                    color="#1E293B",
                    rotation=0,
                )

        ax.set_title(titulo, fontsize=10.5, fontweight="bold", color="#0F172A")
        ax.set_xlabel("Tamanho do Lote (registros)", fontsize=9.0)
        ax.set_xticks(indices_x)
        ax.set_xticklabels([str(t) for t in tamanhos])
        ax.grid(axis="y", linestyle="--", alpha=0.45)
        ax.legend(fontsize=8.0)

    fig.suptitle(
        "Urna Lógica (Verídia, 2042) — Comparativo de Ordenação (Bubble vs. Merge vs. Quick)",
        fontsize=12.0,
        fontweight="bold",
        color="#0F172A",
    )
    fig.tight_layout(rect=(0.0, 0.0, 1.0, 0.93))
    caminho_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(caminho_png, dpi=150)
    plt.close(fig)
    return caminho_png


def executar_benchmark_busca(
    seed: int = SEED_BENCHMARK_PADRAO,
) -> RelatorioAuditoriaFinal:
    """Executa a Fase 5 completa (BFS vs. DFS nos 2 cenários + relatório ordenado via Merge Sort)."""
    fase5 = Fase5AuditoriaFinal()
    return fase5.executar_auditoria_completa(
        seed=seed,
        quantidade_registros=50,
        algoritmo_ordenacao_lote="merge_sort",
        algoritmo_ordenacao_relatorio="merge_sort",
        criterio_ordenacao_relatorio="custo_energia",
    )


def gerar_grafico_busca(
    relatorio: RelatorioAuditoriaFinal,
    caminho_png: Path,
) -> Path:
    """Gera e salva o gráfico `.png` comparando BFS vs. DFS nos dois cenários da Fase 5."""
    cenarios = (
        (CENARIO_PADRAO_ID, "Cenário Padrão\n(8 vértices)"),
        (CENARIO_EXPANDIDO_ID, "Cenário Expandido\n(14 vértices)"),
    )
    metricas = (
        ("estados_explorados", "Estados Visitados"),
        ("tamanho_max_estrutura", "Tam. Máx. Fila / Pilha"),
        ("tempo_ms", "Tempo (ms)"),
        ("avl_altura", "Altura da AVL"),
        ("avl_total_rotacoes", "Rotações da AVL"),
    )

    fig, eixos = plt.subplots(1, 5, figsize=(18.0, 4.6), dpi=150)
    fig.patch.set_facecolor("#FFFFFF")

    indices_x = [0, 1]
    largura = 0.34

    for ax, (campo, titulo) in zip(eixos, metricas):
        ax.set_facecolor("#F8FAFC")
        vals_bfs: list[float] = []
        vals_dfs: list[float] = []

        for cid, _ in cenarios:
            item_bfs = relatorio.resultados_cenarios[cid]["bfs"]
            item_dfs = relatorio.resultados_cenarios[cid]["dfs_recursiva"]
            vals_bfs.append(float(getattr(item_bfs, campo)))
            vals_dfs.append(float(getattr(item_dfs, campo)))

        b_bfs = ax.bar(
            [x - largura / 2.0 for x in indices_x],
            vals_bfs,
            width=largura,
            label="BFS (Fila + AVL)",
            color="#2563EB",
            edgecolor="#0F172A",
            linewidth=0.5,
        )
        b_dfs = ax.bar(
            [x + largura / 2.0 for x in indices_x],
            vals_dfs,
            width=largura,
            label="DFS Recursiva (+ AVL)",
            color="#D97706",
            edgecolor="#0F172A",
            linewidth=0.5,
        )

        for barras, vals in ((b_bfs, vals_bfs), (b_dfs, vals_dfs)):
            for barra, val in zip(barras, vals):
                txt = f"{val:.3f}" if campo == "tempo_ms" else f"{int(val)}"
                ax.text(
                    barra.get_x() + barra.get_width() / 2.0,
                    barra.get_height(),
                    txt,
                    ha="center",
                    va="bottom",
                    fontsize=7.5,
                    color="#1E293B",
                )

        ax.set_title(titulo, fontsize=10.0, fontweight="bold", color="#0F172A")
        ax.set_xticks(indices_x)
        ax.set_xticklabels([rotulo for _, rotulo in cenarios], fontsize=8.5)
        ax.grid(axis="y", linestyle="--", alpha=0.45)
        ax.legend(fontsize=7.2)

    fig.suptitle(
        "Urna Lógica (Verídia, 2042) — Comparativo BFS vs. DFS Recursiva com Controle AVL",
        fontsize=12.0,
        fontweight="bold",
        color="#0F172A",
    )
    fig.tight_layout(rect=(0.0, 0.0, 1.0, 0.92))
    caminho_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(caminho_png, dpi=150)
    plt.close(fig)
    return caminho_png


def gerar_evidencia_avl_txt(caminho_txt: Path) -> Path:
    """Salva em texto a evidência técnica da AVL (4 rotações antes/depois + buscas)."""
    demo = gerar_demonstracao_tecnica_avl()
    linhas: list[str] = [
        "========================================================================",
        "EVIDÊNCIA TÉCNICA DA ÁRVORE AVL PRÓPRIA — URNA LÓGICA (VERÍDIA, 2042)",
        "========================================================================",
        "",
        "1. DEMONSTRAÇÃO DAS 4 ROTAÇÕES DE BALANCEAMENTO (LL, RR, LR, RL)",
        "------------------------------------------------------------------------",
    ]

    for tipo in ("LL", "RR", "LR", "RL"):
        ev = demo.rotacoes[tipo]
        linhas.extend(
            [
                "",
                f"=== CASO {tipo} ===",
                f"Cenário: {ev.descricao_cenario}",
                f"Sequência inserida: {list(ev.sequencia_insercao)} (chave gatilho: {ev.chave_gatilho})",
                f"Altura final: {ev.altura_final} | Total de rotações: {ev.total_rotacoes} | Contadores: {ev.rotacoes_por_tipo}",
                "",
                "[Árvore antes da inserção da chave gatilho]",
                ev.ascii_antes_insercao,
                "",
                "[Subárvore imediatamente ANTES da rotação (desbalanceada, |FB| = 2)]",
                ev.ascii_antes_rotacao,
                "",
                "[Árvore imediatamente APÓS a rotação (balanceada, |FB| <= 1)]",
                ev.ascii_depois_rotacao,
            ]
        )
        for reg in ev.historico_rotacoes:
            linhas.append(f"Log de rotação: {reg.descricao}")

    linhas.extend(
        [
            "",
            "========================================================================",
            "2. DEMONSTRAÇÃO DE BUSCA NA AVL (CHAVE EXISTENTE E CHAVE INEXISTENTE)",
            "========================================================================",
            "",
            "[Árvore AVL de Consulta — 5 chaves fictícias inseridas]",
            demo.arvore_consulta_ascii,
            "",
            f"Busca por chave EXISTENTE ({demo.busca_existente.chave_buscada}):",
            f"  - Encontrada: {demo.busca_existente.encontrada}",
            f"  - Valor associado: {demo.busca_existente.valor_encontrado}",
            f"  - Altura do nó: {demo.busca_existente.altura_no}",
            f"  - Fator de balanceamento (FB): {demo.busca_existente.fator_balanceamento_no}",
            "",
            f"Busca por chave INEXISTENTE ({demo.busca_inexistente.chave_buscada}):",
            f"  - Encontrada: {demo.busca_inexistente.encontrada}",
            f"  - Valor associado: {demo.busca_inexistente.valor_encontrado}",
            "",
        ]
    )

    caminho_txt.parent.mkdir(parents=True, exist_ok=True)
    caminho_txt.write_text("\n".join(linhas), encoding="utf-8")
    return caminho_txt


def gerar_resumo_markdown(
    resultados_ordenacao: Sequence[dict[str, Any]],
    relatorio_fase5: RelatorioAuditoriaFinal,
    seed: int,
    caminho_md: Path,
) -> Path:
    """Gera o relatório consolidado em Markdown para subsidiar o Relatório PDF do EP."""
    linhas: list[str] = [
        "# Resultados de Benchmarks — Urna Lógica (Verídia, 2042)",
        "",
        f"Experimentos 100% reproduzíveis executados com **`seed = {seed}`** utilizando exclusivamente "
        "estruturas de dados e algoritmos implementados do zero em `src/`.",
        "",
        "## 1. Comparativo de Algoritmos de Ordenação (Bubble vs. Merge vs. Quick Sort)",
        "",
        "Critério utilizado: chave composta `(zona, secao, timestamp)` sobre registros fictícios de Verídia (2042).",
        "",
        "| Tamanho (N) | Algoritmo | Tempo (ms) | Comparações | Movimentações |",
        "|---:|---|---:|---:|---:|",
    ]

    for item in resultados_ordenacao:
        linhas.append(
            f"| {item['tamanho']} | {item['algoritmo_nome']} | {item['tempo_ms']:.4f} | "
            f"{item['comparacoes']} | {item['movimentacoes']} |"
        )

    linhas.extend(
        [
            "",
            "Gráfico salvo em: `docs/resultados/benchmark_ordenacao.png`",
            "",
            "## 2. Comparativo BFS vs. DFS Recursiva com Controle de Visitados em Árvore AVL",
            "",
            "Ambos os algoritmos consomem exatamente a mesma função `gerar_sucessores` do modo manual "
            "e validam cada caminho encontrado reproduzindo-o em `Fase3MapaSecoes.mover_manual()`.",
            "",
            "| Código | Cenário | Algoritmo | Passos | Custo Energia | Estados Visitados | Repetidos Evitados | Tam. Máx. Estrutura | AVL Nós | AVL Altura | AVL Rotações | Tempo (ms) | Manual OK | Caminho |",
            "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|",
        ]
    )

    for item in relatorio_fase5.relatorio_ordenado:
        linhas.append(
            f"| {item.codigo} | {item.cenario_nome} | {item.algoritmo} | {item.passos} | "
            f"{item.custo_energia} | {item.estados_explorados} | {item.estados_repetidos_evitados} | "
            f"{item.tamanho_max_estrutura} | {item.avl_nos} | {item.avl_altura} | "
            f"{item.avl_total_rotacoes} | {item.tempo_ms:.4f} | "
            f"{'Sim' if item.validado_modo_manual else 'Não'} | `{' -> '.join(item.caminho)}` |"
        )

    met_ord = relatorio_fase5.metricas_ordenacao_relatorio
    linhas.extend(
        [
            "",
            f"- **Ordenação do Relatório (Requisito 9.3):** `{met_ord['algoritmo']}` próprio "
            f"(critério `{met_ord['criterio']}`, {met_ord['comparacoes']} comparações, "
            f"{met_ord['movimentacoes']} movimentações, {met_ord['tempo_ms']:.4f} ms).",
            f"- **Trilha de Custódia Validada (Fase 2):** `{' -> '.join(relatorio_fase5.trilha_validada)}`",
            f"- **Consistência Geral da Auditoria:** `{'APROVADA' if relatorio_fase5.consistencia_aprovada else 'FALHOU'}`",
            "",
            "Gráfico salvo em: `docs/resultados/benchmark_busca_bfs_dfs.png`",
            "",
            "## 3. Evidência Técnica da Árvore AVL",
            "",
            "O arquivo `docs/resultados/evidencia_avl.txt` registra o desenho ASCII antes e depois "
            "das 4 rotações (`LL`, `RR`, `LR`, `RL`) bem como uma busca por chave existente e uma "
            "busca por chave inexistente.",
            "",
        ]
    )

    caminho_md.parent.mkdir(parents=True, exist_ok=True)
    caminho_md.write_text("\n".join(linhas), encoding="utf-8")
    return caminho_md


def executar_todos_benchmarks(
    diretorio_saida: Path = DIRETORIO_RESULTADOS_PADRAO,
    tamanhos_ordenacao: Sequence[int] = TAMANHOS_ORDENACAO_PADRAO,
    seed: int = SEED_BENCHMARK_PADRAO,
) -> dict[str, Any]:
    """Executa todos os benchmarks e gera os arquivos `.png`, `.md` e `.txt`."""
    diretorio_saida.mkdir(parents=True, exist_ok=True)

    res_ord = executar_benchmark_ordenacao(tamanhos=tamanhos_ordenacao, seed=seed)
    arq_png_ord = gerar_grafico_ordenacao(
        res_ord,
        tamanhos=tamanhos_ordenacao,
        caminho_png=diretorio_saida / "benchmark_ordenacao.png",
    )

    rel_f5 = executar_benchmark_busca(seed=seed)
    arq_png_busca = gerar_grafico_busca(
        rel_f5,
        caminho_png=diretorio_saida / "benchmark_busca_bfs_dfs.png",
    )

    arq_md = gerar_resumo_markdown(
        res_ord,
        rel_f5,
        seed=seed,
        caminho_md=diretorio_saida / "resumo_benchmarks.md",
    )
    arq_avl = gerar_evidencia_avl_txt(diretorio_saida / "evidencia_avl.txt")

    return {
        "seed": seed,
        "resultados_ordenacao": res_ord,
        "relatorio_fase5": rel_f5,
        "arquivos_gerados": {
            "grafico_ordenacao": str(arq_png_ord),
            "grafico_busca": str(arq_png_busca),
            "resumo_markdown": str(arq_md),
            "evidencia_avl": str(arq_avl),
        },
    }


if __name__ == "__main__":
    saida = executar_todos_benchmarks()
    print("Benchmarks concluídos com sucesso! Arquivos gerados:")
    for chave, caminho in saida["arquivos_gerados"].items():
        print(f"  - {chave}: {caminho}")
