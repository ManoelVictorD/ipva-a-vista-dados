#!/usr/bin/env python3
"""Comando único: valida, constrói, renderiza relatório e painel."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ipva_a_vista_dados.build import construir
from ipva_a_vista_dados.report import renderizar_dados_painel, renderizar_relatorio

if __name__ == "__main__":
    raiz = Path(__file__).resolve().parents[1]
    metricas = construir(raiz)
    renderizar_relatorio(metricas, raiz)
    renderizar_dados_painel(metricas, [], raiz)
    print("reproducao completa: metricas, relatorio e painel atualizados")
