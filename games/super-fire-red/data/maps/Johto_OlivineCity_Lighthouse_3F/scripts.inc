Johto_OlivineCity_Lighthouse_3F_MapScripts::
	.byte 0

Johto_OlivineCity_Lighthouse_3F_Quiz::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	@ 0: no request, 1: find herbalist, 2: return remedy, 3: light restored
	goto_if_lt VAR_0x40F8, 2, BeaconCare_Request
	goto_if_eq VAR_0x40F8, 2, BeaconCare_Light
	goto_if_eq VAR_0x40FC, 2, BeaconFog_Start
	goto_if_eq VAR_0x40FC, 3, BeaconDJ_Lab
	msgbox Johto_OlivineCity_Lighthouse_3F_Text_Question, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, Johto_OlivineCity_Lighthouse_3F_Correct
	msgbox Johto_OlivineCity_Lighthouse_3F_Text_TryAgain, MSGBOX_DEFAULT
	release
	end

Johto_OlivineCity_Lighthouse_3F_Correct::
	msgbox Johto_OlivineCity_Lighthouse_3F_Text_Correct, MSGBOX_DEFAULT
	release
	end

Johto_OlivineCity_Lighthouse_3F_Text_Question::
	.string "Does AMPHAROS guide ships\nwith the light on its tail?$"

Johto_OlivineCity_Lighthouse_3F_Text_TryAgain::
	.string "Look at the tip of its tail.\nIt shines across the sea.$"

Johto_OlivineCity_Lighthouse_3F_Text_Correct::
	.string "Right! Sailors out at sea\ncan see that light for miles.$"

BeaconCare_Request::
	msgbox BeaconCare_Text_Request, MSGBOX_DEFAULT
	setvar VAR_0x40F8, 1
	release
	end

BeaconCare_Light::
	msgbox BeaconCare_Text_Light, MSGBOX_DEFAULT
	setvar VAR_0x40F8, 3
	release
	end

BeaconCare_Text_Request::
	.string "AMPHAROS is sick! The light\nis fading.\pFind the house just northeast\nof the CIANWOOD GYM.$"

BeaconCare_Text_Light::
	.string "AMPHAROS drank the remedy!\pThe light is back! Ships can\nenter the harbor again.$"

BeaconFog_Start::
	msgbox BeaconFog_Text_Start, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, BeaconFog_End
	closemessage
	playmoncry SPECIES_AMPHAROS, CRY_MODE_ENCOUNTER
	waitmoncry
	call BeaconFog_Light
	delay 45
	call BeaconFog_Light
	setvar VAR_0x40FC, 3
	goto BeaconDJ_Lab

BeaconFog_Light:
	fadescreen FADE_TO_WHITE
	fadescreen FADE_FROM_WHITE
	return

BeaconFog_End:
	release
	end

BeaconFog_Text_Start::
	.string "A ship is adrift! Have AMPHAROS\nflash twice to guide it home?$"
