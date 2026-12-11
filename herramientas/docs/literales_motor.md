# Literales de ancho completo del motor (propuesta r5, 2026-12-10)

Fuente: el japonés. Pokémon con nombre oficial; ataques, entrenadores, personajes y términos traducidos del JP
(decisión del usuario 2026-12-10). El glosario del TCG1 español es solo consulta.

## Se quedan (símbolos o letras sin idioma)
- `・` tras el número de mazo (bank02 6040, 8778; bank0e 7751): «1・» → se queda (o «1.» si se cambia a medio ancho).
- `×`, `○`, `※` de la máquina de mazos (bank0e 7813–7883) y `××` de las promo (bank02 7757–7759).
- `★` del glosario (glossary.asm 117), espacios de ancho completo (process_text 405, text_box 70/85).
- Letras de colección `A`–`H`, `P`, `E` (bank02 7505–7538, 7728): códigos de colección, no se traducen.
- `-------------` de huecos vacíos (bank02 7663).
- `_` de InputMultilineText (bank06 7055, aplazado).

## Se traducen del JP
| Sitio | JP | Propuesta ES | Nota de espacio |
|---|---|---|---|
| bank02 AppendDeckName `.text_start` (máquina de mazos, tras el nombre) | デッキ (3 casillas) | «mazo» en medio ancho (2 casillas) + relleno | nombre ≤10 casillas desde x=5, indicador en x=18 |
| bank02 AppendDeckName_Breakdown `.DeckNameSuffix` (desglose del mazo) | デッキ + espacio | «mazo» igual | revisar ancho de la cabecera |
| bank02 DeckNameSuffix (~3563) | デッキ | «mazo» | ¿quién lo usa? |
| bank02 6437 `.title_text` (título de la lista de cartas para regalar, va en wCurDeckName) | あげるカードいちらん | «Cartas para regalar» (medio ancho, 19 letras) | cabe en 20 medias casillas |
| bank02 7009, 7083, 9395; bills_pc 398 | N枚 (contador de cartas) | «×N»: «×» ya existe en ancho completo; o «N» + «c.» | el orden cambia (prefijo); medir columnas |
| save.asm `.default_scorers` (récords por defecto de la máquina de desafíos) | Dr.オーヤマ / ビルリッチ | «Dr. Ooyama» / «Bill Rich» (decididos por el usuario 2026-12-10; mismas grafías en todo el guion) | 12 bytes cada uno; medio ancho con relleno TX_END |
| bank02 .UnnamedDeck | <jugador>のNNN | «<jugador> NNN» (の = posesivo, se omite); de reserva «Mazo NNN» | ya implementado en b6cdecf + «Mazo» |

## Preguntas para la revisión
1. ¿Orden y forma del contador 枚 en cada pantalla (prefijo «×» o sufijo)?
2. ¿«mazo» como sufijo tras el nombre o eliminar el sufijo y alinear el indicador?
3. Lectores de `.default_scorers` (formato de 12 bytes, ¿medio ancho válido ahí?).
