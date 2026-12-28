Hoenn_Route121_SafariZoneEntrance_MapScripts::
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
	.string "The injured POKéMON are\nrecovering thanks to you!\pThe reserve is still closed.$"
