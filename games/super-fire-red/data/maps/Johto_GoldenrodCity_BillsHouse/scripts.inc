Johto_GoldenrodCity_BillsHouse_MapScripts::
	.byte 0

Johto_GoldenrodCity_BillsHouse_Bill::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	msgbox Johto_GoldenrodCity_BillsHouse_Text_Offer, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, Johto_GoldenrodCity_BillsHouse_End
	goto Johto_GoldenrodCity_BillsHouse_Access
	end

Johto_GoldenrodCity_BillsHouse_Terminal::
	goto_if_questlog EventScript_ReleaseEnd
	lock
Johto_GoldenrodCity_BillsHouse_Access::
	goto_if_set FLAG_SYS_PC_STORAGE_DISABLED, Johto_GoldenrodCity_BillsHouse_Offline
	closemessage
	setvar VAR_0x8004, HELPCONTEXT_PC
	special Script_SetHelpContext
	playse SE_PC_LOGIN
	special ShowPokemonStorageSystemPC
	waitstate
	special SetHelpContextForMap
Johto_GoldenrodCity_BillsHouse_End::
	release
	end

Johto_GoldenrodCity_BillsHouse_Offline::
	msgbox OneIsland_PokemonCenter_1F_Text_UsualPCServicesUnavailable, MSGBOX_DEFAULT
	release
	end

Johto_GoldenrodCity_BillsHouse_Text_Offer::
	.string "BILL: Want to use my PC to\norganize your POKéMON?$"
