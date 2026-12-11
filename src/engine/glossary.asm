Glossary:
	xor a
	ld [wd0d2], a
	bank1call SetDefaultPalettes
	lb de, $38, $9f
	call SetupText
	jr .asm_186ba

.OpenScreen
	ld a, $01
	ld [wd0d2], a

.asm_186ba
	xor a
.main_menu
	ld hl, .MainMenuParameters
	call InitializeMenuParameters
	xor a
	ld [wTileMapFill], a
	call ZeroObjectPositions
	ld a, TRUE
	ld [wVBlankOAMCopyToggle], a
	call DoFrame
	call EmptyScreen
	farcall LoadMenuCursorTile
	ld hl, .MainMenuItems
	call PlaceTextItems
	ldtx hl, ChooseWordAndPressAButtonText
	call DrawWideTextBox_PrintText
.loop_input
	call DoFrame
	call HandleMenuInput
	jr nc, .loop_input
	cp MENU_CANCEL
	ret z ; return

	; selection was made
	call EraseCursor
	ldh a, [hCurScrollMenuItem]
	ld [wGlossaryMenu], a
	cp GLOSSARY_EXIT
	ret z ; exit Glossary

	call .ShowMenuContent
	ld a, [wGlossaryMenu]
	cp GLOSSARY_STATUS_WINNING_LOSING
	jr nz, .has_10_topics
; GLOSSARY_STATUS_WINNING_LOSING
	xor a
	ld de, GlossaryTransitionTable_8Topics
	jr .got_transition_table
.has_10_topics
	cp GLOSSARY_SPECIAL_DUEL_RULES
	jr nz, .not_special_duel_rules
; GLOSSARY_SPECIAL_DUEL_RULES
	ld a, [wSpecialRule]
	or a
	jr z, .asm_18714
	dec a
.asm_18714
	ld de, GlossaryTransitionTable_10Topics
	jr .got_transition_table
.not_special_duel_rules
	xor a
	ld de, GlossaryTransitionTable_10Topics
.got_transition_table
	ld [wMultiDirectionalMenuCursorPosition], a
	ld hl, wTransitionTablePtr
	ld [hl], e
	inc hl
	ld [hl], d
	ld a, $ff
	ld [wd0c4], a

	xor a
	ld [wScrollMenuCursorBlinkCounter], a
.topic_menu
	ld a, TRUE
	ld [wVBlankOAMCopyToggle], a
	call DoFrame
	ld a, [wd0d2]
	or a
	call nz, .Func_18763
	farcall HandleMultiDirectionalMenu
	jr nc, .topic_menu
	cp MENU_CANCEL
	jr nz, .selected_topic
	farcall ZeroObjectPositionsAndToggleOAMCopy_Bank02
	ldh a, [hCurScrollMenuItem]
	jp .main_menu

.selected_topic
	push af
	farcall ZeroObjectPositionsAndToggleOAMCopy_Bank02
	pop af
	call .ShowExplanation
	call .ShowMenuContent
	xor a
	ld [wScrollMenuCursorBlinkCounter], a
	jr .topic_menu

.Func_18763:
	ld a, [wGlossaryMenu]
	cp GLOSSARY_SPECIAL_DUEL_RULES
	ret nz ; not in special duel rules menu
	ld a, [wSpecialRule]
	or a
	ret z ; no special rules
	dec a
	sla a
	ld c, a
	ld hl, wScrollMenuCursorBlinkCounter
	ld a, [hl]
	and CURSOR_BLINK_PERIOD_MASK
	ret nz

	ldfw de, "★"
	bit B_CURSOR_BLINK_PERIOD, [hl]
	jr z, .got_tile
	ldfw de, " "
.got_tile
	ld b, $00
	ld hl, .rule_coords
	add hl, bc
	push de
	ld e, [hl]
	inc hl
	ld d, [hl]
	call InitTextPrinting
	pop de
	call Func_22ca
	ret

.rule_coords
	; x, y
	db  3,  8 ; CHLOROPHYLL
	db  5,  8 ; THUNDER_CHARGE
	db  7,  8 ; FLAME_ARMOR
	db  9,  7 ; SMALL_BENCH
	db 11,  7 ; RUNNING_WATER
	db  3, 18 ; EARTH_POWER
	db  5, 17 ; LOW_RESISTANCE
	db  7, 17 ; ENERGY_RETURN
	db  9, 17 ; TOUGH_ESCAPE
	db 11, 18 ; BLACK_HOLE

.MainMenuParameters:
	menu_params 1, 3, 2, 5, SYM_CURSOR_R, SYM_SPACE, NULL

.MainMenuItems:
	textitem 2,  1, GlossaryTitleText
	textitem 3,  3, GlossaryGameBasicsText
	textitem 3,  5, GlossaryCardTypesAndKeywordsText
	textitem 3,  7, GlossaryStatusesAndDecisionText
	textitem 3,  9, GlossarySpecialRulesText
	textitem 3, 11, GlossaryExitText
	textitems_end

; shows which topics are inside this Glossary menu
; each menu has a text ID for title and for the items
.ShowMenuContent:
	xor a
	ld [wTileMapFill], a
	call EmptyScreen
	ld a, [wGlossaryMenu]
	or a
	jr nz, .asm_187df
; GLOSSARY_GAME_BASICS
	ldtx hl, GlossaryGameBasicsText
	ldtx de, GlossaryGameBasicsMenuText
	jr .got_title_and_topics
.asm_187df
	cp GLOSSARY_CARD_TYPE_EXPLANATIONS
	jr nz, .asm_187eb
; GLOSSARY_CARD_TYPE_EXPLANATIONS
	ldtx hl, GlossaryCardTypesAndKeywordsText
	ldtx de, GlossaryCardTypesAndKeywordsMenuText
	jr .got_title_and_topics
.asm_187eb
	cp GLOSSARY_STATUS_WINNING_LOSING
	jr nz, .asm_187f7
; GLOSSARY_STATUS_WINNING_LOSING
	ldtx hl, GlossaryStatusesAndDecisionText
	ldtx de, GlossaryStatusesAndDecisionMenuText
	jr .got_title_and_topics
.asm_187f7
; GLOSSARY_SPECIAL_DUEL_RULES
	lb de, 6, 1
	call InitTextPrinting
	ldtx hl, GlossarySpecialRulesText
	ldtx de, GlossarySpecialRulesMenuText
	push de
	jr .skip_init_text

; hl = title
; de = topics
.got_title_and_topics
	push de
	push hl
	lb de, 3, 1
	call InitTextPrinting
	pop hl
.skip_init_text
	call ProcessTextFromID
	lb de, 1, 3
	call InitTextPrinting
	pop hl
	call ProcessTextFromID
	ldtx hl, ChooseWordAndPressAButtonText
	call DrawWideTextBox_PrintText
	ret

; shows a big box with the explanation of the
; selected topic, each topic has data
; related to the x position of the topic title text
; and the text IDs of the information shown
; waits for the player to press the B button
.ShowExplanation:
	push af
	xor a
	ld [wTileMapFill], a
	call EmptyScreen
	lb de, 0, 4
	lb bc, 20, 14
	call DrawRegularTextBox

	ld a, [wGlossaryMenu]
	or a
	jr nz, .asm_18847
; GLOSSARY_GAME_BASICS
	ld hl, .ExplanationTextData_GameBasics
	push hl
	ldtx hl, GlossaryGameBasicsTitleText
	push hl
	lb de, 5, 0
	jr .got_explanation_data

.asm_18847
	cp GLOSSARY_CARD_TYPE_EXPLANATIONS
	jr nz, .asm_18858
; GLOSSARY_CARD_TYPE_EXPLANATIONS
	ld hl, .ExplanationTextData_CardTypes
	push hl
	ldtx hl, GlossaryCardTypesAndKeywordsTitleText
	push hl
	lb de, 3, 0
	jr .got_explanation_data

.asm_18858
	cp GLOSSARY_STATUS_WINNING_LOSING
	jr nz, .asm_18869
; GLOSSARY_STATUS_WINNING_LOSING
	ld hl, .ExplanationTextData_StatusWinningLosing
	push hl
	ldtx hl, GlossaryStatusesAndDecisionTitleText
	push hl
	lb de, 4, 0
	jr .got_explanation_data

.asm_18869
; GLOSSARY_SPECIAL_DUEL_RULES
	ld hl, .ExplanationTextData_SpecialDuelRules
	push hl
	ldtx hl, GlossarySpecialRulesTitleText
	push hl
	lb de, 5, 0
.got_explanation_data
	call InitTextPrinting
	pop hl
	call ProcessTextFromID
	pop hl
	pop af
	ld c, a
	ld b, $00
	add hl, bc
	sla a
	sla a ; *4
	ld c, a
	add hl, bc

	; topic title
	ld a, [hli]
	push hl
	ld d, a ; x
	ld e, 2
	call InitTextPrinting
	ld a, [hli]
	ld h, [hl]
	ld l, a
	call ProcessTextFromID
	pop hl

	; topic explanation
	lb de, 1, 5
	call InitTextPrinting
	inc hl
	inc hl
	ld a, [hli]
	ld h, [hl]
	ld l, a
	ld a, SINGLE_SPACED
	ld [wLineSeparation], a
	call ProcessTextFromID
	xor a ; DOUBLE_SPACED
	ld [wLineSeparation], a
	call EnableLCD
.loop_wait_b_btn
	call DoFrame
	ldh a, [hKeysPressed]
	and PAD_B
	jr z, .loop_wait_b_btn
	ld a, MENU_CANCEL
	farcall PlaySFXConfirmOrCancel
	ret

MACRO explanation
	db \1 ; title x position
	tx \2 ; title text ID
	tx \3 ; explanation text ID
ENDM

.ExplanationTextData_GameBasics:
	explanation 9, GlossaryDeckTitleText, GlossaryDeckDescriptionText
	explanation 7, GlossaryDeckPileTitleText, GlossaryDeckPileDescriptionText
	explanation 5, GlossaryDiscardPileTitleText, GlossaryDiscardPileDescriptionText
	explanation 9, GlossaryHandTitleText, GlossaryHandDescriptionText
	explanation 6, GlossaryArenaTitleText, GlossaryArenaDescriptionText
	explanation 8, GlossaryBenchTitleText, GlossaryBenchDescriptionText
	explanation 6, GlossaryActivePokemonTitleText, GlossaryActivePokemonDescriptionText
	explanation 5, GlossaryBenchedPokemonTitleText, GlossaryBenchedPokemonDescriptionText
	explanation 6, GlossaryPrizesTitleText, GlossaryPrizesDescriptionText
	explanation 5, GlossaryDamageCountersTitleText, GlossaryDamageCountersDescriptionText

.ExplanationTextData_CardTypes:
	explanation 5, GlossaryEnergyCardsTitleText, GlossaryEnergyCardsDescriptionText
	explanation 5, GlossaryTrainerCardsTitleText, GlossaryTrainerCardsDescriptionText
	explanation 6, GlossaryBasicPokemonTitleText, GlossaryBasicPokemonText
	explanation 5, GlossaryEvolutionCardsTitleText, GlossaryEvolutionCardsDescriptionText
	explanation 6, GlossaryDarkEvolutionCardsTitleText, GlossaryDarkEvolutionCardsDescriptionText
	explanation 8, GlossaryAttackTitleText, GlossaryAttackDescriptionText
	explanation 7, GlossaryPokemonPowerTitleText, GlossaryPokemonPowerDescriptionText
	explanation 7, GlossaryWeaknessTitleText, GlossaryWeaknessDescriptionText
	explanation 7, GlossaryResistanceTitleText, GlossaryResistanceDescriptionText
	explanation 8, GlossaryRetreatTitleText, GlossaryRetreatDescriptionText

.ExplanationTextData_StatusWinningLosing:
	explanation 7, GlossaryPoisonedTitleText, GlossaryPoisonedDescriptionText
	explanation 7, GlossaryParalyzedTitleText, GlossaryParalyzedDescriptionText
	explanation 8, GlossaryAsleepTitleText, GlossaryAsleepDescriptionText
	explanation 7, GlossaryConfusedTitleText, GlossaryConfusedDescriptionText
	explanation 6, GlossaryDecision1TakenAllPrizesTitleText, GlossaryDecision1TakenAllPrizesDescriptionText
	explanation 6, GlossaryDecision2DeckedOutTitleText, GlossaryDecision2DeckedOutDescriptionText
	explanation 6, GlossaryDecision3RunOutOfPokemonTitleText, GlossaryDecision3RunOutOfPokemonDescriptionText
	explanation 6, GlossarySuddenDeathTitleText, GlossarySuddenDeathDescriptionText

.ExplanationTextData_SpecialDuelRules:
	explanation 7, GlossaryChlorophyllTitleText, GlossaryChlorophyllDescriptionText
	explanation 7, GlossaryThunderChargeTitleText, GlossaryThunderChargeDescriptionText
	explanation 6, GlossaryFlameArmorTitleText, GlossaryFlameArmorDescriptionText
	explanation 6, GlossarySmallBenchTitleText, GlossarySmallBenchDescriptionText
	explanation 7, GlossaryRunningWaterTitleText, GlossaryRunningWaterDescriptionText
	explanation 6, GlossaryEarthPowerTitleText, GlossaryEarthPowerDescriptionText
	explanation 5, GlossaryLowResistanceTitleText, GlossaryLowResistanceDescriptionText
	explanation 6, GlossaryEnergyReturnTitleText, GlossaryEnergyReturnDescriptionText
	explanation 6, GlossaryToughEscapeTitleText, GlossaryToughEscapeDescriptionText
	explanation 6, GlossaryBlackHoleTitleText, GlossaryBlackHoleDescriptionText
