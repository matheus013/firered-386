Johto_RuinsOfAlph_WordsRoom3_MapScripts::
	.byte 0

Johto_RuinsOfAlph_WordsRoom3_Drop0::
	lockall
	playse SE_FALL
	warp MAP_JOHTO_RUINS_OF_ALPH_B1F, 5, 23
	waitstate
	releaseall
	end
