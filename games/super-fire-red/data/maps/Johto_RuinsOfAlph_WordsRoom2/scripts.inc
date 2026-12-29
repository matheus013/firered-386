Johto_RuinsOfAlph_WordsRoom2_MapScripts::
	.byte 0

Johto_RuinsOfAlph_WordsRoom2_Drop0::
	lockall
	playse SE_FALL
	warp MAP_JOHTO_RUINS_OF_ALPH_B1F, 21, 23
	waitstate
	releaseall
	end

AlphGlyph2::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	goto_if_set FLAG_ALPH_GLYPH_2, AlphGlyph2_Read
	msgbox AlphGlyph2_Text, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, AlphGlyph_Retry
	msgbox AlphGlyph_Confirm, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, AlphGlyph_Retry
	setflag FLAG_ALPH_GLYPH_2
	playse SE_DING_DONG
AlphGlyph2_Read:
	msgbox AlphGlyph2_Word, MSGBOX_DEFAULT
	releaseall
	end

AlphGlyph2_Word::
	.string "Fragment 2: PATHS.\nShow the four words to the lab.$"

AlphGlyph2_Text::
	.string "The sun sets behind you.\nAre you facing west?$"
