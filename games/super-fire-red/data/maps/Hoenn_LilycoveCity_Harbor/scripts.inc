Hoenn_LilycoveCity_Harbor_MapScripts::
	.byte 0

Hoenn_LilycoveCity_Harbor_Ferry::
	lock
	faceplayer
	goto_if_unset FLAG_SYS_GAME_CLEAR, Hoenn_LilycoveCity_Harbor_Closed
	msgbox Hoenn_LilycoveCity_Harbor_Text_Board, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, LilycoveDeck_CheckBeacon
	setvar VAR_0x8004, SEAGALLOP_LILYCOVE
	setvar VAR_0x8006, SEAGALLOP_SLATEPORT
	goto EventScript_SailToDest
	end

LilycoveDeck_CheckBeacon:
	goto_if_lt VAR_0x40FC, 3, LilycoveDeck_Closed
	msgbox LilycoveDeck_Text_Board, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, Hoenn_LilycoveCity_Harbor_Stay
	setvar VAR_0x8004, SEAGALLOP_LILYCOVE
	setvar VAR_0x8006, SEAGALLOP_OLIVINE
	goto EventScript_SailToDest

LilycoveDeck_Closed:
	call OlivineDeck_Guide
	goto Hoenn_LilycoveCity_Harbor_Stay

LilycoveDeck_Text_Board::
	.string "Sail to OLIVINE in JOHTO?\nThe crossing is free.$"

Hoenn_LilycoveCity_Harbor_Closed::
	msgbox Hoenn_LilycoveCity_Harbor_Text_Closed, MSGBOX_DEFAULT
Hoenn_LilycoveCity_Harbor_Stay::
	release
	end

Hoenn_LilycoveCity_Harbor_Text_Board::
	.string "Sail to SLATEPORT CITY?\nThe crossing is free.$"

Hoenn_LilycoveCity_Harbor_Text_Closed::
	.string "This line opens after your\nfirst Pokémon League victory.$"
