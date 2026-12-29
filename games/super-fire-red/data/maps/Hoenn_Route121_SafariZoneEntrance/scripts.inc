Hoenn_Route121_SafariZoneEntrance_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HoennSafari_Leave
	.byte 0

SafariRelief::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_set FLAG_HOENN_SAFARI_RELIEF, SafariRelief_Thanks
	goto_if_lt VAR_HOENN_STORY, 17, SafariRelief_Wait
	msgbox SafariRelief_Text_Crate, MSGBOX_DEFAULT
	giveitem ITEM_FULL_RESTORE
	goto_if_eq VAR_RESULT, FALSE, SafariRelief_End
	setflag FLAG_HOENN_SAFARI_RELIEF
	goto SafariRelief_End

SafariRelief_Wait::
	msgbox SafariRelief_Text_Wait, MSGBOX_DEFAULT
	goto SafariRelief_End

SafariRelief_Thanks::
	msgbox SafariRelief_Text_Thanks, MSGBOX_DEFAULT
SafariRelief_End::
	release
	end

SafariRelief_Text_Wait::
	.string "The ship with our medicine\nis missing at sea!\pAsk the navigator on 2F of\nthe SLATEPORT shipyard.$"

SafariRelief_Text_Crate::
	.string "You guided our ship home!\nThe medicine is here.\pTake this for your team.$"

SafariRelief_Text_Thanks::
	.string "The injured POKéMON are\nrecovering thanks to you!\pThe reserve is open! Use the\nexit on the left.$"

HoennSafari_Enter::
	goto_if_set FLAG_SYS_SAFARI_MODE, HoennSafari_Done
	special EnterSafariMode
	end

HoennSafari_Leave::
	goto_if_unset FLAG_SYS_SAFARI_MODE, HoennSafari_Done
	special ExitSafariMode
HoennSafari_Done:
	end

SafariReception::
	msgbox SafariReception_Text_Start, MSGBOX_NPC
	end

SafariLodge::
	lock
	faceplayer
	msgbox SafariLodge_Text_Tip, MSGBOX_DEFAULT
	msgbox HoennSafari_Text_Bike, MSGBOX_DEFAULT
	release
	end

SafariReception_Text_Start::
	.string "The reserve is free! Take the\nleft exit to enter.\pYou have 30 SAFARI BALLS and\n600 steps. Retire to return.$"

SafariLodge_Text_Tip::
	.string "Six habitats share one visit.\nYour remaining steps and BALLS\lcarry over between them.$"

HoennSafari_Feeder::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	special FillHoennSafariFeeder
	msgbox HoennSafari_Text_Feed, MSGBOX_DEFAULT
	releaseall
	end

HoennSafari_Text_Feed::
	.string "Bait in the feeder!\pGrass encounter rates double\nhere for 100 steps.$"

HoennSafari_Text_Bike::
	.string "Borrow a bike automatically\non rails and steep slopes.\pUse ROCK SMASH in the north\nto find wild POKéMON.$"
