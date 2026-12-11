# Fase 2 — motor (estado 2026-12-10)

## Hecho (rama `es` de tcg2/fuente)
- Fuente de medio ancho $20–$FF en ISO-8859-1: á é í ó ú ñ ü Á É Í Ó Ú Ñ Ü ¿ ¡ « » º ª
  (herramientas/fuente_es.py). Excepción: `é` sigue en $60 (charmap original); `É` pasa a $C9.
  Sección propia "Half Width Font".
- ROM de 4 MiB; texto nuevo en banco $80 ("Text 18"). Punteros válidos hasta $FF (Codex r1).
- Prueba en emulador: diálogos de la pantalla inicial en español.
- print_text.asm (r1/g1/r2): al volver de un texto insertado solo se cierra la pareja pendiente si el padre es
  de ancho completo; .tx_ram2 cierra la pareja del padre si el hijo no empieza por TX_HALFWIDTH.
- Codificación ISO-8859-1 pura: é = $E9, É = $C9 (glifos antiguos en $60/$40, sin usar).
- CopyCardNameAndLevel en ROMX ("ES Text Engine") con rama de medio ancho (" Lv12" ASCII, relleno acotado a wDefaultText).
- Límites de texto: caja ancha = 18 casillas interiores = 36 letras de medio ancho por línea (contando expansiones).

## Pendiente
1. Nombre del jugador y de baraja — HECHO (r3/g3/r3b, r4/g4/r4b/r4c): medio ancho (marca + 11 letras jugador,
   + 19 baraja), teclado MAYÚS/minús/Borrar/Fin, validación al abrir (nombre no editable se conserva si no se
   escribe), relleno TX_END al confirmar (Card Pop), subrayado de medio ancho, nombre automático
   «<jugador> NNN» / «Baraja NNN», AppendDeckName acotado en ambas ramas.
   Pendiente: probar en emulador renombrar baraja y la máquina de barajas; traducir el sufijo デッキ.
2. Aplazado: InputMultilineText (sin llamadores) sigue con la tabla española y está roto si se invoca.
3. CopyCardNameAndLevel: hecho. Queda (r2): probar en emulador; validar en la herramienta que nombre+nivel quepan
   (no se trunca en ejecución); adaptar los listados que añaden cantidades (枚, bank02.asm:4572/6910) al ancho de su fila.
4. Literales de ancho completo del motor: HECHO (r5/g5/r5b, r6/g6/r6c; detalle en docs/literales_motor.md).
   Sin sufijo デッキ en listas (nombre recortado por ancho visible), «×N» por carta (SYM_CROSS), «N cartas»
   en la cabecera, «Cartas para regalar», récords «Dr. Ooyama» / «Bill Rich», «Mazo NNN».
   Pendiente en la fase de textos: frases con «mazo» (SavedDeckToMachineText y demás, nombre en línea propia
   de hasta 18 casillas); la herramienta de inserción debe validar que todo nombre de carta es
   [TX_HALFWIDTH, bytes >= $20, TX_END]; el título de wCurDeck=$ff tiene tope de 19 letras.
5. Herramienta de inserción: TSV de traducción → textN.asm repartidos por bancos ($49–$4A, $80–$FF),
   cada cadena entera dentro de un banco; conservar etiquetas/IDs (Codex r1 #3).
6. Pruebas: texto en $FF, texto que acabe en $7FFF, TX_RAM2 entre bancos, líneas al ancho exacto y +1.
7. Glosario oficial del TCG1 español: HECHO → tcg2/glosario/tcg1_es.tsv (herramientas/glosario_tcg1.py).
   ROM EU (En,Es,It): tablas de punteros de 3 bytes en 0x100000 (EN), 0x1A8000 (ES), 0x48000 (IT), 3307 textos;
   alineada con las etiquetas de pret/poketcg (USA, 2989) por contenido del inglés. Texto ES en mayúsculas;
   b=Á e=É g=Í j=Ó m=Ú h=Ñ n=Ü r=¡ s=¿. Términos: deck = MAZO (baraja = barajar), Dr. Mason = DR. MAYO,
   HP = PI, bench = BANCA (solo consulta: decisión del usuario 2026-12-10 = Pokémon con nombre oficial; ataques, entrenadores, personajes y términos traducidos del JP). Los emparejados por aproximación (ratio ≥ 0,5) están sin marcar: revisar al usarlos.

## Regresión a montar (r2)
Padres e hijos de ambos anchos con longitud impar, hijo vacío, TX_RAM2 entre bancos, nombres con nivel y relleno
cero, nombres largos con cantidades, borde de caja (36/37 letras), texto en $FF y TX_END en $7FFF.
