#!/usr/bin/env python3
"""Mutação dirigida: cada mutante precisa mudar o resultado esperado."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ipva_a_vista_dados.calculo import faixa_desconto, juros_implicito_mensal_pct, veredito

if __name__ == "__main__":
    original = juros_implicito_mensal_pct(10, 3)
    mutantes = {
        "desconto menor": juros_implicito_mensal_pct(9, 3),
        "mais parcelas": juros_implicito_mensal_pct(10, 6),
        "desconto zero": juros_implicito_mensal_pct(0, 3),
        "parcela unica": juros_implicito_mensal_pct(10, 1),
    }
    mortos = sum(1 for valor in mutantes.values() if valor != original)
    assert faixa_desconto(3) == "até 3%" and faixa_desconto(20) == "acima de 10%"
    assert veredito(status="divulgado", desconto_pct=10, juros_mensal_pct=11.55,
                    rendimento_mensal_pct=1.08) == "à vista compensa"
    print(f"mutacao dirigida: {mortos}/{len(mutantes)} mortos")
    if mortos != len(mutantes):
        raise SystemExit("mutante sobrevivente: teste fraco")
