Johto_OlivineCity_Lighthouse_2F_MapScripts::
	.byte 0

Johto_OlivineCity_Lighthouse_2F_Guide::
	goto_if_lt VAR_OLIVINE_BULLETIN, 1, LightEcho_Hint
	goto_if_gt VAR_OLIVINE_BULLETIN, 2, LightEcho_Hint
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	msgbox LightEcho_Text_Code, MSGBOX_DEFAULT
	setvar VAR_OLIVINE_BULLETIN, 2
	goto LightEcho_End

LightEcho_Hint:
	goto_if_eq VAR_0x40F8, 1, BeaconWatch_Offer
	goto_if_eq VAR_0x40F8, 2, BeaconWatch_Offer
	msgbox Johto_OlivineCity_Lighthouse_2F_Text_Hint, MSGBOX_NPC
	end

BeaconWatch_Offer:
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	msgbox BeaconWatch_Text_Offer, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, BeaconWatch_Signal
	goto_if_eq VAR_0x40F8, 2, BeaconWatch_Return
	msgbox BeaconWatch_Text_Herbs, MSGBOX_DEFAULT
	goto BeaconWatch_End
BeaconWatch_Return:
	msgbox BeaconWatch_Text_Return, MSGBOX_DEFAULT
	goto BeaconWatch_End
BeaconWatch_Signal:
	msgbox BeaconWatch_Text_Signal, MSGBOX_DEFAULT
BeaconWatch_End:
	release
	end

BeaconWatch_Text_Offer::
	.string "I'm on night watch.\pNeed directions? Say NO to\nlook through my telescope.$"

BeaconWatch_Text_Herbs::
	.string "Sail west from ROUTE 41\nto CIANWOOD.\pThe herbalist lives just\nnortheast of the GYM.$"

BeaconWatch_Text_Return::
	.string "You have the medicine!\pTake it up to AMPHAROS\non the third floor.$"

BeaconWatch_Text_Signal::
	.string "See those dots of light?\nFishing boats, all waiting.\pUntil AMPHAROS gets better,\nthey dare not pass the rocks.$"

Johto_OlivineCity_Lighthouse_2F_Text_Hint::
	.string "AMPHAROS can shine a light\nfrom the tip of its tail.$"
