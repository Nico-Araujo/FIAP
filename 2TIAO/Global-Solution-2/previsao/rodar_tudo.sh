#!/usr/bin/env bash
# Reexecuta o pipeline completo (GS-05 a GS-08) com a mesma semente.
set -euo pipefail
cd "$(dirname "$0")"

python "src modelo/gerar_base.py" --semente 42 --inicio 2025-01-01 --fim 2026-09-30 --saida data
python "src modelo/validar_base.py" data relatorios/gs06
python "src modelo/preparar_variaveis.py" data modelo
python "src modelo/treinar_modelo.py" modelo
python "src modelo/prever.py" exemplos/exemplo_entrada.json
