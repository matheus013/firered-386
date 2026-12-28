Johto_GoldenrodCity_TrainStation_MapScripts::
	.byte 0

Johto_GoldenrodCity_TrainStation_Platform::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	msgbox Johto_GoldenrodCity_TrainStation_Text_Platform, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, Johto_GoldenrodCity_TrainStation_Cancel
	call Johto_GoldenrodCity_TrainStation_Depart
	warp MAP_ROUTE5_SOUTH_ENTRANCE, 4, 7
	waitstate
	release
	end

Johto_GoldenrodCity_TrainStation_Saffron::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_unset FLAG_SYS_GAME_CLEAR, Johto_GoldenrodCity_TrainStation_League
	goto_if_unset FLAG_WORLD_MAP_GOLDENROD_CITY, Johto_GoldenrodCity_TrainStation_Visit
	msgbox Johto_GoldenrodCity_TrainStation_Text_Return, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, Johto_GoldenrodCity_TrainStation_Cancel
	call Johto_GoldenrodCity_TrainStation_Depart
	warp MAP_JOHTO_GOLDENROD_CITY_TRAIN_STATION, 7, 3
	waitstate
	release
	end

Johto_GoldenrodCity_TrainStation_Depart:
	closemessage
	playse SE_DING_DONG
	waitse
	playse SE_SLIDING_DOOR
	waitse
	fadescreen FADE_TO_BLACK
	playse SE_TRUCK_MOVE
	delay 55
	playse SE_TRUCK_STOP
	waitse
	return

Johto_GoldenrodCity_TrainStation_League:
	msgbox Johto_GoldenrodCity_TrainStation_Text_League, MSGBOX_DEFAULT
	goto Johto_GoldenrodCity_TrainStation_Cancel

Johto_GoldenrodCity_TrainStation_Visit:
	msgbox Johto_GoldenrodCity_TrainStation_Text_Visit, MSGBOX_DEFAULT

Johto_GoldenrodCity_TrainStation_Cancel:
	release
	end

Johto_GoldenrodCity_TrainStation_Ferry::
	msgbox Johto_GoldenrodCity_TrainStation_Text_Ferry, MSGBOX_NPC
	end

Johto_GoldenrodCity_TrainStation_Text_Platform::
	.string "Free train to SAFFRON's north\ngate. Would you like to board?$"

Johto_GoldenrodCity_TrainStation_Text_Return::
	.string "Free train to GOLDENROD.\nWould you like to board?$"

Johto_GoldenrodCity_TrainStation_Text_League::
	.string "Free rail service for POKéMON\nLEAGUE CHAMPIONS only.$"

Johto_GoldenrodCity_TrainStation_Text_Visit::
	.string "Visit GOLDENROD first. Sail\nfrom VERMILION to NEW BARK.$"

Johto_GoldenrodCity_TrainStation_Text_Ferry::
	.string "Going to KANTO? The ferry from\nNEW BARK sails to VERMILION.$"
