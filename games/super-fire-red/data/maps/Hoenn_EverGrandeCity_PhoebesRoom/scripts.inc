Hoenn_EverGrandeCity_PhoebesRoom_MapScripts::
	.byte 0

Hoenn_EverGrandeCity_PhoebesRoom_Challenge::
	trainerbattle_double TRAINER_ELITE_FOUR_PHOEBE, Hoenn_EverGrandeCity_PhoebesRoom_Intro, Hoenn_EverGrandeCity_PhoebesRoom_Loss, HoennLeague_NeedPair, Hoenn_EverGrandeCity_PhoebesRoom_Won
	end

Hoenn_EverGrandeCity_PhoebesRoom_Won::
	removeobject 1
	releaseall
	end

Hoenn_EverGrandeCity_PhoebesRoom_Intro:
	.string "Can you sense my ghosts?$"

Hoenn_EverGrandeCity_PhoebesRoom_Loss:
	.string "You have a strong bond.$"
