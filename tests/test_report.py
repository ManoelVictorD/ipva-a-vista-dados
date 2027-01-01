import json
import shutil
from pathlib import Path

from ipva_a_vista_dados.report import renderizar_dados_painel, renderizar_relatorio

RAIZ = Path(__file__).resolve().parents[1]


def test_renderizar(tmp_path):
    shutil.copytree(RAIZ / "data", tmp_path / "data")
    metricas = json.loads((RAIZ / "data" / "processed" / "metricas.json").read_text())
    relatorio = renderizar_relatorio(metricas, tmp_path)
    texto = relatorio.read_text(encoding="utf-8")
    assert "22 UFs" in texto and "Santa Catarina" in texto and "<script" not in texto
    dados = renderizar_dados_painel(metricas, [], tmp_path)
    assert dados.read_text(encoding="utf-8").startswith("window.DADOS_IPVA = ")
