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
	ld a, 'L'
	ld [hli], a
	ld a, 'v'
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

