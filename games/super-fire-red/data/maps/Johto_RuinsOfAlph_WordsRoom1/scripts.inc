Johto_RuinsOfAlph_WordsRoom1_MapScripts::
	.byte 0

Johto_RuinsOfAlph_WordsRoom1_Drop0::
	lockall
	playse SE_FALL
	warp MAP_JOHTO_RUINS_OF_ALPH_B1F, 5, 6
	waitstate
	releaseall
	end
