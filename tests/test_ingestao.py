from pathlib import Path

import pytest

from ipva_a_vista_dados.estados import enriquecer
from ipva_a_vista_dados.ingestao import ler_calendarios

RAIZ = Path(__file__).resolve().parents[1]
CAB = ("uf;estado;regiao;status;desconto_pct;parcelas_max;prazo_nota;"
       "bonus_nota;parcelamento_cartao;fonte;data_fonte\n")


def _arquivo(tmp_path, conteudo):
    caminho = tmp_path / "calendarios.csv"
    caminho.write_text(conteudo, encoding="utf-8")
    return caminho


def test_calendarios_reais_completos():
    linhas = ler_calendarios(RAIZ / "data" / "raw" / "calendarios.csv")
    assert len(linhas) == 27
    divulgadas = [l for l in linhas if l["status"] == "divulgado"]
    sem = [l for l in linhas if l["status"] == "sem_calendario"]
    assert len(divulgadas) == 22 and len(sem) == 5
    assert {l["uf"] for l in sem} == {"AM", "MT", "RO", "RR", "TO"}
    assert all(l["desconto_pct"] is None for l in sem)
    sc = next(l for l in linhas if l["uf"] == "SC")
    assert sc["desconto_pct"] == 0  # zero publicado, diferente de ausência


def test_enriquecer_ranking_e_veredito():
    linhas = ler_calendarios(RAIZ / "data" / "raw" / "calendarios.csv")
    estados = enriquecer(linhas, 1.08)
    assert estados[0]["juros_implicito_mensal_pct"] >= estados[1]["juros_implicito_mensal_pct"]
    assert [e["posicao"] for e in estados] == list(range(1, 28))
    sp = next(e for e in estados if e["uf"] == "SP")
    assert sp["veredito"] == "à vista compensa"
    se = next(e for e in estados if e["uf"] == "SE")
    assert se["veredito"] == "comparar com custo do cartão"


@pytest.mark.parametrize("linha", [
    "XX;Exemplo;Sul;divulgado;3;3;;;nao;Fonte;2026-12-30\n",
    "SP;São Paulo;Sudeste;inventado;3;3;;;nao;Fonte;2026-12-30\n",
    "SP;São Paulo;Sudeste;divulgado;150;3;;;nao;Fonte;2026-12-30\n",
    "SP;São Paulo;Sudeste;divulgado;3;3;;;nao;;2026-12-30\n",
    "SP;São Paulo;Sudeste;divulgado;3;3;;;talvez;Fonte;2026-12-30\n",
    "AM;Amazonas;Norte;sem_calendario;10;3;;;nao;Fonte;2026-12-30\n",
    "SP;São Paulo;Marte;divulgado;3;3;;;nao;Fonte;2026-12-30\n",
])
def test_ingestao_invalida(tmp_path, linha):
    with pytest.raises(ValueError):
        ler_calendarios(_arquivo(tmp_path, CAB + linha))


def test_coluna_ausente_e_incompleto(tmp_path):
    with pytest.raises(ValueError):
        ler_calendarios(_arquivo(tmp_path, "uf;estado\nSP;São Paulo\n"))
    linha = "SP;São Paulo;Sudeste;divulgado;3;5;;;nao;Fonte;2026-12-30\n"
    with pytest.raises(ValueError):
        ler_calendarios(_arquivo(tmp_path, CAB + linha))
