# Pokémon Card GB2 al español — Fase 1: reconocimiento (2026-12-10)

## ROM base
- Pokemon Card GB 2 - GR Dan Sanjou! (Japan).gbc — 2 MiB, MBC5+RAM+BATTERY, SRAM 32 KiB
- CRC32 6C933A14 · SHA1 a7e12bcc5f514e3aad8de570fd511aab0a308822

## Desensamblado pret/poketcg2 (ext/poketcg2)
- Completo: sin baserom; reconstruye la ROM idéntica (SHA1 coincide) con RGBDS v1.0.0 (ext/rgbds).
- Texto en src/text/text1..17.asm (macros textfw/linefw = ancho completo, text/line = medio ancho).
- 6443 punteros (src/text/text_offsets.asm), ~18 000 líneas y ~226 000 caracteres japoneses.
- Puntero de texto = desplazamiento de 24 bits desde BANK(TextOffsets)=$37 (GetTextOffsetFromTextID,
  src/home/print_text.asm): el texto puede ir en cualquier banco $37–$FF. Bancos $38–$48 llenos;
  $49–$4A vacíos. Con la ROM ampliada a 4 MiB hay ~180 bancos libres.

## Fuente
- Medio ancho (src/gfx/fonts/half_width.png, 1bpp, $20–$7F): glifos de 4 px, dos letras por casilla,
  la misma fuente del TCG1 en inglés. Ya incluye É ($40) y é ($60).
- Faltan á í ó ú ñ ü ¿ ¡ (y mayúsculas acentuadas): sustituir símbolos sin uso (≠ ♂ ♀ \ ^ _ { ¦ } | ‾ …), tras comprobar que no se usan.

## Prueba en emulador (prueba_hw/)
- Dos diálogos cambiados a `text`/`line`: se pintan bien, ~35–36 caracteres por línea en la ventana grande.
- emu.py de Riviera (núcleo libretro de mGBA) carga GBC sin cambios.

## Referencias
- Traducción al inglés de Artemis251 (v1.0, 2012), sobre parche binario: solo como referencia de espacio y términos.
- TCG1 oficial en español: glosario de cartas, ataques y términos.

## Consecuencias para el plan
- Trabajar sobre el código fuente (no parche binario): editar .asm, recompilar y generar IPS/BPS contra la ROM JP.
- Pendiente: mover/añadir secciones de texto a bancos nuevos (ampliar a 4 MiB en rgbfix y layout.link),
  revisar rutinas que asumen ancho completo (nombres de cartas, menús de ancho fijo, entrada de nombre,
  números TX_SYMBOL), rótulos gráficos (logo, títulos), y extraer el glosario del TCG1 español.
