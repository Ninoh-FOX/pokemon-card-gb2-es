#!/bin/bash
# aplicar.sh MENSAJE FINAL.tsv... — normaliza, aplica, inserta, compila, verifica y hace commit
set -e
T=/opt/codes/traduccion/tcg2; cd $T
MSG="$1"; shift
python3 herramientas/normalizar.py "$@"
for f in "$@"; do python3 herramientas/comprobar_lote.py "$f" | grep -v LINEAS | grep -v '^problemas: 0$' && { echo "PROBLEMAS en $f"; exit 1; } || true; done
for f in "$@"; do python3 herramientas/lote.py "$f"; done
python3 herramientas/textos.py insertar traduccion/textos_es.tsv > /tmp/claude-1000/s/294690046912/scratchpad/insertar.log 2>&1 || { tail -5 /tmp/claude-1000/s/294690046912/scratchpad/insertar.log; exit 1; }
cd fuente
W=$(PATH=$T/ext/rgbds:$PATH make -j8 2>&1 | grep -ci warning || true)
[ "$W" = 0 ] || { echo "AVISOS DE COMPILACIÓN: $W"; exit 1; }
cd ..; python3 herramientas/textos.py verificar | tail -1
cd fuente; git add -A; git commit -q -m "$MSG

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_017YQqiAC8JV9RgQSjZwjhjf"; git log --oneline -1
