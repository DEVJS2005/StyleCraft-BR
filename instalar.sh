#!/usr/bin/env bash
set -e
python3 -m pip install --user mido
echo "Pronto. Gere seu ritmo:"
echo "PYTHONPATH=src python3 -m stylecraft_br generate --preset arrocha -o arrocha.sty --mid"
