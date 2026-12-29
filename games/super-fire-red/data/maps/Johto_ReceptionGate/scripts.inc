Johto_ReceptionGate_MapScripts::
	.byte 0

JohtoLeague_Check:
	goto_if_unset FLAG_SYS_GAME_CLEAR, JohtoLeague_Incomplete
	goto_if_lt VAR_JOHTO_STORY, 3, JohtoLeague_Incomplete
	goto_if_not_defeated TRAINER_JOHTO_FALKNER, JohtoLeague_Incomplete
	goto_if_not_defeated TRAINER_JOHTO_BUGSY, JohtoLeague_Incomplete
	goto_if_not_defeated TRAINER_JOHTO_WHITNEY, JohtoLeague_Incomplete
	goto_if_not_defeated TRAINER_JOHTO_MORTY, JohtoLeague_Incomplete
	goto_if_not_defeated TRAINER_JOHTO_CHUCK, JohtoLeague_Incomplete
	goto_if_not_defeated TRAINER_JOHTO_JASMINE, JohtoLeague_Incomplete
	goto_if_not_defeated TRAINER_JOHTO_PRYCE, JohtoLeague_Incomplete
	goto_if_not_defeated TRAINER_JOHTO_CLAIR, JohtoLeague_Incomplete
	setvar VAR_RESULT, TRUE
	return
JohtoLeague_Incomplete:
	setvar VAR_RESULT, FALSE
	return

JohtoLeague_Guide::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	call JohtoLeague_Check
	goto_if_eq VAR_RESULT, FALSE, JohtoLeague_Explain
	msgbox JohtoLeague_Text_Out, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, JohtoLeague_End
	warp MAP_INDIGO_PLATEAU_POKEMON_CENTER_1F, 7, 15
	waitstate
	release
	end

JohtoLeague_Explain:
	msgbox JohtoLeague_Text_Need, MSGBOX_DEFAULT
JohtoLeague_End:
	release
	end

JohtoLeague_Return::
	call JohtoLeague_Check
	goto_if_eq VAR_RESULT, FALSE, IndigoPlateau_GymAdvice
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	msgbox JohtoLeague_Text_Back, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, JohtoLeague_Advice
	warp MAP_JOHTO_RECEPTION_GATE, 10, 3
	waitstate
	release
	end

JohtoLeague_Advice:
	release
	goto IndigoPlateau_GymAdvice

JohtoLeague_Record::
	goto_if_ne VAR_JOHTO_STORY, 3, JohtoLeague_Done
	call JohtoLeague_Check
	goto_if_eq VAR_RESULT, FALSE, JohtoLeague_Done
	setvar VAR_JOHTO_STORY, 4
	msgbox JohtoLeague_Text_Won, MSGBOX_DEFAULT
	closemessage
JohtoLeague_Done:
	return

JohtoLeague_Text_Out::
	.string "Travel to INDIGO PLATEAU?\nThe guide there brings you back.$"

JohtoLeague_Text_Need::
	.string "Win in KANTO, beat SILVER and\nearn all eight JOHTO BADGES.\pCheck the computer in ELM's\nlab for missing wins.$"

JohtoLeague_Text_Back::
	.string "Return to the JOHTO gate\non ROUTE 26?$"

JohtoLeague_Text_Won::
	.string "Your eight JOHTO BADGES shine!\p{PLAYER}, your JOHTO team is now\nin the HALL OF FAME!\pThe TV at home in PALLET has\nthe next regional bulletin.$"

Crossing_West::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_unset FLAG_SYS_GAME_CLEAR, Crossing_League
	goto_if_lt VAR_JOHTO_STORY, 3, Crossing_Locked
	msgbox Crossing_WestText, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, JohtoLeague_End
	warp MAP_ROUTE22_NORTH_ENTRANCE, 5, 7
	waitstate
	release
	end

Crossing_WestText::
	.string "Visit the ROUTE 22 gate?$"

Crossing_WestBack::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_unset FLAG_SYS_GAME_CLEAR, Crossing_League
	goto_if_lt VAR_JOHTO_STORY, 3, Crossing_Locked
	msgbox Crossing_WestBackText, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, JohtoLeague_End
	warp MAP_JOHTO_RECEPTION_GATE, 9, 9
	waitstate
	release
	end

Crossing_WestBackText::
	.string "Return to the JOHTO gate?$"

Crossing_East::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_unset FLAG_SYS_GAME_CLEAR, Crossing_League
	goto_if_lt VAR_JOHTO_STORY, 3, Crossing_Locked
	msgbox Crossing_EastText, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, JohtoLeague_End
	warp MAP_VICTORY_ROAD_2F, 4, 9
	waitstate
	release
	end

Crossing_EastText::
	.string "Visit VICTORY ROAD in KANTO?$"

Crossing_EastBack::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_unset FLAG_SYS_GAME_CLEAR, Crossing_League
	goto_if_lt VAR_JOHTO_STORY, 3, Crossing_Locked
	msgbox Crossing_EastBackText, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, JohtoLeague_End
	warp MAP_JOHTO_RECEPTION_GATE, 12, 9
	waitstate
	release
	end

Crossing_EastBackText::
	.string "Return to the JOHTO gate?$"

Crossing_League:
	msgbox Crossing_LeagueText, MSGBOX_DEFAULT
	goto JohtoLeague_End

Crossing_Locked:
	msgbox Crossing_LockedText, MSGBOX_DEFAULT
	goto JohtoLeague_End

Crossing_LockedText::
	.string "Face SILVER in NEW BARK TOWN.\pSail there from VERMILION to\nopen the pass.$"

Crossing_LeagueText::
	.string "Win the KANTO LEAGUE first.\pThen sail from VERMILION to\nNEW BARK and face SILVER.$"
