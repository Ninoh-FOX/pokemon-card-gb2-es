#!/bin/bash
# ciclo.sh LOTE.tsv NOMBRE  — ciclo completo de un lote de traducción (sin intervención):
#   1) aplica el lote, inserta, compila (sin avisos) y verifica
#   2) Codex revisa  → Gemini contrasta (reintentos) → Codex concluye con el lote final
# Resultado: $R/NOMBRE_final.tsv (etiqueta<TAB>es) y los informes en $R. Lanzar en segundo plano.
set -u
LOTE=$(readlink -f "$1"); N=$2
T=/opt/codes/traduccion/tcg2; R=$T/docs/revisiones/lotes; mkdir -p $R
IA=$T/herramientas/ia.sh; GEM=$T/herramientas/gemini_agy.py
log(){ echo "[$(date +%T)] $*" | tee -a $R/$N.ciclo; }

python3 $T/herramientas/lote.py "$LOTE" || exit 1
python3 $T/herramientas/textos.py insertar $T/traduccion/textos_es.tsv > $R/$N.insercion || { cat $R/$N.insercion; exit 1; }
( cd $T/fuente && PATH=$T/ext/rgbds:$PATH make -j8 2>&1 | grep -iE "warn|error:" | grep -v "compare" ) > $R/$N.make
[ -s $R/$N.make ] && { log "avisos al compilar:"; cat $R/$N.make; exit 1; }
python3 $T/herramientas/textos.py verificar >> $R/$N.insercion || exit 1
python3 - "$LOTE" $R/$N.revisar.tsv <<'PY'
import sys
jp={}
for l in open('/opt/codes/traduccion/tcg2/traduccion/textos_jp.tsv',encoding='utf-8').read().split('\n')[1:]:
    if l: c=l.split('\t'); jp[c[0]]=(c[2],c[4])
out=['etiqueta\tjp\tes\tnota']
for l in open(sys.argv[1],encoding='utf-8').read().split('\n'):
    if l: e,es=l.split('\t'); out.append(f'{e}\t{jp[e][0]}\t{es}\t{jp[e][1]}')
open(sys.argv[2],'w',encoding='utf-8').write('\n'.join(out)+'\n')
PY
log "insertado y compilado; avisos: $(grep -c AVISO $R/$N.insercion)"

COMUN="Proyecto: traducción al castellano (español de España) de Pokémon Card GB2 (GBC, japonés), fiel al japonés. Normas y glosario: $T/traduccion/glosario.md (léelo entero). Lote: $R/$N.revisar.tsv (etiqueta, jp, es, nota; «\\n» = salto de línea; 2 líneas por pantalla; ≤36 medias casillas por línea, <RAMNAME> = 11; la herramienta $T/herramientas/textos.py ya lo ha medido: avisos en $R/$N.insercion). Fuente del juego para contexto: $T/fuente/src (guiones en engine/, textos JP en $T/traduccion/base_jp)."

log "Codex revisa"
$IA "Codex (solo lectura) - $N revisión" $R/$N.codex.log codex exec -s read-only --skip-git-repo-check -C /opt/codes/traduccion -o $R/$N.codex.md \
 "$COMUN
Revisa cada fila: fidelidad al JP, naturalidad en castellano peninsular, registro del personaje, forma neutra de género, coherencia con el glosario, paginación y ancho; consulta los guiones si dudas del contexto. Propón términos nuevos para el glosario si hacen falta. Da solo las filas con cambios, con la redacción exacta. Español. DE ACUERDO / DE ACUERDO CON CAMBIOS / EN DESACUERDO."

if [ "${GEMINI:-1}" = 1 ]; then
log "Gemini contrasta"
printf '%s\n' "Eres revisor de una traducción al castellano (España) de Pokémon Card GB2, fiel al japonés. Adjuntos: glosario y normas, el lote (etiqueta, jp, es, nota; «\\n» = salto; 2 líneas por pantalla; ≤36 medias casillas por línea, cada letra 1, <RAMNAME> = 11) y la revisión de Codex. Para cada cambio de Codex di CONFIRMO / MATIZO / REFUTO con razones y añade los errores que Codex no vio (fidelidad, naturalidad peninsular, género neutro, glosario, ancho). Responde en español, al final una tabla etiqueta → texto recomendado." > $R/$N.gemini_prompt.txt
for i in 1 2 3; do
  $IA "Gemini - $N contraste ($i)" $R/$N.gemini.log python3 $GEM $R/$N.gemini.md $R/$N.gemini_prompt.txt $T/traduccion/glosario.md $R/$N.revisar.tsv $R/$N.codex.md && [ -s $R/$N.gemini.md ] && break
  log "Gemini falló (intento $i)"; sleep 30
done
[ -s $R/$N.gemini.md ] || echo "(Gemini no respondió tras 3 intentos)" > $R/$N.gemini.md
else
  log "Gemini desactivado (sin créditos; contraste pendiente)"
  echo "(Gemini desactivado: sin créditos de API; contraste pendiente para más adelante)" > $R/$N.gemini.md
fi

log "Codex concluye"
$IA "Codex (solo lectura) - $N conclusión" $R/$N.final.log codex exec -s read-only --skip-git-repo-check -C /opt/codes/traduccion -o $R/$N.final.md \
 "$COMUN
Tu revisión: $R/$N.codex.md. Contraste de Gemini: $R/$N.gemini.md. Da la conclusión conjunta: DE ACUERDO CON CAMBIOS o EN DESACUERDO, cambios de glosario acordados, y al final un bloque \`\`\`tsv con TODAS las filas del lote (etiqueta<TAB>es, con «\\n» literal entre líneas, sin cabecera) en su redacción final, cada línea ≤36 medias casillas."
python3 - $R/$N.final.md $R/${N}_final.tsv <<'PY'
import sys,re
s=open(sys.argv[1],encoding='utf-8').read()
m=re.findall(r'```tsv\n(.*?)```',s,re.S)
if m: open(sys.argv[2],'w',encoding='utf-8').write(m[-1].rstrip('\n')+'\n'); print('lote final', sys.argv[2])
else: print('SIN bloque tsv en la conclusión')
PY
log "fin"
