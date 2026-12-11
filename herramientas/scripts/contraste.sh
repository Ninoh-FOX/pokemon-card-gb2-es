#!/bin/bash
# contraste.sh LOTE...  — contraste de Gemini (vía agy) sobre lotes YA aplicados, y arbitraje de Codex.
#   Para cada lote (nombre sin .tsv, p. ej. l13_text3): toma las etiquetas de traduccion/lotes/LOTE.tsv
#   con el texto ACTUAL de textos_es.tsv, Gemini revisa en tandas de 150 filas y propone cambios,
#   Codex arbitra; resultado: $R/LOTE.contraste_final.tsv (etiqueta<TAB>es), que se revisa y aplica a mano.
set -u
T=/opt/codes/traduccion/tcg2; R=$T/docs/revisiones/lotes; mkdir -p $R
IA=$T/herramientas/ia.sh; GEM=$T/herramientas/gemini_agy.py
TANDA=${TANDA:-150}

for N in "$@"; do
log(){ echo "[$(date +%T)] $*" | tee -a $R/$N.contraste; }
[ -s $R/$N.contraste_final.tsv ] && { log "ya hecho"; continue; }
rm -f $R/$N.cont_*.tsv
python3 - $T/traduccion/lotes/$N.tsv $R/$N.cont_ $TANDA <<'PY'
import sys
lote, pre, tanda = sys.argv[1], sys.argv[2], int(sys.argv[3])
fil = {}
for l in open('/opt/codes/traduccion/tcg2/traduccion/textos_es.tsv', encoding='utf-8').read().split('\n')[1:]:
    if l:
        c = l.split('\t'); fil[c[0]] = (c[2], c[3], c[4] if len(c) > 4 else '')
vistas, filas = set(), []
for l in open(lote, encoding='utf-8').read().split('\n'):
    e = l.split('\t')[0]
    if e and e in fil and e not in vistas:
        vistas.add(e); jp, es, nota = fil[e]; filas.append(f'{e}\t{jp}\t{es}\t{nota}')
for k in range(0, len(filas), tanda):
    open(f'{pre}{k // tanda + 1:02d}.tsv', 'w', encoding='utf-8').write(
        'etiqueta\tjp\tes\tnota\n' + '\n'.join(filas[k:k + tanda]) + '\n')
print(len(filas), 'filas')
PY
log "Gemini contrasta $(ls $R/$N.cont_*.tsv | wc -l) tandas"
printf '%s\n' "Eres revisor de una traducción al castellano (España) de Pokémon Card GB2 (GBC), que debe ser fiel al japonés. Adjuntos: el glosario con las normas y una tanda del texto YA traducido (etiqueta, jp, es, nota; «\\n» = salto de línea; 2 líneas por pantalla; ≤36 medias casillas por línea, cada letra cuenta 1, <RAMNAME> = 11; nombres de carta ≤23). Busca solo ERRORES reales: sentido distinto del japonés, omisiones, añadidos, nombres o términos contrarios al glosario, frases poco naturales en castellano peninsular, género no neutro para el jugador, incoherencias de registro, erratas, líneas demasiado largas. No propongas cambios de estilo sin motivo. Responde en español: una explicación breve por fila y, al final, un bloque \`\`\`tsv con las filas a cambiar (etiqueta<TAB>texto propuesto completo, con «\\n» literal entre líneas<TAB>motivo breve), sin cabecera. Si no hay errores, el bloque vacío." > $R/$N.contraste_prompt.txt
: > $R/$N.gem_propuestas.tsv
for t in $R/$N.cont_*.tsv; do
  k=${t##*.cont_}; k=${k%.tsv}
  out=$R/$N.gem_$k.md
  for i in 1 2 3 4 5 6; do
    [ -s $out ] && break
    $IA "Gemini - $N contraste tanda $k ($i)" $R/$N.gem_$k.log python3 $GEM $out $R/$N.contraste_prompt.txt $T/traduccion/glosario.md $t && break
    rm -f $out; log "Gemini falló en tanda $k (intento $i); espero"; sleep $((i * 300))
  done
  [ -s $out ] || { log "Gemini no respondió en tanda $k: me detengo"; exit 1; }
  python3 - $out >> $R/$N.gem_propuestas.tsv <<'PY'
import sys, re
s = open(sys.argv[1], encoding='utf-8').read()
m = re.findall(r'```tsv\n(.*?)```', s, re.S)
if m:
    for l in m[-1].split('\n'):
        if l.count('\t') >= 1: print(l)
PY
done
np=$(grep -c . $R/$N.gem_propuestas.tsv)
log "propuestas de Gemini: $np"
if [ "$np" = 0 ]; then : > $R/$N.contraste_final.tsv; echo "# sin cambios" > $R/$N.contraste_final.tsv; log "fin (sin cambios)"; continue; fi
cat $R/$N.cont_*.tsv | grep -v '^etiqueta' > $R/$N.cont_todo.tsv
log "Codex arbitra"
$IA "Codex (solo lectura) - $N arbitraje" $R/$N.arbitraje.log codex exec -s read-only --skip-git-repo-check -C /opt/codes/traduccion -o $R/$N.arbitraje.md \
 "Proyecto: traducción al castellano (España) de Pokémon Card GB2 (GBC, japonés), fiel al japonés. Normas y glosario: $T/traduccion/glosario.md (léelo entero). Texto actual del lote: $R/$N.cont_todo.tsv (etiqueta, jp, es, nota; «\\n» = salto; 2 líneas por pantalla; ≤36 medias casillas por línea, <RAMNAME> = 11). Gemini ha propuesto estos cambios: $R/$N.gem_propuestas.tsv (etiqueta, propuesta, motivo). Fuente del juego para contexto: $T/fuente/src y textos JP en $T/traduccion/base_jp.
Arbitra cada propuesta: ACEPTO / ACEPTO CON RETOQUE / RECHAZO, con una razón breve (fidelidad al JP, naturalidad peninsular, glosario, género neutro, ancho). Rechaza los cambios de mero estilo. Español. Al final, un bloque \`\`\`tsv solo con las filas que deben cambiar (etiqueta<TAB>texto final completo, con «\\n» literal entre líneas), sin cabecera, cada línea ≤36 medias casillas."
python3 - $R/$N.arbitraje.md $R/$N.contraste_final.tsv <<'PY'
import sys, re
s = open(sys.argv[1], encoding='utf-8').read()
m = re.findall(r'```tsv\n(.*?)```', s, re.S)
open(sys.argv[2], 'w', encoding='utf-8').write((m[-1].rstrip('\n') + '\n') if m and m[-1].strip() else '# sin cambios\n')
print('arbitraje:', sys.argv[2])
PY
log "fin: $(grep -vc '^#' $R/$N.contraste_final.tsv) cambios acordados"
done
