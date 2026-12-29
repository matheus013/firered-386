Johto_RuinsOfAlph_WordsRoom3_MapScripts::
	.byte 0

Johto_RuinsOfAlph_WordsRoom3_Drop0::
	lockall
	playse SE_FALL
	warp MAP_JOHTO_RUINS_OF_ALPH_B1F, 5, 23
	waitstate
	releaseall
	end

AlphGlyph3::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	goto_if_set FLAG_ALPH_GLYPH_3, AlphGlyph3_Read
	msgbox AlphGlyph3_Text, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, AlphGlyph_Retry
	msgbox AlphGlyph_Confirm, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, AlphGlyph_Retry
	setflag FLAG_ALPH_GLYPH_3
	playse SE_DING_DONG
AlphGlyph3_Read:
	msgbox AlphGlyph3_Word, MSGBOX_DEFAULT
	releaseall
	end

AlphGlyph3_Word::
	.string "Fragment 3: ONE.\nShow the four words to the lab.$"

AlphGlyph3_Text::
	.string "Two gates, two notes per gate.\nDo you find six notes?$"
