# Urna Lógica — O Enigma da Eleição de Verídia (2042)

Jogo interativo e motor de auditoria lógica desenvolvido para o Exercício-Programa (EP — IPT), ambientado no universo 100% fictício de **Verídia (2042)**. Todas as estruturas de dados e algoritmos centrais foram implementados do zero em Python, sem uso de `sorted()`, `.sort()`, `collections.deque`, `queue.Queue`, `networkx` ou substituição da AVL por `set`/`dict` nativos.

---

## Arquitetura do Projeto

```text
urna-logica-veridia/
├── docs/
│   └── resultados/                  # Gráficos (.png), resumo (.md) e evidência AVL (.txt)
├── src/
│   ├── models/
│   │   ├── registro.py              # Modelo de registro fictício de votação (Verídia, 2042)
│   │   └── estado.py                # Modelo imutável de Estado e chave canônica para AVL
│   ├── structures/
│   │   ├── pilha.py                 # Pilha própria (LIFO) encadeada
│   │   ├── fila.py                  # Fila própria (FIFO) encadeada
│   │   ├── lista_ligada.py          # Lista Duplamente Ligada própria
│   │   ├── grafo.py                 # Grafo próprio por lista de adjacência
│   │   └── avl.py                   # Árvore AVL própria (rotações LL, RR, LR, RL + ASCII)
│   ├── algorithms/
│   │   ├── ordenacao.py             # Bubble Sort, Merge Sort e Quick Sort instrumentados
│   │   └── busca.py                 # BFS (Fila própria + AVL) e DFS Recursiva (+ AVL)
│   ├── game/
│   │   ├── gerador.py               # Gerador determinístico por seed + Fisher-Yates
│   │   ├── fase1.py                 # Fase 1: O Arquivo Embaralhado
│   │   ├── fase2.py                 # Fase 2: A Central de Triagem (custódia + Desfazer)
│   │   ├── fase3.py                 # Fase 3: O Mapa das Seções (regras manuais e solver)
│   │   ├── fase4.py                 # Fase 4: O Cofre dos Estados (enigma AVL + evidências)
│   │   ├── fase5.py                 # Fase 5: A Auditoria Final (2 cenários + motor de sessão)
│   │   └── benchmarks.py            # Script reproduzível de benchmarks e gráficos
│   └── ui/
│       └── app.py                   # Interface web interativa em Streamlit
├── tests/
│   ├── test_fase1.py                # Testes unitários da Fase 1 e conformidade AST
│   ├── test_fase2.py                # Testes unitários da Fase 2 e estruturas lineares
│   ├── test_fase3.py                # Testes unitários da Fase 3, Grafo, BFS e DFS
│   ├── test_fase4.py                # Testes unitários da Fase 4 e Árvore AVL
│   └── test_fase5.py                # Testes de integração (manual vs solver, 2 cenários, benchmarks)
├── pytest.ini
├── requirements.txt
└── RULES.md
```

---

## Instalação

1. Clone ou acesse a pasta do projeto:
   ```bash
   cd urna-logica-veridia
   ```

2. Crie e ative um ambiente virtual (`venv`):
   - **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - **Linux / macOS:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

---

## Como Executar

### 1. Interface Web do Jogo (Streamlit)
```bash
streamlit run src/ui/app.py
```
A interface disponibiliza:
- **Menu Inicial (RF01):** *Jogar*, *Resolver (Solver)*, *Instruções*, *Resultados/Métricas* e *Sair*.
- **5 Selos de Auditoria** com barra de progresso em tempo real e livre seleção/reinício independente de cada fase (**RF02**).
- Visualização ao vivo dos registros embaralhados/ordenados, Fila, Pilha, Lista Ligada (com **Desfazer**), Mapa das Seções, Árvore AVL em ASCII e Auditoria Final nos dois cenários.

### 2. Suíte Completa de Testes Automatizados (`pytest`)
```bash
pytest
```
Para saída detalhada:
```bash
pytest -v
```

### 3. Script de Benchmarks e Geração de Evidências para Relatório
```bash
python -m src.game.benchmarks
```
*(Ou `python src/game/benchmarks.py`.)*

Os experimentos usam `seed = 2042` fixa e salvam automaticamente em `docs/resultados/`:
- `benchmark_ordenacao.png` — comparativo de tempo (ms), comparações e movimentações para Bubble, Merge e Quick Sort (50, 200 e 500 registros).
- `benchmark_busca_bfs_dfs.png` — comparativo de BFS vs. DFS Recursiva nos Cenários Padrão (8 vértices) e Expandido (14 vértices), incluindo métricas da AVL.
- `resumo_benchmarks.md` — tabelas completas de resultados e relatório ordenado da Fase 5.
- `evidencia_avl.txt` — demonstração em ASCII das 4 rotações (`LL`, `RR`, `LR`, `RL`) antes e depois, mais buscas por chave existente e inexistente.
