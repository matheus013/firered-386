Johto_EcruteakCity_SageOffice2_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, BellchimeDoor
	.byte 0

BellchimeDoor::
	setmetatile 7, 1, 0x60, FALSE
	end

Johto_EcruteakCity_SageOffice2_Sage::
	lock
	faceplayer
	specialvar VAR_RESULT, GetLeadMonFriendship
	goto_if_ge VAR_RESULT, 6, Johto_EcruteakCity_SageOffice2_Max
	msgbox Johto_EcruteakCity_SageOffice2_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_EcruteakCity_SageOffice2_Max::
	msgbox Johto_EcruteakCity_SageOffice2_Text_Max, MSGBOX_DEFAULT
	release
	end

Johto_EcruteakCity_SageOffice2_Text_Tip::
	.string "Face your partner outdoors.\nAfter it lands, press A to say hi!$"

Johto_EcruteakCity_SageOffice2_Text_Max::
	.string "A perfect bond! Face your partner\nand press A after it lands.\pWatch for two little hops!$"
