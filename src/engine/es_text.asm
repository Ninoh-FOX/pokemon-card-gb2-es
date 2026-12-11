DEF WDEFAULTTEXT_SIZE EQU $3c
	ASSERT HIGH(wDefaultText) == HIGH(wDefaultText + WDEFAULTTEXT_SIZE - 1)

; es: versión de CopyCardNameAndLevel que admite nombres de medio ancho.
; a = longitud del campo en casillas. Devuelve hl justo tras el nombre (y el nivel),
; como la original, para que el llamador pueda cortar el relleno con TX_END.
_CopyCardNameAndLevel::
	push bc
	push de
	ld c, a
	ld hl, wLoadedCard1Name
	ld a, [hli]
	ld h, [hl]
	ld l, a
	ld de, wDefaultText
	call CopyText ; de = TX_END
	ld a, [wDefaultText]
	cp TX_HALFWIDTH
	jr z, .half_width
	call _CopyCardNameAndLevel_FullWidth
	pop de
	pop bc
	ret

.half_width
	; b = medias casillas libres = 2 * c - longitud del nombre (puede ser <= 0)
	push de
	push bc ; GetTextLengthInHalfTiles devuelve en c los bytes: conservar el ancho
	ld hl, wDefaultText
	call GetTextLengthInHalfTiles
	ld a, b ; medias casillas del nombre
	pop bc
	ld b, a
	pop hl ; hl = TX_END del nombre
	ld a, c
	add a
	sub b
	ld b, a
	ld a, [wLoadedCard1Type]
	cp TYPE_ENERGY
	jr nc, .level_done ; energía o entrenador
	ld a, [wLoadedCard1Level]
	or a
	jr z, .level_done
	ld c, a
	ld a, ' '
	ld [hli], a
	ld a, 'M'
	ld [hli], a
	ld a, 'I'
	ld [hli], a
	dec b
	dec b
	dec b
	ld a, c
	cp 10
	jr c, .last_digit
	ld c, '0' - 1
.first_digit_loop
	inc c
	sub 10
	jr nc, .first_digit_loop
	add 10
	ld [hl], c
	inc hl
	dec b
.last_digit
	add '0'
	ld [hli], a
	dec b
.level_done
	push hl
	; rellenar con espacios solo si queda sitio (b > 0 con signo)
	ld a, b
	bit 7, a
	jr nz, .no_fill
	or a
	jr z, .no_fill
.fill_loop
	; no pasar del último byte de wDefaultText (reservado para TX_END)
	ld a, l
	cp LOW(wDefaultText + WDEFAULTTEXT_SIZE - 1)
	jr nc, .no_fill
	ld a, ' '
	ld [hli], a
	dec b
	jr nz, .fill_loop
.no_fill
	ld [hl], TX_END
	pop hl
	pop de
	pop bc
	ret

; copy the name and level of the card at wLoadedCard1 to wDefaultText
; a = length in number of tiles (the resulting string will be padded with spaces to match it)
_CopyCardNameAndLevel_FullWidth:
	ld a, [wLoadedCard1Type]
	cp TYPE_ENERGY
	jr nc, .level_done ; jump if energy or trainer
	ld a, [wLoadedCard1Level]
	or a
	jr z, .level_done
	inc c
	inc c
	ld a, [wLoadedCard1Level]
	cp 10
	jr c, .level_done
	inc c ; second digit
.level_done
	ld hl, wLoadedCard1Name
	ld a, [hli]
	ld h, [hl]
	ld l, a
	ld de, wDefaultText
	push de
	call CopyText
	pop hl
	push de
	ld e, c
	call GetTextLengthInTiles
	add e
	ld c, a
	pop hl
	push hl
.fill_loop
	ld a, $70
	ld [hli], a
	dec c
	jr nz, .fill_loop
	ld [hl], TX_END
	pop hl
	ld a, [wLoadedCard1Type]
	cp TYPE_ENERGY
	jr nc, .done
	ld a, [wLoadedCard1Level]
	or a
	jr z, .done
	ld a, TX_SYMBOL
	ld [hli], a
	ld [hl], SYM_Lv
	inc hl
	ld a, [wLoadedCard1Level]
	cp 10
	jr c, .one_digit
	ld [hl], TX_SYMBOL
	inc hl
	ld b, SYM_0 - 1
.first_digit_loop
	inc b
	sub 10
	jr nc, .first_digit_loop
	add 10
	ld [hl], b ; first digit
	inc hl
.one_digit
	ld [hl], TX_SYMBOL
	inc hl
	add SYM_0
	ld [hl], a ; last (or only) digit
	inc hl
.done
	ret


; es: como _CopyCardNameAndLevel, pero un nombre de medio ancho ocupa EXACTAMENTE
; a casillas: se reserva el nivel (« MI12»), se recorta el nombre por letras y se
; rellena con espacios. Un nombre de ancho completo usa la rutina original (sin recorte).
; Devuelve hl en el TX_END final.
_CopyCardNameAndLevelClamped_ES::
	push bc
	push de
	ld c, a
	ld hl, wLoadedCard1Name
	ld a, [hli]
	ld h, [hl]
	ld l, a
	ld de, wDefaultText
	call CopyText
	ld a, [wDefaultText]
	cp TX_HALFWIDTH
	ld a, c
	pop de
	pop bc
	jr z, .half_width_name
	; ancho completo (solo nombres japoneses sin traducir): rutina original; hl queda
	; tras el nombre y el nivel, antes del relleno ($70), así que el primer $00 desde
	; ahí es el TX_END real
	call _CopyCardNameAndLevel
.find_end
	ld a, [hl]
	or a
	ret z
	inc hl
	jr .find_end
.half_width_name
	push bc
	push de
	add a
	ld b, a ; b = medias casillas del campo
	; e = medias casillas del nivel: 0, 4 (« MI7») o 5 (« MI12»)
	ld e, 0
	ld a, [wLoadedCard1Type]
	cp TYPE_ENERGY
	jr nc, .got_level_width ; energía o entrenador
	ld a, [wLoadedCard1Level]
	or a
	jr z, .got_level_width
	ld e, 4
	cp 10
	jr c, .got_level_width
	inc e
.got_level_width
	ld a, b
	sub e
	ld d, a ; d = letras del nombre que caben
	ld hl, wDefaultText + 1
	ld c, 0
.name_loop
	ld a, [hl]
	cp ' '
	jr c, .name_done ; TX_END o código de control
	ld a, c
	cp d
	jr z, .name_done
	inc hl
	inc c
	jr .name_loop
.name_done
	ld a, b
	sub c
	ld b, a ; b = medias casillas que quedan para el nivel y el relleno
	ld a, e
	or a
	jr z, .fill
	ld a, ' '
	ld [hli], a
	ld a, 'M'
	ld [hli], a
	ld a, 'I'
	ld [hli], a
	ld a, [wLoadedCard1Level]
	cp 10
	jr c, .last_digit
	ld c, '0' - 1
.first_digit_loop
	inc c
	sub 10
	jr nc, .first_digit_loop
	add 10
	ld [hl], c
	inc hl
.last_digit
	add '0'
	ld [hli], a
	ld a, b
	sub e
	ld b, a
.fill
	ld a, b
	or a
	jr z, .done
	ld a, ' '
.fill_loop
	ld [hli], a
	dec b
	jr nz, .fill_loop
.done
	ld [hl], TX_END
	pop de
	pop bc
	ret

; es: escribe en hl (el TX_END de la fila, devuelto por _CopyCardNameAndLevelClamped_ES)
; la cantidad en símbolos de 3 casillas: «␠×7» o «×12» (a = cantidad, se limita a 99).
; Conserva todos los registros.
AppendCardCountCross_ES::
	push af
	push bc
	push hl
	cp 100
	jr c, .got_count
	ld a, 99
.got_count
	ld c, -1
.tens_loop
	inc c
	sub 10
	jr nc, .tens_loop
	add 10
	ld b, a ; b = unidades, c = decenas
	ld a, c
	or a
	jr nz, .two_digits
	ld [hl], TX_SYMBOL
	inc hl
	ld [hl], SYM_SPACE
	inc hl
	ld [hl], TX_SYMBOL
	inc hl
	ld [hl], SYM_CROSS
	inc hl
	jr .ones
.two_digits
	ld [hl], TX_SYMBOL
	inc hl
	ld [hl], SYM_CROSS
	inc hl
	ld [hl], TX_SYMBOL
	inc hl
	add SYM_0
	ld [hli], a
.ones
	ld [hl], TX_SYMBOL
	inc hl
	ld a, b
	add SYM_0
	ld [hli], a
	ld [hl], TX_END
	pop hl
	pop bc
	pop af
	ret
