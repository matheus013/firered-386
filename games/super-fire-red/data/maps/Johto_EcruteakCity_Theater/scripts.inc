Johto_EcruteakCity_Theater_MapScripts::
	.byte 0

Johto_EcruteakCity_Theater_Dance::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	msgbox Johto_EcruteakCity_Theater_Text_Watch, MSGBOX_DEFAULT
	closemessage
	applymovement 1, Johto_EcruteakCity_Theater_Left
	applymovement 3, Johto_EcruteakCity_Theater_Right
	applymovement 2, Johto_EcruteakCity_Theater_Center
	waitmovement 2
	msgbox Johto_EcruteakCity_Theater_Text_Question, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, Johto_EcruteakCity_Theater_Correct
	msgbox Johto_EcruteakCity_Theater_Text_Hint, MSGBOX_DEFAULT
	releaseall
	end

Johto_EcruteakCity_Theater_Correct::
	msgbox Johto_EcruteakCity_Theater_Text_Right, MSGBOX_DEFAULT
	releaseall
	end

Johto_EcruteakCity_Theater_Left::
	walk_in_place_faster_right
	walk_in_place_faster_up
	walk_in_place_faster_left
	jump_in_place_down
	step_end

Johto_EcruteakCity_Theater_Right::
	walk_in_place_faster_left
	walk_in_place_faster_up
	walk_in_place_faster_right
	jump_in_place_down
	step_end

Johto_EcruteakCity_Theater_Center::
	walk_in_place_faster_left
	walk_in_place_faster_up
	walk_in_place_faster_right
	jump_in_place_down
	delay_16
	jump_in_place_down
	delay_16
	step_end

Johto_EcruteakCity_Theater_Text_Watch::
	.string "Watch our steps!\nCount the jumps in the middle.$"

Johto_EcruteakCity_Theater_Text_Question::
	.string "Did the dancer in the middle\njump twice?$"

Johto_EcruteakCity_Theater_Text_Hint::
	.string "Watch the middle dancer after\nthe other two land.$"

Johto_EcruteakCity_Theater_Text_Right::
	.string "Exactly! The last jump is a solo.\nThanks for watching!$"
