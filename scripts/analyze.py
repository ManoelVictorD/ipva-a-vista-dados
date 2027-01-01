#!/usr/bin/env python3
"""Análise cross-engine: DuckDB e Polars sobre os agregados publicados."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import duckdb
import polars as pl

if __name__ == "__main__":
    raiz = Path(__file__).resolve().parents[1]
    csv_demo = raiz / "data" / "processed" / "estados.csv"
    quadro = pl.read_csv(csv_demo, separator=";")
    via_polars = quadro.group_by("faixa_desconto").agg(pl.len().alias("n")).sort("faixa_desconto").to_dicts()
    con = duckdb.connect()
    via_duckdb = [
        {"faixa_desconto": faixa, "n": int(n)}
        for faixa, n in con.execute(
            "SELECT faixa_desconto, count(*) FROM read_csv_auto(?, delim=';') GROUP BY faixa_desconto ORDER BY faixa_desconto",
            [str(csv_demo)],
        ).fetchall()
    ]
    assert via_polars == via_duckdb, (via_polars, via_duckdb)
    metricas = json.loads((raiz / "data" / "processed" / "metricas.json").read_text())
    print("cross-engine confere:", via_polars, metricas["cross_check"])
