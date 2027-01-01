"""Juros implícito do parcelamento do IPVA, com premissas declaradas.

Premissas (versionadas, nunca escondidas): cota única com desconto e
primeira parcela no mesmo mês (t0), parcelas mensais iguais, total
parcelado igual ao valor cheio. A taxa mensal r resolve
(1 - d) = (1/n) * soma_{k=0}^{n-1} (1+r)^-k, onde d é o desconto e n
o número de parcelas. Onde a primeira parcela vence depois da cota
única, a premissa é simplificadora e está declarada na metodologia.
"""

from __future__ import annotations

import math

UFS_BRASIL = frozenset(
    "AC AL AM AP BA CE DF ES GO MA MG MS MT PA PB PE PI PR RJ RN RO RR RS SC SE SP TO".split()
)
REGIOES = ("Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul")


def _valor_presente_parcelas(taxa_mensal: float, parcelas: int) -> float:
    return sum((1.0 + taxa_mensal) ** -k for k in range(parcelas)) / parcelas


def juros_implicito_mensal_pct(desconto_pct: float, parcelas: int) -> float:
    """Taxa mensal implícita em %; desconto zero devolve 0."""
    if not math.isfinite(desconto_pct) or desconto_pct < 0 or desconto_pct >= 100:
        raise ValueError(f"desconto fora de 0 a 100: {desconto_pct!r}")
    if parcelas < 1 or parcelas > 24:
        raise ValueError(f"parcelas fora do intervalo seguro: {parcelas!r}")
    if desconto_pct == 0 or parcelas == 1:
        return 0.0
    alvo = 1.0 - desconto_pct / 100.0
    baixo, alto = 0.0, 2.0
    for _ in range(200):
        meio = (baixo + alto) / 2.0
        if _valor_presente_parcelas(meio, parcelas) > alvo:
            baixo = meio
        else:
            alto = meio
    return round(((baixo + alto) / 2.0) * 100.0, 4)


def rendimento_mensal_de_anual_pct(taxa_anual_pct: float) -> float:
    if not math.isfinite(taxa_anual_pct) or taxa_anual_pct < 0:
        raise ValueError(f"taxa anual inválida: {taxa_anual_pct!r}")
    return round(((1.0 + taxa_anual_pct / 100.0) ** (1.0 / 12.0) - 1.0) * 100.0, 4)


def faixa_desconto(desconto_pct: float | None) -> str:
    if desconto_pct is None:
        return "sem calendário"
    if desconto_pct == 0:
        return "sem desconto"
    if desconto_pct <= 3:
        return "até 3%"
    if desconto_pct <= 7:
        return "4% a 7%"
    if desconto_pct <= 10:
        return "8% a 10%"
    return "acima de 10%"


def veredito(
    *,
    status: str,
    desconto_pct: float | None,
    juros_mensal_pct: float | None,
    rendimento_mensal_pct: float,
    parcelamento_cartao: bool = False,
) -> str:
    if not math.isfinite(rendimento_mensal_pct) or rendimento_mensal_pct < 0:
        raise ValueError(f"rendimento inválido: {rendimento_mensal_pct!r}")
    if status == "sem_calendario" or desconto_pct is None:
        return "aguardar calendário"
    if desconto_pct == 0:
        return "sem desconto: parcelar"
    if parcelamento_cartao:
        return "comparar com custo do cartão"
    if juros_mensal_pct is None:
        return "aguardar calendário"
    if juros_mensal_pct > rendimento_mensal_pct:
        return "à vista compensa"
    if juros_mensal_pct < rendimento_mensal_pct:
        return "parcelar compensa"
    return "empate técnico"


def economia_a_vista(valor_ipva: float, desconto_pct: float) -> float:
    if not math.isfinite(valor_ipva) or valor_ipva < 0:
        raise ValueError(f"valor do IPVA inválido: {valor_ipva!r}")
    if not math.isfinite(desconto_pct) or desconto_pct < 0 or desconto_pct > 100:
        raise ValueError(f"desconto inválido: {desconto_pct!r}")
    return round(valor_ipva * desconto_pct / 100.0, 2)


def ganho_parcelando(
    valor_ipva: float, desconto_pct: float, parcelas: int, rendimento_mensal_pct: float
) -> float:
    """Diferença em valor presente: à vista menos parcelas descontadas.

    Positivo significa que parcelar e manter o dinheiro aplicado rende
    mais que o desconto, nas premissas declaradas.
    """
    if not math.isfinite(valor_ipva) or valor_ipva < 0:
        raise ValueError(f"valor do IPVA inválido: {valor_ipva!r}")
    if parcelas < 1:
        raise ValueError("parcelas precisa ser positivo")
    taxa = rendimento_mensal_pct / 100.0
    presente_parcelas = valor_ipva * _valor_presente_parcelas(taxa, parcelas)
    a_vista = valor_ipva * (1.0 - desconto_pct / 100.0)
    return round(a_vista - presente_parcelas, 2)
