"""Regras da Fase 2: A Central de Triagem — Enigma da Sequência de Custódia (Verídia, 2042).

Utiliza exclusivamente estruturas lineares próprias (`Fila`, `Pilha` e
`ListaDuplamenteLigada`) para organizar as evidências fictícias `E1..E6` na
trilha de custódia `E2 -> E4 -> E1 -> E6`, com validação estrita de transições,
histórico completo de `desfazer()` em pilha dedicada e verificação dinâmica da
condição de vitória.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Sequence

from src.structures.fila import Fila
from src.structures.lista_ligada import ListaDuplamenteLigada
from src.structures.pilha import Pilha

EVIDENCIAS_INICIAIS: tuple[str, ...] = ("E1", "E2", "E3", "E4", "E5", "E6")
SEQUENCIA_ALVO_PADRAO: tuple[str, ...] = ("E2", "E4", "E1", "E6")

ACAO_FILA_PARA_PILHA = "FILA_PARA_PILHA"
ACAO_FILA_PARA_LISTA = "FILA_PARA_LISTA"
ACAO_PILHA_PARA_LISTA = "PILHA_PARA_LISTA"
ACAO_PILHA_PARA_FILA = "PILHA_PARA_FILA"


@dataclass(frozen=True)
class AcaoFase2:
    """Registro imutável de uma ação válida executada na Fase 2 para suporte a `desfazer()`."""

    tipo: str
    evidencia: str


class Fase2Triagem:
    """Controlador de estado e validação da Fase 2 (A Central de Triagem)."""

    def __init__(
        self,
        evidencias_iniciais: Sequence[str] = EVIDENCIAS_INICIAIS,
        sequencia_alvo: Sequence[str] = SEQUENCIA_ALVO_PADRAO,
    ) -> None:
        evidencias = tuple(evidencias_iniciais)
        alvo = tuple(sequencia_alvo)

        if not evidencias or any(not isinstance(e, str) or not e.strip() for e in evidencias):
            raise ValueError("evidencias_iniciais deve conter códigos de evidência não vazios.")
        if not alvo or any(not isinstance(e, str) or not e.strip() for e in alvo):
            raise ValueError("sequencia_alvo deve conter códigos de evidência não vazios.")

        self._evidencias_iniciais: tuple[str, ...] = evidencias
        self._sequencia_alvo: tuple[str, ...] = alvo

        self._fila_entrada: Fila[str] = Fila()
        self._pilha_temporaria: Pilha[str] = Pilha()
        self._lista_custodia: ListaDuplamenteLigada[str] = ListaDuplamenteLigada()
        self._historico: Pilha[AcaoFase2] = Pilha()

        self._movimentacoes_validas: int = 0
        self._tentativas_invalidas: int = 0
        self._desfazer_executados: int = 0

        self._inicializar_estruturas()

    def _inicializar_estruturas(self) -> None:
        """Popula a fila inicial e zera pilha temporária, lista, histórico e métricas."""
        self._fila_entrada = Fila()
        for evidencia in self._evidencias_iniciais:
            self._fila_entrada.enqueue(evidencia)

        self._pilha_temporaria = Pilha()
        self._lista_custodia = ListaDuplamenteLigada()
        self._historico = Pilha()

        self._movimentacoes_validas = 0
        self._tentativas_invalidas = 0
        self._desfazer_executados = 0

    def _proxima_evidencia_esperada(self) -> str | None:
        """Retorna a próxima evidência esperada na trilha de custódia, ou None se completa."""
        indice = self._lista_custodia.tamanho
        if indice >= len(self._sequencia_alvo):
            return None
        return self._sequencia_alvo[indice]

    def _recolocar_inicio_fila(self, evidencia: str) -> None:
        """Devolve `evidencia` ao início da fila utilizando apenas operações FIFO próprias."""
        nova_fila: Fila[str] = Fila()
        nova_fila.enqueue(evidencia)
        while not self._fila_entrada.is_empty():
            item = self._fila_entrada.dequeue()
            if item is not None:
                nova_fila.enqueue(item)
        self._fila_entrada = nova_fila

    def _remover_fim_fila(self) -> str | None:
        """Remove e retorna o último elemento da fila utilizando apenas operações FIFO próprias."""
        total = self._fila_entrada.tamanho
        if total == 0:
            return None

        nova_fila: Fila[str] = Fila()
        for _ in range(total - 1):
            item = self._fila_entrada.dequeue()
            if item is not None:
                nova_fila.enqueue(item)
        ultimo = self._fila_entrada.dequeue()
        self._fila_entrada = nova_fila
        return ultimo

    def esta_concluida(self) -> bool:
        """Verifica dinamicamente se o percurso da lista ligada coincide com a sequência-alvo."""
        percurso_atual = self._lista_custodia.percorrer()
        if len(percurso_atual) != len(self._sequencia_alvo):
            return False
        for atual, esperado in zip(percurso_atual, self._sequencia_alvo):
            if atual != esperado:
                return False
        return True

    def mover_fila_para_pilha(self) -> tuple[bool, str]:
        """Move a primeira evidência da fila de entrada para o topo da pilha temporária."""
        if self.esta_concluida():
            self._tentativas_invalidas += 1
            return (
                False,
                "A trilha de custódia já foi concluída. Use desfazer() ou reiniciar() para continuar.",
            )

        if self._fila_entrada.is_empty():
            self._tentativas_invalidas += 1
            return (
                False,
                "Movimento inválido: a fila de entrada está vazia.",
            )

        evidencia = self._fila_entrada.dequeue()
        assert evidencia is not None
        self._pilha_temporaria.push(evidencia)
        self._historico.push(AcaoFase2(tipo=ACAO_FILA_PARA_PILHA, evidencia=evidencia))
        self._movimentacoes_validas += 1
        return (
            True,
            f"Evidência '{evidencia}' movida da fila de entrada para a pilha temporária.",
        )

    def mover_fila_para_lista(self) -> tuple[bool, str]:
        """Move a primeira evidência da fila diretamente para a lista de custódia, se válida."""
        if self.esta_concluida():
            self._tentativas_invalidas += 1
            return (
                False,
                "A trilha de custódia já foi concluída. Use desfazer() ou reiniciar() para continuar.",
            )

        if self._fila_entrada.is_empty():
            self._tentativas_invalidas += 1
            return (
                False,
                "Movimento inválido: a fila de entrada está vazia.",
            )

        candidata = self._fila_entrada.peek()
        esperada = self._proxima_evidencia_esperada()
        if candidata != esperada:
            self._tentativas_invalidas += 1
            posicao = self._lista_custodia.tamanho + 1
            return (
                False,
                f"Movimento inválido: '{candidata}' viola a sequência de custódia "
                f"(posição {posicao} espera '{esperada}').",
            )

        evidencia = self._fila_entrada.dequeue()
        assert evidencia is not None
        self._lista_custodia.inserir_fim(evidencia)
        self._historico.push(AcaoFase2(tipo=ACAO_FILA_PARA_LISTA, evidencia=evidencia))
        self._movimentacoes_validas += 1

        if self.esta_concluida():
            return (
                True,
                f"Evidência '{evidencia}' inserida na trilha de custódia. Sequência concluída!",
            )
        return (
            True,
            f"Evidência '{evidencia}' movida da fila de entrada para a trilha de custódia.",
        )

    def mover_pilha_para_lista(self) -> tuple[bool, str]:
        """Move a evidência do topo da pilha temporária para a lista de custódia, se válida."""
        if self.esta_concluida():
            self._tentativas_invalidas += 1
            return (
                False,
                "A trilha de custódia já foi concluída. Use desfazer() ou reiniciar() para continuar.",
            )

        if self._pilha_temporaria.is_empty():
            self._tentativas_invalidas += 1
            return (
                False,
                "Movimento inválido: a pilha temporária está vazia.",
            )

        candidata = self._pilha_temporaria.peek()
        esperada = self._proxima_evidencia_esperada()
        if candidata != esperada:
            self._tentativas_invalidas += 1
            posicao = self._lista_custodia.tamanho + 1
            return (
                False,
                f"Movimento inválido: '{candidata}' no topo da pilha viola a sequência de custódia "
                f"(posição {posicao} espera '{esperada}').",
            )

        evidencia = self._pilha_temporaria.pop()
        assert evidencia is not None
        self._lista_custodia.inserir_fim(evidencia)
        self._historico.push(AcaoFase2(tipo=ACAO_PILHA_PARA_LISTA, evidencia=evidencia))
        self._movimentacoes_validas += 1

        if self.esta_concluida():
            return (
                True,
                f"Evidência '{evidencia}' inserida na trilha de custódia. Sequência concluída!",
            )
        return (
            True,
            f"Evidência '{evidencia}' movida da pilha temporária para a trilha de custódia.",
        )

    def mover_pilha_para_fila(self) -> tuple[bool, str]:
        """Devolve a evidência do topo da pilha temporária para o fim da fila de entrada."""
        if self.esta_concluida():
            self._tentativas_invalidas += 1
            return (
                False,
                "A trilha de custódia já foi concluída. Use desfazer() ou reiniciar() para continuar.",
            )

        if self._pilha_temporaria.is_empty():
            self._tentativas_invalidas += 1
            return (
                False,
                "Movimento inválido: a pilha temporária está vazia.",
            )

        evidencia = self._pilha_temporaria.pop()
        assert evidencia is not None
        self._fila_entrada.enqueue(evidencia)
        self._historico.push(AcaoFase2(tipo=ACAO_PILHA_PARA_FILA, evidencia=evidencia))
        self._movimentacoes_validas += 1
        return (
            True,
            f"Evidência '{evidencia}' devolvida da pilha temporária para o fim da fila de entrada.",
        )

    def desfazer(self) -> tuple[bool, str]:
        """Reverte a última ação válida registrada na pilha de histórico sem corromper o estado."""
        if self._historico.is_empty():
            self._tentativas_invalidas += 1
            return (False, "Não há ações no histórico para desfazer.")

        ultima = self._historico.pop()
        assert ultima is not None

        if ultima.tipo == ACAO_FILA_PARA_PILHA:
            evidencia = self._pilha_temporaria.pop()
            assert evidencia == ultima.evidencia
            self._recolocar_inicio_fila(evidencia)
            descricao = f"retornou '{evidencia}' da pilha temporária para o início da fila"
        elif ultima.tipo == ACAO_FILA_PARA_LISTA:
            evidencia = self._lista_custodia.remover_fim()
            assert evidencia == ultima.evidencia
            self._recolocar_inicio_fila(evidencia)
            descricao = f"retornou '{evidencia}' da trilha de custódia para o início da fila"
        elif ultima.tipo == ACAO_PILHA_PARA_LISTA:
            evidencia = self._lista_custodia.remover_fim()
            assert evidencia == ultima.evidencia
            self._pilha_temporaria.push(evidencia)
            descricao = f"retornou '{evidencia}' da trilha de custódia para o topo da pilha"
        elif ultima.tipo == ACAO_PILHA_PARA_FILA:
            evidencia = self._remover_fim_fila()
            assert evidencia == ultima.evidencia
            self._pilha_temporaria.push(evidencia)
            descricao = f"retornou '{evidencia}' do fim da fila para o topo da pilha"
        else:  # pragma: no cover - proteção defensiva
            return (False, f"Ação desconhecida no histórico: {ultima.tipo!r}.")

        self._desfazer_executados += 1
        return (True, f"Ação desfeita: {descricao}.")

    def reiniciar(self) -> tuple[bool, str]:
        """Restaura a Fase 2 ao estado inicial com todas as evidências na fila de entrada."""
        self._inicializar_estruturas()
        return (True, "Fase 2 reiniciada para o estado inicial.")

    def obter_estado(self) -> dict[str, Any]:
        """Retorna um resumo completo do estado atual das estruturas e métricas da Fase 2."""
        return {
            "fila_entrada": self._fila_entrada.listar(),
            "pilha_temporaria": self._pilha_temporaria.listar(),
            "lista_custodia": self._lista_custodia.percorrer(),
            "sequencia_alvo": list(self._sequencia_alvo),
            "proxima_esperada": self._proxima_evidencia_esperada(),
            "qtd_acoes_historico": self._historico.tamanho,
            "concluida": self.esta_concluida(),
            "metricas": {
                "movimentacoes_validas": self._movimentacoes_validas,
                "tentativas_invalidas": self._tentativas_invalidas,
                "desfazer_executados": self._desfazer_executados,
            },
        }
