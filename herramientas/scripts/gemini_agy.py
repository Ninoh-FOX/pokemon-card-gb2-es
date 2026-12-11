#!/usr/bin/env python3
"""Gemini sin API: usa la CLI agy (Google Antigravity) con la cuenta de Google.
Uso (igual que work/tools/gemini.py): gemini_agy.py SALIDA.md PROMPT.txt [ARCHIVO...]
Solo lectura: --mode plan --sandbox. Modelo: Gemini 4 Neon (elegido por el usuario)."""
import pathlib, subprocess, sys, tempfile, time
out, prompt, *files = sys.argv[1:]
d = pathlib.Path(tempfile.mkdtemp(prefix='agy_'))
partes = [pathlib.Path(prompt).read_text()]
for f in files:
    partes.append(f'\n===== ARCHIVO {f} =====\n' + pathlib.Path(f).read_text(errors='replace'))
(d / 'consulta.md').write_text(''.join(partes))
orden = ['agy', '-p', f'Lee entero el archivo {d}/consulta.md y responde a lo que pide. '
         'No modifiques ningún archivo: da tu respuesta completa aquí, en texto. '
         'Léelo solo con tu herramienta de lectura de archivos, por tramos de líneas si es largo; '
         'no ejecutes órdenes de terminal (están denegadas en este modo).',
         '--model', 'gemini-4-neon-high', '--mode', 'plan', '--sandbox', '--add-dir', str(d),
         '--print-timeout', '1500s']
print(f'[{time.strftime("%H:%M:%S")}] agy → {out}', file=sys.stderr, flush=True)
r = subprocess.run(orden, cwd=d, capture_output=True, text=True)
sys.stderr.write(r.stderr[-2000:])
texto = r.stdout.strip()
if r.returncode != 0 or len(texto) < 50:
    print(f'agy falló (código {r.returncode})', file=sys.stderr); sys.exit(1)
pathlib.Path(out).write_text(texto + '\n')
print(f'[{time.strftime("%H:%M:%S")}] respuesta: {len(texto)} caracteres', file=sys.stderr)
