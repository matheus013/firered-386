Johto_CherrygroveCity_House3_MapScripts::
	.byte 0

Johto_CherrygroveCity_House3_Resident::
	lock
	faceplayer
	goto_if_set FLAG_GOT_JOHTO_MYSTIC_WATER, Johto_CherrygroveCity_House3_AfterGift
	msgbox Johto_CherrygroveCity_House3_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_CherrygroveCity_House3_AfterGift::
	msgbox Johto_CherrygroveCity_House3_Text_AfterGift, MSGBOX_DEFAULT
	release
	end

Johto_CherrygroveCity_House3_Text_AfterGift::
	.string "So you met my brother! Let a\nWater attacker hold his gift.$"

Johto_CherrygroveCity_House3_Read::
	msgbox Johto_CherrygroveCity_House3_Text_Note, MSGBOX_SIGN
	end

Johto_CherrygroveCity_House3_Text_Tip::
	.string "My brother fishes west of town.\nSurf over and say hello!$"

Johto_CherrygroveCity_House3_Text_Note::
	.string "A note by the window.\nMYSTIC WATER boosts Water moves.$"
