Johto_RuinsOfAlph_WordsRoom4_MapScripts::
	.byte 0

Johto_RuinsOfAlph_WordsRoom4_Drop0::
	lockall
	playse SE_FALL
	warp MAP_JOHTO_RUINS_OF_ALPH_B1F, 21, 6
	waitstate
	releaseall
	end
