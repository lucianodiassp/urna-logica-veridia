"""Testes unitários da Sprint 3: Grafo, Estado, BFS, DFS Recursiva e Fase 3."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from src.algorithms.busca import (
    ControladorVisitados,
    RegistroVisitadosTemporario,
    ResultadoBusca,
    buscar_bfs,
    buscar_dfs_recursiva,
)
from src.game.fase3 import (
    DESTINO_PADRAO,
    ENERGIA_INICIAL_PADRAO,
    ORIGEM_PADRAO,
    PISTA_AUTENTICACAO,
    PISTA_SEQUENCIA,
    PORTA_ARQUIVO_OESTE,
    PORTA_CENTRO_VALIDACAO,
    Fase3MapaSecoes,
    criar_mapa_veridia,
    gerar_sucessores,
)
from src.models.estado import ChaveEstado, Estado
from src.structures.grafo import Aresta, Grafo, Vertice


# ---------------------------------------------------------------------------
# Testes da Estrutura Grafo (Lista de Adjacência Própria)
# ---------------------------------------------------------------------------


def test_grafo_vertice_isolado_e_consultas_seguras() -> None:
    grafo = Grafo()
    assert grafo.adicionar_vertice("Z", nome="Setor Isolado", descricao="Sem conexões.") is True
    assert grafo.existe_vertice("Z") is True
    assert grafo.existe_vertice("INEXISTENTE") is False
    assert grafo.existe_aresta("Z", "INEXISTENTE") is False
    assert grafo.obter_vizinhos("Z") == []
    assert grafo.obter_vizinhos("INEXISTENTE") == []
    assert grafo.obter_aresta("Z", "INEXISTENTE") is None
    assert grafo.obter_vertice("INEXISTENTE") is None

    vertice_z = grafo.obter_vertice("Z")
    assert isinstance(vertice_z, Vertice)
    assert vertice_z.nome == "Setor Isolado"
    assert vertice_z.pista_disponivel is None


def test_grafo_prevencao_vizinhos_repetidos_e_vertices_duplicados() -> None:
    grafo = Grafo()
    assert grafo.adicionar_vertice("A", nome="Central", pista_disponivel="pista_x") is True
    assert grafo.adicionar_vertice("B", nome="Arquivo") is True

    assert grafo.adicionar_aresta("A", "B", custo_energia=3) is True
    assert grafo.existe_aresta("A", "B") is True
    assert grafo.existe_aresta("B", "A") is True

    # Tentar reinserir a mesma aresta não pode duplicar vizinhos
    assert grafo.adicionar_aresta("A", "B", custo_energia=3) is False
    assert grafo.adicionar_aresta("B", "A", custo_energia=3) is False
    assert len(grafo.obter_vizinhos("A")) == 1
    assert len(grafo.obter_vizinhos("B")) == 1
    assert grafo.total_arestas == 1

    # Tentar reinserir vértice existente não apaga seus vizinhos
    assert grafo.adicionar_vertice("A", nome="Outro Nome") is False
    assert len(grafo.obter_vizinhos("A")) == 1

    # Alterar a lista retornada por obter_vizinhos não corrompe o grafo interno
    vizinhos_copia = grafo.obter_vizinhos("A")
    vizinhos_copia.clear()
    assert len(grafo.obter_vizinhos("A")) == 1


def test_grafo_validacoes_erros_e_arestas_com_condicao() -> None:
    grafo = Grafo()
    with pytest.raises(ValueError):
        grafo.adicionar_vertice("")

    grafo.adicionar_vertice("A")
    grafo.adicionar_vertice("B")

    with pytest.raises(ValueError):
        grafo.adicionar_aresta("A", "DESCONHECIDO")

    with pytest.raises(ValueError):
        grafo.adicionar_aresta("A", "B", custo_energia=-1)

    assert grafo.adicionar_aresta(
        "A",
        "B",
        custo_energia=4,
        condicao_pista="pista_selagem",
        porta_id="porta_b",
    ) is True
    aresta = grafo.obter_aresta("A", "B")
    assert isinstance(aresta, Aresta)
    assert aresta.custo_energia == 4
    assert aresta.condicao_pista == "pista_selagem"
    assert aresta.porta_id == "porta_b"


def test_grafo_destino_inalcancavel_bfs_e_dfs() -> None:
    grafo = Grafo()
    for v in ("A", "B", "C", "ISOLADO"):
        grafo.adicionar_vertice(v)
    grafo.adicionar_aresta("A", "B", custo_energia=1)
    grafo.adicionar_aresta("B", "C", custo_energia=1)

    estado_inicial = Estado(posicao_atual="A", energia_restante=20)
    sucessores_fn = lambda est: gerar_sucessores(est, grafo)
    objetivo_fn = lambda est: est.posicao_atual == "ISOLADO"

    res_bfs = buscar_bfs(estado_inicial, objetivo_fn, sucessores_fn)
    res_dfs = buscar_dfs_recursiva(estado_inicial, objetivo_fn, sucessores_fn)

    for res in (res_bfs, res_dfs):
        assert res.encontrou is False
        assert res.caminho == []
        assert res.caminho_vertices == []
        assert res.custo_total == 0
        assert res.estados_visitados == 3  # A, B e C
        assert {e.posicao_atual for e in res.ordem_visita} == {"A", "B", "C"}


def test_grafo_com_ciclos_sem_loop_infinito_e_caminhos_alternativos() -> None:
    grafo = Grafo()
    for v in ("A", "B", "C", "D", "E"):
        grafo.adicionar_vertice(v)

    # Ciclo A-B-C-A + caminhos alternativos até E (A-B-E e A-C-D-E)
    grafo.adicionar_aresta("A", "B", custo_energia=1)
    grafo.adicionar_aresta("B", "C", custo_energia=1)
    grafo.adicionar_aresta("C", "A", custo_energia=1)
    grafo.adicionar_aresta("C", "D", custo_energia=1)
    grafo.adicionar_aresta("D", "E", custo_energia=1)
    grafo.adicionar_aresta("B", "E", custo_energia=1)

    estado_inicial = Estado(posicao_atual="A", energia_restante=50)
    sucessores_fn = lambda est: gerar_sucessores(est, grafo)
    objetivo_fn = lambda est: est.posicao_atual == "E"

    res_bfs = buscar_bfs(estado_inicial, objetivo_fn, sucessores_fn)
    res_dfs = buscar_dfs_recursiva(estado_inicial, objetivo_fn, sucessores_fn)

    assert res_bfs.encontrou is True
    # BFS encontra o menor caminho em número de arestas: A -> B -> E (2 arestas)
    assert res_bfs.caminho_vertices == ["A", "B", "E"]
    assert res_bfs.custo_total == 2

    assert res_dfs.encontrou is True
    assert res_dfs.caminho_vertices[0] == "A"
    assert res_dfs.caminho_vertices[-1] == "E"
    # Sem revisita de estados repetidos no ciclo
    chaves_dfs = [e.chave_estado() for e in res_dfs.ordem_visita]
    assert len(chaves_dfs) == len(set(chaves_dfs))


# ---------------------------------------------------------------------------
# Testes do Modelo de Estado e Chave Canônica
# ---------------------------------------------------------------------------


def test_estado_normalizacao_canonica_e_comparabilidade() -> None:
    est_1 = Estado(
        posicao_atual="F",
        pistas_coletadas=("pista_sequencia", "pista_autenticacao", "pista_sequencia"),
        portas_liberadas=("porta_b", "porta_a"),
        energia_restante=10,
        custo_acumulado=4,
    )
    est_2 = Estado(
        posicao_atual="F",
        pistas_coletadas=frozenset({"pista_autenticacao", "pista_sequencia"}),  # type: ignore[arg-type]
        portas_liberadas=["porta_a", "porta_b"],  # type: ignore[arg-type]
        energia_restante=8,
        custo_acumulado=6,
    )

    assert est_1.pistas_coletadas == ("pista_autenticacao", "pista_sequencia")
    assert est_1.portas_liberadas == ("porta_a", "porta_b")
    assert est_1.chave_estado() == est_2.chave_estado()

    # Estados na mesma posição com pistas ou portas diferentes têm chaves distintas e comparáveis
    est_sem_pista = Estado(posicao_atual="F", energia_restante=10)
    est_outra_porta = Estado(
        posicao_atual="F",
        pistas_coletadas=("pista_autenticacao", "pista_sequencia"),
        portas_liberadas=("porta_a",),
        energia_restante=10,
    )
    assert est_sem_pista.chave_estado() != est_1.chave_estado()
    assert est_outra_porta.chave_estado() != est_1.chave_estado()
    assert est_sem_pista.chave_estado() < est_1.chave_estado()
    assert est_outra_porta.chave_estado() < est_1.chave_estado()


def test_estado_validacao_campos_invalidos() -> None:
    with pytest.raises(ValueError):
        Estado(posicao_atual="")
    with pytest.raises(ValueError):
        Estado(posicao_atual="A", energia_restante=-1)
    with pytest.raises(ValueError):
        Estado(posicao_atual="A", custo_acumulado=-2)
    with pytest.raises(ValueError):
        Estado(posicao_atual="A", pistas_coletadas="pista_unica")  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# Testes de BFS e DFS em Grafo Pequeno com Ordem de Visita Conhecida
# ---------------------------------------------------------------------------


def test_bfs_e_dfs_grafo_pequeno_ordem_visita_conhecida_e_arvore_busca() -> None:
    """Valida ordem exata de visita em árvore/grafo pequeno:

            A
          /   \\
         B     C
        / \\     \\
       D   E     F
    """
    grafo = Grafo(direcionado=True)
    for v in ("A", "B", "C", "D", "E", "F"):
        grafo.adicionar_vertice(v)

    grafo.adicionar_aresta("A", "B", custo_energia=1)
    grafo.adicionar_aresta("A", "C", custo_energia=1)
    grafo.adicionar_aresta("B", "D", custo_energia=2)
    grafo.adicionar_aresta("B", "E", custo_energia=2)
    grafo.adicionar_aresta("C", "F", custo_energia=3)

    inicial = Estado(posicao_atual="A", energia_restante=20)
    sucessores_fn = lambda est: gerar_sucessores(est, grafo)
    objetivo_fn = lambda est: est.posicao_atual == "F"

    res_bfs = buscar_bfs(inicial, objetivo_fn, sucessores_fn)
    assert isinstance(res_bfs, ResultadoBusca)
    assert res_bfs.encontrou is True
    assert res_bfs.caminho_vertices == ["A", "C", "F"]
    # BFS por níveis: A -> B, C -> D, E, F
    assert [e.posicao_atual for e in res_bfs.ordem_visita] == ["A", "B", "C", "D", "E", "F"]
    assert res_bfs.estados_visitados == 6
    assert res_bfs.custo_total == 4  # A->C (1) + C->F (3)
    assert res_bfs.tamanho_max_estrutura >= 3
    assert res_bfs.tempo_ms >= 0.0

    # Valida árvore de busca (filho -> (pai, acao))
    assert res_bfs.arvore_busca[inicial] == (None, None)
    est_c = res_bfs.caminho[1]
    est_f = res_bfs.caminho[2]
    assert res_bfs.arvore_busca[est_c] == (inicial, "A->C")
    assert res_bfs.arvore_busca[est_f] == (est_c, "C->F")

    res_dfs = buscar_dfs_recursiva(inicial, objetivo_fn, sucessores_fn)
    assert res_dfs.encontrou is True
    assert res_dfs.caminho_vertices == ["A", "C", "F"]
    # DFS recursiva aprofunda ramo esquerdo primeiro: A -> B -> D -> E -> C -> F
    assert [e.posicao_atual for e in res_dfs.ordem_visita] == ["A", "B", "D", "E", "C", "F"]
    assert res_dfs.estados_visitados == 6
    assert res_dfs.tamanho_max_estrutura == 3  # profundidade máxima A->B->D (3)
    assert res_dfs.custo_total == 4
    assert res_dfs.tempo_ms >= 0.0

    # Verifica serialização to_dict()
    dados = res_bfs.to_dict()
    assert set(dados.keys()) == {
        "algoritmo",
        "encontrou",
        "caminho",
        "caminho_vertices",
        "ordem_visita",
        "arvore_busca",
        "tempo_ms",
        "estados_visitados",
        "tamanho_max_estrutura",
        "custo_total",
        "avl_altura",
        "avl_total_rotacoes",
        "avl_nos",
        "estados_repetidos_evitados",
    }


def test_injecao_controlador_visitados_desacoplado() -> None:
    """Confirma que um controlador externo (como a futura AVL) é usado sem alterar BFS/DFS."""

    class ControladorEspiao:
        def __init__(self) -> None:
            self._registro = RegistroVisitadosTemporario()
            self.chamadas_contem = 0
            self.chamadas_inserir = 0

        @property
        def tamanho(self) -> int:
            return self._registro.tamanho

        def contem(self, chave: ChaveEstado) -> bool:
            self.chamadas_contem += 1
            return self._registro.contem(chave)

        def inserir(self, chave: ChaveEstado) -> bool:
            self.chamadas_inserir += 1
            return self._registro.inserir(chave)

    fase = Fase3MapaSecoes()
    espiao_bfs = ControladorEspiao()
    assert isinstance(espiao_bfs, ControladorVisitados)

    res_bfs = buscar_bfs(
        fase.criar_estado_inicial(),
        fase.eh_objetivo,
        fase.gerar_sucessores,
        controlador_visitados=espiao_bfs,
    )
    assert res_bfs.encontrou is True
    assert espiao_bfs.chamadas_inserir > 0
    assert espiao_bfs.chamadas_contem > 0
    assert espiao_bfs.tamanho >= res_bfs.estados_visitados

    espiao_dfs = ControladorEspiao()
    res_dfs = buscar_dfs_recursiva(
        fase.criar_estado_inicial(),
        fase.eh_objetivo,
        fase.gerar_sucessores,
        controlador_visitados=espiao_dfs,
    )
    assert res_dfs.encontrou is True
    assert espiao_dfs.chamadas_inserir == res_dfs.estados_visitados
    assert espiao_dfs.chamadas_contem > 0


# ---------------------------------------------------------------------------
# Testes de Regras e Lógica da Fase 3 (Mapa de Verídia)
# ---------------------------------------------------------------------------


def test_mapa_veridia_topologia_minima_e_metadados() -> None:
    mapa = criar_mapa_veridia()
    assert mapa.total_vertices >= 8
    assert mapa.total_arestas >= 10

    for v in ("A", "B", "C", "D", "E", "F", "G", "H"):
        assert mapa.existe_vertice(v)

    vertice_d = mapa.obter_vertice("D")
    vertice_e = mapa.obter_vertice("E")
    assert vertice_d is not None and vertice_d.pista_disponivel == PISTA_AUTENTICACAO
    assert vertice_e is not None and vertice_e.pista_disponivel == PISTA_SEQUENCIA

    # Todas as entradas em G exigem pista_sequencia; todas em H exigem pista_autenticacao
    for aresta in mapa.listar_arestas():
        if aresta.destino == "G":
            assert aresta.condicao_pista == PISTA_SEQUENCIA
        if aresta.destino == "H":
            assert aresta.condicao_pista == PISTA_AUTENTICACAO


def test_cenario_1_solver_rejeita_caminho_mais_curto_bloqueado_e_coleta_pista() -> None:
    """Cenário 1: BFS e DFS rejeitam o atalho A -> F -> H bloqueado sem pista_autenticacao."""
    fase = Fase3MapaSecoes()
    estado_inicial = fase.criar_estado_inicial()

    # Confirma que existe conexão topológica direta A -> F -> H (2 arestas)
    assert fase.grafo.existe_aresta("A", "F") is True
    assert fase.grafo.existe_aresta("F", "H") is True

    res_bfs = buscar_bfs(estado_inicial, fase.eh_objetivo, fase.gerar_sucessores)
    res_dfs = buscar_dfs_recursiva(estado_inicial, fase.eh_objetivo, fase.gerar_sucessores)

    for res in (res_bfs, res_dfs):
        assert res.encontrou is True
        # Atalho ilegal A -> F -> H (2 arestas) DEVE ser rejeitado
        assert res.caminho_vertices != ["A", "F", "H"]
        assert len(res.caminho_vertices) > 3
        # Deve visitar D (Unidade Leste) para coletar pista_autenticacao antes de entrar em H
        assert "D" in res.caminho_vertices
        assert res.caminho_vertices.index("D") < res.caminho_vertices.index("H")
        assert res.caminho[-1].possui_pista(PISTA_AUTENTICACAO)
        assert res.caminho[-1].porta_esta_liberada(PORTA_CENTRO_VALIDACAO)
        assert res.custo_total == res.caminho[-1].custo_acumulado

        # Equivalência total: reproduz exatamente o caminho do solver no modo manual!
        fase_validacao = Fase3MapaSecoes()
        for passo in res.caminho_vertices[1:]:
            ok, msg = fase_validacao.mover_manual(passo)
            assert ok is True, f"Passo do solver '{passo}' falhou no modo manual: {msg}"
        assert fase_validacao.esta_concluida() is True
        assert fase_validacao.estado_atual == res.caminho[-1]

    # Também valida a regra análoga para o Arquivo Oeste (G): atalho A -> F -> G bloqueado sem pista_sequencia
    objetivo_g = lambda est: est.posicao_atual == "G"
    res_bfs_g = buscar_bfs(estado_inicial, objetivo_g, fase.gerar_sucessores)
    res_dfs_g = buscar_dfs_recursiva(estado_inicial, objetivo_g, fase.gerar_sucessores)
    for res_g in (res_bfs_g, res_dfs_g):
        assert res_g.encontrou is True
        assert res_g.caminho_vertices != ["A", "F", "G"]
        assert "E" in res_g.caminho_vertices
        assert res_g.caminho_vertices.index("E") < res_g.caminho_vertices.index("G")
        assert res_g.caminho[-1].possui_pista(PISTA_SEQUENCIA)
        assert res_g.caminho[-1].porta_esta_liberada(PORTA_ARQUIVO_OESTE)


def test_cenario_2_mesmo_vertice_com_pistas_diferentes_sao_estados_distintos() -> None:
    """Cenário 2: dois estados no mesmo vértice com pistas diferentes são tratados como distintos."""
    # Grafo mínimo forçando ida e volta pelo mesmo vértice B:
    # A -- B -- C (pista_autenticacao) e B -- H (exige pista_autenticacao)
    grafo = Grafo()
    grafo.adicionar_vertice("A", nome="Início")
    grafo.adicionar_vertice("B", nome="Corredor Central")
    grafo.adicionar_vertice("C", nome="Sala da Pista", pista_disponivel=PISTA_AUTENTICACAO)
    grafo.adicionar_vertice("H", nome="Cofre Final")

    grafo.adicionar_aresta("A", "B", custo_energia=1)
    grafo.adicionar_aresta("B", "C", custo_energia=1)
    grafo.adicionar_aresta(
        "B",
        "H",
        custo_energia=1,
        condicao_pista=PISTA_AUTENTICACAO,
        porta_id=PORTA_CENTRO_VALIDACAO,
    )

    fase = Fase3MapaSecoes(grafo=grafo, origem="A", destino="H", energia_inicial=10)
    inicial = fase.criar_estado_inicial()

    res_bfs = buscar_bfs(inicial, fase.eh_objetivo, fase.gerar_sucessores)
    res_dfs = buscar_dfs_recursiva(inicial, fase.eh_objetivo, fase.gerar_sucessores)

    for res in (res_bfs, res_dfs):
        assert res.encontrou is True
        # O único caminho válido exige passar por B duas vezes: sem pista e depois com pista
        assert res.caminho_vertices == ["A", "B", "C", "B", "H"]
        estados_em_b = [e for e in res.caminho if e.posicao_atual == "B"]
        assert len(estados_em_b) == 2

        b_sem_pista, b_com_pista = estados_em_b
        assert b_sem_pista.pistas_coletadas == ()
        assert b_com_pista.pistas_coletadas == (PISTA_AUTENTICACAO,)
        assert b_sem_pista.chave_estado() != b_com_pista.chave_estado()

    # No mapa oficial de Verídia, o caminho mínimo da BFS também revisita F com estado distinto
    fase_veridia = Fase3MapaSecoes()
    res_veridia = buscar_bfs(
        fase_veridia.criar_estado_inicial(),
        fase_veridia.eh_objetivo,
        fase_veridia.gerar_sucessores,
    )
    estados_em_f = [e for e in res_veridia.ordem_visita if e.posicao_atual == "F"]
    chaves_em_f = {e.chave_estado() for e in estados_em_f}
    assert len(chaves_em_f) >= 2


# ---------------------------------------------------------------------------
# Testes do Modo Manual da Fase 3
# ---------------------------------------------------------------------------


def test_modo_manual_jogada_valida_porta_bloqueada_coleta_pista_e_vitoria() -> None:
    fase = Fase3MapaSecoes()
    assert fase.estado_atual.posicao_atual == ORIGEM_PADRAO
    assert fase.estado_atual.energia_restante == ENERGIA_INICIAL_PADRAO

    # Sem conexão direta A -> H
    ok, msg = fase.mover_manual("H")
    assert ok is False
    assert "sem conexão" in msg.lower()
    assert fase.estado_atual.posicao_atual == "A"

    # Jogada válida A -> F
    ok, msg = fase.mover_manual("F")
    assert ok is True
    assert "aceito" in msg.lower()
    assert fase.estado_atual.posicao_atual == "F"
    assert fase.estado_atual.energia_restante == ENERGIA_INICIAL_PADRAO - 2

    # Porta bloqueada F -> H sem pista_autenticacao
    estado_antes_bloqueio = fase.estado_atual
    ok, msg = fase.mover_manual("H")
    assert ok is False
    assert "porta bloqueada" in msg.lower()
    assert PISTA_AUTENTICACAO in msg
    assert fase.estado_atual == estado_antes_bloqueio

    # Porta bloqueada F -> G sem pista_sequencia
    ok, msg = fase.mover_manual("G")
    assert ok is False
    assert "porta bloqueada" in msg.lower()
    assert PISTA_SEQUENCIA in msg
    assert fase.estado_atual == estado_antes_bloqueio

    # Coleta pista_autenticacao em D (F -> D)
    ok, msg = fase.mover_manual("D")
    assert ok is True
    assert PISTA_AUTENTICACAO in msg
    assert fase.estado_atual.possui_pista(PISTA_AUTENTICACAO) is True

    # Retorna para F e agora atravessa F -> H com sucesso
    ok, _ = fase.mover_manual("F")
    assert ok is True
    ok, msg = fase.mover_manual("H")
    assert ok is True
    assert PORTA_CENTRO_VALIDACAO in msg
    assert fase.esta_concluida() is True
    assert fase.estado_atual.posicao_atual == DESTINO_PADRAO
    assert fase.estado_atual.porta_esta_liberada(PORTA_CENTRO_VALIDACAO) is True


def test_modo_manual_energia_insuficiente_e_reinicio() -> None:
    # Energia inicial 3: permite A -> F (custo 2, sobra 1), mas impede F -> D (custo 2)
    fase = Fase3MapaSecoes(energia_inicial=3)

    ok, _ = fase.mover_manual("F")
    assert ok is True
    assert fase.estado_atual.energia_restante == 1

    estado_antes = fase.estado_atual
    ok, msg = fase.mover_manual("D")
    assert ok is False
    assert "energia insuficiente" in msg.lower()
    assert fase.estado_atual == estado_antes

    # Reinício restaura energia, posição, histórico e métricas
    ok, msg = fase.reiniciar()
    assert ok is True
    assert "reiniciada" in msg.lower()
    assert fase.estado_atual.posicao_atual == ORIGEM_PADRAO
    assert fase.estado_atual.energia_restante == 3
    assert fase.estado_atual.custo_acumulado == 0
    assert fase.estado_atual.pistas_coletadas == ()
    assert fase.estado_atual.portas_liberadas == ()
    assert fase.esta_concluida() is False
    resumo = fase.obter_resumo()
    assert resumo["historico_vertices"] == ["A"]
    assert resumo["metricas"]["movimentos_validos"] == 0
    assert resumo["metricas"]["tentativas_invalidas"] == 0


# ---------------------------------------------------------------------------
# Auditoria de Conformidade com RULES.md (Sprint 3)
# ---------------------------------------------------------------------------


def test_conformidade_sprint3_sem_networkx_e_com_fila_e_dfs_recursiva() -> None:
    """Garante via AST ausência de networkx, uso de Fila na BFS e recursão na DFS."""
    raiz_src = Path(__file__).resolve().parent.parent / "src"

    for arquivo in raiz_src.rglob("*.py"):
        arvore = ast.parse(arquivo.read_text(encoding="utf-8"), filename=str(arquivo))
        for no in ast.walk(arvore):
            if isinstance(no, ast.Import):
                for alias in no.names:
                    assert not alias.name.startswith("networkx"), (
                        f"Uso proibido de networkx em {arquivo}"
                    )
            elif isinstance(no, ast.ImportFrom):
                modulo = no.module or ""
                assert not modulo.startswith("networkx"), (
                    f"Uso proibido de networkx em {arquivo}"
                )

    busca_path = raiz_src / "algorithms" / "busca.py"
    busca_src = busca_path.read_text(encoding="utf-8")
    busca_ast = ast.parse(busca_src, filename=str(busca_path))

    importou_fila_propria = False
    dfs_eh_recursiva = False

    for no in ast.walk(busca_ast):
        if isinstance(no, ast.ImportFrom) and no.module == "src.structures.fila":
            if any(alias.name == "Fila" for alias in no.names):
                importou_fila_propria = True
        if isinstance(no, ast.FunctionDef) and no.name == "buscar_dfs_recursiva":
            # Verifica chamada recursiva em função interna `_dfs` ou na própria função
            for sub in ast.walk(no):
                if isinstance(sub, ast.FunctionDef) and sub.name == "_dfs":
                    for call in ast.walk(sub):
                        if isinstance(call, ast.Call) and isinstance(call.func, ast.Name):
                            if call.func.id == "_dfs":
                                dfs_eh_recursiva = True

    assert importou_fila_propria is True
    assert dfs_eh_recursiva is True
    assert "CASO-BASE" in busca_src
    assert "CHAMADA RECURSIVA" in busca_src
    assert "CONDIÇÃO DE RETORNO" in busca_src
