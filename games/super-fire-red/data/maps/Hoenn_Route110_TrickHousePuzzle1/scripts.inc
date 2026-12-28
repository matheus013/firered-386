Hoenn_Route110_TrickHousePuzzle1_MapScripts::
	.byte 0

TrickReward::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_set FLAG_HOENN_TRICK_MAZE, TrickReward_Return
	msgbox TrickReward_Text_Prize, MSGBOX_DEFAULT
	giveitem ITEM_PP_MAX
	goto_if_eq VAR_RESULT, FALSE, TrickReward_End
	setflag FLAG_HOENN_TRICK_MAZE
TrickReward_Return::
	msgbox TrickReward_Text_Return, MSGBOX_DEFAULT
TrickReward_End::
	release
	end

TrickReward_Text_Prize::
	.string "You beat my maze! Here's a\nPP MAX for your cleverness.$"

TrickReward_Text_Return::
	.string "Remember the way back?\nHead southwest to the exit!$"
