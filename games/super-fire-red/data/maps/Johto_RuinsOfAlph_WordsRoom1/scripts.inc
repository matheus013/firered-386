Johto_RuinsOfAlph_WordsRoom1_MapScripts::
	.byte 0

Johto_RuinsOfAlph_WordsRoom1_Drop0::
	lockall
	playse SE_FALL
	warp MAP_JOHTO_RUINS_OF_ALPH_B1F, 5, 6
	waitstate
	releaseall
	end

AlphGlyph1::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	goto_if_set FLAG_ALPH_GLYPH_1, AlphGlyph1_Read
	msgbox AlphGlyph1_Text, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, AlphGlyph_Retry
	msgbox AlphGlyph_Confirm, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, AlphGlyph_Retry
	setflag FLAG_ALPH_GLYPH_1
	playse SE_DING_DONG
AlphGlyph1_Read:
	msgbox AlphGlyph1_Word, MSGBOX_DEFAULT
	releaseall
	end

AlphGlyph1_Word::
	.string "Fragment 1: FOUR.\nShow the four words to the lab.$"

AlphGlyph_Retry::
	msgbox AlphGlyph_Blank, MSGBOX_DEFAULT
	releaseall
	end

AlphGlyph_Confirm::
	.string "Trace the glowing word?$"
AlphGlyph_Blank::
	.string "The marks fade. Try again.$"

AlphGlyph1_Text::
	.string "One dot, two, four.\nIs the next row eight?$"
