"""Testes unitários da Sprint 2: Estruturas Lineares Próprias e Fase 2 (A Central de Triagem)."""

from __future__ import annotations

import ast
from collections import Counter
from pathlib import Path
from typing import Any

import pytest

from src.game.fase2 import (
    EVIDENCIAS_INICIAIS,
    SEQUENCIA_ALVO_PADRAO,
    Fase2Triagem,
)
from src.structures.fila import Fila
from src.structures.lista_ligada import ListaDuplamenteLigada
from src.structures.pilha import Pilha


def _assert_sem_corrupcao_estado(
    estado_antes: dict[str, Any],
    estado_depois: dict[str, Any],
) -> None:
    """Garante que fila, pilha, lista, histórico e conclusão não foram alterados."""
    assert estado_depois["fila_entrada"] == estado_antes["fila_entrada"]
    assert estado_depois["pilha_temporaria"] == estado_antes["pilha_temporaria"]
    assert estado_depois["lista_custodia"] == estado_antes["lista_custodia"]
    assert estado_depois["qtd_acoes_historico"] == estado_antes["qtd_acoes_historico"]
    assert estado_depois["concluida"] == estado_antes["concluida"]


def _assert_conservacao_evidencias(
    estado: dict[str, Any],
    esperadas: tuple[str, ...] = EVIDENCIAS_INICIAIS,
) -> None:
    """Verifica que nenhuma evidência foi perdida ou duplicada entre as três estruturas."""
    todas = (
        estado["fila_entrada"]
        + estado["pilha_temporaria"]
        + estado["lista_custodia"]
    )
    assert Counter(todas) == Counter(esperadas)


# ---------------------------------------------------------------------------
# Testes da Pilha (LIFO)
# ---------------------------------------------------------------------------


def test_pilha_vazia_e_operacoes_seguras() -> None:
    pilha: Pilha[str] = Pilha()
    assert pilha.is_empty() is True
    assert pilha.tamanho == 0
    assert len(pilha) == 0
    assert pilha.listar() == []
    assert pilha.peek() is None
    assert pilha.pop() is None
    assert pilha.is_empty() is True
    assert pilha.tamanho == 0


def test_pilha_um_elemento() -> None:
    pilha: Pilha[str] = Pilha()
    pilha.push("E1")

    assert pilha.is_empty() is False
    assert pilha.tamanho == 1
    assert pilha.peek() == "E1"
    assert pilha.tamanho == 1
    assert pilha.listar() == ["E1"]

    assert pilha.pop() == "E1"
    assert pilha.is_empty() is True
    assert pilha.tamanho == 0
    assert pilha.peek() is None
    assert pilha.pop() is None


def test_pilha_multiplos_push_pop_ordem_lifo() -> None:
    pilha: Pilha[str] = Pilha()
    for item in ("E1", "E2", "E3", "E4"):
        pilha.push(item)

    assert pilha.tamanho == 4
    assert pilha.peek() == "E4"
    assert pilha.listar() == ["E4", "E3", "E2", "E1"]

    assert pilha.pop() == "E4"
    assert pilha.pop() == "E3"
    assert pilha.peek() == "E2"
    assert pilha.tamanho == 2

    pilha.push("E5")
    assert pilha.listar() == ["E5", "E2", "E1"]
    assert pilha.pop() == "E5"
    assert pilha.pop() == "E2"
    assert pilha.pop() == "E1"
    assert pilha.pop() is None
    assert pilha.is_empty() is True


# ---------------------------------------------------------------------------
# Testes da Fila (FIFO)
# ---------------------------------------------------------------------------


def test_fila_vazia_e_operacoes_seguras() -> None:
    fila: Fila[str] = Fila()
    assert fila.is_empty() is True
    assert fila.tamanho == 0
    assert len(fila) == 0
    assert fila.listar() == []
    assert fila.front() is None
    assert fila.peek() is None
    assert fila.dequeue() is None
    assert fila.is_empty() is True
    assert fila.tamanho == 0


def test_fila_um_elemento_e_reutilizacao_apos_esvaziar() -> None:
    fila: Fila[str] = Fila()
    fila.enqueue("E1")

    assert fila.is_empty() is False
    assert fila.tamanho == 1
    assert fila.front() == "E1"
    assert fila.peek() == "E1"
    assert fila.listar() == ["E1"]

    assert fila.dequeue() == "E1"
    assert fila.is_empty() is True
    assert fila.tamanho == 0
    assert fila.dequeue() is None

    # Garante que os ponteiros inicio e fim foram restaurados corretamente
    fila.enqueue("E2")
    fila.enqueue("E3")
    assert fila.front() == "E2"
    assert fila.listar() == ["E2", "E3"]
    assert fila.dequeue() == "E2"
    assert fila.dequeue() == "E3"
    assert fila.is_empty() is True


def test_fila_multiplos_enqueue_dequeue_ordem_fifo() -> None:
    fila: Fila[str] = Fila()
    for item in ("E1", "E2", "E3", "E4"):
        fila.enqueue(item)

    assert fila.tamanho == 4
    assert fila.front() == "E1"
    assert fila.peek() == "E1"
    assert fila.listar() == ["E1", "E2", "E3", "E4"]

    assert fila.dequeue() == "E1"
    assert fila.dequeue() == "E2"
    assert fila.peek() == "E3"
    assert fila.tamanho == 2

    fila.enqueue("E5")
    assert fila.listar() == ["E3", "E4", "E5"]
    assert fila.dequeue() == "E3"
    assert fila.dequeue() == "E4"
    assert fila.dequeue() == "E5"
    assert fila.dequeue() is None
    assert fila.is_empty() is True


# ---------------------------------------------------------------------------
# Testes da Lista Duplamente Ligada
# ---------------------------------------------------------------------------


def test_lista_duplamente_ligada_vazia() -> None:
    lista: ListaDuplamenteLigada[str] = ListaDuplamenteLigada()
    assert lista.is_empty() is True
    assert lista.tamanho == 0
    assert len(lista) == 0
    assert lista.consultar_inicio() is None
    assert lista.consultar_fim() is None
    assert lista.percorrer() == []
    assert lista.percorrer_reverso() == []
    assert lista.buscar("E1") == -1
    assert ("E1" in lista) is False
    assert lista.remover_inicio() is None
    assert lista.remover_fim() is None
    assert lista.remover_valor("E1") is False


def test_lista_insercao_inicio_meio_fim_e_indices_invalidos() -> None:
    lista: ListaDuplamenteLigada[str] = ListaDuplamenteLigada()

    lista.inserir_fim("E4")
    lista.inserir_inicio("E2")
    assert lista.inserir_em(2, "E6") is True
    assert lista.inserir_em(2, "E1") is True
    assert lista.inserir_em(0, "E0") is True

    assert lista.percorrer() == ["E0", "E2", "E4", "E1", "E6"]
    assert lista.percorrer_reverso() == ["E6", "E1", "E4", "E2", "E0"]
    assert lista.consultar_inicio() == "E0"
    assert lista.consultar_fim() == "E6"
    assert lista.tamanho == 5

    # Índices inválidos não devem modificar nem corromper a lista
    assert lista.inserir_em(-1, "EX") is False
    assert lista.inserir_em(6, "EX") is False
    assert lista.inserir_em(True, "EX") is False  # type: ignore[arg-type]
    assert lista.percorrer() == ["E0", "E2", "E4", "E1", "E6"]
    assert lista.tamanho == 5


def test_lista_remocao_inicio_meio_fim_e_inexistente() -> None:
    lista: ListaDuplamenteLigada[str] = ListaDuplamenteLigada()
    for item in ("E1", "E2", "E3", "E4", "E5"):
        lista.inserir_fim(item)

    # Remoção no início
    assert lista.remover_inicio() == "E1"
    assert lista.percorrer() == ["E2", "E3", "E4", "E5"]
    assert lista.percorrer_reverso() == ["E5", "E4", "E3", "E2"]

    # Remoção no fim
    assert lista.remover_fim() == "E5"
    assert lista.percorrer() == ["E2", "E3", "E4"]
    assert lista.percorrer_reverso() == ["E4", "E3", "E2"]

    # Remoção no meio por valor
    assert lista.remover_valor("E3") is True
    assert lista.percorrer() == ["E2", "E4"]
    assert lista.percorrer_reverso() == ["E4", "E2"]

    # Tentativa de remover elemento inexistente
    assert lista.remover_valor("E99") is False
    assert lista.percorrer() == ["E2", "E4"]
    assert lista.tamanho == 2

    # Remover extremos restantes via remover_valor
    assert lista.remover_valor("E2") is True
    assert lista.consultar_inicio() == "E4"
    assert lista.consultar_fim() == "E4"
    assert lista.remover_valor("E4") is True
    assert lista.is_empty() is True
    assert lista.consultar_inicio() is None
    assert lista.consultar_fim() is None


def test_lista_busca_e_elementos_duplicados() -> None:
    lista: ListaDuplamenteLigada[str] = ListaDuplamenteLigada()
    for item in ("E2", "E4", "E2", "E6"):
        lista.inserir_fim(item)

    assert lista.buscar("E2") == 0
    assert lista.buscar("E4") == 1
    assert lista.buscar("E6") == 3
    assert lista.buscar("E9") == -1
    assert ("E4" in lista) is True
    assert ("E9" in lista) is False

    # Remove apenas a primeira ocorrência de E2
    assert lista.remover_valor("E2") is True
    assert lista.percorrer() == ["E4", "E2", "E6"]
    assert lista.buscar("E2") == 1


# ---------------------------------------------------------------------------
# Testes da Fase 2 (A Central de Triagem — Enigma da Sequência de Custódia)
# ---------------------------------------------------------------------------


def test_fase2_estado_inicial() -> None:
    fase = Fase2Triagem()
    estado = fase.obter_estado()

    assert estado["fila_entrada"] == list(EVIDENCIAS_INICIAIS)
    assert estado["pilha_temporaria"] == []
    assert estado["lista_custodia"] == []
    assert estado["sequencia_alvo"] == list(SEQUENCIA_ALVO_PADRAO)
    assert estado["proxima_esperada"] == "E2"
    assert estado["qtd_acoes_historico"] == 0
    assert estado["concluida"] is False
    _assert_conservacao_evidencias(estado)


def test_fase2_jogadas_invalidas_nao_corrompem_dados() -> None:
    fase = Fase2Triagem()

    # 1. Tentar mover da pilha vazia
    antes = fase.obter_estado()
    ok, msg = fase.mover_pilha_para_lista()
    assert ok is False
    assert "vazia" in msg.lower()
    _assert_sem_corrupcao_estado(antes, fase.obter_estado())

    ok, msg = fase.mover_pilha_para_fila()
    assert ok is False
    assert "vazia" in msg.lower()
    _assert_sem_corrupcao_estado(antes, fase.obter_estado())

    # 2. Tentar desfazer com histórico vazio
    ok, msg = fase.desfazer()
    assert ok is False
    assert "histórico" in msg.lower()
    _assert_sem_corrupcao_estado(antes, fase.obter_estado())

    # 3. Tentar mover E1 direto da fila para lista (espera E2)
    ok, msg = fase.mover_fila_para_lista()
    assert ok is False
    assert "E1" in msg and "E2" in msg
    _assert_sem_corrupcao_estado(antes, fase.obter_estado())

    # 4. Empilhar E1 e tentar mover E1 da pilha para lista (ainda espera E2)
    assert fase.mover_fila_para_pilha()[0] is True
    estado_com_e1 = fase.obter_estado()
    ok, msg = fase.mover_pilha_para_lista()
    assert ok is False
    assert "E1" in msg and "E2" in msg
    _assert_sem_corrupcao_estado(estado_com_e1, fase.obter_estado())

    # 5. Esvaziar toda a fila para a pilha e tentar mover da fila vazia
    for _ in range(5):
        assert fase.mover_fila_para_pilha()[0] is True
    estado_fila_vazia = fase.obter_estado()
    assert estado_fila_vazia["fila_entrada"] == []

    ok, msg = fase.mover_fila_para_pilha()
    assert ok is False
    assert "vazia" in msg.lower()
    _assert_sem_corrupcao_estado(estado_fila_vazia, fase.obter_estado())

    ok, msg = fase.mover_fila_para_lista()
    assert ok is False
    assert "vazia" in msg.lower()
    _assert_sem_corrupcao_estado(estado_fila_vazia, fase.obter_estado())
    _assert_conservacao_evidencias(fase.obter_estado())


def test_fase2_desfazer_multiplas_acoes_em_sequencia() -> None:
    fase = Fase2Triagem()
    snapshots = [fase.obter_estado()]

    # Executa todos os 4 tipos de ações válidas
    acoes = [
        fase.mover_fila_para_pilha,   # E1 -> pilha
        fase.mover_fila_para_lista,   # E2 -> lista
        fase.mover_fila_para_pilha,   # E3 -> pilha
        fase.mover_fila_para_lista,   # E4 -> lista
        fase.mover_pilha_para_fila,   # E3 -> fim da fila
        fase.mover_pilha_para_lista,  # E1 -> lista
    ]

    for acao in acoes:
        ok, _ = acao()
        assert ok is True
        snapshots.append(fase.obter_estado())

    assert fase.obter_estado()["lista_custodia"] == ["E2", "E4", "E1"]
    assert fase.obter_estado()["qtd_acoes_historico"] == 6

    # Desfaz uma a uma em ordem inversa e valida restauração exata de cada passo
    for esperado in reversed(snapshots[:-1]):
        ok, _ = fase.desfazer()
        assert ok is True
        atual = fase.obter_estado()
        assert atual["fila_entrada"] == esperado["fila_entrada"]
        assert atual["pilha_temporaria"] == esperado["pilha_temporaria"]
        assert atual["lista_custodia"] == esperado["lista_custodia"]
        assert atual["qtd_acoes_historico"] == esperado["qtd_acoes_historico"]
        assert atual["concluida"] == esperado["concluida"]
        _assert_conservacao_evidencias(atual)

    # Histórico esgotado novamente
    ok, _ = fase.desfazer()
    assert ok is False


def test_fase2_reiniciar_restaura_estado_inicial() -> None:
    fase = Fase2Triagem()
    inicial = fase.obter_estado()

    assert fase.mover_fila_para_pilha()[0] is True
    assert fase.mover_fila_para_lista()[0] is True
    assert fase.mover_fila_para_lista()[0] is False  # tentativa inválida
    assert fase.mover_fila_para_pilha()[0] is True

    ok, msg = fase.reiniciar()
    assert ok is True
    assert "reiniciada" in msg.lower()

    reiniciado = fase.obter_estado()
    assert reiniciado == inicial


def test_fase2_resolucao_completa_enigma_e2_e4_e1_e6() -> None:
    fase = Fase2Triagem()

    sequencia_jogadas = [
        fase.mover_fila_para_pilha,   # Fila:[E2..E6], Pilha:[E1], Lista:[]
        fase.mover_fila_para_lista,   # Fila:[E3..E6], Pilha:[E1], Lista:[E2]
        fase.mover_fila_para_pilha,   # Fila:[E4..E6], Pilha:[E3, E1], Lista:[E2]
        fase.mover_fila_para_lista,   # Fila:[E5, E6], Pilha:[E3, E1], Lista:[E2, E4]
        fase.mover_pilha_para_fila,   # Fila:[E5, E6, E3], Pilha:[E1], Lista:[E2, E4]
        fase.mover_pilha_para_lista,  # Fila:[E5, E6, E3], Pilha:[], Lista:[E2, E4, E1]
        fase.mover_fila_para_pilha,   # Fila:[E6, E3], Pilha:[E5], Lista:[E2, E4, E1]
        fase.mover_fila_para_lista,   # Fila:[E3], Pilha:[E5], Lista:[E2, E4, E1, E6]
    ]

    for indice, jogada in enumerate(sequencia_jogadas):
        ok, msg = jogada()
        assert ok is True, f"Falha inesperada no passo {indice + 1}: {msg}"
        estado = fase.obter_estado()
        _assert_conservacao_evidencias(estado)
        if indice < len(sequencia_jogadas) - 1:
            assert estado["concluida"] is False

    estado_final = fase.obter_estado()
    assert estado_final["concluida"] is True
    assert estado_final["lista_custodia"] == ["E2", "E4", "E1", "E6"]
    assert estado_final["proxima_esperada"] is None
    assert estado_final["qtd_acoes_historico"] == 8
    assert estado_final["metricas"]["movimentacoes_validas"] == 8
    assert estado_final["metricas"]["tentativas_invalidas"] == 0

    # Após conclusão, novas movimentações são bloqueadas sem corromper o estado
    ok, _ = fase.mover_fila_para_pilha()
    assert ok is False
    _assert_sem_corrupcao_estado(estado_final, fase.obter_estado())

    # Mas desfazer após vitória reverte a conclusão dinamicamente
    ok, _ = fase.desfazer()
    assert ok is True
    assert fase.esta_concluida() is False
    assert fase.obter_estado()["lista_custodia"] == ["E2", "E4", "E1"]


def test_fase2_vitoria_dinamica_com_sequencia_customizada() -> None:
    """Comprova que a vitória é validada dinamicamente sem solução fixa escondida."""
    fase = Fase2Triagem(
        evidencias_iniciais=("E1", "E2", "E3"),
        sequencia_alvo=("E3", "E2"),
    )

    assert fase.mover_fila_para_pilha()[0] is True  # E1 -> pilha
    assert fase.mover_fila_para_pilha()[0] is True  # E2 -> pilha (topo=E2)
    assert fase.mover_fila_para_lista()[0] is True  # E3 -> lista
    assert fase.esta_concluida() is False
    assert fase.mover_pilha_para_lista()[0] is True  # E2 -> lista
    assert fase.esta_concluida() is True
    assert fase.obter_estado()["lista_custodia"] == ["E3", "E2"]


# ---------------------------------------------------------------------------
# Auditoria de Conformidade com RULES.md
# ---------------------------------------------------------------------------


def test_proibicao_estruturas_prontas_em_src() -> None:
    """Garante via AST que src/ não importa deque nem queue.Queue e usa nós próprios."""
    raiz_src = Path(__file__).resolve().parent.parent / "src"
    for arquivo in raiz_src.rglob("*.py"):
        arvore = ast.parse(arquivo.read_text(encoding="utf-8"), filename=str(arquivo))
        for no in ast.walk(arvore):
            if isinstance(no, ast.ImportFrom):
                modulo = no.module or ""
                nomes = {alias.name for alias in no.names}
                if modulo == "collections" and "deque" in nomes:
                    pytest.fail(f"Uso proibido de collections.deque em {arquivo}")
                if modulo == "queue" and "Queue" in nomes:
                    pytest.fail(f"Uso proibido de queue.Queue em {arquivo}")
            elif isinstance(no, ast.Import):
                for alias in no.names:
                    if alias.name == "queue":
                        pytest.fail(f"Import proibido de queue em {arquivo}")

    # Verifica em tempo de execução que nenhuma estrutura guarda seus dados em list nativa
    pilha: Pilha[str] = Pilha()
    pilha.push("E1")
    fila: Fila[str] = Fila()
    fila.enqueue("E1")
    lista: ListaDuplamenteLigada[str] = ListaDuplamenteLigada()
    lista.inserir_fim("E1")

    for estrutura in (pilha, fila, lista):
        for nome_attr, valor_attr in vars(estrutura).items():
            assert not isinstance(valor_attr, list), (
                f"{type(estrutura).__name__}.{nome_attr} não pode armazenar dados em list nativa"
            )
