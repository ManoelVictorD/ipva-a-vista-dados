import json
from datetime import date
from pathlib import Path

import pytest

from ipva_a_vista_dados.validate import frescor_vencido, validar_manifesto

RAIZ = Path(__file__).resolve().parents[1]


def test_manifesto_real():
    manifesto = validar_manifesto(RAIZ / "data" / "raw" / "manifest.json")
    assert manifesto["validade_ate"] == "2027-01-31"
    assert manifesto["rendimento_referencia_mensal_pct"] == 1.08
    assert len(manifesto["fontes"]) == 2


def test_manifesto_invalido(tmp_path):
    caminho = tmp_path / "manifest.json"
    caminho.write_text(json.dumps({"fontes": []}), encoding="utf-8")
    with pytest.raises(ValueError):
        validar_manifesto(caminho)


def test_frescor():
    assert not frescor_vencido("2027-01-31", date(2027, 1, 1))
    assert frescor_vencido("2027-01-31", date(2027, 2, 1))
