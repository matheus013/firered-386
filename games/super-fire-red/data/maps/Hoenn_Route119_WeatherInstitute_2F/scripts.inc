Hoenn_Route119_WeatherInstitute_2F_MapScripts::
	.byte 0

Hoenn_Route119_WeatherInstitute_2F_Shop::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Hoenn_Route119_WeatherInstitute_2F_Text_Welcome
	waitmessage
	pokemart Hoenn_Route119_WeatherInstitute_2F_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Hoenn_Route119_WeatherInstitute_2F_Items::
	.2byte ITEM_TM18_RAIN_DANCE
	.2byte ITEM_TM11_SUNNY_DAY
	.2byte ITEM_TM07_HAIL
	.2byte ITEM_TM37_SANDSTORM
	.2byte ITEM_NONE

Hoenn_Route119_WeatherInstitute_2F_Text_Welcome::
	.string "Our TMs let you change the\nweather in battle. Take a look!$"
