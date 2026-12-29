Johto_GoldenrodCity_RadioTower_2F_MapScripts::
	.byte 0

Johto_GoldenrodCity_RadioTower_2F_Guide::
	goto_if_set FLAG_UNUSED_0x4AF, VioletTape_Play
	goto_if_lt VAR_0x402D, 3, StudioWire_Normal
	goto_if_not_defeated TRAINER_JOHTO_ROCKET_ADMIN, StudioWire_Tune
StudioWire_Normal:
	msgbox Johto_GoldenrodCity_RadioTower_2F_Text_Hint, MSGBOX_NPC
	end

StudioWire_Tune:
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	msgbox StudioWire_Text_Choice, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, StudioWire_Route
	goto_if_defeated TRAINER_JOHTO_ROCKET_SCOUT, StudioWire_Admin
	msgbox StudioWire_Text_Scout, MSGBOX_DEFAULT
	goto StudioWire_End
StudioWire_Admin:
	msgbox StudioWire_Text_Admin, MSGBOX_DEFAULT
	goto StudioWire_End
StudioWire_Route:
	msgbox StudioWire_Text_Route, MSGBOX_DEFAULT
StudioWire_End:
	release
	end

StudioWire_Text_Choice::
	.string "They left the studio mic on!\pListen in? Pick NO for\ndirections to the studio.$"

StudioWire_Text_Scout::
	.string "ROCKET: Guard the stairs!\nKeep them away from the boss!\pBring two POKéMON to fight\nthe lookout on 5F.$"

StudioWire_Text_Admin::
	.string "ROCKET: Lookout? Come in!\nWhy is nobody answering?\pThe boss is alone at the back\nof the east studio on 5F.$"

StudioWire_Text_Route::
	.string "Take the south stairs on 3F.\nOn 4F turn east and go up.\pBring two POKéMON ready\nfor battle on 5F!$"

VioletTape_Play:
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	msgbox VioletTape_Text_Intro, MSGBOX_DEFAULT
	playmoncry SPECIES_MAGIKARP, CRY_MODE_NORMAL
	waitmoncry
	msgbox VioletTape_Text_Question, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, VioletTape_Retry
	msgbox VioletTape_Text_Correct, MSGBOX_DEFAULT
	release
	end

VioletTape_Retry:
	msgbox VioletTape_Text_Retry, MSGBOX_DEFAULT
	release
	end

VioletTape_Text_Intro::
	.string "VIOLET sent your interview!\nListen past the splash…$"

VioletTape_Text_Question::
	.string "Was that a MAGIKARP?$"

VioletTape_Text_Correct::
	.string "Right! It jumped into the\nfisherman's bucket!\p"
	.string "Try the live quiz upstairs.\nListen for the next cry!$"

VioletTape_Text_Retry::
	.string "Too small for a GYARADOS!\nIt fit in a bucket.\p"
	.string "Talk to me to hear it again.$"

Johto_GoldenrodCity_RadioTower_2F_Text_Hint::
	.string "Listen before you answer.\nThe host plays a POKéMON cry.$"
