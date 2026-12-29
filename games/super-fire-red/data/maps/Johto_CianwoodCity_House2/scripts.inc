Johto_CianwoodCity_House2_MapScripts::
	.byte 0

Johto_CianwoodCity_House2_Resident::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_eq VAR_0x40F8, 1, BeaconCare_Mix
	goto_if_eq VAR_0x40F8, 2, BeaconCare_Carry
	goto_if_eq VAR_0x40F8, 3, BeaconCare_Thanks
	msgbox Johto_CianwoodCity_House2_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_CianwoodCity_House2_Read::
	msgbox Johto_CianwoodCity_House2_Text_Note, MSGBOX_SIGN
	end

Johto_CianwoodCity_House2_Text_Tip::
	.string "The shop sells FULL HEAL.\nIt cures poison but restores no HP.$"

Johto_CianwoodCity_House2_Text_Note::
	.string "A faded label\nPOTION restores HP.$"

BeaconCare_Mix::
	msgbox BeaconCare_Text_Mix, MSGBOX_DEFAULT
	setvar VAR_0x40F8, 2
	release
	end

BeaconCare_Carry::
	msgbox BeaconCare_Text_Carry, MSGBOX_DEFAULT
	release
	end

BeaconCare_Thanks::
	msgbox BeaconCare_Text_Thanks, MSGBOX_DEFAULT
	release
	end

BeaconCare_Text_Mix::
	.string "The lighthouse AMPHAROS?\nI made a herbal remedy!\pTake this vial to the 3F of\nthe OLIVINE lighthouse.$"

BeaconCare_Text_Carry::
	.string "The vial is sealed. Go to 3F\nof the OLIVINE lighthouse!$"

BeaconCare_Text_Thanks::
	.string "I saw the light from CIANWOOD.\nI'm glad AMPHAROS is well!$"
