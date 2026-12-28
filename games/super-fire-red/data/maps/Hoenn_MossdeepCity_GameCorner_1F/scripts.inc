Hoenn_MossdeepCity_GameCorner_1F_MapScripts::
	.byte 0

Hoenn_MossdeepCity_GameCorner_1F_Quiz::
	lock
	faceplayer
	msgbox Hoenn_MossdeepCity_GameCorner_1F_Text_Question, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Hoenn_MossdeepCity_GameCorner_1F_Correct
	playse SE_FAILURE
	goto Hoenn_MossdeepCity_GameCorner_1F_Lesson

Hoenn_MossdeepCity_GameCorner_1F_Correct::
	playse SE_SUCCESS

Hoenn_MossdeepCity_GameCorner_1F_Lesson::
	msgbox Hoenn_MossdeepCity_GameCorner_1F_Text_Lesson, MSGBOX_DEFAULT
	release
	end

Hoenn_MossdeepCity_GameCorner_1F_Text_Question::
	.string "Quick quiz! Can you surface\nfrom any underwater tile?$"

Hoenn_MossdeepCity_GameCorner_1F_Text_Lesson::
	.string "Look for a spot where light\ncomes through the water.$"

