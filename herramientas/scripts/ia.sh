#!/bin/bash
# Uso: ia.sh TITULO LOG orden args...   (ejecuta la IA en primer plano, con terminal visible)
# Abre una terminal con tail del LOG, ejecuta la orden, escribe LOG.fin con el código de salida
# y cierra la terminal al acabar (mata solo su propio tail, por PID).
titulo=$1; log=$2; shift 2
: > "$log"; rm -f "$log.fin"
setsid xfce4-terminal --title="$titulo" -x bash -c "echo \$\$ > '$log.pid'; exec tail -n 200 -f '$log'" >/dev/null 2>&1 &
"$@" < /dev/null >> "$log" 2>&1; rc=$?
echo "== FIN (código $rc) $(date +%T) ==" >> "$log"; echo $rc > "$log.fin"
sleep 3; [ -f "$log.pid" ] && kill "$(cat "$log.pid")" 2>/dev/null; rm -f "$log.pid"
exit $rc
