Hoenn_VerdanturfTown_BattleTentLobby_MapScripts::
	.byte 0

Hoenn_VerdanturfTown_BattleTentLobby_Quiz::
	lock
	faceplayer
	msgbox Hoenn_VerdanturfTown_BattleTentLobby_Text_Question, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Hoenn_VerdanturfTown_BattleTentLobby_Correct
	playse SE_FAILURE
	goto Hoenn_VerdanturfTown_BattleTentLobby_Lesson

Hoenn_VerdanturfTown_BattleTentLobby_Correct::
	playse SE_SUCCESS

Hoenn_VerdanturfTown_BattleTentLobby_Lesson::
	msgbox Hoenn_VerdanturfTown_BattleTentLobby_Text_Lesson, MSGBOX_DEFAULT
	release
	end

Hoenn_VerdanturfTown_BattleTentLobby_Text_Question::
	.string "Does EARTHQUAKE normally hit\nFlying types?$"

Hoenn_VerdanturfTown_BattleTentLobby_Text_Lesson::
	.string "Flying partners normally avoid\nEARTHQUAKE. Plan your pair!$"

