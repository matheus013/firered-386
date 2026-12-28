Johto_EcruteakCity_SageOffice1_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, Johto_EcruteakCity_SageOffice1_RearDoor
	.byte 0

Johto_EcruteakCity_SageOffice1_RearDoor::
	setmetatile 1, 1, 0x60, FALSE
	end

Johto_EcruteakCity_SageOffice1_Guide::
	lock
	faceplayer
	msgbox Johto_EcruteakCity_SageOffice1_Text_Choice, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, Johto_EcruteakCity_SageOffice1_West
	msgbox Johto_EcruteakCity_SageOffice1_Text_South, MSGBOX_DEFAULT
	release
	end

Johto_EcruteakCity_SageOffice1_West::
	msgbox Johto_EcruteakCity_SageOffice1_Text_West, MSGBOX_DEFAULT
	release
	end

Johto_EcruteakCity_SageOffice1_Text_Choice::
	.string "Headed to OLIVINE CITY?\nIf not, I can point to GOLDENROD.$"

Johto_EcruteakCity_SageOffice1_Text_West::
	.string "Take the west gate to ROUTE 38.\nFollow ROUTE 39 south to OLIVINE.$"

Johto_EcruteakCity_SageOffice1_Text_South::
	.string "Take ROUTE 37 south to ROUTE 36.\nROUTE 35 leads to GOLDENROD.$"
