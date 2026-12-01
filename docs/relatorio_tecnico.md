# Relatório Técnico — Urna Lógica: O Enigma da Eleição de Verídia (2042)

**Instituição:** Instituto de Pesquisas Tecnológicas (IPT) — Mestrado Profissional em Computação Aplicada  
**Disciplina:** Estruturas de Dados e Análise de Algoritmos  
**Autor:** Luciano Dias de Oliveira  
**Repositório GitHub:** [https://github.com/lucianodiassp/urna-logica-veridia](https://github.com/lucianodiassp/urna-logica-veridia)  
**Data:** Dezembro/2026  

---

## 1. Resumo do Jogo e Objetivo

**Urna Lógica: O Enigma da Eleição de Verídia (2042)** é um jogo educativo interativo e motor de auditoria lógica desenvolvido em Python para o Exercício-Programa (EP) da disciplina de Estruturas de Dados e Análise de Algoritmos do IPT. Ambientado na cidade 100% fictícia de **Verídia**, no ano de **2042**, o projeto propõe uma investigação técnica rigorosamente apartidária sobre inconsistências ocorridas após o encerramento de uma votação comunitária: lotes de registros foram embaralhados, evidências físicas perderam sua ordem de custódia e travas lógicas de acesso foram acionadas nas seções eleitorais. Em estrita observância à neutralidade definida em `RULES.md`, todos os identificadores — zonas (`VRD-Z01` a `VRD-Z05`), seções (`SEC-001` a `SEC-006`), códigos de opção (`101` a `105`), códigos de evidência (`E1` a `E6`) e setores do mapa (`A` a `N`) — são inteiramente fictícios, sem qualquer referência a eleições, partidos ou candidatos reais.

O objetivo central do sistema é duplo:

1. **Modo Manual (Jogável):** permitir que o usuário atue como auditor lógico em cinco fases progressivas, manipulando visualmente registros, estruturas lineares, grafos condicionais e uma árvore balanceada até conquistar os **5 Selos de Auditoria**.
2. **Modo Automático (Solver Real):** fornecer algoritmos de busca em espaço de estados (BFS e DFS Recursiva) que consomem exatamente a mesma função de transição de estado (`gerar_sucessores`) utilizada pelo modo manual — sem qualquer solução fixa (*hardcoded*) — e validam automaticamente cada rota encontrada reproduzindo-a passo a passo no motor manual.

Do ponto de vista computacional, o projeto implementa **do zero** todas as estruturas de dados e algoritmos exigidos, proibindo explicitamente o uso de `sorted()`, `.sort()`, `collections.deque`, `queue.Queue`, `networkx` ou a substituição da Árvore AVL por `set`/`dict` nativos no controle de estados visitados:

- **Estruturas de dados próprias (`src/structures/`):** `Pilha` (LIFO encadeada), `Fila` (FIFO encadeada com ponteiros `_inicio` e `_fim`), `ListaDuplamenteLigada` (encadeamento duplo com ponteiros `_inicio`, `_fim`, `anterior` e `proximo`), `Grafo` (lista de adjacência com metadados em vértices e arestas condicionais) e `ArvoreAVL` (auto-balanceável com as quatro rotações `LL`, `RR`, `LR`, `RL` e renderização ASCII).
- **Algoritmos próprios (`src/algorithms/` e `src/game/gerador.py`):** embaralhamento determinístico de Fisher-Yates com `seed` fixa, `bubble_sort`, `merge_sort`, `quick_sort` (instrumentados com tempo, comparações e movimentações), `buscar_bfs` (usando a `Fila` própria + `ArvoreAVL`) e `buscar_dfs_recursiva` (recursiva com caso-base explícito + `ArvoreAVL`).

---

## 2. História, Fases, Regras e Condições de Vitória

### 2.1 Narrativa da CIV (Comissão Independente de Verificação)

Em 2042, logo após o encerramento da votação comunitária de Verídia, uma falha de sincronização no barramento de auditoria acionou o protocolo de contingência da **Comissão Independente de Verificação (CIV)**. Como medida de proteção, os boletins digitais de apuração foram embaralhados, o protocolo de custódia das evidências foi interrompido na Central de Triagem e as portas eletrônicas das unidades de conferência passaram a exigir credenciais lógicas (pistas) específicas para liberação.

O jogador assume o papel de **Auditor Lógico da CIV**, encarregado de restaurar a rastreabilidade completa do processo de apuração em cinco etapas encadeadas, conquistando um **Selo de Auditoria** ao cumprir os critérios verificáveis de cada fase.

### 2.2 Detalhamento das 5 Fases, Regras e Condições de Vitória

| Fase | Título | Estruturas / Algoritmos | Regras Principais | Condição de Vitória (Selo) |
|---|---|---|---|---|
| **Fase 1** | *O Arquivo Embaralhado* | `Registro`, Fisher-Yates (`seed`), `bubble_sort`, `merge_sort`, `quick_sort` | Geração determinística de lote embaralhado (padrão: 25 registros, `seed=2042`). Escolha entre 6 critérios (padrão: chave composta `zona -> secao -> timestamp`) e os 3 algoritmos próprios, ou comparativo simultâneo entre os três. | **Selo 1 — Arquivo Ordenado:** executar ordenação própria com integridade preservada (mesmo tamanho e ordem não decrescente verificada por `verificar_ordem_registros`). |
| **Fase 2** | *A Central de Triagem* | `Fila`, `Pilha` (temporária e histórico), `ListaDuplamenteLigada` | Evidências iniciais `E1..E6` chegam na `Fila` (FIFO). O jogador executa 4 operações: `Fila -> Pilha`, `Fila -> Lista`, `Pilha -> Lista` e `Pilha -> Fila`, além de `Desfazer` (via `Pilha[AcaoFase2]`). Inserções na lista de custódia só são aceitas se o elemento da frente da fila ou do topo da pilha coincidir exatamente com o próximo código esperado. | **Selo 2 — Custódia Validada:** montar dinamicamente na `ListaDuplamenteLigada` a sequência exata `E2 -> E4 -> E1 -> E6`. |
| **Fase 3** | *O Mapa das Seções* | `Grafo`, `Estado`, `gerar_sucessores`, `buscar_bfs`, `buscar_dfs_recursiva` | O agente inicia em `A` (*Central de Auditoria*) com `energia_inicial = 25` e deve alcançar `H` (*Centro de Validação*). Cada aresta consome energia (`1` a `3`). A entrada em `G` exige `pista_sequencia` (coletada em `E`); a entrada em `H` exige `pista_autenticacao` (coletada em `D`). O atalho topológico `A -> F -> H` fica bloqueado sem `pista_autenticacao`. | **Selo 3 — Rota Autenticada:** alcançar o vértice objetivo `H` no modo manual respeitando limites de energia e portas condicionais (e podendo comparar com o Solver real). |
| **Fase 4** | *O Cofre dos Estados* | `ArvoreAVL`, `ControladorVisitadosAVL`, `Estado`, `buscar_bfs`, `buscar_dfs_recursiva` | Enigma *"O estado que parece igual"*: o jogador insere e compara configurações no vértice foco `F` (*Posto Intermediário*) e pode acionar `executar_prova_cofre()` e `gerar_demonstracao_tecnica_avl()` para inspecionar as 4 rotações (`LL`, `RR`, `LR`, `RL`) em ASCII. | **Selo 4 — Cofre Balanceado:** comprovar os 3 marcos: (1) `F` sem pista registrado com `F->H` bloqueada; (2) `F` com `pista_autenticacao` registrado com chave distinta e `F->H` liberada; (3) configuração equivalente a `F` sem pista barrada como duplicada pela AVL. |
| **Fase 5** | *A Auditoria Final* | Pipeline completo + `CenarioMapa` (Padrão e Expandido) + `merge_sort` / `quick_sort` | Executa integradamente: geração e ordenação de lote (`seed`), triagem de custódia (reaproveitando `Fase2Triagem` concluída ou executando operações reais válidas), prova do Cofre AVL, comparativo BFS vs. DFS nos Cenários Padrão (8 vértices) e Expandido (14 vértices) com validação manual cruzada, e ordenação obrigatória do relatório final via `merge_sort` ou `quick_sort` próprio. | **Selo 5 — Auditoria Certificada:** todas as etapas aprovadas (`etapa1_lote_ordenado`, `etapa2_concluida`, `etapa4_cofre_aprovado`), ambos os solvers encontrando soluções válidas com invariantes AVL íntegras e 100% reproduzíveis no modo manual. |

### 2.3 Selos de Auditoria, Feedback de Ações Inválidas e Reinício Independente

- **Progressão por Selos (`GerenciadorSessaoJogo`):** a barra lateral da interface mantém em tempo real o placar `Selos de auditoria (X/5)` com barra de progresso, *badges* visuais coloridos (ícones Material Symbols de verificado/bloqueado) para cada um dos cinco selos definidos em `SELOS_AUDITORIA_DEFINICAO`, notificações `st.toast` na conquista de cada selo e celebração visual ao concluir os 5/5.
- **Feedback Claro sem Corrupção de Estado:** toda operação inválida é interceptada nos controladores em `src/game/` e devolve uma tupla `(False, mensagem_explicativa)` sem lançar exceções não tratadas nem alterar as estruturas internas:
  - *Fase 1:* algoritmo ou critério inexistente, quantidade `< 1` ou `seed` não inteira;
  - *Fase 2:* remoção em `Fila` ou `Pilha` vazia, tentativa de `desfazer()` com histórico vazio, violação da sequência de custódia (ex.: tentar inserir `E1` quando a posição 1 espera `E2`), ou novas jogadas após a conclusão;
  - *Fase 3:* vértice inexistente, ausência de conexão direta (*sem conexão*), tentativa de atravessar *porta bloqueada* (informando a pista exigida) e *energia insuficiente* (informando custo e saldo disponível);
  - *Fase 4:* tentativa de inserir estado com chave canônica já presente na AVL (retornando `aceito=False, duplicado=True` e incrementando `duplicados_bloqueados`).
- **Navegação Livre e Reinício Independente (RF02):** por meio do menu *Jogar* (`st.segmented_control` indicando quais fases já tiveram selo conquistado) e de `GerenciadorSessaoJogo.reiniciar_fase(id_fase)`, o usuário pode alternar livremente entre as cinco fases e reiniciar qualquer fase isoladamente preservando integralmente o estado e os selos conquistados nas demais fases, além de contar com o botão global *Reiniciar jogo completo* (`reiniciar_jogo_completo()`).

---

## 3. Modelagem dos Dados, do Grafo e dos Estados

### 3.1 Modelo `Registro` (`src/models/registro.py`)

Cada registro fictício de apuração é modelado pela `@dataclass Registro` com validação estrita em `__post_init__`:

| Campo | Tipo | Domínio / Validação Implementada |
|---|---|---|
| `id_registro` | `str` | String não vazia (no gerador: `VRD-2042-000001`, `VRD-2042-000002`, ..., único por lote) |
| `zona` | `str` | String não vazia (no gerador: `VRD-Z01` a `VRD-Z05`) |
| `secao` | `str` | String não vazia (no gerador: `SEC-001` a `SEC-006`) |
| `opcao` | `int` | Inteiro estrito (rejeita `bool`; no gerador: códigos fictícios `101` a `105`) |
| `timestamp` | `str` | Formato `HH:MM:SS` validado por regex `^(?:[01]\d\|2[0-3]):[0-5]\d:[0-5]\d$` (no gerador: `08:00:00` a `17:59:59`) |
| `status` | `str` | Padrão `"PENDENTE"`; valores aceitos em `STATUS_VALIDOS`: `"PENDENTE"`, `"CONFERIDO"`, `"DIVERGENTE"` (pesos no gerador: 70%, 20% e 10%) |

O método `chave_composta()` retorna a tupla `(self.zona, self.secao, self.timestamp)`, viabilizando comparação lexicográfica hierárquica direta pelos algoritmos de ordenação. A geração determinística em `src/game/gerador.py` (`gerar_registros(n, seed=2042, embaralhar=True)`) instancia um gerador isolado `random.Random(seed)` e aplica `embaralhar_fisher_yates(registros, seed=seed)` para assegurar 100% de reprodutibilidade.

### 3.2 Modelagem do `Grafo` e Justificativa da Lista de Adjacência (`src/structures/grafo.py`)

O mapa de seções eleitorais é modelado pelas estruturas imutáveis `Vertice(id_vertice, nome, descricao, pista_disponivel)` e `Aresta(origem, destino, custo_energia, condicao_pista, porta_id)`, gerenciadas pela classe `Grafo(direcionado=False)`.

**Justificativa pela Lista de Adjacência:** optou-se por representar as conexões por **lista de adjacência** (`_adjacencia: dict[str, list[Aresta]]`, complementada por `_vertices: dict[str, Vertice]`) em vez de matriz de adjacência por três razões técnicas:

1. **Eficiência de memória em grafos esparsos:** mapas de instalações físicas têm grau médio baixo. Enquanto uma matriz de adjacência exige $\Theta(V^2)$ células independentemente do número de ligações, a lista de adjacência consome $\Theta(V + E)$. No Cenário Expandido ($V = 14$, 52 entradas direcionadas), armazenam-se apenas as ligações existentes, sem desperdiçar posições nulas.
2. **Eficiência na geração de sucessores:** durante a busca em espaço de estados (BFS/DFS) e no modo manual, a operação dominante é consultar os vizinhos do vértice atual (`obter_vizinhos(v)`). Na lista de adjacência, o custo é proporcional ao grau do vértice, $O(\deg(v))$, contra $O(V)$ de uma varredura de linha em matriz.
3. **Metadados ricos e integridade:** cada entrada da lista armazena um objeto `Aresta` imutável com custo de energia, condição de pista e identificador lógico da porta, enquanto `adicionar_aresta` verifica `existe_aresta` antes de inserir, impedindo vizinhos duplicados.

### 3.3 Topologia dos Dois Cenários do Grafo

#### Cenário 1 — Cenário Padrão: Rede Central (`criar_mapa_veridia`, Fase 3 e Fase 5)

- **Parâmetros:** `origem = "A"`, `destino = "H"`, `energia_inicial = 25`.
- **Dimensão:** **8 vértices (`A..H`)** e **14 registros de aresta** (12 conexões bidirecionais + 2 conexões direcionadas assimétricas `G -> H` e `H -> G`, totalizando 13 pares de vértices adjacentes e 26 entradas nas listas de adjacência).
- **Vértices e pistas:** `A` (*Central de Auditoria*), `B` (*Arquivo Norte*), `C` (*Arquivo Sul*), `D` (*Unidade Leste* — fornece `pista_autenticacao`), `E` (*Unidade Oeste* — fornece `pista_sequencia`), `F` (*Posto Intermediário*), `G` (*Arquivo Oeste*), `H` (*Centro de Validação*).
- **Arestas livres (bidirecionais):** `A-B` (2), `A-C` (2), `A-F` (2), `B-D` (3), `B-F` (2), `C-E` (2), `C-F` (2), `D-F` (2), `E-F` (2) — formando múltiplos ciclos (`A-B-F-A`, `A-C-F-A`, `B-D-F-B`, `C-E-F-C`) e rotas alternativas.
- **Portas bloqueadas:**
  - `E-G` (2) e `F-G` (2) [bidirecionais], além de `H -> G` (1) [direcionada]: exigem `pista_sequencia` (`porta_arquivo_oeste`).
  - `F-H` (2) [bidirecional] e `G -> H` (1) [direcionada]: exigem `pista_autenticacao` (`porta_centro_validacao`).
  - *Efeito lógico:* o caminho topologicamente mais curto `A -> F -> H` (2 arestas, custo 4) é bloqueado em `F -> H`; o agente precisa ir a `D` coletar `pista_autenticacao` antes de ingressar em `H`.

#### Cenário 2 — Cenário Expandido: Complexo Metropolitano (`criar_mapa_veridia_expandido`, Fase 5)

- **Parâmetros:** `origem = "A"`, `destino = "N"`, `energia_inicial = 55`.
- **Dimensão:** **14 vértices (`A..N`)** e **27 registros de aresta** (25 conexões bidirecionais + 2 direcionadas assimétricas `G -> H` e `H -> G`, totalizando 26 pares de vértices adjacentes e 52 entradas nas listas de adjacência).
- **Novos vértices (`I..N`) e 3ª pista:** `I` (*Galeria de Lacres Norte*), `J` (*Setor de Protocolos Sul*), `K` (*Câmara de Lacres* — fornece `pista_selo_cofre`), `L` (*Corredor de Conferência*), `M` (*Antecâmara do Cofre*) e `N` (*Cofre de Verificação Final*).
- **Arestas livres adicionais (bidirecionais):** `B-I` (2), `I-D` (2), `C-J` (2), `J-E` (2), somadas às 9 conexões livres do mapa base (13 bidirecionais livres no total).
- **3 camadas encadeadas de bloqueios:**
  - *Camada 1 (exige `pista_sequencia`, obtida em `E`):* `E-G` (2) e `F-G` (2) [`porta_arquivo_oeste`]; `G-K` (2) e `J-K` (3) [`porta_camara_lacres`]; `H -> G` (2) [direcionada]. Sem essa camada, não é possível alcançar `K` para coletar `pista_selo_cofre`.
  - *Camada 2 (exige `pista_autenticacao`, obtida em `D`):* `F-H` (2) e `H-M` (2) [`porta_centro_validacao`]; `D-L` (2), `I-L` (3), `H-L` (2) e `L-M` (2) [`porta_corredor_conferencia`]; `G -> H` (2) [direcionada]. Sem essa camada, não é possível acessar `H` ou `M`, os únicos acessos a `N`.
  - *Camada 3 (exige `pista_selo_cofre`, obtida em `K`):* `M-N` (2) e `H-N` (3) [`porta_cofre_verificacao`]. Assim, toda solução válida exige coletar as três pistas (`pista_sequencia`, `pista_selo_cofre` e `pista_autenticacao`) em ordem compatível com as travas.

### 3.4 Modelo `Estado` e Chave Canônica para a Árvore AVL (`src/models/estado.py`)

O estado do agente no espaço de busca é representado pela `@dataclass(frozen=True) Estado`:

```python
@dataclass(frozen=True)
class Estado:
    posicao_atual: str
    pistas_coletadas: tuple[str, ...] = ()
    portas_liberadas: tuple[str, ...] = ()
    energia_restante: int = 0
    custo_acumulado: int = 0
```

No `__post_init__`, os conjuntos `pistas_coletadas` e `portas_liberadas` são normalizados por `_normalizar_tupla_ordenada()`, que remove duplicatas e ordena as strings lexicograficamente por inserção própria (sem recorrer a `sorted()` ou `.sort()`, mantendo `models/` isolado de `algorithms/`).

O método `chave_estado()` produz a chave canônica imutável e totalmente ordenável (`<`, `>`, `==`) utilizada diretamente na `ArvoreAVL`:

```python
ChaveEstado = tuple[str, tuple[str, ...], tuple[str, ...]]
# Retorno: (self.posicao_atual, self.pistas_coletadas, self.portas_liberadas)
```

**Por que a mesma posição com pistas diferentes gera estados distintos?**  
Em um grafo estático sem condições, bastaria marcar o vértice `F` como visitado. Contudo, em Verídia, o conjunto de transições válidas em um vértice depende do histórico lógico de credenciais:

- No estado `('F', (), ())` (alcançado por `A -> F`), a ação `F -> H` está **bloqueada**, pois falta `pista_autenticacao`.
- No estado `('F', ('pista_autenticacao',), ())` (alcançado após visitar `D`), embora o vértice físico seja novamente `F`, a chave canônica na AVL é **distinta**, permitindo que o solver revisite `F` e desbloqueie a transição `F -> H`.
- Por outro lado, se o agente chegar a `F` por um caminho alternativo mais longo sem novas pistas (ex.: `A -> B -> F`), a chave continua sendo `('F', (), ())`. Como `avl.contem(chave)` retorna `True`, o estado redundante é podado, evitando ciclos infinitos e reduzindo drasticamente a explosão combinatória do espaço de estados.

---

## 4. Arquitetura do Software e Divisão dos Módulos

### 4.1 Árvore de Pastas do Projeto

```text
urna-logica-veridia/
├── .streamlit/
│   └── config.toml                        # Tema dual claro/escuro 100% local (sem fontes externas)
├── docs/
│   ├── especificacao_regras.md
│   ├── registro_iag.md
│   ├── relatorio_tecnico.md               # Este documento (fonte em Markdown)
│   ├── relatorio_tecnico.pdf              # Versão final exportada em PDF (A4)
│   └── resultados/
│       ├── benchmark_ordenacao.png        # Gráfico comparativo Bubble x Merge x Quick
│       ├── benchmark_busca_bfs_dfs.png    # Gráfico comparativo BFS x DFS + AVL
│       ├── evidencia_avl.txt              # Evidência ASCII das 4 rotações + buscas
│       └── resumo_benchmarks.md           # Tabelas consolidadas (seed = 2042)
├── src/
│   ├── __init__.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── registro.py                    # Dataclass Registro e chave_composta()
│   │   └── estado.py                      # Dataclass imutável Estado e chave_estado()
│   ├── structures/
│   │   ├── __init__.py
│   │   ├── pilha.py                       # Pilha (LIFO) encadeada (_NoPilha)
│   │   ├── fila.py                        # Fila (FIFO) encadeada (_NoFila)
│   │   ├── lista_ligada.py                # ListaDuplamenteLigada (_NoDuplo)
│   │   ├── grafo.py                       # Grafo por lista de adjacência (Vertice, Aresta)
│   │   └── avl.py                         # ArvoreAVL (NoAVL, LL/RR/LR/RL, ASCII)
│   ├── algorithms/
│   │   ├── __init__.py
│   │   ├── ordenacao.py                   # bubble_sort, merge_sort, quick_sort
│   │   └── busca.py                       # buscar_bfs, buscar_dfs_recursiva, ControladorVisitadosAVL
│   ├── game/
│   │   ├── __init__.py
│   │   ├── gerador.py                     # gerar_registros(seed) + embaralhar_fisher_yates
│   │   ├── fase1.py                       # Fase1ArquivoEmbaralhado
│   │   ├── fase2.py                       # Fase2Triagem (custódia + desfazer)
│   │   ├── fase3.py                       # criar_mapa_veridia, gerar_sucessores, Fase3MapaSecoes
│   │   ├── fase4.py                       # Fase4CofreEstados + gerar_demonstracao_tecnica_avl
│   │   ├── fase5.py                       # Fase5AuditoriaFinal, Cenário Expandido, GerenciadorSessaoJogo
│   │   └── benchmarks.py                  # Script reproduzível de benchmarks e gráficos
│   └── ui/
│       ├── __init__.py
│       ├── app.py                         # Interface web local em Streamlit (claro/escuro)
│       └── visualizacoes.py               # Tabuleiro visual, mapa ECharts clicável, AVL SVG e gráficos
├── tests/
│   ├── test_fase1.py                      # Sprint 1: Registro, gerador, ordenação e AST
│   ├── test_fase2.py                      # Sprint 2: Pilha, Fila, Lista, Fase 2 e AST
│   ├── test_fase3.py                      # Sprint 3: Grafo, Estado, BFS/DFS, Fase 3 e AST
│   ├── test_fase4.py                      # Sprint 4: ArvoreAVL, 4 rotações, Fase 4 e AST
│   ├── test_fase5.py                      # Sprint 5: Integração, 2 cenários, 5 selos, benchmarks e AST
│   └── test_ui.py                         # Testes de visualização (claro/escuro) e UI via AppTest
├── pytest.ini
├── requirements.txt
├── README.md
└── RULES.md
```

### 4.2 Responsabilidades de Cada Camada

- **`src/models/`:** define entidades de domínio puras e validações de invariantes (`Registro`, `Estado`), sem dependência de algoritmos, interface ou regras de fase.
- **`src/structures/`:** implementa integralmente do zero as estruturas de dados lineares, o grafo por lista de adjacência e a Árvore AVL balanceada, fornecendo contratos genéricos (`Generic[T]` / `Generic[K, V]`) e operações seguras em casos-limite.
- **`src/algorithms/`:** implementa algoritmos clássicos de ordenação e busca em espaço de estados desacoplados do jogo, recebendo funções de chave (`key`), objetivo (`eh_objetivo`) e transição (`gerar_sucessores`) por injeção de dependência.
- **`src/game/`:** concentra toda a lógica de negócios, narrativa, geração determinística por `seed`, regras das cinco fases, motor unificado de sessão (`GerenciadorSessaoJogo`) e geração de benchmarks (`benchmarks.py`).
- **`src/ui/`:** camada estritamente de apresentação dividida em `app.py` (fluxo de telas, Menu Inicial RF01, gamificação e replay via `@st.fragment`) e `visualizacoes.py` (tabuleiro visual da Fase 2, mapa interativo clicável em `st.echarts_chart` sem `networkx`, Árvore AVL em SVG e gráficos comparativos adaptados ao tema claro/escuro de `.streamlit/config.toml`), sem implementar regras de negócio nem algoritmos próprios.
- **`tests/`:** valida comportamento funcional, casos-limite, integração ponta a ponta, interface web (`AppTest`) e conformidade arquitetural via análise da Árvore Sintática Abstrata (`ast`).

### 4.3 Escolha por Python + Streamlit (100% Local)

Adotou-se **Python 3** combinado a **Streamlit** e **Matplotlib** (`requirements.txt`: `streamlit`, `pytest`, `matplotlib`) pelos seguintes motivos:

- **Execução 100% local e portátil:** não depende de APIs externas, fontes remotas, bancos remotos ou conexão com a internet, rodando diretamente via `streamlit run src/ui/app.py` com tema claro/escuro alternável em `.streamlit/config.toml`.
- **Visualização interativa sem perder o foco algorítmico:** permite combinar interatividade nativa (grafos clicáveis com `st.echarts_chart`, replay passo a passo de BFS/DFS, tabuleiro visual de Fila/Pilha/Lista Ligada, Árvore AVL em SVG e ASCII) com métricas em tempo real e código enxuto.
- **Integração nativa com testes e análise experimental:** a mesma base de código em Python alimenta a interface interativa, a suíte automatizada em `pytest` (incluindo `st.testing.v1.AppTest`) e o script de benchmarks `src/game/benchmarks.py` (que utiliza `matplotlib` para exportar os gráficos em PNG para o relatório).

### 4.4 Reutilização das Regras do Modo Manual pelo Solver

A equivalência entre o modo manual e o solver automático é garantida arquiteturalmente em três pontos:

1. **Fonte única de verdade:** `gerar_sucessores(estado, grafo)` em `src/game/fase3.py` aplica as regras formais de porta (`_transicao_permitida_por_porta`) e energia (`estado.energia_restante >= aresta.custo_energia`) e constrói os novos estados via `_construir_estado_sucessor`.
2. **Consumo idêntico no manual e no solver:** `Fase3MapaSecoes.mover_manual(destino)` consulta `self.gerar_sucessores(estado_anterior)` para validar e obter o próximo estado; exatamente o mesmo método `fase.gerar_sucessores` é passado como argumento para `buscar_bfs` e `buscar_dfs_recursiva` em `GerenciadorSessaoJogo.executar_solver_fase3()`, `Fase4CofreEstados.executar_prova_cofre()` e `Fase5AuditoriaFinal.executar_solver_cenario()`.
3. **Verificação empírica automática:** na Fase 5, toda rota encontrada por BFS ou DFS passa por `_validar_caminho_em_modo_manual(cenario, resultado)`, que cria uma instância nova de `Fase3MapaSecoes`, executa `mover_manual(passo)` para cada vértice do caminho do solver e confirma que `fase_manual.esta_concluida()` é verdadeiro e que o estado final manual é idêntico ao estado final retornado pelo solver.

---

## 5. Implementação das Estruturas de Dados

Todas as estruturas em `src/structures/` foram construídas com nós encadeados próprios e `__slots__` para reduzir sobrecarga de memória, sem recorrer a `list`, `collections.deque`, `queue.Queue`, `set` ou `dict` nativos para substituir as estruturas lineares ou a árvore balanceada (auditado por testes AST).

### 5.1 `Pilha` — LIFO Encadeada (`src/structures/pilha.py`)

Implementada sobre o nó privado `_NoPilha(valor, proximo)` com ponteiro `_topo` e contador `_tamanho`:

- `push(valor)`: instancia `_NoPilha(valor, self._topo)`, atualiza `_topo` e incrementa `_tamanho` em $O(1)$.
- `pop()`: quando `_topo is None`, retorna `None` sem lançar exceção; caso contrário, avança `_topo = no_removido.proximo`, limpa a referência `no_removido.proximo = None` e decrementa `_tamanho` em $O(1)$.
- `peek()`, `is_empty()`, `tamanho` e `__len__()`: operam em $O(1)$.
- `listar()`: percorre do topo à base em $O(n)$ apenas para visualização na UI e nos testes.

Na Fase 2, `Pilha` cumpre dois papéis simultâneos: área de armazenamento temporário de evidências (`_pilha_temporaria`) e pilha de histórico de ações (`_historico: Pilha[AcaoFase2]`) para suportar o mecanismo de `desfazer()`.

### 5.2 `Fila` — FIFO Encadeada (`src/structures/fila.py`)

Implementada sobre `_NoFila(valor, proximo)` com ponteiros explícitos `_inicio` e `_fim` e contador `_tamanho`:

- `enqueue(valor)`: insere no fim em $O(1)$; se vazia, `_inicio = _fim = novo_no`; caso contrário, encadeia `_fim.proximo = novo_no` e atualiza `_fim`.
- `dequeue()`: remove da frente em $O(1)$; retorna `None` com segurança se vazia; quando o último elemento é removido (`_inicio is None`), zera também `_fim = None`, garantindo reutilização segura após esvaziamento.
- `front()` / `peek()`, `is_empty()`, `tamanho` e `__len__()`: operam em $O(1)$.

Além de gerenciar a chegada de evidências na Fase 2, a `Fila` própria é utilizada obrigatoriamente como fronteira da Busca em Largura (`buscar_bfs`).

### 5.3 `ListaDuplamenteLigada` (`src/structures/lista_ligada.py`)

Implementada sobre `_NoDuplo(valor, anterior, proximo)` com ponteiros `_inicio`, `_fim` e `_tamanho`.

**Justificativa pela Lista Duplamente Ligada (em vez de simplesmente ligada):**

1. **Remoção no fim em $O(1)$ para o `desfazer()` da Fase 2:** na Central de Triagem, evidências válidas são apensadas ao final da trilha de custódia (`inserir_fim`). Ao acionar `desfazer()` após uma inserção na lista (`ACAO_FILA_PARA_LISTA` ou `ACAO_PILHA_PARA_LISTA`), é necessário remover exatamente o último nó inserido (`remover_fim`). Em uma lista simplesmente ligada, encontrar o penúltimo nó exigiria percurso linear $O(n)$; com ponteiro `anterior` em `_NoDuplo`, `remover_fim()` executa em tempo constante $O(1)$.
2. **Desacoplamento direto e acesso otimizado por índice:** `remover_valor(valor)` religa diretamente `atual.anterior` e `atual.proximo` sem manter variável auxiliar de nó anterior; `_no_no_indice(indice)` percorre a partir de `_inicio` se `indice <= tamanho // 2` ou a partir de `_fim` caso contrário, reduzindo pela metade o deslocamento no pior caso.
3. **Auditoria bidirecional:** os métodos `percorrer()` e `percorrer_reverso()` permitem verificar nos testes unitários a consistência simétrica dos ponteiros `proximo` e `anterior` após cada inserção ou remoção.

As operações `inserir_inicio`, `inserir_fim`, `remover_inicio`, `remover_fim`, `consultar_inicio` e `consultar_fim` operam em $O(1)$; `inserir_em`, `remover_valor`, `buscar`, `__contains__`, `percorrer` e `percorrer_reverso` operam em $O(n)$. Índices inválidos ou valores ausentes retornam `False` / `None` / `-1` sem corromper a lista.

### 5.4 `ArvoreAVL` (`src/structures/avl.py`)

A Árvore Binária de Busca Auto-Balanceada (`ArvoreAVL[K, V]`) foi implementada sobre `NoAVL(chave, valor, esquerda, direita, altura)` e o registro imutável `RegistroRotacao`:

- **Convenções de altura e balanceamento:**
  - Árvore/subárvore vazia (`None`) possui altura `0`; nó folha possui altura `1`.
  - Altura atualizada em `_atualizar_altura(no)`: $h(u) = 1 + \max(h(u.\text{esq}),\, h(u.\text{dir}))$.
  - Fator de Balanceamento em `fator_balanceamento(no)`: $FB(u) = h(u.\text{esq}) - h(u.\text{dir})$.
  - Invariante mantida após toda inserção (verificável por `validar_invariantes()`): $-1 \le FB(u) \le 1$ para todos os nós $u$ da árvore.
- **Inserção e rejeição de duplicatas:** `inserir(chave, valor)` desce recursivamente pela propriedade BST; se `chave == no.chave`, retorna `False` sem modificar nós nem acionar rebalanceamento; ao retornar da recursão após uma inserção efetiva, invoca `_balancear(no)` em cada ancestral do caminho.
- **As 4 rotações de balanceamento:**
  - **Caso LL (`FB > 1` e `FB(no.esquerda) >= 0`):** chama `rotacao_simples_direita(no)` (`_rotacionar_direita_primitiva`), promovendo `no.esquerda` a nova raiz da subárvore.
  - **Caso LR (`FB > 1` e `FB(no.esquerda) < 0`):** chama `rotacao_dupla_direita(no)`, executando `_rotacionar_esquerda_primitiva(no.esquerda)` seguida de `_rotacionar_direita_primitiva(no)`.
  - **Caso RR (`FB < -1` e `FB(no.direita) <= 0`):** chama `rotacao_simples_esquerda(no)` (`_rotacionar_esquerda_primitiva`), promovendo `no.direita` a nova raiz da subárvore.
  - **Caso RL (`FB < -1` e `FB(no.direita) > 0`):** chama `rotacao_dupla_esquerda(no)`, executando `_rotacionar_direita_primitiva(no.direita)` seguida de `_rotacionar_esquerda_primitiva(no)`.
- **Busca, percurso e instrumentação:** `buscar(chave)` realiza busca binária iterativa em $O(\log n)$ retornando `NoAVL` ou `None`; `contem(chave)` verifica pertencimento; `em_ordem()` / `chaves_em_ordem()` retornam as entradas ordenadas; `obter_metricas()` expõe `total_nos`, `altura`, `total_rotacoes`, `rotacoes_por_tipo` (`LL`, `RR`, `LR`, `RL`) e `historico_rotacoes`; `renderizar_ascii()` imprime cada nó com marcador de posição (`[R]`, `[E]`, `[D]`), chave, altura (`h`) e fator de balanceamento (`FB`).

### 5.5 Evidência Técnica Real da Árvore AVL (`docs/resultados/evidencia_avl.txt`)

Abaixo reproduz-se integralmente a saída gerada por `gerar_demonstracao_tecnica_avl()` e gravada em [docs/resultados/evidencia_avl.txt](resultados/evidencia_avl.txt), comprovando as quatro rotações (árvore antes da inserção gatilho, subárvore desbalanceada com $|FB| = 2$ imediatamente antes da rotação e árvore rebalanceada com $|FB| \le 1$ imediatamente após a rotação) e as buscas por chave existente e inexistente:

```text
========================================================================
EVIDÊNCIA TÉCNICA DA ÁRVORE AVL PRÓPRIA — URNA LÓGICA (VERÍDIA, 2042)
========================================================================

1. DEMONSTRAÇÃO DAS 4 ROTAÇÕES DE BALANCEAMENTO (LL, RR, LR, RL)
------------------------------------------------------------------------

=== CASO LL ===
Cenário: Inserção decrescente à esquerda -> Rotação simples à direita (LL).
Sequência inserida: [30, 20, 10] (chave gatilho: 10)
Altura final: 2 | Total de rotações: 1 | Contadores: {'LL': 1, 'RR': 0, 'LR': 0, 'RL': 0}

[Árvore antes da inserção da chave gatilho]
[R] 30 (h=2, FB=1)
└── [E] 20 (h=1, FB=0)

[Subárvore imediatamente ANTES da rotação (desbalanceada, |FB| = 2)]
[R] 30 (h=3, FB=2)
└── [E] 20 (h=2, FB=1)
    └── [E] 10 (h=1, FB=0)

[Árvore imediatamente APÓS a rotação (balanceada, |FB| <= 1)]
[R] 20 (h=2, FB=0)
├── [E] 10 (h=1, FB=0)
└── [D] 30 (h=1, FB=0)
Log de rotação: Rotação simples à direita (LL) no pivô 30 (FB=2) -> nova raiz da subárvore: 20.

=== CASO RR ===
Cenário: Inserção crescente à direita -> Rotação simples à esquerda (RR).
Sequência inserida: [10, 20, 30] (chave gatilho: 30)
Altura final: 2 | Total de rotações: 1 | Contadores: {'LL': 0, 'RR': 1, 'LR': 0, 'RL': 0}

[Árvore antes da inserção da chave gatilho]
[R] 10 (h=2, FB=-1)
└── [D] 20 (h=1, FB=0)

[Subárvore imediatamente ANTES da rotação (desbalanceada, |FB| = 2)]
[R] 10 (h=3, FB=-2)
└── [D] 20 (h=2, FB=-1)
    └── [D] 30 (h=1, FB=0)

[Árvore imediatamente APÓS a rotação (balanceada, |FB| <= 1)]
[R] 20 (h=2, FB=0)
├── [E] 10 (h=1, FB=0)
└── [D] 30 (h=1, FB=0)
Log de rotação: Rotação simples à esquerda (RR) no pivô 10 (FB=-2) -> nova raiz da subárvore: 20.

=== CASO LR ===
Cenário: Inserção em joelho esquerda-direita -> Rotação dupla à direita (LR).
Sequência inserida: [30, 10, 20] (chave gatilho: 20)
Altura final: 2 | Total de rotações: 1 | Contadores: {'LL': 0, 'RR': 0, 'LR': 1, 'RL': 0}

[Árvore antes da inserção da chave gatilho]
[R] 30 (h=2, FB=1)
└── [E] 10 (h=1, FB=0)

[Subárvore imediatamente ANTES da rotação (desbalanceada, |FB| = 2)]
[R] 30 (h=3, FB=2)
└── [E] 10 (h=2, FB=-1)
    └── [D] 20 (h=1, FB=0)

[Árvore imediatamente APÓS a rotação (balanceada, |FB| <= 1)]
[R] 20 (h=2, FB=0)
├── [E] 10 (h=1, FB=0)
└── [D] 30 (h=1, FB=0)
Log de rotação: Rotação dupla à direita (LR) no pivô 30 (FB=2) -> nova raiz da subárvore: 20.

=== CASO RL ===
Cenário: Inserção em joelho direita-esquerda -> Rotação dupla à esquerda (RL).
Sequência inserida: [10, 30, 20] (chave gatilho: 20)
Altura final: 2 | Total de rotações: 1 | Contadores: {'LL': 0, 'RR': 0, 'LR': 0, 'RL': 1}

[Árvore antes da inserção da chave gatilho]
[R] 10 (h=2, FB=-1)
└── [D] 30 (h=1, FB=0)

[Subárvore imediatamente ANTES da rotação (desbalanceada, |FB| = 2)]
[R] 10 (h=3, FB=-2)
└── [D] 30 (h=2, FB=1)
    └── [E] 20 (h=1, FB=0)

[Árvore imediatamente APÓS a rotação (balanceada, |FB| <= 1)]
[R] 20 (h=2, FB=0)
├── [E] 10 (h=1, FB=0)
└── [D] 30 (h=1, FB=0)
Log de rotação: Rotação dupla à esquerda (RL) no pivô 10 (FB=-2) -> nova raiz da subárvore: 20.

========================================================================
2. DEMONSTRAÇÃO DE BUSCA NA AVL (CHAVE EXISTENTE E CHAVE INEXISTENTE)
========================================================================

[Árvore AVL de Consulta — 5 chaves fictícias inseridas]
[R] 20 (h=3, FB=-1)
├── [E] 10 (h=1, FB=0)
└── [D] 40 (h=2, FB=0)
    ├── [E] 30 (h=1, FB=0)
    └── [D] 50 (h=1, FB=0)

Busca por chave EXISTENTE (30):
  - Encontrada: True
  - Valor associado: VRD-SEC-030
  - Altura do nó: 1
  - Fator de balanceamento (FB): 0

Busca por chave INEXISTENTE (99):
  - Encontrada: False
  - Valor associado: None
```

---

## 6. Implementação e Comparação dos Algoritmos

### 6.1 Algoritmos de Ordenação (`src/algorithms/ordenacao.py`)

Todos os três algoritmos recebem `(itens: Sequence[T], key: KeyFn[T] | None = None)`, preservam a imutabilidade da sequência original, pré-calculam os pares `(chave_fn(item), item)` uma única vez por elemento e retornam um objeto `ResultadoOrdenacao(algoritmo, dados_ordenados, tempo_ms, comparacoes, movimentacoes)` cronometrado com `time.perf_counter()`.

- **Bubble Sort (`bubble_sort`):** percorre adjacências com comparação estrita `>` (garantindo estabilidade) e utiliza o sinalizador `houve_troca` para parada antecipada quando o lote já está ordenado (reduzindo o melhor caso para $O(n)$ comparações e `0` movimentações).
- **Merge Sort (`merge_sort`):** aplica divisão e conquista recursiva particionando ao meio (`meio = len(sublista) // 2`) e combinando em `_intercalar` com condição `<=`, preservando a ordem relativa de registros empatados (estabilidade) e garantindo $O(n \log n)$ em todos os casos.
- **Quick Sort (`quick_sort`):** utiliza **pivô central** (`sublista[len(sublista) // 2][0]`) para evitar degeneração quadrática em vetores já ordenados ou em ordem inversa, aliado a **particionamento em 3 vias** (`menores`, `iguais`, `maiores`). Essa escolha oferece estabilidade mesmo na presença de chaves repetidas e excelente comportamento quando há muitos empates.

**Chave Composta e Uso na Fase 5:**  
Na Fase 1 e nos benchmarks, os registros de Verídia são ordenados prioritariamente pela chave composta `zona -> secao -> timestamp` (`Registro.chave_composta()`). Como os três algoritmos implementados são estáveis, os testes verificam que, mesmo em lotes contendo empates exatos nos três atributos simultaneamente, Bubble, Merge e Quick Sort produzem **exatamente a mesma sequência final de `id_registro`**.

Na **Fase 5 (`Fase5AuditoriaFinal.executar_auditoria_completa`)**, além da ordenação do lote de registros (Etapa 1), os itens consolidados do relatório de auditoria (`ItemEvidenciaRelatorio`, correspondentes às execuções BFS e DFS nos dois cenários) são ordenados obrigatoriamente por **`merge_sort` ou `quick_sort` próprios** (`ALGORITMOS_ORDENACAO_RELATORIO`), atendendo ao requisito de ordenação do relatório final segundo critérios configuráveis (`custo_energia`, `tempo_ms`, `estados_explorados`, `passos` ou `avl_total_rotacoes`). Nos benchmarks com `seed = 2042`, o relatório foi ordenado por `merge_sort` (critério `custo_energia`: 4 comparações, 8 movimentações, `0,0130 ms`).

### 6.2 Busca em Largura — BFS (`buscar_bfs` em `src/algorithms/busca.py`)

A função `buscar_bfs(estado_inicial, eh_objetivo, gerar_sucessores, controlador_visitados=None)` emprega obrigatoriamente a classe própria `Fila[Estado]` (`src/structures/fila.py`) para gerenciar a fronteira e `ControladorVisitadosAVL()` (apoiado na `ArvoreAVL` própria) como controlador padrão de estados visitados:

1. Registra `estado_inicial.chave_estado()` na AVL e executa `fila.enqueue(estado_inicial)`.
2. Enquanto `not fila.is_empty()`, retira o estado mais antigo (`atual = fila.dequeue()`), registra em `ordem_visita` e testa `eh_objetivo(atual)`.
3. Caso não seja objetivo, invoca `gerar_sucessores(atual)`. Para cada sucessor `(acao, proximo)`, verifica `visitados.contem(chave_proximo)` na AVL em $O(\log m)$: se já existir, incrementa `estados_repetidos_evitados` e descarta; se novo, insere na AVL, anota `arvore_busca[proximo] = (atual, acao)`, enfileira `proximo` e atualiza `tamanho_max_fila`.
4. Ao encontrar `estado_final`, reconstrói a solução percorrendo os ponteiros de pai em `_reconstruir_caminho`.

**Propriedade de otimalidade e limitação em grafos ponderados:**  
Como a `Fila` (FIFO) expande todos os estados à distância $d$ (em número de transições) antes de expandir qualquer estado à distância $d + 1$, a BFS **garante encontrar o caminho com o menor número de arestas (passos)** sempre que o espaço de estados for finito e existir solução (equivalente a grafos não ponderados ou com custos unitários iguais). Contudo, **a BFS não garante o menor custo acumulado em grafos ponderados** com custos de aresta heterogêneos (como no mapa de Verídia, onde os custos variam entre `1`, `2` e `3`): um caminho com 3 arestas de custo `1` (custo total `3`) pode ser encontrado *depois* de um caminho de 2 arestas de custo `3` (custo total `6`). Para garantir otimalidade em custo de energia sob pesos positivos arbitrários, seria necessário empregar Busca de Custo Uniforme (Dijkstra) com fila de prioridade ou A*.

### 6.3 Busca em Profundidade Recursiva — DFS (`buscar_dfs_recursiva` em `src/algorithms/busca.py`)

A DFS é implementada estritamente por recursão na função interna `_dfs(atual: Estado, profundidade: int) -> Estado | None`, registrando `tamanho_max_estrutura` como a profundidade máxima da pilha de chamadas recursivas (raiz na profundidade `1`) e utilizando `ControladorVisitadosAVL` para impedir ciclos. Os elementos formais da recursão estão explicitamente delimitados em `src/algorithms/busca.py` (linhas 352–389):

- **Caso-base (sucesso):** logo após registrar `atual` na AVL e em `ordem_visita`, verifica `if eh_objetivo(atual): return atual`, encerrando a descida recursiva imediatamente ao atingir o objetivo.
- **Chamada recursiva:** ao iterar sobre os sucessores gerados por `gerar_sucessores(atual)` que ainda não constam na AVL (`not visitados.contem(chave_proximo)`), registra a relação de paternidade em `arvore_busca[proximo] = (atual, acao)` e aprofunda com `encontrado = _dfs(proximo, profundidade + 1)`.
- **Condição de retorno (propagação do objetivo):** `if encontrado is not None: return encontrado` interrompe os demais ramos irmãos e propaga o estado-solução de volta até a chamada raiz `_dfs(estado_inicial, 1)`.
- **Caso-base / Condição de retorno (esgotamento do ramo — *backtracking*):** quando todos os sucessores de `atual` já foram visitados ou explorados sem sucesso, executa `return None`, desempilhando a chamada e devolvendo o controle ao estado pai para testar o próximo sucessor.

### 6.4 Crescimento da Árvore de Busca e Explosão do Espaço de Estados

No problema de Verídia, o espaço de estados não é limitado a $|V|$ vértices físicos, mas sim ao produto cartesiano entre vértices e subconjuntos alcançáveis de pistas/portas, com cota teórica $O(|V| \cdot 2^{|P| + |D|})$, onde $|P|$ é o número de pistas e $|D|$ o de portas controladas. Na ausência de controle de visitados, ciclos como `A -> B -> F -> A` gerariam uma árvore de busca infinita com crescimento exponencial $O(b^d)$ (fator de ramificação médio $b$ e profundidade $d$).

A integração da `ArvoreAVL` corta drasticamente esse crescimento:

- Na **BFS**, a fronteira cresce em largura nível a nível, exigindo mais memória de fila (`tamanho_max_estrutura = 49` no Cenário Expandido, com `223` nós na AVL e `434` estados repetidos evitados), mas retornando o trajeto mínimo em passos (`9` passos no Expandido).
- Na **DFS Recursiva**, a memória ativa cresce apenas proporcionalmente à profundidade do ramo corrente (`tamanho_max_estrutura = 28`, `129` nós na AVL e `180` repetidos evitados), executando mais rápido no Cenário Expandido (`4,0937 ms` vs. `6,9590 ms`), porém podendo seguir desvios longos antes de alcançar o destino (`26` passos e custo `54` de energia, contra `9` passos e custo `21` da BFS).

---

## 7. Estratégia e Resultados dos Testes

A validação do projeto foi conduzida de forma incremental por sprint em seis módulos de testes automatizados com `pytest`, cobrindo testes unitários de modelos e estruturas, testes de regras de jogo, testes de integração ponta a ponta (modo manual vs. solver), testes da interface gráfica (`AppTest` + renderizadores claro/escuro) e **testes de auditoria estática via AST** (`ast.parse` / `ast.walk`) que verificam automaticamente todos os arquivos de `src/` quanto à proibição de `sorted()`, `.sort()`, `collections.deque`, `queue.Queue`, `networkx` e uso indevido de `set`/`dict` ou `list` nativa nas estruturas próprias.

### 7.1 Resumo dos Arquivos de Teste

| Arquivo | Qtd. de Testes | Escopo Principal Validado |
|---|---:|---|
| `tests/test_fase1.py` | 36 | Validações de `Registro`, `chave_composta()`, determinismo por `seed`, `embaralhar_fisher_yates`, `bubble_sort`, `merge_sort` e `quick_sort` em todos os casos-limite, estabilidade/equivalência com empates e auditoria AST contra `sorted()`/`.sort()`. |
| `tests/test_fase2.py` | 17 | Operações e casos-limite de `Pilha`, `Fila` e `ListaDuplamenteLigada` (verificando ponteiros bidirecionais), regras da `Fase2Triagem`, conservação de evidências, jogadas inválidas sem corrupção, múltiplos `desfazer()`, vitória dinâmica customizada e auditoria AST/runtime contra `deque`, `Queue` e `list` interna. |
| `tests/test_fase3.py` | 15 | `Grafo` (vértice isolado, prevenção de vizinhos repetidos, arestas condicionais), `Estado` (normalização canônica e comparabilidade), `buscar_bfs` e `buscar_dfs_recursiva` (destino inalcançável, ciclos, ordem exata em árvore conhecida, controlador injetável), rejeição do atalho bloqueado `A -> F -> H`, revisita ao mesmo vértice com pista distinta, modo manual (bloqueio, energia, reinício) e auditoria AST (sem `networkx`, `Fila` própria na BFS e recursão + marcadores na DFS). |
| `tests/test_fase4.py` | 14 | `ArvoreAVL` vazia, buscas existente/inexistente, rejeição de duplicados, renderização ASCII (`h` e `FB`), inserções crescentes/decrescentes/mistas, testes dedicados às 4 rotações (`LL`, `RR`, `LR`, `RL`), integração `Estado` + `ControladorVisitadosAVL` + BFS/DFS, desafio interativo e prova completa da `Fase4CofreEstados`, `gerar_demonstracao_tecnica_avl()` e auditoria AST/runtime da AVL. |
| `tests/test_fase5.py` | 13 | Controlador `Fase1ArquivoEmbaralhado`, topologia e bloqueios dos dois cenários (Padrão 8 vértices e Expandido 14 vértices), integração modo manual vs. BFS/DFS nos dois cenários, auditoria completa da Fase 5 com ordenação própria do relatório (`merge_sort` e `quick_sort` em 3 critérios), conquista dos 5 Selos e reinício independente (RF02), geração de todos os arquivos de `benchmarks.py` e auditoria AST da Sprint 5. |
| `tests/test_ui.py` | 5 | Renderização de visualizações nos temas claro e escuro (tabuleiro Fase 2 vazio e preenchido, barra de energia, AVL vazia/populada/desbalanceada, Raio-X do Estado), especificação ECharts dos mapas Padrão (8v) e Expandido (14v), gráficos comparativos e navegação ponta a ponta da interface Streamlit via `AppTest`. |
| **Total** | **100** | **100 testes aprovados (100% de aprovação)** |

### 7.2 Tabela de Cobertura de Casos-Limite

| Categoria / Caso-Limite | Onde é Testado | Comportamento Verificado |
|---|---|---|
| Coleção vazia (`[]`, pilha/fila/lista/AVL vazias) | `test_fase1.py`, `test_fase2.py`, `test_fase4.py`, `test_ui.py` | Retorno seguro (`[]`, `None`, `False`, altura `0`, `0` comparações e fallback visual amigável na UI) sem exceções |
| 1 único elemento e reutilização após esvaziar | `test_fase1.py`, `test_fase2.py` | Restauração correta de `_topo`, `_inicio` e `_fim` e integridade na ordenação |
| Entrada já ordenada e ordem inversa | `test_fase1.py`, `test_fase4.py` | Bubble faz `0` movimentações quando ordenado; Quick não degenera; AVL mantém altura $\le 6$ para 31 chaves ordenadas |
| Valores duplicados e empates na chave composta | `test_fase1.py`, `test_fase2.py`, `test_fase4.py` | Estabilidade idêntica entre Bubble/Merge/Quick; remoção apenas da 1ª ocorrência na lista; AVL rejeita duplicatas sem alterar nós/rotações |
| Entradas e índices inválidos | `test_fase1.py`, `test_fase2.py`, `test_fase3.py`, `test_fase5.py` | `ValueError` em construtores de modelo/grafo e `(False, msg)` sem corrupção nos controladores de fase |
| Vértice isolado, destino inalcançável e ciclos | `test_fase3.py` | BFS e DFS encerram sem loop infinito (`encontrou=False` ou caminho válido sem revisitar chaves) |
| Portas bloqueadas e energia insuficiente | `test_fase3.py`, `test_fase5.py` | Recusa com diagnóstico explícito e rejeição do atalho ilegal `A -> F -> H` / entrada em `N` sem `pista_selo_cofre` |
| Mesmo vértice com pistas distintas vs. estado equivalente | `test_fase3.py`, `test_fase4.py` | Chaves distintas aceitas na AVL (`F` sem pista vs. `F` com pista); equivalente barrado via `avl.contem` |
| As 4 rotações de balanceamento (`LL`, `RR`, `LR`, `RL`) | `test_fase4.py`, `test_ui.py` | Contadores unitários exatos, snapshots ASCII/SVG antes (`|FB|=2`) e depois (`|FB|<=1`) e `validar_invariantes() == True` |
| Equivalência Modo Manual vs. Solver, UI Claro/Escuro e RF02 | `test_fase5.py`, `test_ui.py` | Todo passo do solver é aceito em `mover_manual()`; reiniciar uma fase preserva os selos das outras 4; todas as telas e fases renderizam sem exceção no `AppTest` |

### 7.3 Saída Resumida Real do `pytest -v`

A execução real da suíte completa no ambiente virtual do projeto produziu **100 testes aprovados em 28,48 segundos**, sem falhas ou alertas de erro:

```text
============================= test session starts =============================
platform win32 -- Python 3.14.5, pytest-9.2.0, pluggy-1.7.0 -- D:\Home\urna-logica-veridia\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: D:\HOME\urna-logica-veridia
configfile: pytest.ini
testpaths: tests
plugins: anyio-4.16.0
collecting ... collected 100 items

tests/test_fase1.py (36 testes) ....................................... PASSED [  1% -  36%]
tests/test_fase2.py (17 testes) ....................................... PASSED [ 37% -  53%]
tests/test_fase3.py (15 testes) ....................................... PASSED [ 54% -  68%]
tests/test_fase4.py (14 testes) ....................................... PASSED [ 69% -  82%]
tests/test_fase5.py (13 testes) ....................................... PASSED [ 83% -  95%]
tests/test_ui.py    ( 5 testes) ....................................... PASSED [ 96% - 100%]

============================ 100 passed in 28.48s =============================
```

---

## 8. Análise de Complexidade e Desempenho

### 8.1 Ambiente de Execução e Reprodutibilidade

Todos os experimentos de `src/game/benchmarks.py` foram executados de forma 100% local e reproduzível com **`seed = 2042`** no seguinte ambiente real coletado via Python:

- **Sistema Operacional:** Windows 11 (`Windows-11-10.0.26300-SP0`, arquitetura 64 bits `AMD64`)
- **Processador:** `Intel(R) Core(TM) i7-10510U CPU @ 1.80GHz` (`Intel64 Family 6 Model 142 Stepping 12, GenuineIntel`, 8 threads lógicas)
- **Memória RAM:** 16 GB nominais (`15,79 GB` / `16.952.967.168 bytes` físicos reportados via `GlobalMemoryStatusEx`)
- **Interpretador Python:** `Python 3.14.5` (`tags/v3.14.5:5607950`, MSC v.1944 64 bit AMD64)
- **Bibliotecas no ambiente virtual (`.venv`):** `streamlit 1.67.0`, `pytest 9.2.0`, `matplotlib 3.11.2`

### 8.2 Complexidade Teórica (Big-O) das Estruturas e Algoritmos

Na tabela abaixo, $n$ denota o número de elementos na estrutura/vetor; $V$ e $E$ representam vértices e arestas do grafo; $S$ e $T$ representam o número de estados alcançáveis e transições exploradas no espaço de estados ($S \le |V| \cdot 2^{|P|+|D|}$).

| Componente | Operação / Algoritmo | Melhor Caso | Caso Médio | Pior Caso | Espaço Auxiliar |
|---|---|---|---|---|---|
| `Pilha` | `push`, `pop`, `peek`, `is_empty` | $O(1)$ | $O(1)$ | $O(1)$ | $O(n)$ total |
| `Fila` | `enqueue`, `dequeue`, `front`, `is_empty` | $O(1)$ | $O(1)$ | $O(1)$ | $O(n)$ total |
| `ListaDuplamenteLigada` | `inserir/remover_inicio`, `inserir/remover_fim` | $O(1)$ | $O(1)$ | $O(1)$ | $O(n)$ total |
| `ListaDuplamenteLigada` | `buscar`, `remover_valor`, `inserir_em` | $O(1)$ | $O(n)$ | $O(n)$ | $O(1)$ auxiliar |
| `Grafo` (Lista Adj.) | `adicionar_vertice`, `existe_vertice` | $O(1)$ | $O(1)$ | $O(1)$ | $O(V + E)$ total |
| `Grafo` (Lista Adj.) | `obter_vizinhos(v)` / `existe_aresta(u, v)` | $O(1)$ | $O(\deg(v))$ | $O(\deg(v))$ | $O(\deg(v))$ cópia |
| `ArvoreAVL` | `buscar`, `contem`, `inserir` (+ rotações) | $O(1)$ | $O(\log n)$ | $O(\log n)$ | $O(\log n)$ pilha / $O(n)$ nós |
| `ArvoreAVL` | `em_ordem`, `validar_invariantes` | $O(n)$ | $O(n)$ | $O(n)$ | $O(n)$ |
| `embaralhar_fisher_yates` | Embaralhamento determinístico | $O(n)$ | $O(n)$ | $O(n)$ | $O(n)$ |
| `bubble_sort` | Ordenação estável (parada antecipada) | $O(n)$ | $O(n^2)$ | $O(n^2)$ | $O(n)$ (pares chave-item) |
| `merge_sort` | Ordenação estável (divisão e conquista) | $O(n \log n)$ | $O(n \log n)$ | $O(n \log n)$ | $O(n)$ |
| `quick_sort` | Ordenação estável (pivô central, 3 vias) | $O(n)$ (todas iguais) / $O(n \log n)$ | $O(n \log n)$ | $O(n^2)$ | $O(n)$ (sublistas) |
| `buscar_bfs` (+ AVL) | Busca em largura no espaço de estados | $O(1)$ | $O((S + T) \log S)$ | $O((S + T) \log S)$ | $O(S)$ (Fila + AVL + árvore) |
| `buscar_dfs_recursiva` (+ AVL) | Busca em profundidade recursiva | $O(1)$ | $O((S + T) \log S)$ | $O((S + T) \log S)$ | $O(S)$ (AVL + árvore + pilha recursiva $O(d_{\max})$) |

> **Observação sobre o fator $\log S$ nas buscas:** diferentemente de implementações baseadas em tabelas *hash* ($O(1)$ amortizado), o uso da `ArvoreAVL` própria como conjunto de visitados confere custo determinístico garantido de $O(\log S)$ em toda consulta `contem` e inserção `inserir`, sem risco de degeneração por colisões de *hash*.

### 8.3 Resultados Experimentais — Ordenação (`seed = 2042`)

Critério avaliado: chave composta `(zona, secao, timestamp)` sobre lotes fictícios gerados por `gerar_registros(N, seed=2042, embaralhar=True)` (dados extraídos de [docs/resultados/resumo_benchmarks.md](resultados/resumo_benchmarks.md)):

| Tamanho ($N$) | Algoritmo | Tempo (ms) | Comparações | Movimentações |
|---:|---|---:|---:|---:|
| 50 | Bubble Sort | 0,2554 | 1.222 | 636 |
| 50 | Merge Sort | 0,1105 | 227 | 286 |
| 50 | Quick Sort | 0,0884 | 389 | 263 |
| 200 | Bubble Sort | 4,1158 | 19.879 | 9.914 |
| 200 | Merge Sort | 0,5061 | 1.278 | 1.544 |
| 200 | Quick Sort | 0,5226 | 2.726 | 1.851 |
| 500 | Bubble Sort | 23,8714 | 123.804 | 63.829 |
| 500 | Merge Sort | 1,5996 | 3.863 | 4.488 |
| 500 | Quick Sort | 2,0777 | 7.571 | 4.909 |

![Comparativo de Algoritmos de Ordenação — Bubble vs. Merge vs. Quick Sort](resultados/benchmark_ordenacao.png)

**Relação entre teoria e experimento (Ordenação):**

- **Crescimento quadrático do Bubble Sort:** quando $N$ cresce $10\times$ (de 50 para 500), o número de comparações do Bubble Sort cresce **$101{,}3\times$** (de 1.222 para 123.804, muito próximo do limite teórico $N(N-1)/2 = 124.750$), as movimentações crescem **$100{,}4\times$** (636 para 63.829, metade do número de pares, coerente com permutação aleatória) e o tempo cresce **$93{,}5\times$** (`0,2554 ms` para `23,8714 ms`), confirmando experimentalmente $\Theta(n^2)$.
- **Escalabilidade $O(n \log n)$ de Merge Sort e Quick Sort:** ao passar de $N = 50$ para $N = 500$ ($10\times$), as comparações do Merge Sort crescem apenas **$17{,}0\times$** (227 para 3.863) e o tempo **$14{,}5\times$** (`0,1105 ms` para `1,5996 ms`), tornando-se **$14{,}9\times$ mais rápido** que o Bubble Sort em $N = 500$. O Quick Sort apresenta tempo **$11{,}5\times$ menor** que o Bubble Sort em $N = 500$ (`2,0777 ms`).
- **Por que Merge Sort superou Quick Sort em $N = 200$ e $N = 500$?** Na implementação estável de 3 vias do `quick_sort`, cada elemento com chave $\ge \text{pivô}$ executa duas comparações (`<` e `>`), resultando em quase o dobro de comparações em relação ao `merge_sort` (7.571 vs. 3.863 em $N = 500$), além da criação de três sublistas auxiliares por chamada recursiva. Em $N = 50$, o menor número de movimentações (`263` vs. `286`) deu ligeira vantagem ao Quick Sort (`0,0884 ms` vs. `0,1105 ms`), mas a partir de $N = 200$ o menor custo de comparações de tuplas compostas favoreceu o Merge Sort.

### 8.4 Resultados Experimentais — BFS vs. DFS Recursiva com Controle AVL (`seed = 2042`)

Os resultados abaixo foram obtidos por `Fase5AuditoriaFinal.executar_auditoria_completa()` (registrados em [docs/resultados/resumo_benchmarks.md](resultados/resumo_benchmarks.md)), com 100% dos caminhos validados no modo manual (`Fase3MapaSecoes.mover_manual()`) e todas as árvores AVL aprovadas em `validar_invariantes()`:

| Código | Cenário | Algoritmo | Passos | Custo Energia | Estados Visitados | Repetidos Evitados | Tam. Máx. Estrutura | AVL Nós | AVL Altura | AVL Rotações | Tempo (ms) | Manual OK | Caminho |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| `AUD-PADRAO-BFS` | Cenário Padrão — Rede Central (8 vértices) | `bfs` | 4 | 9 | 15 | 26 | 9 | 23 | 6 | 7 | 0,4031 | Sim | `A -> B -> D -> F -> H` |
| `AUD-PADRAO-DFS` | Cenário Padrão — Rede Central (8 vértices) | `dfs_recursiva` | 8 | 17 | 19 | 16 | 12 | 19 | 5 | 6 | 0,3251 | Sim | `A -> B -> D -> B -> A -> C -> E -> G -> H` |
| `AUD-EXPANDIDO-BFS` | Cenário Expandido — Complexo Metropolitano (14 vértices) | `bfs` | 9 | 21 | 178 | 434 | 49 | 223 | 9 | 116 | 6,9590 | Sim | `A -> B -> D -> F -> E -> J -> K -> G -> H -> N` |
| `AUD-EXPANDIDO-DFS` | Cenário Expandido — Complexo Metropolitano (14 vértices) | `dfs_recursiva` | 26 | 54 | 129 | 180 | 28 | 129 | 8 | 75 | 4,0937 | Sim | `A -> B -> I -> D -> B -> A -> C -> J -> E -> C -> A -> B -> I -> D -> F -> H -> F -> A -> C -> J -> K -> G -> H -> L -> H -> M -> N` |

- **Ordenação do Relatório (Requisito 9.3):** `merge_sort` próprio (critério `custo_energia`, `4` comparações, `8` movimentações, `0,0130 ms`).
- **Trilha de Custódia Validada (Fase 2):** `E2 -> E4 -> E1 -> E6`.
- **Consistência Geral da Auditoria:** `APROVADA`.

![Comparativo BFS vs. DFS Recursiva com Controle AVL nos Cenários Padrão e Expandido](resultados/benchmark_busca_bfs_dfs.png)

**Relação entre teoria e experimento (Busca e AVL):**

1. **Qualidade da solução (passos e energia):** em ambos os cenários, a BFS garantiu o caminho mínimo em número de transições — **4 passos** (custo `9`) no Padrão e **9 passos** (custo `21`) no Expandido — enquanto a DFS, por aprofundar o primeiro vizinho disponível (`A -> B -> ...`), encontrou rotas significativamente mais longas (**8 passos**, custo `17` no Padrão; **26 passos**, custo `54` no Expandido, tangenciando o limite de energia `55`). Observe também que, no Cenário Padrão, a BFS encontrou `A -> B -> D -> F -> H` (4 passos, custo `2+3+2+2 = 9`), enquanto `A -> F -> D -> F -> H` possui os mesmos 4 passos com custo `2+2+2+2 = 8`: isso ilustra concretamente a observação teórica da Seção 6.2 de que a BFS minimiza o **número de arestas**, e não necessariamente a soma de pesos em grafos ponderados.
2. **Compromisso tempo/memória entre BFS e DFS:** ao passar do Cenário Padrão (8 vértices, 2 pistas) para o Expandido (14 vértices, 3 pistas encadeadas), o espaço de estados alcançáveis cresceu drasticamente. A BFS precisou expandir todas as camadas até a profundidade 9 (`178` estados visitados, `223` nós na AVL contando a fronteira descoberta, fila máxima de `49` elementos e tempo de `6,9590 ms`). Já a DFS atingiu uma solução com menos estados explorados (`129`), menor uso de memória (`pilha máxima = 28`) e menor tempo (`4,0937 ms`), porém sacrificando a concisão e o consumo de energia da rota.
3. **Eficácia do balanceamento da Árvore AVL:** uma árvore AVL com $n$ nós tem altura teoricamente limitada por $h < 1{,}44 \log_2(n + 2) - 0{,}328$. Os dados experimentais confirmam estritamente essa cota logarítmica:
   - $n = 19$ (DFS Padrão): limite teórico $\approx 6{,}0$, altura medida **`5`** (`6` rotações);
   - $n = 23$ (BFS Padrão): limite teórico $\approx 6{,}4$, altura medida **`6`** (`7` rotações);
   - $n = 129$ (DFS Expandido): limite teórico $\approx 9{,}8$, altura medida **`8`** (`75` rotações);
   - $n = 223$ (BFS Expandido): limite teórico $\approx 10{,}9$, altura medida **`9`** (`116` rotações).
4. **Poda de estados repetidos:** a AVL impediu **`434`** reexpansões redundantes na BFS Expandida e **`180`** na DFS Expandida (e `26`/`16` no Cenário Padrão), mantendo todas as consultas em $O(\log S)$ e inviabilizando ciclos infinitos.

---

## 9. Uso de IAG e Curadoria Humana

### 9.1 Metodologia em 5 Sprints Guiada por `RULES.md`

O desenvolvimento foi conduzido de forma incremental em **5 sprints**, sempre ancoradas nas restrições explícitas do arquivo `RULES.md` na raiz do repositório:

- **Sprint 1:** modelagem de `Registro`, gerador determinístico por `seed`, Fisher-Yates e algoritmos de ordenação (`bubble_sort`, `merge_sort`, `quick_sort`) + `tests/test_fase1.py`.
- **Sprint 2:** estruturas lineares encadeadas (`Pilha`, `Fila`, `ListaDuplamenteLigada`), regras da Fase 2 com mecanismo de `desfazer()` + `tests/test_fase2.py`.
- **Sprint 3:** `Grafo` (lista de adjacência), modelo imutável `Estado` com chave canônica, `Fase3MapaSecoes`, `buscar_bfs`, `buscar_dfs_recursiva` e controlador desacoplado de visitados + `tests/test_fase3.py`.
- **Sprint 4:** `ArvoreAVL` própria (4 rotações + ASCII), integração via `ControladorVisitadosAVL` na BFS/DFS, `Fase4CofreEstados` e evidências técnicas + `tests/test_fase4.py`.
- **Sprint 5:** `Fase1ArquivoEmbaralhado`, `Fase5AuditoriaFinal` (Cenário Padrão + Cenário Expandido + ordenação própria do relatório), `GerenciadorSessaoJogo` (5 Selos + RF02), interface Streamlit (`src/ui/app.py`), script de benchmarks (`src/game/benchmarks.py`) e testes de integração (`tests/test_fase5.py`).

Em todas as sprints, a curadoria humana consistiu em auditar o código gerado frente ao enunciado e ao `RULES.md`, revisar nomenclaturas e regras de domínio, validar manualmente invariantes e casos-limite via `pytest -v` e garantir conformidade automatizada por meio de testes AST.

### 9.2 Registro Completo de Interações com IAG (`docs/registro_iag.md`)

A tabela abaixo incorpora integralmente todas as interações registradas em [docs/registro_iag.md](registro_iag.md):

| Ferramenta e data | Objetivo do prompt | Trecho/ideia aproveitada | Alterações feitas por você | Como foi validado |
| :--- | :--- | :--- | :--- | :--- |
| Gemini + Antigravity (30/11/2026) | Definir arquitetura modular, stack (Python + Streamlit) e regras de restrição (`RULES.md`) do EP | Separação de pastas (`models`, `structures`, `algorithms`, `game`, `ui`, `tests`) e divisão do projeto em 5 sprints | Adaptação da estrutura para versionamento no GitHub e inclusão das restrições contra uso de funções prontas (`sorted`, `deque`) | Revisão ponto a ponto contra os requisitos funcionais (RF01–RF12) e checklist do enunciado |
| Antigravity (30/11/2026) | Implementar Sprint 1: classe `Registro`, gerador com `seed`, embaralhamento Fisher-Yates e algoritmos Bubble, Merge e Quick Sort | Esqueleto da classe `Registro`, lógica dos 3 algoritmos de ordenação com contagem de comparações/movimentações e bateria inicial de testes | Revisão no formato de `zona`/`secao`, revisão da chave composta | Execução do `pytest tests/test_fase1.py -v` (incluindo casos-limite: vetor vazio, 1 elemento, ordem inversa e empates na chave composta `zona -> secao -> timestamp`) e inspeção manual confirmando ausência de `.sort()`/`sorted()` |
| Antigravity (30/11/2026) | Implementar Sprint 2: estruturas lineares próprias (`Pilha`, `Fila`, `ListaDuplamenteLigada`) com nós encadeados, regras da Fase 2 (Central de Triagem) e testes | Implementação das classes `No`, `Pilha`, `Fila` e `ListaDuplamenteLigada`, lógica de validação da sequência de custódia (`E2 -> E4 -> E1 -> E6`), mecanismo de `desfazer()` e bateria de testes unitários | Auditoria e validação de conformidade com as regras do EP (confirmando ausência de estruturas nativas/prontas e aderência das regras de custódia e reversão) | Execução do `pytest tests/test_fase2.py -v` cobrindo casos-limite e inspeção manual de `pilha.py`, `fila.py`, `lista_ligada.py` e `fase2.py` confirmando uso exclusivo da classe `No` (`valor`, `proximo`/`anterior`) e uso da classe `Pilha` própria no `desfazer()` revertendo movimentações para a pilha temporária e inserções na lista ligada |
| Antigravity (30/11/2026) | Implementar Sprint 3: `Grafo` (lista de adjacência), modelo `Estado`, regras da Fase 3 (Mapa das Seções), `BFS`, `DFS` recursiva e testes | Implementação de `Grafo` com 8+ vértices e 10+ arestas, `Estado` com chave canônica, `buscar_bfs` usando `Fila` própria, `buscar_dfs_recursiva` com caso-base explícito e controlador de visitados desacoplado | Auditoria técnica do espaço de estados, verificação das regras de bloqueio de portas e validação do desacoplamento para futura integração da AVL | Execução do `pytest tests/test_fase3.py -v` (incluindo ciclos, portas bloqueadas e estados distintos na mesma posição) e inspeção manual de `busca.py` confirmando uso da `Fila` própria na BFS, recursão segura na DFS e controlador de visitados isolado |
| Antigravity (30/11/2026) | Implementar Sprint 4: `ArvoreAVL` própria (com as 4 rotações LL, RR, LR, RL), integração da AVL ao controle de visitados da BFS/DFS, Fase 4 (O Cofre dos Estados) e testes | Implementação de `NoAVL`, `ArvoreAVL` com métricas de altura/rotações e `renderizar_ascii()`, adaptador de visitados baseado em AVL na busca e bateria de testes da Fase 4 | Auditoria das rotações de balanceamento, validação da chave canônica de estado na AVL e conferência da remoção de estruturas nativas (`set`/`dict`) no controle de visitados | Execução do `pytest tests/test_fase4.py -v` cobrindo as 4 rotações, buscas existente/inexistente e integração com BFS/DFS, além da inspeção da saída ASCII antes e depois das rotações |
| Antigravity (01/12/2026) | Implementar Sprint 5: Fase 5 (Auditoria Final), interface web em Streamlit, script de benchmarks/gráficos, testes de integração e atualização do `README.md` | Integração das 5 fases, dois cenários de grafo para comparação BFS vs DFS, menu completo em Streamlit (`app.py`), ordenação do relatório final com algoritmo próprio, `benchmarks.py` e `test_fase5.py` | Revisão da separação entre regras de negócio (`src/game/`) e interface (`src/ui/app.py`), conferência dos gráficos/métricas gerados e validação da usabilidade no modo manual e solver | Execução completa do `pytest -v` (incluindo integração manual vs solver), execução de `python -m src.game.benchmarks` e teste prático de ponta a ponta jogando as fases no navegador via `streamlit run src/ui/app.py` |
| Antigravity (01/12/2026) | Gerar o rascunho completo do Relatório Técnico (`docs/relatorio_tecnico.md`) seguindo as 10 seções obrigatórias do EP com os dados reais do projeto | Estruturação das 10 seções, consolidação das métricas de `docs/resultados/`, inserção da evidência técnica da AVL, resumo do `pytest` e cópia da tabela de uso de IAG | Revisão técnica integral do texto, redação autoral dos trechos marcados com `[REVISÃO DO AUTOR]` (dificuldades, limitações, melhorias e conclusão) e ajustes finais antes da exportação para PDF | Conferência cruzada de todos os valores e gráficos com os arquivos gerados por `benchmarks.py`, verificação ponto a ponto contra o checklist da Seção 19 do enunciado e revisão visual do PDF final |
| Antigravity (01/12/2026) | Analisar a viabilidade de melhorar o visual e a diversão da interface gráfica sem violar `RULES.md` e implementar tema claro/escuro alternável com visualizações interativas | Diagnóstico de conformidade com `RULES.md` e auditorias AST, criação de tema dual 100% local (`.streamlit/config.toml`), módulo `src/ui/visualizacoes.py` (tabuleiro visual FIFO/LIFO/Lista, mapa interativo ECharts clicável, replay passo a passo de BFS/DFS, árvore AVL em SVG e gráficos comparativos), gamificação em `src/ui/app.py` e testes de UI (`tests/test_ui.py`) | Escolha pelo tema dual claro/escuro alternável, validação de conformidade contra uso de APIs externas/fontes remotas e conferência da manutenção integral das regras de negócio em `src/game/` | Execução da suíte completa `pytest -v` (100/100 testes aprovados, incluindo todas as verificações AST em `src/` e novos testes de UI com `AppTest`) e validação de execução sem alertas/depreciações no Streamlit |

---

## 10. Dificuldades, Limitações, Melhorias e Conclusão

### 10.1 Dificuldades Enfrentadas e Decisões de Projeto

- **Modelagem da chave canônica de `Estado` sem estruturas prontas:** garantir que a normalização de `pistas_coletadas` e `portas_liberadas` fosse determinística e comparável diretamente na `ArvoreAVL` sem usar `sorted()` nem `.sort()` exigiu implementar a inserção ordenada lexicográfica própria (`_normalizar_tupla_ordenada`) dentro de `src/models/estado.py`, mantendo o isolamento entre `models/` e `algorithms/`.
- **Desacoplamento entre modo manual, solver e AVL:** estruturar o projeto para que a Sprint 3 já operasse com um protocolo de visitados (`ControladorVisitados`) permitiu acoplar a `ArvoreAVL` na Sprint 4 sem reescrever `buscar_bfs` nem `buscar_dfs_recursiva`, além de assegurar que `gerar_sucessores()` fosse a única fonte de verdade compartilhada com `mover_manual()`.
- **Controle de portas assimétricas e evidências visuais da AVL:** na ligação entre setores restritos (`G <-> H`), foi necessário modelar arestas direcionadas assimétricas para que a entrada em `H` exigisse sempre `pista_autenticacao` e a entrada em `G` exigisse sempre `pista_sequencia`. Na `ArvoreAVL`, a captura de *snapshots* ASCII imediatamente antes (`|FB| = 2`) e depois de cada rotação exigiu instrumentação cuidadosa nos métodos de rotação sem impactar a corretude dos ponteiros.
- **Equilíbrio entre interface rica e execução 100% local:** De uma visão técnica, tudo o que foi especificado foi implementado perfeitamente; contudo, na primeira versão em Streamlit o jogo ficou com um aspecto mais engessado e puramente objetivo. Em uma iteração subsequente de refinamento de UI (respeitando integralmente `RULES.md`), o visual foi elevado com tema dual claro/escuro local (`.streamlit/config.toml`), tabuleiro gráfico na Fase 2, mapa clicável em ECharts com replay passo a passo de BFS/DFS na Fase 3 e Árvore AVL em SVG na Fase 4 — embora uma *engine* dedicada de jogos ainda pudesse trazer animações contínuas ainda mais fluidas.

### 10.2 Limitações Conhecidas

1. **Chave canônica sem `energia_restante`:** a chave `ChaveEstado = (posicao_atual, pistas_coletadas, portas_liberadas)` poda eficientemente estados redundantes e ilustra com clareza o enigma da Fase 4. Contudo, em cenários hipotéticos com orçamento de energia muito restrito, se um caminho mais custoso alcançar `(v, P, D)` antes de um caminho mais econômico (caso possível sobretudo na DFS), o estado com maior energia restante será descartado por possuir a mesma chave canônica.
2. **Ausência de otimalidade em custo ponderado na BFS:** conforme analisado nas Seções 6.2 e 8.4, a BFS minimiza o número de transições (passos), mas não garante a menor soma de `custo_energia` quando há arestas de pesos distintos (`1`, `2` e `3`).
3. **Escopo da `ArvoreAVL` sem operação de remoção:** como o conjunto de estados visitados em busca em grafos é estritamente monotônico (estados são apenas inseridos e consultados), implementou-se inserção com as quatro rotações e busca em $O(\log n)$, não sendo necessária a operação de remoção de nós.
4. **Uso de memória auxiliar no `quick_sort` e limite de recursão na DFS:** o particionamento estável em 3 vias aloca listas auxiliares ($O(n)$ em espaço) em vez de operar *in-place*; já a `buscar_dfs_recursiva` herda o limite de profundidade da pilha de chamadas do Python (`sys.getrecursionlimit()`), o que demandaria atenção em espaços de estados com milhares de níveis de profundidade.

### 10.3 Propostas de Melhorias Futuras

- Implementar **Busca de Custo Uniforme (Dijkstra)** com *heap* binário próprio (fila de prioridade) e **Busca A\*** com heurística admissível para encontrar rotas de **custo mínimo de energia** em grafos ponderados, comparando-as com BFS e DFS.
- Estender o controle de visitados para suportar poda sensível à energia (reabrir um estado apenas se revisitado com `energia_restante` estritamente maior) em mapas de orçamento crítico.
- Adicionar operação completa de **remoção com rebalanceamento** na `ArvoreAVL`, ampliando seu reaproveitamento para cenários dinâmicos.
- Permitir importação/exportação de mapas customizados em JSON e evoluir o replay passo a passo da interface para animação contínua temporizada (play/pause) das operações de ordenação e busca.

### 10.4 Conclusão

O desenvolvimento do **Urna Lógica: O Enigma da Eleição de Verídia (2042)** demonstrou, na prática, como a escolha adequada de estruturas de dados e algoritmos determina diretamente a corretude, a escalabilidade e a clareza de um sistema de resolução de problemas. Todas as estruturas exigidas (`Pilha`, `Fila`, `ListaDuplamenteLigada`, `Grafo` e `ArvoreAVL`) e os algoritmos centrais (`Bubble Sort`, `Merge Sort`, `Quick Sort`, `BFS` e `DFS Recursiva`) foram implementados do zero em arquitetura modular, validados por **100 testes automatizados** (incluindo auditoria AST e testes de interface) e avaliados experimentalmente com `seed = 2042` em cenários de complexidade crescente, confirmando integralmente a aderência entre a teoria assintótica (Big-O) e os resultados empíricos.

Ver os conceitos aprendidos em sala de aula aplicados a um programa dá uma dimensão real de que absorvemos um grande conteúdo e de que esses conceitos não ficam somente na base teórica, mas possuem aplicação prática. Mesmo utilizando uma IAG para auxiliar no desenvolvimento, revisar o que ela produziu e manter as regras preestabelecidas faz com que o conhecimento se firme ainda mais — foi uma ótima experiência.
