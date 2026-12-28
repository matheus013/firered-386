Hoenn_EverGrandeCity_SidneysRoom_MapScripts::
	.byte 0

Hoenn_EverGrandeCity_SidneysRoom_Challenge::
	trainerbattle_double TRAINER_ELITE_FOUR_SIDNEY, Hoenn_EverGrandeCity_SidneysRoom_Intro, Hoenn_EverGrandeCity_SidneysRoom_Loss, HoennLeague_NeedPair, Hoenn_EverGrandeCity_SidneysRoom_Won
	end

Hoenn_EverGrandeCity_SidneysRoom_Won::
	removeobject 1
	releaseall
	end

Hoenn_EverGrandeCity_SidneysRoom_Intro:
	.string "Show me your opening move!$"

Hoenn_EverGrandeCity_SidneysRoom_Loss:
	.string "You saw right through my plan!$"

HoennLeague_NeedPair::
	.string "Bring two fit POKEMON!$"
