import random

import pytest

from ipva_a_vista_dados.calculo import faixa_desconto, juros_implicito_mensal_pct


def test_fuzz_juros_cresce_com_desconto():
    rng = random.Random(42)  # noqa: S311 - fuzz deterministico
    for _ in range(300):
        desconto = rng.uniform(0.1, 30)
        parcelas = rng.randint(2, 12)
        juros = juros_implicito_mensal_pct(desconto, parcelas)
        assert juros > 0
        assert juros_implicito_mensal_pct(desconto + 1, parcelas) > juros
        assert faixa_desconto(desconto) in {
            "até 3%", "4% a 7%", "8% a 10%", "acima de 10%"}


def test_fuzz_absurdo_reprova():
    rng = random.Random(7)  # noqa: S311 - fuzz deterministico
    for _ in range(50):
        with pytest.raises(ValueError):
            juros_implicito_mensal_pct(rng.uniform(100, 500), 3)
