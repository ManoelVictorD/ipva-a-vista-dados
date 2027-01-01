import json
import shutil
from pathlib import Path

from ipva_a_vista_dados.build import construir

RAIZ = Path(__file__).resolve().parents[1]


def test_construir_cross_check(tmp_path):
    destino = tmp_path / "repo"
    shutil.copytree(RAIZ / "data", destino / "data")
    metricas = construir(destino)
    assert metricas["divulgadas"] == 22
    assert metricas["sem_calendario"] == 5
    assert metricas["sem_calendario_ufs"] == ["AM", "MT", "RO", "RR", "TO"]
    assert metricas["desconto_max_pct"] == 20
    assert metricas["cross_check"] == "duckdb_e_polars_conferem"
    assert (destino / "data" / "processed" / "estados.parquet").exists()
    assert (destino / "data" / "processed" / "estados.csv").exists()


def test_metricas_commitadas_batem():
    metricas = json.loads((RAIZ / "data" / "processed" / "metricas.json").read_text())
    assert metricas["validade_ate"] == "2027-01-31"
    assert metricas["divulgadas"] == 22
