Hoenn_Route119_WeatherInstitute_1F_MapScripts::
	.byte 0

Hoenn_Route119_WeatherInstitute_1F_Advice::
	checkpartymove MOVE_SURF
	goto_if_eq VAR_RESULT, PARTY_SIZE, Hoenn_Route119_WeatherInstitute_1F_Guide
	msgbox Hoenn_Route119_WeatherInstitute_1F_Text_Rain, MSGBOX_NPC
	end

Hoenn_Route119_WeatherInstitute_1F_Guide::
	msgbox Hoenn_Route119_WeatherInstitute_1F_Text_Guide, MSGBOX_NPC
	end

Hoenn_Route119_WeatherInstitute_1F_Text_Guide::
	.string "Looking for weather TMs?\nTry the lab upstairs.$"

Hoenn_Route119_WeatherInstitute_1F_Text_Rain::
	.string "Rain makes SURF stronger.\nGet RAIN DANCE upstairs!$"
