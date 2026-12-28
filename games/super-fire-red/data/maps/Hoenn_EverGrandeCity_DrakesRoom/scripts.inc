Hoenn_EverGrandeCity_DrakesRoom_MapScripts::
	.byte 0

Hoenn_EverGrandeCity_DrakesRoom_Challenge::
	trainerbattle_double TRAINER_ELITE_FOUR_DRAKE, Hoenn_EverGrandeCity_DrakesRoom_Intro, Hoenn_EverGrandeCity_DrakesRoom_Loss, HoennLeague_NeedPair, Hoenn_EverGrandeCity_DrakesRoom_Won
	end

Hoenn_EverGrandeCity_DrakesRoom_Won::
	removeobject 1
	releaseall
	end

Hoenn_EverGrandeCity_DrakesRoom_Intro:
	.string "My dragons await you!$"

Hoenn_EverGrandeCity_DrakesRoom_Loss:
	.string "You earned your next battle.$"
