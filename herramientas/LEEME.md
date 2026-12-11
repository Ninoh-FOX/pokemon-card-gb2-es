# Herramientas de la traducción

Estas son las herramientas con las que se ha hecho la traducción. Para jugar no hacen falta: usa el instalador
o el parche del README principal.

## Contenido

| Carpeta / archivo | Qué es |
|---|---|
| `traduccion/textos_es.tsv` | **Todos los textos**: columnas `etiqueta`, `archivo`, `jp` (japonés) y `es` (español). `\n` es un salto de línea. |
| `traduccion/textos_jp.tsv`, `traduccion/base_jp/` | Textos japoneses originales y la base de `src/text/` a partir de la que se regeneran los textos. |
| `traduccion/ataques.tsv`, `traduccion/categorias.tsv`, `traduccion/glosario.md` | Nombres de ataques y categorías de Pokémon (JP → ES) y criterios de la traducción. |
| `traduccion/gfx_jp/` | Gráficos japoneses originales que modifican los scripts de rótulos (para poder volver a generarlos). |
| `traduccion/logo_pokemon_*.txt` | Logo «Pokémon» de estilo TCG1 para el título y los sobres (Y relleno, B contorno, N sombra). |
| `scripts/textos.py` | Inserta `textos_es.tsv` en el código (`insertar`) y comprueba que todo cabe (`verificar`). |
| `scripts/*_es.py`, `scripts/rotulos*.py` | Generan los gráficos traducidos (título, sobres, duelo, tragaperras, Card Pop!…). |
| `scripts/crear_parche.py` | Crea el parche BPS a partir de la ROM japonesa y la ROM compilada. |
| `scripts/auditor_emu.py`, `scripts/emu_secuencia.py` | Pruebas automáticas en emulador (libretro). |
| `scripts/ciclo.sh`, `scripts/aplicar.sh`, `scripts/comprobar_lote.py` | Flujo de trabajo por lotes y revisión. |
| `docs/` | Notas técnicas: reconocimiento del juego, cambios del motor de texto, literales del código. |

Los scripts se escribieron para el equipo de trabajo y usan rutas absolutas (`/opt/codes/traduccion/tcg2/…`);
para usarlos en otro sitio, cambia esas rutas al principio de cada uno.

## Compilar la ROM traducida

El código está en la rama `codigo-fuente` de este repositorio (desensamblado de
[pret/poketcg2](https://github.com/pret/poketcg2) con los cambios de la traducción). Hace falta
[RGBDS](https://rgbds.gbdev.io/) **1.0.0**, Python 3 con Pillow y `make`:

```
git clone -b codigo-fuente https://github.com/Ninoh-FOX/pokemon-card-gb2-es.git fuente
cd fuente
make
```

Al final, `make` avisa de que la suma SHA-1 no coincide: es normal (la compara con la ROM japonesa). El resultado
es `poketcg2.gbc`, con CRC32 `3363724C` si no has cambiado nada.

Para cambiar un texto: edita la columna `es` de `traduccion/textos_es.tsv`, ejecuta
`scripts/textos.py insertar traduccion/textos_es.tsv`, compila y ejecuta `scripts/textos.py verificar`.
No edites a mano `src/text/text*.asm`: se regeneran desde `traduccion/base_jp/`.

Para crear el parche: `scripts/crear_parche.py ROM_JAPONESA poketcg2.gbc PokemonCardGB2_ES.bps`.
