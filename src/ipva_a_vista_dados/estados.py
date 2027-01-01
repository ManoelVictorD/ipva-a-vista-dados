"""Enriquecimento dos calendários: juros implícito, faixa e veredito."""

from __future__ import annotations

from .calculo import faixa_desconto, juros_implicito_mensal_pct, veredito


def enriquecer(linhas: list[dict], rendimento_mensal_pct: float) -> list[dict]:
    resultado = []
    for linha in linhas:
        desconto = linha["desconto_pct"]
        parcelas = linha["parcelas_max"]
        juros = (
            juros_implicito_mensal_pct(desconto, parcelas)
            if desconto is not None and parcelas is not None
            else None
        )
        resultado.append(
            {
                **linha,
                "juros_implicito_mensal_pct": juros,
                "faixa_desconto": faixa_desconto(desconto),
                "veredito": veredito(
                    status=linha["status"],
                    desconto_pct=desconto,
                    juros_mensal_pct=juros,
                    rendimento_mensal_pct=rendimento_mensal_pct,
                    parcelamento_cartao=linha["parcelamento_cartao"],
                ),
            }
        )
    resultado.sort(
        key=lambda e: (
            e["juros_implicito_mensal_pct"] is None,
            -(e["juros_implicito_mensal_pct"] or 0.0),
            e["uf"],
        )
    )
    for posicao, item in enumerate(resultado, start=1):
        item["posicao"] = posicao
    return resultado
