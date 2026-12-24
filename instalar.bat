@echo off
py -m pip install mido
echo Pronto. Gere seu ritmo:
echo set PYTHONPATH=src ^& py -m stylecraft_br generate --preset arrocha -o arrocha.sty --mid
pause
