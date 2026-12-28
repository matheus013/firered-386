Hoenn_SlateportCity_BattleTentLobby_MapScripts::
	.byte 0

Hoenn_SlateportCity_BattleTentLobby_Quiz::
	lock
	faceplayer
	msgbox Hoenn_SlateportCity_BattleTentLobby_Text_Question, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, Hoenn_SlateportCity_BattleTentLobby_Correct
	playse SE_FAILURE
	goto Hoenn_SlateportCity_BattleTentLobby_Lesson

Hoenn_SlateportCity_BattleTentLobby_Correct::
	playse SE_SUCCESS

Hoenn_SlateportCity_BattleTentLobby_Lesson::
	msgbox Hoenn_SlateportCity_BattleTentLobby_Text_Lesson, MSGBOX_DEFAULT
	release
	end

Hoenn_SlateportCity_BattleTentLobby_Text_Question::
	.string "Can a partner use HELPING HAND\nto boost your next attack?$"

Hoenn_SlateportCity_BattleTentLobby_Text_Lesson::
	.string "HELPING HAND boosts the ally's\nattack on that same turn.$"

