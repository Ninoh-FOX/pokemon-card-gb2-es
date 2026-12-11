# Pokémon Card GB2: ¡Llega el Team GR! — traducción al español (Game Boy Color)

Traducción completa al español (de España) de **Pokémon Card GB2: GR Dan Sanjou!** (ポケモンカードGB2 GR団参上!),
la segunda entrega del juego de cartas de Pokémon para Game Boy Color, que solo salió en Japón.

Está traducido todo: diálogos, menús, reglas y glosario, todas las cartas (nombres, ataques, Poké-Poderes y
descripciones), la Pokédex de las cartas, los mazos, y los rótulos gráficos (título, sobres, avisos del duelo,
tragaperras, Card Pop!…). La traducción sigue el **japonés original**. Los Pokémon llevan su nombre oficial, y
algunos detalles visuales siguen al primer juego en español (*Pokémon Trading Card Game*): el nivel aparece como
**MI**, los Pokémon en la Banca como **PB1–PB5** y el logo de Pokémon tiene su estilo.

> Este proyecto **no incluye ninguna ROM** ni la distribuye. Necesitas tu propia copia del juego japonés.

---

## Capturas

| | |
|:---:|:---:|
| <img src="capturas/01-titulo.png" width="360" alt="Pantalla de título"><br>Pantalla de título | <img src="capturas/02-intro-sobre.png" width="360" alt="Sobre de la intro"><br>Intro |
| <img src="capturas/03-menu-inicio.png" width="360" alt="Menú de inicio"><br>Menú de inicio | <img src="capturas/04-mapa.png" width="360" alt="Mapa de la isla"><br>Mapa de la isla |
| <img src="capturas/05-dialogo.png" width="360" alt="Diálogos"><br>Diálogos | <img src="capturas/14-menu.png" width="360" alt="Menú"><br>Menú |
| <img src="capturas/06-duelo.png" width="360" alt="Duelo"><br>Duelo | <img src="capturas/07-duelo-mano.png" width="360" alt="Mano"><br>Tu mano |
| <img src="capturas/08-pokemon-en-juego.png" width="360" alt="Pokémon en juego"><br>Pokémon en juego | <img src="capturas/09-duelo-ko.png" width="360" alt="Fuera de combate"><br>Mensajes del duelo |
| <img src="capturas/10-resultado.png" width="360" alt="Resultado"><br>Resultado del duelo | <img src="capturas/11-sobre.png" width="360" alt="Sobre de ampliación"><br>Sobres de ampliación |
| <img src="capturas/12-carta.png" width="360" alt="Ficha de carta"><br>Ficha de carta | <img src="capturas/13-glosario.png" width="360" alt="Glosario"><br>Glosario |

---

## Qué necesitas

| Archivo | Comprobación |
|---|---|
| ROM **japonesa**: *Pokemon Card GB 2 - GR Dan Sanjou! (Japan).gbc* | CRC32 `6C933A14` · MD5 `1134862e84110443190df460351d4575` · SHA-1 `a7e12bcc5f514e3aad8de570fd511aab0a308822` |

La ROM traducida ocupa 4 MiB (la original, 2 MiB): se ha ampliado para que quepa el texto en español.

---

## Opción 1 — El instalador (recomendado, con ventanas, sin instalar nada)

1. Descarga de [**Releases**](https://github.com/Ninoh-FOX/pokemon-card-gb2-es/releases) el instalador para tu sistema:
   - Windows: `PokemonCardGB2-ES-Windows.exe`
   - macOS: `PokemonCardGB2-ES-macOS-arm64` (Apple M1, M2, M3…) o `PokemonCardGB2-ES-macOS` (Mac con Intel)
   - Linux: `PokemonCardGB2-ES-Linux` (PC) o `PokemonCardGB2-ES-Linux-arm64` (ARM: Raspberry Pi, etc.)
2. Ponlo en la misma carpeta que tu ROM japonesa. El nombre del archivo da igual (el instalador la reconoce por
   su contenido), pero debe terminar en `.gbc` o `.gb`.
3. **Haz doble clic** en el instalador. Si no encuentra la ROM, abre una ventana para que la busques.
4. Al terminar te dice dónde ha guardado **`Pokemon Card GB2 (ES).gbc`**: junto a tu ROM o, si esa carpeta no
   admite escritura, junto al instalador. Si ya existía, te pregunta antes de reemplazarla. Nunca modifica tu ROM
   original.

Primera vez en cada sistema:
- **Windows**: puede aparecer «Windows protegió su PC» (SmartScreen), porque el programa no está firmado.
  Pulsa *Más información* → *Ejecutar de todas formas*.
- **macOS**: la primera vez, clic derecho sobre el instalador → *Abrir* → *Abrir*. Si macOS sigue sin dejarte,
  ve a *Ajustes del Sistema → Privacidad y seguridad* y pulsa *Abrir igualmente*. Si al descargarlo pierde el
  permiso de ejecución, abre el Terminal y escribe `chmod +x ` seguido del archivo (puedes arrastrarlo a la
  ventana), y pulsa Intro.
- **Linux**: dale permiso de ejecución (clic derecho → *Propiedades → Permisos → Permitir ejecutar*). Las
  ventanas usan `zenity` o `kdialog`, que traen casi todos los escritorios. Si con doble clic no se abre nada,
  ábrelo desde una terminal en esa carpeta:
  ```
  chmod +x PokemonCardGB2-ES-Linux        # o PokemonCardGB2-ES-Linux-arm64
  ./PokemonCardGB2-ES-Linux
  ```
  Si no hay ventanas disponibles, sigue en modo texto en la propia terminal (también con `-consola`).

## Opción 2 — Solo el parche

1. Descarga `PokemonCardGB2_ES.bps` de [**Releases**](https://github.com/Ninoh-FOX/pokemon-card-gb2-es/releases).
2. Entra en **[Rom Patcher JS](https://www.marcrobledo.com/RomPatcher.js/)**, elige tu ROM japonesa y el
   parche, y pulsa *Aplicar parche*. También sirven Flips, beat o cualquier parcheador BPS.
3. La ROM resultante debe tener CRC32 `3363724C`.

## Jugar

Cualquier emulador de Game Boy Color: mGBA, SameBoy, Gambatte, RetroArch (núcleos Gambatte, SameBoy, mGBA)…
o un cartucho flash. Conviene **empezar una partida nueva**: así eliges un nombre con letras latinas. Los
estados guardados (*save states*) de otras versiones no son compatibles.

*Card Pop!* (intercambio por infrarrojos) funciona entre dos copias traducidas; con un cartucho japonés el nombre
del jugador se verá ilegible.

## Notas de la traducción

- Variante: **castellano de España** (ordenador, vosotros, coger…).
- Nombres propios: transcripción fiel del japonés (Dr. Ooyama, Bill Rich, Rand, Hidero, Norio…); Pokémon con
  su nombre oficial; ataques, entrenadores y términos traducidos del japonés.
- Términos de juego: **mazo**, **Banca**, **PI** (puntos de impacto), **MI** (nivel), Puesto Activo, Premios.
- Gráficos traducidos: título, sobres, cajas de aviso del duelo, ¿Quién gana?/GANA/PIERDE, tragaperras,
  Card Pop!, carteles de las copas y del Diagnóstico de mazo del Dr. Ooyama. Se mantienen, como emblemas, los
  kanji decorativos de los dojos del Fuerte Lucha.

¿Has encontrado un error, un texto cortado o algo sin traducir? Abre un *issue* con una captura y dónde ocurre.

## Para modificar la traducción

El código fuente del juego traducido está en la rama
[**`codigo-fuente`**](https://github.com/Ninoh-FOX/pokemon-card-gb2-es/tree/codigo-fuente), basada en el
desensamblado de [pret/poketcg2](https://github.com/pret/poketcg2). Las herramientas y los textos están en
[`herramientas/`](herramientas/LEEME.md).

## Créditos

- Traducción, herramientas y adaptación gráfica: Ninoh-FOX, con Claude (Anthropic); revisión con Codex y Gemini.
- Desensamblado del juego: [pret/poketcg2](https://github.com/pret/poketcg2).
- *Pokémon Card GB2* © Nintendo / Creatures / GAME FREAK. Pokémon es una marca de Nintendo.
  Proyecto de aficionados sin ánimo de lucro, sin relación con Nintendo ni The Pokémon Company.

Licencia de las herramientas y el instalador: MIT (ver `LICENSE`).
