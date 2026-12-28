Hoenn_FallarborTown_BattleTentLobby_MapScripts::
	.byte 0

Hoenn_FallarborTown_BattleTentLobby_Quiz::
	lock
	faceplayer
	msgbox Hoenn_FallarborTown_BattleTentLobby_Text_Question, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, Hoenn_FallarborTown_BattleTentLobby_Correct
	playse SE_FAILURE
	goto Hoenn_FallarborTown_BattleTentLobby_Lesson

Hoenn_FallarborTown_BattleTentLobby_Correct::
	playse SE_SUCCESS

Hoenn_FallarborTown_BattleTentLobby_Lesson::
	msgbox Hoenn_FallarborTown_BattleTentLobby_Text_Lesson, MSGBOX_DEFAULT
	release
	end

Hoenn_FallarborTown_BattleTentLobby_Text_Question::
	.string "Can EARTHQUAKE hit your partner\nin a Double Battle?$"

Hoenn_FallarborTown_BattleTentLobby_Text_Lesson::
	.string "It can hit a grounded ally.\nUse PROTECT or switch safely.$"

