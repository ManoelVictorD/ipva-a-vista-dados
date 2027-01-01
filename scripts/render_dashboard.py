#!/usr/bin/env python3
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ipva_a_vista_dados.report import renderizar_dados_painel

if __name__ == "__main__":
    raiz = Path(__file__).resolve().parents[1]
    metricas = json.loads((raiz / "data" / "processed" / "metricas.json").read_text())
    print(renderizar_dados_painel(metricas, [], raiz))
