Johto_VioletCity_TrainerSchool_MapScripts::
	.byte 0

Johto_VioletCity_TrainerSchool_Teacher::
	lock
	faceplayer
	msgbox Johto_VioletCity_TrainerSchool_Text_Quiz, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, Johto_VioletCity_TrainerSchool_Right
	msgbox Johto_VioletCity_TrainerSchool_Text_Wrong, MSGBOX_DEFAULT
	release
	end

Johto_VioletCity_TrainerSchool_Right::
	msgbox Johto_VioletCity_TrainerSchool_Text_Right, MSGBOX_DEFAULT
	release
	end

Johto_VioletCity_TrainerSchool_Student::
	msgbox Johto_VioletCity_TrainerSchool_Text_Student, MSGBOX_NPC
	end

Johto_VioletCity_TrainerSchool_Board::
	msgbox Johto_VioletCity_TrainerSchool_Text_Board, MSGBOX_SIGN
	end

Johto_VioletCity_TrainerSchool_Text_Quiz::
	.string "In doubles, can EARTHQUAKE\nhit your own partner?$"

Johto_VioletCity_TrainerSchool_Text_Right::
	.string "Correct! Pair it with a Flying\npartner or one with LEVITATE.$"

Johto_VioletCity_TrainerSchool_Text_Wrong::
	.string "It can! Have your partner use\nPROTECT to block the hit.$"

Johto_VioletCity_TrainerSchool_Text_Student::
	.string "I use HELPING HAND to power up\na move my partner is about to use.$"

Johto_VioletCity_TrainerSchool_Text_Board::
	.string "Physical moves use ATTACK.\nSpecial moves use SP. ATK.$"
