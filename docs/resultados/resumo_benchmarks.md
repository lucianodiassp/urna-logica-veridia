# Resultados de Benchmarks — Urna Lógica (Verídia, 2042)

Experimentos 100% reproduzíveis executados com **`seed = 2042`** utilizando exclusivamente estruturas de dados e algoritmos implementados do zero em `src/`.

## 1. Comparativo de Algoritmos de Ordenação (Bubble vs. Merge vs. Quick Sort)

Critério utilizado: chave composta `(zona, secao, timestamp)` sobre registros fictícios de Verídia (2042).

| Tamanho (N) | Algoritmo | Tempo (ms) | Comparações | Movimentações |
|---:|---|---:|---:|---:|
| 50 | Bubble Sort | 0.2554 | 1222 | 636 |
| 50 | Merge Sort | 0.1105 | 227 | 286 |
| 50 | Quick Sort | 0.0884 | 389 | 263 |
| 200 | Bubble Sort | 4.1158 | 19879 | 9914 |
| 200 | Merge Sort | 0.5061 | 1278 | 1544 |
| 200 | Quick Sort | 0.5226 | 2726 | 1851 |
| 500 | Bubble Sort | 23.8714 | 123804 | 63829 |
| 500 | Merge Sort | 1.5996 | 3863 | 4488 |
| 500 | Quick Sort | 2.0777 | 7571 | 4909 |

Gráfico salvo em: `docs/resultados/benchmark_ordenacao.png`

## 2. Comparativo BFS vs. DFS Recursiva com Controle de Visitados em Árvore AVL

Ambos os algoritmos consomem exatamente a mesma função `gerar_sucessores` do modo manual e validam cada caminho encontrado reproduzindo-o em `Fase3MapaSecoes.mover_manual()`.

| Código | Cenário | Algoritmo | Passos | Custo Energia | Estados Visitados | Repetidos Evitados | Tam. Máx. Estrutura | AVL Nós | AVL Altura | AVL Rotações | Tempo (ms) | Manual OK | Caminho |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| AUD-PADRAO-BFS | Cenário Padrão — Rede Central (8 vértices) | bfs | 4 | 9 | 15 | 26 | 9 | 23 | 6 | 7 | 0.4031 | Sim | `A -> B -> D -> F -> H` |
| AUD-PADRAO-DFS | Cenário Padrão — Rede Central (8 vértices) | dfs_recursiva | 8 | 17 | 19 | 16 | 12 | 19 | 5 | 6 | 0.3251 | Sim | `A -> B -> D -> B -> A -> C -> E -> G -> H` |
| AUD-EXPANDIDO-BFS | Cenário Expandido — Complexo Metropolitano (14 vértices) | bfs | 9 | 21 | 178 | 434 | 49 | 223 | 9 | 116 | 6.9590 | Sim | `A -> B -> D -> F -> E -> J -> K -> G -> H -> N` |
| AUD-EXPANDIDO-DFS | Cenário Expandido — Complexo Metropolitano (14 vértices) | dfs_recursiva | 26 | 54 | 129 | 180 | 28 | 129 | 8 | 75 | 4.0937 | Sim | `A -> B -> I -> D -> B -> A -> C -> J -> E -> C -> A -> B -> I -> D -> F -> H -> F -> A -> C -> J -> K -> G -> H -> L -> H -> M -> N` |

- **Ordenação do Relatório (Requisito 9.3):** `merge_sort` próprio (critério `custo_energia`, 4 comparações, 8 movimentações, 0.0130 ms).
- **Trilha de Custódia Validada (Fase 2):** `E2 -> E4 -> E1 -> E6`
- **Consistência Geral da Auditoria:** `APROVADA`

Gráfico salvo em: `docs/resultados/benchmark_busca_bfs_dfs.png`

## 3. Evidência Técnica da Árvore AVL

O arquivo `docs/resultados/evidencia_avl.txt` registra o desenho ASCII antes e depois das 4 rotações (`LL`, `RR`, `LR`, `RL`) bem como uma busca por chave existente e uma busca por chave inexistente.
