Hoenn_EverGrandeCity_GlaciasRoom_MapScripts::
	.byte 0

Hoenn_EverGrandeCity_GlaciasRoom_Challenge::
	trainerbattle_double TRAINER_ELITE_FOUR_GLACIA, Hoenn_EverGrandeCity_GlaciasRoom_Intro, Hoenn_EverGrandeCity_GlaciasRoom_Loss, HoennLeague_NeedPair, Hoenn_EverGrandeCity_GlaciasRoom_Won
	end

Hoenn_EverGrandeCity_GlaciasRoom_Won::
	removeobject 1
	releaseall
	end

Hoenn_EverGrandeCity_GlaciasRoom_Intro:
	.string "Feel the chill of my ice team!$"

Hoenn_EverGrandeCity_GlaciasRoom_Loss:
	.string "You broke through the ice!$"
