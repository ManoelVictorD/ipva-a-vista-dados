"""A132: contrato de dados executável sobre a superfície real."""

import csv
import io
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

COLUNAS_CALENDARIOS = [
    "uf", "estado", "regiao", "status", "desconto_pct", "parcelas_max",
    "prazo_nota", "bonus_nota", "parcelamento_cartao", "fonte", "data_fonte",
]
COLUNAS_ESTADOS = [
    "posicao", "uf", "estado", "regiao", "status", "desconto_pct",
    "parcelas_max", "juros_implicito_mensal_pct", "faixa_desconto",
    "veredito", "parcelamento_cartao", "prazo_nota", "bonus_nota",
    "fonte", "data_fonte",
]


def _linhas(rel, delimitador=";"):
    bruto = (RAIZ / rel).read_text(encoding="utf-8")
    return list(csv.DictReader(io.StringIO(bruto), delimiter=delimitador))


def test_contrato_calendarios_forma_volume_e_dominio():
    bruto = (RAIZ / "data/raw/calendarios.csv").read_text(encoding="utf-8")
    cabecalho = next(csv.reader(io.StringIO(bruto), delimiter=";"))
    assert cabecalho == COLUNAS_CALENDARIOS
    linhas = _linhas("data/raw/calendarios.csv")
    assert len(linhas) == 27
    assert {l["status"] for l in linhas} <= {"divulgado", "sem_calendario"}
    for linha in linhas:
        assert linha["fonte"] and linha["data_fonte"], linha
        if linha["status"] == "sem_calendario":
            assert linha["desconto_pct"] == "" and linha["parcelas_max"] == "", linha


def test_contrato_estados_processados():
    bruto = (RAIZ / "data/processed/estados.csv").read_text(encoding="utf-8")
    cabecalho = next(csv.reader(io.StringIO(bruto), delimiter=";"))
    assert cabecalho == COLUNAS_ESTADOS
    linhas = _linhas("data/processed/estados.csv")
    assert len(linhas) == 27
    assert {l["veredito"] for l in linhas} <= {
        "à vista compensa", "parcelar compensa", "sem desconto: parcelar",
        "comparar com custo do cartão", "aguardar calendário", "empate técnico",
    }


def test_contrato_manifesto_e_metricas():
    manifesto = json.loads((RAIZ / "data/raw/manifest.json").read_text(encoding="utf-8"))
    assert sorted(manifesto) == [
        "fontes", "recorte_declarado", "rendimento_referencia_mensal_pct", "validade_ate",
    ]
    assert manifesto["validade_ate"] == "2027-01-31"
    metricas = json.loads(
        (RAIZ / "data/processed/metricas.json").read_text(encoding="utf-8")
    )
    assert metricas["cross_check"] == "duckdb_e_polars_conferem"
    assert metricas["divulgadas"] == 22 and metricas["sem_calendario"] == 5
