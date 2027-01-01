import pytest

from ipva_a_vista_dados.calculo import (
    economia_a_vista,
    faixa_desconto,
    ganho_parcelando,
    juros_implicito_mensal_pct,
    rendimento_mensal_de_anual_pct,
    veredito,
)


@pytest.mark.parametrize("desconto,parcelas,esperado", [
    (3, 5, 1.55), (7, 10, 1.65), (8, 10, 1.90), (3, 3, 3.13),
    (6, 5, 3.19), (10, 6, 4.42), (20, 6, 9.91), (10, 3, 11.55),
])
def test_juros_confere_com_a_fonte(desconto, parcelas, esperado):
    assert juros_implicito_mensal_pct(desconto, parcelas) == pytest.approx(esperado, abs=0.02)


def test_juros_zero_sem_desconto_ou_parcela_unica():
    assert juros_implicito_mensal_pct(0, 5) == 0.0
    assert juros_implicito_mensal_pct(10, 1) == 0.0


@pytest.mark.parametrize("desconto,parcelas", [(-1, 3), (100, 3), (10, 0), (10, 99)])
def test_juros_entradas_invalidas(desconto, parcelas):
    with pytest.raises(ValueError):
        juros_implicito_mensal_pct(desconto, parcelas)


def test_rendimento_mensal_da_selic():
    assert rendimento_mensal_de_anual_pct(13.75) == pytest.approx(1.08, abs=0.01)
    with pytest.raises(ValueError):
        rendimento_mensal_de_anual_pct(-1)


@pytest.mark.parametrize("valor,esperado", [
    (None, "sem calendário"), (0, "sem desconto"), (3, "até 3%"),
    (5, "4% a 7%"), (10, "8% a 10%"), (15, "acima de 10%"), (20, "acima de 10%"),
])
def test_faixas(valor, esperado):
    assert faixa_desconto(valor) == esperado


def test_vereditos():
    base = dict(status="divulgado", desconto_pct=3, juros_mensal_pct=1.55,
                rendimento_mensal_pct=1.08)
    assert veredito(**base) == "à vista compensa"
    assert veredito(**{**base, "rendimento_mensal_pct": 2.0}) == "parcelar compensa"
    assert veredito(**{**base, "rendimento_mensal_pct": 1.55}) == "empate técnico"
    assert veredito(status="sem_calendario", desconto_pct=None, juros_mensal_pct=None,
                    rendimento_mensal_pct=1.08) == "aguardar calendário"
    assert veredito(status="divulgado", desconto_pct=0, juros_mensal_pct=0,
                    rendimento_mensal_pct=1.08) == "sem desconto: parcelar"
    assert veredito(**base, parcelamento_cartao=True) == "comparar com custo do cartão"
    with pytest.raises(ValueError):
        veredito(**{**base, "rendimento_mensal_pct": -1})


def test_economia_e_ganho():
    assert economia_a_vista(3200, 3) == 96.0
    assert ganho_parcelando(3200, 3, 5, 1.08) < 0  # à vista compensa em SP
    assert ganho_parcelando(3200, 3, 5, 3.0) > 0  # rendimento alto: parcelar
    with pytest.raises(ValueError):
        economia_a_vista(-1, 3)
    with pytest.raises(ValueError):
        ganho_parcelando(3200, 3, 0, 1.08)
