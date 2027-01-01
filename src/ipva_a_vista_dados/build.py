"""Pipeline: valida, calcula em DuckDB e Polars e confere os agregados.

Os dois motores calculam os mesmos agregados por caminhos
independentes; divergência reprova a construção. Saídas versionadas:
data/processed/metricas.json, estados.csv e estados.parquet. O banco
DuckDB gerado não é commitado.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import duckdb
import polars as pl

from .estados import enriquecer
from .ingestao import ler_calendarios
from .validate import validar_manifesto

RAIZ = Path(__file__).resolve().parents[2]


def _agregados_polars(estados: list[dict]) -> dict:
    quadro = pl.DataFrame(estados)
    por_regiao = (
        quadro.group_by("regiao")
        .agg(
            pl.len().alias("ufs"),
            (pl.col("status") == "divulgado").sum().alias("divulgadas"),
            pl.col("desconto_pct").mean().round(4).alias("desconto_medio"),
            pl.col("juros_implicito_mensal_pct").mean().round(4).alias("juros_medio"),
        )
        .sort("regiao")
    )
    por_veredito = (
        quadro.group_by("veredito").agg(pl.len().alias("ufs")).sort("veredito")
    )
    por_faixa = (
        quadro.group_by("faixa_desconto").agg(pl.len().alias("ufs")).sort("faixa_desconto")
    )
    return {
        "por_regiao": por_regiao.to_dicts(),
        "por_veredito": por_veredito.to_dicts(),
        "por_faixa": por_faixa.to_dicts(),
        "divulgadas": int((quadro["status"] == "divulgado").sum()),
        "sem_calendario": int((quadro["status"] == "sem_calendario").sum()),
    }


def _agregados_duckdb(estados: list[dict], caminho_banco: Path) -> dict:
    conexao = duckdb.connect(str(caminho_banco))
    try:
        conexao.execute("DROP TABLE IF EXISTS estados")
        conexao.execute(
            "CREATE TABLE estados (uf VARCHAR, estado VARCHAR, regiao VARCHAR,"
            " status VARCHAR, desconto_pct DOUBLE, parcelas_max INTEGER,"
            " juros DOUBLE, faixa VARCHAR, veredito VARCHAR, cartao BOOLEAN)"
        )
        conexao.executemany(
            "INSERT INTO estados VALUES (?,?,?,?,?,?,?,?,?,?)",
            [
                (
                    e["uf"], e["estado"], e["regiao"], e["status"], e["desconto_pct"],
                    e["parcelas_max"], e["juros_implicito_mensal_pct"],
                    e["faixa_desconto"], e["veredito"], e["parcelamento_cartao"],
                )
                for e in estados
            ],
        )
        por_regiao = conexao.execute(
            "SELECT regiao, count(*), sum(CASE WHEN status='divulgado' THEN 1 ELSE 0 END),"
            " round(avg(desconto_pct),4), round(avg(juros),4)"
            " FROM estados GROUP BY regiao ORDER BY regiao"
        ).fetchall()
        por_veredito = conexao.execute(
            "SELECT veredito, count(*) FROM estados GROUP BY veredito ORDER BY veredito"
        ).fetchall()
        por_faixa = conexao.execute(
            "SELECT faixa, count(*) FROM estados GROUP BY faixa ORDER BY faixa"
        ).fetchall()
        total = conexao.execute(
            "SELECT sum(CASE WHEN status='divulgado' THEN 1 ELSE 0 END),"
            " sum(CASE WHEN status='sem_calendario' THEN 1 ELSE 0 END) FROM estados"
        ).fetchone() or (0, 0)
    finally:
        conexao.close()
    return {
        "por_regiao": [
            {
                "regiao": regiao, "ufs": int(ufs), "divulgadas": int(div),
                "desconto_medio": float(desc) if desc is not None else None,
                "juros_medio": float(juros) if juros is not None else None,
            }
            for regiao, ufs, div, desc, juros in por_regiao
        ],
        "por_veredito": [
            {"veredito": v, "ufs": int(n)} for v, n in por_veredito
        ],
        "por_faixa": [
            {"faixa_desconto": f, "ufs": int(n)} for f, n in por_faixa
        ],
        "divulgadas": int(total[0]),
        "sem_calendario": int(total[1]),
    }


def _quase_igual(a: list[dict], b: list[dict]) -> bool:
    if len(a) != len(b):
        return False
    for x, y in zip(a, b, strict=True):
        if set(x) != set(y):
            return False
        for chave in x:
            vx, vy = x[chave], y[chave]
            if isinstance(vx, float) or isinstance(vy, float):
                if vx is None or vy is None or abs(float(vx) - float(vy)) > 0.001:
                    return False
            elif vx != vy:
                return False
    return True


def construir(raiz: Path = RAIZ) -> dict:
    manifesto = validar_manifesto(raiz / "data" / "raw" / "manifest.json")
    linhas = ler_calendarios(raiz / "data" / "raw" / "calendarios.csv")
    rendimento = float(manifesto["rendimento_referencia_mensal_pct"])
    estados = enriquecer(linhas, rendimento)

    processado = raiz / "data" / "processed"
    processado.mkdir(parents=True, exist_ok=True)
    via_polars = _agregados_polars(estados)
    via_duckdb = _agregados_duckdb(estados, processado / "ipva.duckdb")
    if (
        not _quase_igual(via_polars["por_regiao"], via_duckdb["por_regiao"])
        or via_polars["por_veredito"] != via_duckdb["por_veredito"]
        or via_polars["por_faixa"] != via_duckdb["por_faixa"]
        or via_polars["divulgadas"] != via_duckdb["divulgadas"]
        or via_polars["sem_calendario"] != via_duckdb["sem_calendario"]
    ):
        raise RuntimeError("DuckDB e Polars divergiram nos agregados do IPVA")

    com_desconto = [e for e in estados if (e["desconto_pct"] or 0) > 0]
    metricas = {
        "fontes": manifesto["fontes"],
        "recorte_declarado": manifesto["recorte_declarado"],
        "validade_ate": manifesto["validade_ate"],
        "rendimento_referencia_mensal_pct": rendimento,
        "divulgadas": via_polars["divulgadas"],
        "sem_calendario": via_polars["sem_calendario"],
        "sem_calendario_ufs": sorted(
            e["uf"] for e in estados if e["status"] == "sem_calendario"
        ),
        "desconto_min_pct": min(e["desconto_pct"] for e in com_desconto),
        "desconto_max_pct": max(e["desconto_pct"] for e in com_desconto),
        "parcelas_min": min(e["parcelas_max"] for e in estados if e["parcelas_max"]),
        "parcelas_max": max(e["parcelas_max"] for e in estados if e["parcelas_max"]),
        "por_regiao": via_polars["por_regiao"],
        "por_veredito": via_polars["por_veredito"],
        "por_faixa": via_polars["por_faixa"],
        "topo_juros": [
            {
                "uf": e["uf"], "estado": e["estado"],
                "desconto_pct": e["desconto_pct"], "parcelas_max": e["parcelas_max"],
                "juros_implicito_mensal_pct": e["juros_implicito_mensal_pct"],
                "veredito": e["veredito"],
            }
            for e in estados[:5]
        ],
        "cross_check": "duckdb_e_polars_conferem",
    }
    (processado / "metricas.json").write_text(
        json.dumps(metricas, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    campos = [
        "posicao", "uf", "estado", "regiao", "status", "desconto_pct",
        "parcelas_max", "juros_implicito_mensal_pct", "faixa_desconto",
        "veredito", "parcelamento_cartao", "prazo_nota", "bonus_nota",
        "fonte", "data_fonte",
    ]
    with (processado / "estados.csv").open("w", newline="", encoding="utf-8") as arq:
        escritor = csv.DictWriter(
            arq, fieldnames=campos, delimiter=";", lineterminator="\n",
            extrasaction="ignore",
        )
        escritor.writeheader()
        escritor.writerows(estados)
    pl.DataFrame([{c: e[c] for c in campos} for e in estados]).write_parquet(
        processado / "estados.parquet"
    )
    return metricas
