"""Módulos de regras e geração de dados do jogo Urna Lógica (Verídia, 2042)."""

from src.game.fase2 import (
    EVIDENCIAS_INICIAIS,
    SEQUENCIA_ALVO_PADRAO,
    AcaoFase2,
    Fase2Triagem,
)
from src.game.gerador import (
    OPCOES_VERIDIA,
    SECOES_VERIDIA,
    ZONAS_VERIDIA,
    embaralhar_fisher_yates,
    gerar_registros,
)

__all__ = [
    "ZONAS_VERIDIA",
    "SECOES_VERIDIA",
    "OPCOES_VERIDIA",
    "embaralhar_fisher_yates",
    "gerar_registros",
    "EVIDENCIAS_INICIAIS",
    "SEQUENCIA_ALVO_PADRAO",
    "AcaoFase2",
    "Fase2Triagem",
]
