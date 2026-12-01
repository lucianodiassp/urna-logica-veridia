"""Regras da Fase 1: O Arquivo Embaralhado (Verídia, 2042).

Encapsula a geração determinística de lotes fictícios (por `seed`), a escolha
de critérios de ordenação (simples ou composto) e a execução instrumentada dos
algoritmos próprios (`bubble_sort`, `merge_sort`, `quick_sort`), mantendo toda
a lógica de regras isolada da camada de interface (`src/ui/`).
"""

from __future__ import annotations

from typing import Any, Callable, Sequence

from src.algorithms.ordenacao import (
    ResultadoOrdenacao,
    bubble_sort,
    merge_sort,
    quick_sort,
)
from src.game.gerador import gerar_registros
from src.models.registro import Registro

SEED_PADRAO_FASE1 = 2042
QUANTIDADE_PADRAO_FASE1 = 25

ChaveRegistroFn = Callable[[Registro], Any]

CRITERIOS_ORDENACAO: dict[str, tuple[str, ChaveRegistroFn]] = {
    "composta": ("Chave Composta (zona, seção, timestamp)", lambda r: r.chave_composta()),
    "zona": ("Zona Eleitoral Fictícia (zona)", lambda r: r.zona),
    "secao": ("Seção Eleitoral Fictícia (seção)", lambda r: r.secao),
    "timestamp": ("Horário do Registro (timestamp)", lambda r: r.timestamp),
    "opcao": ("Código da Opção (opção)", lambda r: r.opcao),
    "id_registro": ("Identificador Único (id_registro)", lambda r: r.id_registro),
}

ALGORITMOS_ORDENACAO: dict[str, tuple[str, Callable[..., ResultadoOrdenacao[Registro]]]] = {
    "bubble_sort": ("Bubble Sort", bubble_sort),
    "merge_sort": ("Merge Sort", merge_sort),
    "quick_sort": ("Quick Sort", quick_sort),
}


def verificar_ordem_registros(
    registros: Sequence[Registro],
    key: ChaveRegistroFn,
) -> bool:
    """Verifica manualmente se `registros` está em ordem não decrescente para `key`."""
    for i in range(len(registros) - 1):
        if key(registros[i]) > key(registros[i + 1]):
            return False
    return True


def registros_para_tabela(registros: Sequence[Registro]) -> list[dict[str, Any]]:
    """Converte uma sequência de `Registro` em lista de dicionários pronta para exibição."""
    return [
        {
            "ID": r.id_registro,
            "Zona": r.zona,
            "Seção": r.secao,
            "Opção": r.opcao,
            "Horário": r.timestamp,
            "Status": r.status,
        }
        for r in registros
    ]


class Fase1ArquivoEmbaralhado:
    """Controlador de estado, ordenação e métricas da Fase 1 (O Arquivo Embaralhado)."""

    def __init__(
        self,
        quantidade: int = QUANTIDADE_PADRAO_FASE1,
        seed: int = SEED_PADRAO_FASE1,
    ) -> None:
        if isinstance(quantidade, bool) or not isinstance(quantidade, int) or quantidade < 1:
            raise ValueError("quantidade deve ser um inteiro positivo.")
        if isinstance(seed, bool) or not isinstance(seed, int):
            raise ValueError("seed deve ser um número inteiro.")

        self._quantidade_inicial: int = quantidade
        self._seed_inicial: int = seed

        self._quantidade: int = quantidade
        self._seed: int = seed
        self._lote_original: list[Registro] = gerar_registros(
            self._quantidade,
            seed=self._seed,
            embaralhar=True,
        )
        self._lote_ordenado: list[Registro] = []
        self._criterio_atual: str = "composta"
        self._algoritmo_atual: str = "merge_sort"
        self._ultimo_resultado: ResultadoOrdenacao[Registro] | None = None
        self._historico_execucoes: list[dict[str, Any]] = []
        self._concluida: bool = False

    @property
    def seed(self) -> int:
        """Retorna a seed atualmente configurada para o lote."""
        return self._seed

    @property
    def quantidade(self) -> int:
        """Retorna a quantidade de registros do lote atual."""
        return self._quantidade

    @property
    def lote_original(self) -> list[Registro]:
        """Retorna cópia do lote embaralhado atual."""
        return list(self._lote_original)

    @property
    def lote_ordenado(self) -> list[Registro]:
        """Retorna cópia do último lote ordenado (ou lista vazia se ainda não ordenado)."""
        return list(self._lote_ordenado)

    @property
    def ultimo_resultado(self) -> ResultadoOrdenacao[Registro] | None:
        """Retorna o objeto `ResultadoOrdenacao` da última ordenação executada."""
        return self._ultimo_resultado

    @property
    def criterio_atual(self) -> str:
        """Retorna o identificador do último critério selecionado."""
        return self._criterio_atual

    @property
    def algoritmo_atual(self) -> str:
        """Retorna o identificador do último algoritmo selecionado."""
        return self._algoritmo_atual

    def esta_concluida(self) -> bool:
        """Indica se o jogador concluiu uma ordenação verificada do lote da Fase 1."""
        return self._concluida

    def gerar_novo_lote(self, quantidade: int, seed: int) -> tuple[bool, str]:
        """Gera um novo lote embaralhado de forma determinística pela `seed`."""
        if isinstance(quantidade, bool) or not isinstance(quantidade, int) or quantidade < 1:
            return (False, "Quantidade inválida: informe um número inteiro maior ou igual a 1.")
        if isinstance(seed, bool) or not isinstance(seed, int):
            return (False, "Seed inválida: informe um número inteiro.")

        self._quantidade = quantidade
        self._seed = seed
        self._lote_original = gerar_registros(quantidade, seed=seed, embaralhar=True)
        self._lote_ordenado = []
        self._ultimo_resultado = None
        return (
            True,
            f"Novo lote embaralhado gerado com {quantidade} registros fictícios (seed={seed}).",
        )

    def ordenar(
        self,
        algoritmo: str = "merge_sort",
        criterio: str = "composta",
    ) -> tuple[bool, str, ResultadoOrdenacao[Registro] | None]:
        """Ordena o lote atual utilizando um dos algoritmos próprios da Fase 1."""
        if algoritmo not in ALGORITMOS_ORDENACAO:
            return (
                False,
                f"Algoritmo inválido: '{algoritmo}'. Use bubble_sort, merge_sort ou quick_sort.",
                None,
            )
        if criterio not in CRITERIOS_ORDENACAO:
            return (
                False,
                f"Critério inválido: '{criterio}'. Critérios disponíveis: "
                f"{', '.join(CRITERIOS_ORDENACAO.keys())}.",
                None,
            )

        nome_alg, fn_alg = ALGORITMOS_ORDENACAO[algoritmo]
        nome_crit, fn_chave = CRITERIOS_ORDENACAO[criterio]

        resultado = fn_alg(self._lote_original, key=fn_chave)
        ordenado_corretamente = verificar_ordem_registros(resultado.dados_ordenados, fn_chave)
        integridade_ok = len(resultado.dados_ordenados) == len(self._lote_original)

        if not (ordenado_corretamente and integridade_ok):  # pragma: no cover - proteção defensiva
            return (False, "Falha na verificação de integridade da ordenação.", resultado)

        self._algoritmo_atual = algoritmo
        self._criterio_atual = criterio
        self._lote_ordenado = list(resultado.dados_ordenados)
        self._ultimo_resultado = resultado
        self._concluida = True

        self._historico_execucoes.append(
            {
                "seed": self._seed,
                "quantidade": self._quantidade,
                "algoritmo": algoritmo,
                "algoritmo_nome": nome_alg,
                "criterio": criterio,
                "criterio_nome": nome_crit,
                "tempo_ms": resultado.tempo_ms,
                "comparacoes": resultado.comparacoes,
                "movimentacoes": resultado.movimentacoes,
            }
        )

        return (
            True,
            f"Lote ordenado com sucesso via {nome_alg} ({nome_crit}) em "
            f"{resultado.tempo_ms:.3f} ms ({resultado.comparacoes} comparações, "
            f"{resultado.movimentacoes} movimentações).",
            resultado,
        )

    def comparar_todos_algoritmos(
        self,
        criterio: str = "composta",
    ) -> tuple[bool, str, list[ResultadoOrdenacao[Registro]]]:
        """Executa Bubble, Merge e Quick Sort sobre o mesmo lote e retorna suas métricas."""
        if criterio not in CRITERIOS_ORDENACAO:
            return (False, f"Critério inválido: '{criterio}'.", [])

        resultados: list[ResultadoOrdenacao[Registro]] = []
        for codigo in ("bubble_sort", "merge_sort", "quick_sort"):
            ok, msg, res = self.ordenar(algoritmo=codigo, criterio=criterio)
            if not ok or res is None:
                return (False, msg, [])
            resultados.append(res)

        equivalentes = (
            resultados[0].dados_ordenados == resultados[1].dados_ordenados
            and resultados[1].dados_ordenados == resultados[2].dados_ordenados
        )
        if not equivalentes:  # pragma: no cover - proteção defensiva
            return (False, "Divergência detectada entre os algoritmos de ordenação.", resultados)

        return (
            True,
            "Comparativo concluído: Bubble, Merge e Quick Sort produziram exatamente a mesma "
            "sequência ordenada com 100% de integridade.",
            resultados,
        )

    def reiniciar(self) -> tuple[bool, str]:
        """Restaura a Fase 1 ao estado inicial com o lote embaralhado padrão."""
        self._quantidade = self._quantidade_inicial
        self._seed = self._seed_inicial
        self._lote_original = gerar_registros(
            self._quantidade,
            seed=self._seed,
            embaralhar=True,
        )
        self._lote_ordenado = []
        self._criterio_atual = "composta"
        self._algoritmo_atual = "merge_sort"
        self._ultimo_resultado = None
        self._historico_execucoes = []
        self._concluida = False
        return (True, "Fase 1 reiniciada para o lote embaralhado inicial.")

    def obter_resumo(self) -> dict[str, Any]:
        """Retorna resumo estruturado do estado e métricas da Fase 1."""
        return {
            "seed": self._seed,
            "quantidade": self._quantidade,
            "criterio_atual": self._criterio_atual,
            "algoritmo_atual": self._algoritmo_atual,
            "concluida": self._concluida,
            "lote_original_tabela": registros_para_tabela(self._lote_original),
            "lote_ordenado_tabela": registros_para_tabela(self._lote_ordenado),
            "ultimo_resultado": (
                self._ultimo_resultado.to_dict() if self._ultimo_resultado is not None else None
            ),
            "historico_execucoes": list(self._historico_execucoes),
        }
