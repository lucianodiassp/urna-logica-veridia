# Regras do Projeto: Urna Lógica — O Enigma da Eleição de Verídia (EP IPT)

## 1. Universo e Neutralidade
- Todos os dados, nomes, zonas, seções, códigos de opção e locais são 100% fictícios (Verídia, 2042).
- Proibido usar nomes, partidos, números ou referências a eleições reais.

## 2. Implementação Própria Obrigatória (Proibido usar prontos)
- **Estruturas de Dados:** Pilha (LIFO), Fila (FIFO), Lista Ligada, Grafo e Árvore AVL devem ser implementadas do zero em `src/structures/`.
- **Proibições:** Não usar `sorted()`, `.sort()`, `collections.deque`, `queue.Queue`, `networkx` ou `set`/`dict` nativos para substituir a AVL no controle de estados visitados.
- **Algoritmos:** Bubble Sort, Merge Sort, Quick Sort, BFS (usando a Fila própria) e DFS (recursiva, com caso-base explícito) devem ser implementados em `src/algorithms/`.

## 3. Regras de Arquitetura e Qualidade
- **Separação de camadas:** Manter estritamente isolados `models/`, `structures/`, `algorithms/`, `game/` e `ui/`.
- **Reprodutibilidade:** Toda geração aleatória ou embaralhamento deve exigir/aceitar uma `seed` fixa.
- **Solver Real:** O modo automático (BFS/DFS) deve consumir exatamente as mesmas regras de transição de estado do modo manual. Nunca usar respostas fixas (*hardcoded*).
- **Chave de Estado:** O estado deve considerar no mínimo `(posicao_atual, pistas_coletadas, portas_liberadas, energia_ou_custo)` e gerar uma chave canônica única para a AVL.
- **Tratamento de Erros:** Operações inválidas ou remoções em estruturas vazias não podem quebrar a aplicação nem corromper dados; devem retornar feedback claro ao jogador.
- **Zero APIs Externas:** O sistema deve rodar 100% localmente, sem depender de serviços pagos ou internet.

## 4. Fluxo de Trabalho com IAG
- Desenvolver um módulo por vez (incremental).
- Sempre gerar testes unitários correspondentes em `tests/` cobrindo casos-limite (vazio, 1 elemento, duplicados, ordem inversa, bloqueios).
- Instrumentar métricas (tempo em ms, comparações, movimentações, estados visitados, altura e rotações da AVL).