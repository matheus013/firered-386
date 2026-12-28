Hoenn_SootopolisCity_MysteryEventsHouse_B1F_MapScripts::
	.byte 0

Hoenn_SootopolisCity_MysteryEventsHouse_B1F_Quiz::
	lock
	faceplayer
	msgbox Hoenn_SootopolisCity_MysteryEventsHouse_B1F_Text_Question, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Hoenn_SootopolisCity_MysteryEventsHouse_B1F_Correct
	playse SE_FAILURE
	goto Hoenn_SootopolisCity_MysteryEventsHouse_B1F_Lesson

Hoenn_SootopolisCity_MysteryEventsHouse_B1F_Correct::
	playse SE_SUCCESS

Hoenn_SootopolisCity_MysteryEventsHouse_B1F_Lesson::
	msgbox Hoenn_SootopolisCity_MysteryEventsHouse_B1F_Text_Lesson, MSGBOX_DEFAULT
	release
	end

Hoenn_SootopolisCity_MysteryEventsHouse_B1F_Text_Question::
	.string "Is a POKéMON with 509 EVs\nready for the Effort Ribbon?$"

Hoenn_SootopolisCity_MysteryEventsHouse_B1F_Text_Lesson::
	.string "You need 510 EVs. Visit DEVON\nin RUSTBORO for your ribbon.$"

