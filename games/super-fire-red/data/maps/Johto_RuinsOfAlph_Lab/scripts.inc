Johto_RuinsOfAlph_Lab_MapScripts::
	.byte 0

AlphStudy::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_set FLAG_ALPH_TABLET, AlphStudy_Read
	msgbox AlphStudy_Text, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, AlphStudy_Hint
	msgbox AlphStudy_Check, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, AlphStudy_Hint
	setflag FLAG_ALPH_TABLET
	playse SE_DING_DONG
AlphStudy_Read:
	goto_if_set FLAG_ALPH_ARCHIVE, AlphArchive_Done
	goto_if_unset FLAG_ALPH_GLYPH_1, AlphArchive_Missing
	goto_if_unset FLAG_ALPH_GLYPH_2, AlphArchive_Missing
	goto_if_unset FLAG_ALPH_GLYPH_3, AlphArchive_Missing
	goto_if_unset FLAG_ALPH_GLYPH_4, AlphArchive_Missing
	goto AlphArchive_Prize
AlphArchive_Missing:
	msgbox AlphStudy_Result, MSGBOX_DEFAULT
	release
	end

AlphStudy_Hint:
	msgbox AlphStudy_Notes, MSGBOX_DEFAULT
	release
	end

AlphStudy_Check::
	.string "Then is it four dots?$"
AlphStudy_Notes::
	.string "Look for the notes at the\pROUTE 32 and ROUTE 36 gates.\nTry again when you are ready.$"
AlphStudy_Result::
	.string "One, two, four! Four rooms\plead down to the same hall.\nLook below the word chambers.$"

AlphStudy_Text::
	.string "Two gate notes describe a\ptablet. Does its third row\nhave three dots?$"

AlphTablet::
	goto_if_set FLAG_ALPH_TABLET, AlphTablet_Restored
	msgbox AlphTablet_Text, MSGBOX_SIGN
	end

AlphTablet_Text::
	.string "Copy of a tablet:\p. / .. / ?\nSee both gates for clues.$"

AlphTablet_Restored::
	msgbox AlphTablet_Full, MSGBOX_SIGN
	end

AlphTablet_Full::
	.string "Restored tablet:\n. / .. / ....$"

AlphArchive_Prize:
	msgbox AlphArchive_Translation, MSGBOX_DEFAULT
	giveitem ITEM_STAR_PIECE
	goto_if_eq VAR_RESULT, FALSE, AlphArchive_Full
	setflag FLAG_ALPH_ARCHIVE
	release
	end

AlphArchive_Full:
	msgbox AlphArchive_Bag, MSGBOX_DEFAULT
	release
	end

AlphArchive_Done:
	msgbox AlphArchive_Thanks, MSGBOX_DEFAULT
	release
	end

AlphArchive_Translation::
	.string "FOUR PATHS, ONE HALL.\pYour copies match the tablet!\nTake this STAR PIECE.$"
AlphArchive_Bag::
	.string "Make room and come back.\nYour copies are safe.$"
AlphArchive_Thanks::
	.string "FOUR PATHS, ONE HALL.\nYour work is in our archive.$"
