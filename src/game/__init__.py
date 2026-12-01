"""Módulos de regras e geração de dados do jogo Urna Lógica (Verídia, 2042)."""

from src.game.fase2 import (
    EVIDENCIAS_INICIAIS,
    SEQUENCIA_ALVO_PADRAO,
    AcaoFase2,
    Fase2Triagem,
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
    "ORIGEM_PADRAO",
    "DESTINO_PADRAO",
    "ENERGIA_INICIAL_PADRAO",
    "PISTA_AUTENTICACAO",
    "PISTA_SEQUENCIA",
    "PORTA_ARQUIVO_OESTE",
    "PORTA_CENTRO_VALIDACAO",
    "criar_mapa_veridia",
    "gerar_sucessores",
    "Fase3MapaSecoes",
]
