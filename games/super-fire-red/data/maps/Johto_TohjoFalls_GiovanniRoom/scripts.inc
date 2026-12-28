Johto_TohjoFalls_GiovanniRoom_MapScripts::
	.byte 0

Johto_TohjoFalls_GiovanniRoom_Talk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_set FLAG_0x8F8, Celebi_After
	goto_if_set FLAG_0x8F7, Celebi_Reminder
	goto_if_lt VAR_0x402D, 3, Celebi_Silent
	playmoncry SPECIES_CELEBI, CRY_MODE_ENCOUNTER
	waitmoncry
	setflag FLAG_0x8F7
	msgbox Celebi_Text_Signal, MSGBOX_DEFAULT
	release
	end

Celebi_Reminder::
	msgbox Celebi_Text_Reminder, MSGBOX_DEFAULT
	release
	end

Celebi_After::
	msgbox Celebi_Text_After, MSGBOX_DEFAULT
	release
	end

Celebi_Silent::
	msgbox Johto_TohjoFalls_GiovanniRoom_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_TohjoFalls_GiovanniRoom_Text_Tip::
	.string "This radio is broken.\nWho left it behind?$"

Celebi_Text_Signal::
	.string "The radio has no batteries!\nHow did we hear that cry?\pMy watch just ran backwards!\nTry the ILEX FOREST shrine.$"

Celebi_Text_Reminder::
	.string "I heard that same cry near\nthe shrine in ILEX FOREST.$"

Celebi_Text_After::
	.string "My watch works again. So that\nwas CELEBI calling us!$"
