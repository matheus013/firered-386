Hoenn_EverGrandeCity_ChampionsRoom_MapScripts::
	.byte 0

Hoenn_EverGrandeCity_ChampionsRoom_Challenge::
	trainerbattle_double TRAINER_LEADER_WALLACE, Hoenn_EverGrandeCity_ChampionsRoom_Intro, Hoenn_EverGrandeCity_ChampionsRoom_Loss, HoennLeague_NeedPair, Hoenn_EverGrandeCity_ChampionsRoom_Won
	end

Hoenn_EverGrandeCity_ChampionsRoom_Won::
	removeobject 1
	releaseall
	end

Hoenn_EverGrandeCity_ChampionsRoom_Intro:
	.string "I am WALLACE. Let us begin!$"

Hoenn_EverGrandeCity_ChampionsRoom_Loss:
	.string "You won our duel! Check your\nrecord at the HALL OF FAME.$"
