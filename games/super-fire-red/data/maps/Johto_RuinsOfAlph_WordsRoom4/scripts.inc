Johto_RuinsOfAlph_WordsRoom4_MapScripts::
	.byte 0

Johto_RuinsOfAlph_WordsRoom4_Drop0::
	lockall
	playse SE_FALL
	warp MAP_JOHTO_RUINS_OF_ALPH_B1F, 21, 6
	waitstate
	releaseall
	end

AlphGlyph4::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	goto_if_set FLAG_ALPH_GLYPH_4, AlphGlyph4_Read
	msgbox AlphGlyph4_Text, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, AlphGlyph_Retry
	msgbox AlphGlyph_Confirm, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, AlphGlyph_Retry
	setflag FLAG_ALPH_GLYPH_4
	playse SE_DING_DONG
AlphGlyph4_Read:
	msgbox AlphGlyph4_Word, MSGBOX_DEFAULT
	releaseall
	end

AlphGlyph4_Word::
	.string "Fragment 4: HALL.\nShow the four words to the lab.$"

AlphGlyph4_Text::
	.string "Four shafts end in one room.\nCan two travelers meet below?$"
