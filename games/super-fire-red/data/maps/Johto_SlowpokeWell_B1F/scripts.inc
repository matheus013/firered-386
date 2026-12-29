Johto_SlowpokeWell_B1F_MapScripts::
	.byte 0

AzaleaRain_Yawn::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	playmoncry SPECIES_SLOWPOKE, 0
	waitmoncry
	goto_if_ne VAR_0x40F9, 1, AzaleaRain_Rest
	setvar VAR_0x40F9, 2
	msgbox AzaleaRain_Text_Echo, MSGBOX_DEFAULT
	release
	end

AzaleaRain_Rest::
	msgbox AzaleaRain_Text_Rest, MSGBOX_DEFAULT
	release
	end

AzaleaRain_Text_Echo::
	.string "A long yawn echoes through\nthe well! Drops patter on\lthe water.\pTell the hiker in the house\nin AZALEA TOWN.$"

AzaleaRain_Text_Rest::
	.string "SLOWPOKE watches the ripples\nspread across the water.$"
