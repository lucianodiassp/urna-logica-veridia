"""Testes unitários e de integração da Sprint 4: Árvore AVL, Solver com AVL e Fase 4."""

from __future__ import annotations

import ast
from pathlib import Path
from typing import Any

import pytest

from src.algorithms.busca import (
    ControladorVisitados,
    ControladorVisitadosAVL,
    buscar_bfs,
    buscar_dfs_recursiva,
)
from src.game.fase3 import (
    PISTA_AUTENTICACAO,
    PISTA_SEQUENCIA,
    PORTA_CENTRO_VALIDACAO,
    Fase3MapaSecoes,
)
from src.game.fase4 import (
    ACAO_ALVO_DESAFIO,
    Fase4CofreEstados,
    criar_configuracoes_desafio_fase4,
    gerar_demonstracao_tecnica_avl,
)
from src.models.estado import ChaveEstado, Estado
from src.structures.avl import ArvoreAVL, NoAVL


def _assert_balanceamento_completo(avl: ArvoreAVL[Any, Any]) -> None:
    """Garante -1 <= FB <= 1, altura consistente e ordenação BST em todos os nós."""
    assert avl.validar_invariantes() is True
    nos = avl.nos_em_ordem()
    assert len(nos) == avl.total_nos
    for no in nos:
        fb = avl.fator_balanceamento(no)
        assert -1 <= fb <= 1, f"Nó {no.chave!r} fora do balanceamento AVL: FB={fb}"
        alt_esq = no.esquerda.altura if no.esquerda is not None else 0
        alt_dir = no.direita.altura if no.direita is not None else 0
        assert no.altura == 1 + max(alt_esq, alt_dir)


# ---------------------------------------------------------------------------
# Testes da Árvore AVL Isolada
# ---------------------------------------------------------------------------


def test_avl_arvore_vazia_e_operacoes_seguras() -> None:
    avl: ArvoreAVL[int, str] = ArvoreAVL()

    assert avl.is_empty() is True
    assert avl.raiz is None
    assert avl.total_nos == 0
    assert len(avl) == 0
    assert avl.altura() == 0
    assert avl.fator_balanceamento(None) == 0
    assert avl.buscar(42) is None
    assert avl.contem(42) is False
    assert (42 in avl) is False
    assert avl.em_ordem() == []
    assert avl.chaves_em_ordem() == []
    assert avl.total_rotacoes == 0
    assert avl.rotacoes_por_tipo == {"LL": 0, "RR": 0, "LR": 0, "RL": 0}
    assert avl.historico_rotacoes == []
    assert "vazia" in avl.renderizar_ascii().lower()
    _assert_balanceamento_completo(avl)


def test_avl_busca_existente_inexistente_e_rejeicao_duplicados() -> None:
    avl: ArvoreAVL[int, str] = ArvoreAVL()

    assert avl.inserir(20, "vinte") is True
    assert avl.inserir(10, "dez") is True
    assert avl.inserir(30, "trinta") is True

    # Busca de chave existente
    no_20 = avl.buscar(20)
    assert isinstance(no_20, NoAVL)
    assert no_20.chave == 20
    assert no_20.valor == "vinte"
    assert no_20.altura == 2
    assert avl.contem(10) is True
    assert avl.contem(30) is True
    assert (20 in avl) is True

    # Busca de chave inexistente
    assert avl.buscar(999) is None
    assert avl.contem(999) is False
    assert (999 in avl) is False

    # Rejeição de duplicata sem alterar nó nem contadores
    assert avl.inserir(20, "duplicado") is False
    assert avl.inserir(10, "outro") is False
    assert avl.total_nos == 3
    assert avl.total_rotacoes == 0
    no_20_pos = avl.buscar(20)
    assert no_20_pos is not None and no_20_pos.valor == "vinte"

    # Percurso em ordem crescente
    assert avl.em_ordem() == [(10, "dez"), (20, "vinte"), (30, "trinta")]
    _assert_balanceamento_completo(avl)


def test_avl_renderizacao_ascii_exibe_chave_altura_e_fb() -> None:
    avl: ArvoreAVL[int, str] = ArvoreAVL()
    for chave in (20, 10, 30, 5):
        avl.inserir(chave, f"v-{chave}")

    ascii_txt = avl.renderizar_ascii()
    assert "20" in ascii_txt
    assert "10" in ascii_txt
    assert "30" in ascii_txt
    assert "5" in ascii_txt
    assert "h=3" in ascii_txt
    assert "FB=1" in ascii_txt
    assert "FB=0" in ascii_txt


def test_avl_balanceamento_em_insercoes_crescentes_decrescentes_e_mistas() -> None:
    # 1. Ordem crescente (pior caso de BST comum; AVL mantém altura O(log n))
    avl_cresc: ArvoreAVL[int, int] = ArvoreAVL()
    for i in range(1, 32):
        assert avl_cresc.inserir(i, i * 10) is True
    assert avl_cresc.total_nos == 31
    assert avl_cresc.altura() <= 6  # 31 nós balanceados -> altura 5 ou 6
    assert avl_cresc.total_rotacoes > 0
    assert avl_cresc.chaves_em_ordem() == list(range(1, 32))
    _assert_balanceamento_completo(avl_cresc)

    # 2. Ordem decrescente
    avl_decr: ArvoreAVL[int, int] = ArvoreAVL()
    for i in range(31, 0, -1):
        assert avl_decr.inserir(i, i) is True
    assert avl_decr.total_nos == 31
    assert avl_decr.altura() <= 6
    assert avl_decr.total_rotacoes > 0
    assert avl_decr.chaves_em_ordem() == list(range(1, 32))
    _assert_balanceamento_completo(avl_decr)

    # 3. Sequência mista provocando todos os tipos de rotação (incluindo transferências de subárvores)
    sequencia_mista = [50, 20, 70, 10, 30, 60, 80, 25, 27, 65, 63, 5, 2, 90, 95]
    avl_mista: ArvoreAVL[int, str] = ArvoreAVL()
    for k in sequencia_mista:
        assert avl_mista.inserir(k, f"k-{k}") is True
        _assert_balanceamento_completo(avl_mista)

    # Tentativa de duplicar todas as chaves existentes
    nos_antes = avl_mista.total_nos
    rotacoes_antes = avl_mista.total_rotacoes
    for k in sequencia_mista:
        assert avl_mista.inserir(k, "dup") is False
    assert avl_mista.total_nos == nos_antes
    assert avl_mista.total_rotacoes == rotacoes_antes


# ---------------------------------------------------------------------------
# Testes Dedicados das 4 Rotações AVL (LL, RR, LR, RL)
# ---------------------------------------------------------------------------


def test_avl_rotacao_simples_direita_ll() -> None:
    avl: ArvoreAVL[int, str] = ArvoreAVL(registrar_snapshots_rotacao=True)
    for k in (30, 20, 10):
        assert avl.inserir(k, f"no-{k}") is True

    assert avl.raiz is not None
    assert avl.raiz.chave == 20
    assert avl.raiz.esquerda is not None and avl.raiz.esquerda.chave == 10
    assert avl.raiz.direita is not None and avl.raiz.direita.chave == 30
    assert avl.altura() == 2
    assert avl.total_rotacoes == 1
    assert avl.rotacoes_por_tipo == {"LL": 1, "RR": 0, "LR": 0, "RL": 0}
    assert len(avl.historico_rotacoes) == 1
    reg = avl.historico_rotacoes[0]
    assert reg.tipo == "LL"
    assert reg.chave_pivo == 30
    assert reg.nova_raiz_subarvore == 20
    assert reg.fator_balanceamento_antes == 2
    assert reg.subarvore_antes_ascii is not None and "FB=2" in reg.subarvore_antes_ascii
    assert reg.subarvore_depois_ascii is not None and "FB=0" in reg.subarvore_depois_ascii
    _assert_balanceamento_completo(avl)


def test_avl_rotacao_simples_esquerda_rr() -> None:
    avl: ArvoreAVL[int, str] = ArvoreAVL(registrar_snapshots_rotacao=True)
    for k in (10, 20, 30):
        assert avl.inserir(k, f"no-{k}") is True

    assert avl.raiz is not None
    assert avl.raiz.chave == 20
    assert avl.raiz.esquerda is not None and avl.raiz.esquerda.chave == 10
    assert avl.raiz.direita is not None and avl.raiz.direita.chave == 30
    assert avl.altura() == 2
    assert avl.total_rotacoes == 1
    assert avl.rotacoes_por_tipo == {"LL": 0, "RR": 1, "LR": 0, "RL": 0}
    assert len(avl.historico_rotacoes) == 1
    reg = avl.historico_rotacoes[0]
    assert reg.tipo == "RR"
    assert reg.chave_pivo == 10
    assert reg.nova_raiz_subarvore == 20
    assert reg.fator_balanceamento_antes == -2
    assert reg.subarvore_antes_ascii is not None and "FB=-2" in reg.subarvore_antes_ascii
    _assert_balanceamento_completo(avl)


def test_avl_rotacao_dupla_direita_lr() -> None:
    avl: ArvoreAVL[int, str] = ArvoreAVL(registrar_snapshots_rotacao=True)
    for k in (30, 10, 20):
        assert avl.inserir(k, f"no-{k}") is True

    assert avl.raiz is not None
    assert avl.raiz.chave == 20
    assert avl.raiz.esquerda is not None and avl.raiz.esquerda.chave == 10
    assert avl.raiz.direita is not None and avl.raiz.direita.chave == 30
    assert avl.altura() == 2
    assert avl.total_rotacoes == 1
    assert avl.rotacoes_por_tipo == {"LL": 0, "RR": 0, "LR": 1, "RL": 0}
    assert len(avl.historico_rotacoes) == 1
    reg = avl.historico_rotacoes[0]
    assert reg.tipo == "LR"
    assert reg.chave_pivo == 30
    assert reg.nova_raiz_subarvore == 20
    assert reg.fator_balanceamento_antes == 2
    assert reg.subarvore_antes_ascii is not None and "FB=2" in reg.subarvore_antes_ascii
    _assert_balanceamento_completo(avl)


def test_avl_rotacao_dupla_esquerda_rl() -> None:
    avl: ArvoreAVL[int, str] = ArvoreAVL(registrar_snapshots_rotacao=True)
    for k in (10, 30, 20):
        assert avl.inserir(k, f"no-{k}") is True

    assert avl.raiz is not None
    assert avl.raiz.chave == 20
    assert avl.raiz.esquerda is not None and avl.raiz.esquerda.chave == 10
    assert avl.raiz.direita is not None and avl.raiz.direita.chave == 30
    assert avl.altura() == 2
    assert avl.total_rotacoes == 1
    assert avl.rotacoes_por_tipo == {"LL": 0, "RR": 0, "LR": 0, "RL": 1}
    assert len(avl.historico_rotacoes) == 1
    reg = avl.historico_rotacoes[0]
    assert reg.tipo == "RL"
    assert reg.chave_pivo == 10
    assert reg.nova_raiz_subarvore == 20
    assert reg.fator_balanceamento_antes == -2
    assert reg.subarvore_antes_ascii is not None and "FB=-2" in reg.subarvore_antes_ascii
    _assert_balanceamento_completo(avl)


# ---------------------------------------------------------------------------
# Testes de Integração: Estado + AVL + Solver (BFS e DFS)
# ---------------------------------------------------------------------------


def test_integracao_estado_avl_mesmo_vertice_pistas_diferentes_vs_equivalente() -> None:
    ctrl = ControladorVisitadosAVL()
    assert isinstance(ctrl, ControladorVisitados)

    estado_f_sem_pista = Estado(
        posicao_atual="F",
        pistas_coletadas=(),
        portas_liberadas=(),
        energia_restante=23,
        custo_acumulado=2,
    )
    estado_f_com_auth = Estado(
        posicao_atual="F",
        pistas_coletadas=(PISTA_AUTENTICACAO,),
        portas_liberadas=(),
        energia_restante=19,
        custo_acumulado=6,
    )
    estado_f_com_seq = Estado(
        posicao_atual="F",
        pistas_coletadas=(PISTA_SEQUENCIA,),
        portas_liberadas=(),
        energia_restante=19,
        custo_acumulado=6,
    )
    estado_f_equivalente = Estado(
        posicao_atual="F",
        pistas_coletadas=(),
        portas_liberadas=(),
        energia_restante=11,
        custo_acumulado=14,
    )

    # Mesmo vértice com pistas diferentes -> chaves distintas, todos inseridos na AVL
    assert ctrl.inserir_estado(estado_f_sem_pista) is True
    assert ctrl.inserir_estado(estado_f_com_auth) is True
    assert ctrl.inserir_estado(estado_f_com_seq) is True
    assert ctrl.tamanho == 3
    assert estado_f_sem_pista.chave_estado() != estado_f_com_auth.chave_estado()
    assert estado_f_com_auth.chave_estado() != estado_f_com_seq.chave_estado()
    assert ctrl.contem_estado(estado_f_sem_pista) is True
    assert ctrl.contem_estado(estado_f_com_auth) is True
    assert ctrl.contem_estado(estado_f_com_seq) is True

    # Mesmo vértice com mesmas pistas/portas -> duplicado identificado e bloqueado
    assert estado_f_equivalente.chave_estado() == estado_f_sem_pista.chave_estado()
    assert ctrl.contem_estado(estado_f_equivalente) is True
    assert ctrl.inserir_estado(estado_f_equivalente) is False
    assert ctrl.tamanho == 3
    _assert_balanceamento_completo(ctrl.arvore)


def test_integracao_solver_bfs_e_dfs_fase3_usando_avl_padrao_e_explicita() -> None:
    fase = Fase3MapaSecoes()
    estado_inicial = fase.criar_estado_inicial()

    # 1. Uso padrão (sem passar controlador_visitados -> deve usar ControladorVisitadosAVL)
    res_bfs_padrao = buscar_bfs(estado_inicial, fase.eh_objetivo, fase.gerar_sucessores)
    res_dfs_padrao = buscar_dfs_recursiva(estado_inicial, fase.eh_objetivo, fase.gerar_sucessores)

    for res in (res_bfs_padrao, res_dfs_padrao):
        assert res.encontrou is True
        assert res.caminho_vertices[0] == "A"
        assert res.caminho_vertices[-1] == "H"
        assert "D" in res.caminho_vertices
        assert res.caminho[-1].possui_pista(PISTA_AUTENTICACAO)
        assert res.caminho[-1].porta_esta_liberada(PORTA_CENTRO_VALIDACAO)

        # Métricas obrigatórias da AVL no retorno do solver
        assert res.avl_nos >= res.estados_visitados
        assert res.avl_altura > 0
        assert res.avl_total_rotacoes >= 1
        assert res.estados_repetidos_evitados > 0

        # Garante que nenhuma chave canônica foi expandida duas vezes
        chaves_expandidas = [e.chave_estado() for e in res.ordem_visita]
        assert len(chaves_expandidas) == len(set(chaves_expandidas))

        dados = res.to_dict()
        assert dados["avl_altura"] == res.avl_altura
        assert dados["avl_total_rotacoes"] == res.avl_total_rotacoes
        assert dados["avl_nos"] == res.avl_nos
        assert dados["estados_repetidos_evitados"] == res.estados_repetidos_evitados

    # 2. Uso com ControladorVisitadosAVL explícito para inspecionar invariantes da árvore
    ctrl_bfs = ControladorVisitadosAVL()
    res_bfs = buscar_bfs(
        estado_inicial,
        fase.eh_objetivo,
        fase.gerar_sucessores,
        controlador_visitados=ctrl_bfs,
    )
    assert res_bfs.encontrou is True
    assert res_bfs.avl_nos == ctrl_bfs.tamanho
    assert res_bfs.avl_altura == ctrl_bfs.altura
    assert res_bfs.avl_total_rotacoes == ctrl_bfs.total_rotacoes
    _assert_balanceamento_completo(ctrl_bfs.arvore)

    # Confirma que a AVL registrou estados distintos no mesmo vértice F (com e sem pista)
    estados_em_f_avl = [
        chave for chave in ctrl_bfs.arvore.chaves_em_ordem() if chave[0] == "F"
    ]
    assert len(estados_em_f_avl) >= 2

    ctrl_dfs = ControladorVisitadosAVL()
    res_dfs = buscar_dfs_recursiva(
        estado_inicial,
        fase.eh_objetivo,
        fase.gerar_sucessores,
        controlador_visitados=ctrl_dfs,
    )
    assert res_dfs.encontrou is True
    assert res_dfs.avl_nos == ctrl_dfs.tamanho
    assert res_dfs.avl_altura == ctrl_dfs.altura
    assert res_dfs.avl_total_rotacoes == ctrl_dfs.total_rotacoes
    _assert_balanceamento_completo(ctrl_dfs.arvore)


# ---------------------------------------------------------------------------
# Testes da Fase 4 (O Cofre dos Estados) e Demonstração Técnica AVL
# ---------------------------------------------------------------------------


def test_fase4_desafio_interativo_e_reinicio() -> None:
    fase4 = Fase4CofreEstados()
    assert fase4.esta_concluida() is False

    est_sem_pista, est_com_pista, est_equivalente = criar_configuracoes_desafio_fase4()

    # 1. Registra F sem pista_autenticacao -> aceito, porém F->H bloqueada
    r1 = fase4.registrar_estado(est_sem_pista)
    assert r1.aceito is True
    assert r1.duplicado is False
    assert r1.permite_acesso_destino is False
    assert ACAO_ALVO_DESAFIO not in r1.acoes_permitidas
    assert fase4.esta_concluida() is False

    # 2. Registra F com pista_autenticacao -> aceito com chave distinta e F->H liberada
    r2 = fase4.registrar_estado(est_com_pista)
    assert r2.aceito is True
    assert r2.duplicado is False
    assert r2.chave != r1.chave
    assert r2.permite_acesso_destino is True
    assert ACAO_ALVO_DESAFIO in r2.acoes_permitidas
    assert fase4.esta_concluida() is False

    # 3. Registra configuração equivalente a F sem pista -> barrada como repetida pela AVL
    r3 = fase4.registrar_estado(est_equivalente)
    assert r3.aceito is False
    assert r3.duplicado is True
    assert r3.chave == r1.chave
    assert r3.avl_nos == 2
    assert fase4.esta_concluida() is True

    # Comparações formais
    comp_dist = fase4.comparar_configuracoes(est_sem_pista, est_com_pista)
    assert comp_dist.mesmo_vertice is True
    assert comp_dist.chaves_distintas is True
    assert comp_dist.permitem_acoes_diferentes is True
    assert ACAO_ALVO_DESAFIO in comp_dist.acoes_exclusivas_b

    comp_eq = fase4.comparar_configuracoes(est_sem_pista, est_equivalente)
    assert comp_eq.mesmo_vertice is True
    assert comp_eq.chaves_distintas is False
    assert comp_eq.permitem_acoes_diferentes is False

    resumo = fase4.obter_resumo()
    assert resumo["concluida"] is True
    assert resumo["metricas"]["estados_distintos_avl"] == 2
    assert resumo["metricas"]["duplicados_bloqueados"] == 1
    assert "F|pistas:-" in resumo["avl_ascii"]
    assert PISTA_AUTENTICACAO in resumo["avl_ascii"]

    # Reinício restaura tudo com segurança
    ok, msg = fase4.reiniciar()
    assert ok is True
    assert "reiniciada" in msg.lower()
    assert fase4.esta_concluida() is False
    assert fase4.avl.total_nos == 0


def test_fase4_prova_completa_com_solver() -> None:
    fase4 = Fase4CofreEstados()
    prova = fase4.executar_prova_cofre()

    assert prova.aprovado is True
    assert prova.prova_chaves_distintas is True
    assert prova.prova_acoes_diferentes is True
    assert prova.prova_duplicado_barrado is True
    assert prova.prova_solver_bfs is True
    assert prova.prova_solver_dfs is True
    assert prova.resultado_bfs.encontrou is True
    assert prova.resultado_dfs.encontrou is True
    assert prova.resultado_bfs.avl_nos > 0
    assert prova.resultado_dfs.avl_nos > 0

    dados = prova.to_dict()
    assert dados["aprovado"] is True
    assert "avl_ascii" in dados


def test_fase4_demonstracao_tecnica_quatro_rotacoes_e_buscas() -> None:
    demo = gerar_demonstracao_tecnica_avl()

    assert set(demo.rotacoes.keys()) == {"LL", "RR", "LR", "RL"}

    for tipo in ("LL", "RR", "LR", "RL"):
        ev = demo.rotacoes[tipo]
        assert ev.tipo == tipo
        assert ev.total_rotacoes == 1
        assert ev.rotacoes_por_tipo[tipo] == 1
        assert ev.altura_final == 2
        assert ev.ascii_antes_insercao
        assert ev.ascii_antes_rotacao
        assert ev.ascii_depois_rotacao
        assert ev.ascii_antes_rotacao != ev.ascii_depois_rotacao
        assert "FB=2" in ev.ascii_antes_rotacao or "FB=-2" in ev.ascii_antes_rotacao
        assert "[R] 20 (h=2, FB=0)" in ev.ascii_depois_rotacao

    # Evidência de busca existente e busca inexistente
    assert demo.busca_existente.encontrada is True
    assert demo.busca_existente.chave_buscada == 30
    assert demo.busca_existente.valor_encontrado == "VRD-SEC-030"
    assert demo.busca_existente.altura_no is not None
    assert demo.busca_existente.fator_balanceamento_no is not None
    assert -1 <= demo.busca_existente.fator_balanceamento_no <= 1

    assert demo.busca_inexistente.encontrada is False
    assert demo.busca_inexistente.chave_buscada == 99
    assert demo.busca_inexistente.valor_encontrado is None
    assert demo.busca_inexistente.altura_no is None
    assert demo.busca_inexistente.fator_balanceamento_no is None

    dados = demo.to_dict()
    assert set(dados["rotacoes"].keys()) == {"LL", "RR", "LR", "RL"}
    assert dados["busca_existente"]["encontrada"] is True
    assert dados["busca_inexistente"]["encontrada"] is False


# ---------------------------------------------------------------------------
# Auditoria de Conformidade com RULES.md (Sprint 4)
# ---------------------------------------------------------------------------


def test_conformidade_sprint4_avl_propria_e_integrada_no_solver() -> None:
    """Garante via AST que `avl.py` é própria (sem set/dict para nós) e usada em `busca.py`."""
    raiz_src = Path(__file__).resolve().parent.parent / "src"
    avl_path = raiz_src / "structures" / "avl.py"
    busca_path = raiz_src / "algorithms" / "busca.py"

    avl_src = avl_path.read_text(encoding="utf-8")
    avl_ast = ast.parse(avl_src, filename=str(avl_path))

    # Garante que ArvoreAVL não armazena nós em set ou dict nativo
    avl_teste: ArvoreAVL[int, str] = ArvoreAVL()
    for k in (30, 20, 10, 40, 50):
        avl_teste.inserir(k, f"v-{k}")
    for nome_attr, valor_attr in vars(avl_teste).items():
        assert not isinstance(valor_attr, (set, dict)), (
            f"ArvoreAVL.{nome_attr} não pode usar set/dict nativo."
        )

    # Garante métodos obrigatórios de rotação presentes em avl.py
    metodos_avl = {
        no.name for no in ast.walk(avl_ast) if isinstance(no, ast.FunctionDef)
    }
    for obrigatorio in (
        "buscar",
        "inserir",
        "contem",
        "altura",
        "fator_balanceamento",
        "em_ordem",
        "rotacao_simples_direita",
        "rotacao_simples_esquerda",
        "rotacao_dupla_direita",
        "rotacao_dupla_esquerda",
        "renderizar_ascii",
    ):
        assert obrigatorio in metodos_avl, f"Método obrigatório ausente em avl.py: {obrigatorio}"

    # Garante que busca.py importa ArvoreAVL e utiliza ControladorVisitadosAVL como padrão
    busca_src = busca_path.read_text(encoding="utf-8")
    busca_ast = ast.parse(busca_src, filename=str(busca_path))

    importou_avl = False
    for no in ast.walk(busca_ast):
        if isinstance(no, ast.ImportFrom) and no.module == "src.structures.avl":
            if any(alias.name == "ArvoreAVL" for alias in no.names):
                importou_avl = True
    assert importou_avl is True
    assert "ControladorVisitadosAVL()" in busca_src

    # Garante que ControladorVisitadosAVL não guarda visitados em set/dict
    ctrl = ControladorVisitadosAVL()
    ctrl.inserir(("A", (), ()))
    for nome_attr, valor_attr in vars(ctrl).items():
        assert not isinstance(valor_attr, (set, dict)), (
            f"ControladorVisitadosAVL.{nome_attr} não pode usar set/dict nativo."
        )
