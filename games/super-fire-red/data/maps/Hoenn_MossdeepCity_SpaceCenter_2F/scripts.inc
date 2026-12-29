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
	goto_if_ne VAR_0x402F, 3, CoastLab_Local
	goto_if_eq VAR_0x40FC, 2, BeaconDJ_Tower
	goto_if_eq VAR_0x40FC, 3, BeaconFog_Landed
	goto_if_ge VAR_0x40FC, 4, CoastLab_Live
	setvar VAR_0x40FC, 1
	msgbox CoastLab_Text_Code, MSGBOX_DEFAULT
	release
	end

CoastLab_Local::
	msgbox SkyRelay_Text_Safe, MSGBOX_DEFAULT
	release
	end

SkyRelay_Text_Static::
	.string "Clouds block our view. Find\nRAYQUAZA atop SKY PILLAR.$"

SkyRelay_Text_Signal::
	.string "RAYQUAZA cleared the sky!\nWe can see the convoy again.\pTwo flashes mark the safe lane.\nThree lead to the reef!\pTell the navigator on 2F of\nthe SLATEPORT shipyard.$"

SkyRelay_Text_Safe::
	.string "All ships are in port. Our\nradio watch is finally over.$"

Comet_Wish::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	goto_if_unset FLAG_0x8F9, Comet_Clouds
	setvar VAR_0x8004, SPECIES_JIRACHI
	call Mossdeep_Preview
	msgbox Comet_Text_Wish, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, HoennStone_End
	specialvar VAR_RESULT, IsPlayerPartyAndPokemonStorageFull
	goto_if_eq VAR_RESULT, TRUE, HoennStone_Full
	closemessage
	special QuestLog_CutRecording
	playmoncry SPECIES_JIRACHI, CRY_MODE_ENCOUNTER
	waitmoncry
	setwildbattle SPECIES_JIRACHI, 70
	special StartLegendaryBattle
	waitstate
	call SkyStone_Check
	setflag FLAG_0x8FF
	removeobject VAR_LAST_TALKED
	goto HoennStone_End

Comet_Clouds::
	msgbox Comet_Text_Clouds, MSGBOX_DEFAULT
	goto HoennStone_End

Comet_Text_Clouds::
	.string "The comet is lost in the clouds.\nOnly RAYQUAZA can clear the sky.$"

Comet_Text_Wish::
	.string "The comet lights up a crystal!\nWish for JIRACHI to awaken?$"

CoastLab_Live::
	msgbox CoastLab_Text_Live, MSGBOX_DEFAULT
	release
	end

CoastLab_Text_Code::
	.string "Your DRAGON'S DEN broadcast\nreached our crew!\pTwo flashes mean safe waters.\nThree mean reef.\pTell the DJ on 5F of the\nGOLDENROD RADIO TOWER!$"

CoastLab_Text_Live::
	.string "We hear GOLDENROD loud and\nclear. Our ships have a second\lwarning channel now!$"

BeaconFog_Landed::
	msgbox BeaconFog_Text_Landed, MSGBOX_DEFAULT
	giveitem ITEM_MAX_ELIXIR
	goto_if_eq VAR_RESULT, FALSE, BeaconFog_Full
	setvar VAR_0x40FC, 4
	release
	end

BeaconFog_Full::
	msgbox BeaconFog_Text_Full, MSGBOX_DEFAULT
	release
	end

BeaconFog_Text_Landed::
	.string "Our ship followed AMPHAROS's\nlight to port!\pThe captain left this for you.$"

BeaconFog_Text_Full::
	.string "Make room for a MAX ELIXIR\nand come back.$"
