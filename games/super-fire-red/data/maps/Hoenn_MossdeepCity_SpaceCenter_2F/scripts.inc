Hoenn_MossdeepCity_SpaceCenter_2F_MapScripts::
	.byte 0

SkyRelay_Scientist::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_lt VAR_HOENN_STORY, 15, SkyRelay_Static
	goto_if_unset FLAG_0x8F9, SkyRelay_Static
	goto_if_ge VAR_HOENN_STORY, 17, SkyRelay_Safe
	setvar VAR_HOENN_STORY, 16
	msgbox SkyRelay_Text_Signal, MSGBOX_DEFAULT
	release
	end

SkyRelay_Static::
	msgbox SkyRelay_Text_Static, MSGBOX_DEFAULT
	release
	end

SkyRelay_Safe::
	msgbox SkyRelay_Text_Safe, MSGBOX_DEFAULT
	release
	end

SkyRelay_Text_Static::
	.string "Clouds block our view. Find\nRAYQUAZA atop SKY PILLAR.$"

SkyRelay_Text_Signal::
	.string "RAYQUAZA cleared the sky!\nWe can see the convoy again.\pTwo flashes mark the safe lane.\nThree lead to the reef!\pTell the navigator on 2F of\nthe SLATEPORT shipyard.$"

SkyRelay_Text_Safe::
	.string "All ships are in port. Our\nradio watch is finally over.$"
