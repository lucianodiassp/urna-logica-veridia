"""Testes unitários da Sprint 1: Modelagem de Dados e Fase 1 (O Arquivo Embaralhado)."""

from __future__ import annotations

import ast
from collections import Counter
from pathlib import Path
from typing import Any, Callable, Sequence

import pytest

from src.algorithms.ordenacao import (
    ResultadoOrdenacao,
    bubble_sort,
    merge_sort,
    quick_sort,
)
from src.game.gerador import (
    OPCOES_VERIDIA,
    SECOES_VERIDIA,
    ZONAS_VERIDIA,
    embaralhar_fisher_yates,
    gerar_registros,
)
from src.models.registro import (
    STATUS_CONFERIDO,
    STATUS_DIVERGENTE,
    STATUS_PENDENTE,
    STATUS_VALIDOS,
    Registro,
)

ALGORITMOS_ORDENACAO = [bubble_sort, merge_sort, quick_sort]


def _esta_ordenado(itens: Sequence[Any], key: Callable[[Any], Any] | None = None) -> bool:
    """Verifica manualmente se a sequência está em ordem não decrescente sem usar sorted()."""
    for i in range(len(itens) - 1):
        atual = key(itens[i]) if key is not None else itens[i]
        proximo = key(itens[i + 1]) if key is not None else itens[i + 1]
        if atual > proximo:
            return False
    return True


def _chave_composta(registro: Registro) -> tuple[str, str, str]:
    return (registro.zona, registro.secao, registro.timestamp)


def _garantir_integridade_registros(
    originais: Sequence[Registro],
    ordenados: Sequence[Registro],
) -> None:
    """Garante que nenhum registro foi perdido ou duplicado durante a ordenação."""
    assert len(ordenados) == len(originais)
    ids_originais = Counter(r.id_registro for r in originais)
    ids_ordenados = Counter(r.id_registro for r in ordenados)
    assert ids_ordenados == ids_originais
    assert all(contagem == 1 for contagem in ids_ordenados.values())


# ---------------------------------------------------------------------------
# Testes do Modelo Registro
# ---------------------------------------------------------------------------


def test_registro_valido_criacao_e_chave_composta() -> None:
    reg = Registro(
        id_registro="VRD-2042-000001",
        zona="VRD-Z01",
        secao="SEC-002",
        opcao=101,
        timestamp="09:15:30",
        status=STATUS_PENDENTE,
    )
    assert reg.id_registro == "VRD-2042-000001"
    assert reg.zona == "VRD-Z01"
    assert reg.secao == "SEC-002"
    assert reg.opcao == 101
    assert reg.timestamp == "09:15:30"
    assert reg.status == STATUS_PENDENTE
    assert reg.chave_composta() == ("VRD-Z01", "SEC-002", "09:15:30")


@pytest.mark.parametrize("id_invalido", ["", "   ", "\t\n"])
def test_registro_rejeita_id_vazio(id_invalido: str) -> None:
    with pytest.raises(ValueError, match="id_registro"):
        Registro(
            id_registro=id_invalido,
            zona="VRD-Z01",
            secao="SEC-001",
            opcao=101,
            timestamp="08:00:00",
            status=STATUS_PENDENTE,
        )


def test_registro_rejeita_status_invalido() -> None:
    with pytest.raises(ValueError, match="status"):
        Registro(
            id_registro="VRD-2042-000002",
            zona="VRD-Z01",
            secao="SEC-001",
            opcao=102,
            timestamp="08:30:00",
            status="INVALIDO",
        )


@pytest.mark.parametrize("ts_invalido", ["8:00:00", "24:00:00", "12:60:00", "12:00:60", "abc"])
def test_registro_rejeita_timestamp_invalido(ts_invalido: str) -> None:
    with pytest.raises(ValueError, match="timestamp"):
        Registro(
            id_registro="VRD-2042-000003",
            zona="VRD-Z01",
            secao="SEC-001",
            opcao=103,
            timestamp=ts_invalido,
            status=STATUS_CONFERIDO,
        )


def test_registro_rejeita_opcao_booleana() -> None:
    with pytest.raises(ValueError, match="opcao"):
        Registro(
            id_registro="VRD-2042-000004",
            zona="VRD-Z01",
            secao="SEC-001",
            opcao=True,
            timestamp="10:00:00",
            status=STATUS_DIVERGENTE,
        )


# ---------------------------------------------------------------------------
# Testes do Gerador e Embaralhamento (Fisher-Yates)
# ---------------------------------------------------------------------------


def test_gerador_reprodutibilidade_por_seed() -> None:
    lote_a = gerar_registros(50, seed=2042)
    lote_b = gerar_registros(50, seed=2042)
    lote_c = gerar_registros(50, seed=9999)

    assert lote_a == lote_b
    assert lote_a != lote_c


def test_gerador_ids_unicos_e_dados_ficticios_veridia() -> None:
    registros = gerar_registros(120, seed=1234)
    assert len(registros) == 120

    ids = [r.id_registro for r in registros]
    assert len(set(ids)) == 120

    for reg in registros:
        assert reg.zona in ZONAS_VERIDIA
        assert reg.secao in SECOES_VERIDIA
        assert reg.opcao in OPCOES_VERIDIA
        assert reg.status in STATUS_VALIDOS


def test_gerador_casos_limite() -> None:
    assert gerar_registros(0, seed=42) == []
    unico = gerar_registros(1, seed=42)
    assert len(unico) == 1
    with pytest.raises(ValueError):
        gerar_registros(-5, seed=42)


def test_fisher_yates_reprodutibilidade_integridade_e_imutabilidade() -> None:
    original = list(range(30))
    copia = list(original)

    embaralhado_1 = embaralhar_fisher_yates(original, seed=77)
    embaralhado_2 = embaralhar_fisher_yates(original, seed=77)

    assert original == copia
    assert embaralhado_1 == embaralhado_2
    assert embaralhado_1 != original
    assert Counter(embaralhado_1) == Counter(original)
    assert embaralhar_fisher_yates([], seed=77) == []
    assert embaralhar_fisher_yates([42], seed=77) == [42]


# ---------------------------------------------------------------------------
# Testes dos Algoritmos de Ordenação (Bubble, Merge, Quick)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("algoritmo", ALGORITMOS_ORDENACAO)
def test_ordenacao_lista_vazia(algoritmo: Callable[..., ResultadoOrdenacao[Any]]) -> None:
    res = algoritmo([])
    assert isinstance(res, ResultadoOrdenacao)
    assert res.dados_ordenados == []
    assert res.comparacoes == 0
    assert res.movimentacoes == 0
    assert res.tempo_ms >= 0.0

    dicionario = res.to_dict()
    assert set(dicionario.keys()) == {
        "algoritmo",
        "dados_ordenados",
        "tempo_ms",
        "comparacoes",
        "movimentacoes",
    }


@pytest.mark.parametrize("algoritmo", ALGORITMOS_ORDENACAO)
def test_ordenacao_um_elemento(algoritmo: Callable[..., ResultadoOrdenacao[Any]]) -> None:
    reg = Registro("VRD-2042-000001", "VRD-Z02", "SEC-001", 104, "11:22:33", STATUS_PENDENTE)
    res = algoritmo([reg], key=_chave_composta)
    assert res.dados_ordenados == [reg]
    assert res.comparacoes == 0
    assert res.movimentacoes == 0
    assert res.tempo_ms >= 0.0


@pytest.mark.parametrize("algoritmo", ALGORITMOS_ORDENACAO)
def test_ordenacao_lista_ja_ordenada(algoritmo: Callable[..., ResultadoOrdenacao[int]]) -> None:
    entrada = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    copia = list(entrada)

    res = algoritmo(entrada)
    assert res.dados_ordenados == entrada
    assert entrada == copia
    assert _esta_ordenado(res.dados_ordenados)
    assert res.comparacoes > 0
    if algoritmo is bubble_sort:
        assert res.movimentacoes == 0


@pytest.mark.parametrize("algoritmo", ALGORITMOS_ORDENACAO)
def test_ordenacao_ordem_inversa(algoritmo: Callable[..., ResultadoOrdenacao[int]]) -> None:
    entrada = [10, 9, 8, 7, 6, 5, 4, 3, 2, 1]
    esperado = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

    res = algoritmo(entrada)
    assert res.dados_ordenados == esperado
    assert entrada == [10, 9, 8, 7, 6, 5, 4, 3, 2, 1]
    assert _esta_ordenado(res.dados_ordenados)
    assert res.comparacoes > 0
    assert res.movimentacoes > 0


@pytest.mark.parametrize("algoritmo", ALGORITMOS_ORDENACAO)
def test_ordenacao_valores_repetidos(algoritmo: Callable[..., ResultadoOrdenacao[int]]) -> None:
    entrada = [5, 1, 3, 3, 2, 5, 1, 1, 4, 3, 2, 5]
    esperado = [1, 1, 1, 2, 2, 3, 3, 3, 4, 5, 5, 5]

    res = algoritmo(entrada)
    assert res.dados_ordenados == esperado
    assert Counter(res.dados_ordenados) == Counter(entrada)
    assert _esta_ordenado(res.dados_ordenados)


@pytest.mark.parametrize("algoritmo", ALGORITMOS_ORDENACAO)
def test_ordenacao_chave_simples_e_composta_em_registros(
    algoritmo: Callable[..., ResultadoOrdenacao[Registro]],
) -> None:
    registros = gerar_registros(40, seed=2042)
    copia_original = list(registros)

    res_simples = algoritmo(registros, key=lambda r: r.timestamp)
    assert _esta_ordenado(res_simples.dados_ordenados, key=lambda r: r.timestamp)
    _garantir_integridade_registros(registros, res_simples.dados_ordenados)

    res_composta = algoritmo(registros, key=_chave_composta)
    assert _esta_ordenado(res_composta.dados_ordenados, key=_chave_composta)
    _garantir_integridade_registros(registros, res_composta.dados_ordenados)

    assert registros == copia_original
    assert res_composta.tempo_ms >= 0.0
    assert res_composta.comparacoes > 0


def test_equivalencia_total_entre_algoritmos_chave_composta_gerador() -> None:
    registros = gerar_registros(80, seed=2042)

    res_bubble = bubble_sort(registros, key=_chave_composta)
    res_merge = merge_sort(registros, key=_chave_composta)
    res_quick = quick_sort(registros, key=_chave_composta)

    assert res_bubble.dados_ordenados == res_merge.dados_ordenados
    assert res_merge.dados_ordenados == res_quick.dados_ordenados
    assert _esta_ordenado(res_bubble.dados_ordenados, key=_chave_composta)
    _garantir_integridade_registros(registros, res_bubble.dados_ordenados)


def test_equivalencia_total_com_chaves_compostas_repetidas() -> None:
    registros = [
        Registro("VRD-2042-000001", "VRD-Z02", "SEC-002", 101, "10:00:00", STATUS_PENDENTE),
        Registro("VRD-2042-000002", "VRD-Z01", "SEC-001", 102, "09:00:00", STATUS_CONFERIDO),
        Registro("VRD-2042-000003", "VRD-Z02", "SEC-002", 103, "10:00:00", STATUS_DIVERGENTE),
        Registro("VRD-2042-000004", "VRD-Z01", "SEC-002", 104, "08:30:00", STATUS_PENDENTE),
        Registro("VRD-2042-000005", "VRD-Z01", "SEC-001", 105, "09:00:00", STATUS_PENDENTE),
        Registro("VRD-2042-000006", "VRD-Z02", "SEC-001", 101, "10:00:00", STATUS_CONFERIDO),
        Registro("VRD-2042-000007", "VRD-Z01", "SEC-001", 102, "08:00:00", STATUS_PENDENTE),
    ]

    res_bubble = bubble_sort(registros, key=_chave_composta)
    res_merge = merge_sort(registros, key=_chave_composta)
    res_quick = quick_sort(registros, key=_chave_composta)

    esperado_ids = [
        "VRD-2042-000007",  # Z01, SEC-001, 08:00:00
        "VRD-2042-000002",  # Z01, SEC-001, 09:00:00 (primeiro empate preservado)
        "VRD-2042-000005",  # Z01, SEC-001, 09:00:00 (segundo empate preservado)
        "VRD-2042-000004",  # Z01, SEC-002, 08:30:00
        "VRD-2042-000006",  # Z02, SEC-001, 10:00:00
        "VRD-2042-000001",  # Z02, SEC-002, 10:00:00 (primeiro empate preservado)
        "VRD-2042-000003",  # Z02, SEC-002, 10:00:00 (segundo empate preservado)
    ]

    assert [r.id_registro for r in res_bubble.dados_ordenados] == esperado_ids
    assert res_bubble.dados_ordenados == res_merge.dados_ordenados
    assert res_merge.dados_ordenados == res_quick.dados_ordenados
    _garantir_integridade_registros(registros, res_quick.dados_ordenados)


def test_proibicao_sorted_e_dot_sort_em_src() -> None:
    """Valida via AST que nenhum módulo em src/ utiliza sorted() ou .sort()."""
    raiz_src = Path(__file__).resolve().parent.parent / "src"
    for arquivo in raiz_src.rglob("*.py"):
        arvore = ast.parse(arquivo.read_text(encoding="utf-8"), filename=str(arquivo))
        for no in ast.walk(arvore):
            if isinstance(no, ast.Call):
                if isinstance(no.func, ast.Name) and no.func.id == "sorted":
                    pytest.fail(f"Uso proibido de sorted() encontrado em {arquivo}")
                if isinstance(no.func, ast.Attribute) and no.func.attr == "sort":
                    pytest.fail(f"Uso proibido de .sort() encontrado em {arquivo}")
