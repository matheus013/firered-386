Johto_SSAqua_Exterior_MapScripts::
	.byte 0

@ Field notes 101
AquaPierWatch::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	goto_if_lt VAR_0x40CB, 1, AquaPierWatch0
	goto_if_lt VAR_0x40CB, 4, AquaPierWatch1
	goto_if_lt VAR_0x40CB, 5, AquaPierWatch2
	goto AquaPierWatchFinal

AquaPierWatch0::
	msgbox AquaPierWatch0Msg, MSGBOX_DEFAULT
	releaseall
	end

AquaPierWatch0Msg::
	.string "Two lights in the fog. Which one\nis ours? Ask at the port.$"

AquaPierWatch1::
	msgbox AquaPierWatch1Msg, MSGBOX_DEFAULT
	releaseall
	end

AquaPierWatch1Msg::
	.string "One light moves with the waves.\nCheck the cabins on board.$"

AquaPierWatch2::
	msgbox AquaPierWatch2Msg, MSGBOX_DEFAULT
	releaseall
	end

AquaPierWatch2Msg::
	.string "There they are! Tell the crew\nat the port the boats are safe.$"
AquaPierWatchFinal::
	msgbox AquaPierWatchFinalMsg, MSGBOX_DEFAULT
	releaseall
	end

AquaPierWatchFinalMsg::
	.string "One light on the horizon.\nBoth boats tied up safe.$"
