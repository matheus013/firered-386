Hoenn_SlateportCity_Harbor_MapScripts::
	.byte 0

Hoenn_SlateportCity_Harbor_Ferry::
	lock
	faceplayer
	goto_if_unset FLAG_SYS_GAME_CLEAR, Hoenn_SlateportCity_Harbor_Closed
	msgbox Hoenn_SlateportCity_Harbor_Text_Board, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, Hoenn_SlateportCity_Harbor_Stay
	setvar VAR_0x8004, SEAGALLOP_SLATEPORT
	setvar VAR_0x8006, SEAGALLOP_LILYCOVE
	goto EventScript_SailToDest
	end

Hoenn_SlateportCity_Harbor_Closed::
	msgbox Hoenn_SlateportCity_Harbor_Text_Closed, MSGBOX_DEFAULT
Hoenn_SlateportCity_Harbor_Stay::
	release
	end

Hoenn_SlateportCity_Harbor_Text_Board::
	.string "Sail to LILYCOVE CITY?\nThe crossing is free.$"

Hoenn_SlateportCity_Harbor_Text_Closed::
	.string "This line opens after your\nfirst Pokémon League victory.$"

Faraway_Diary::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	msgbox PokemonMansion_1F_Text_MewGaveBirthToMewtwo, MSGBOX_DEFAULT
	goto_if_ne VAR_0x406D, 0, Faraway_DiaryMap
	setvar VAR_0x406D, 1
	msgbox Faraway_Text_Chart, MSGBOX_DEFAULT
Faraway_DiaryMap:
	@ Re-reading the diary can recover the map without resetting a caught MEW.
	checkitem ITEM_OLD_SEA_MAP
	goto_if_eq VAR_RESULT, TRUE, Faraway_DiaryEnd
	checkpcitem ITEM_OLD_SEA_MAP
	goto_if_eq VAR_RESULT, TRUE, Faraway_DiaryEnd
	giveitem ITEM_OLD_SEA_MAP
	call_if_eq VAR_RESULT, FALSE, EventScript_BagIsFullRet
Faraway_DiaryEnd:
	releaseall
	end

Faraway_Board::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_unset FLAG_SYS_GAME_CLEAR, Faraway_Closed
	goto_if_eq VAR_0x406D, 0, Faraway_Closed
	checkitem ITEM_OLD_SEA_MAP
	goto_if_eq VAR_RESULT, TRUE, Faraway_ShowMap
	msgbox Faraway_Recall, MSGBOX_YESNO
	goto Faraway_Answer
Faraway_ShowMap:
	msgbox Faraway_Text_Sail, MSGBOX_YESNO
Faraway_Answer:
	goto_if_ne VAR_RESULT, YES, Faraway_Stay
	closemessage
	warp MAP_HOENN_FARAWAY_ISLAND_ENTRANCE, 13, 38
	waitstate
	release
	end

Faraway_Closed::
	msgbox Faraway_Text_Clue, MSGBOX_DEFAULT
Faraway_Stay::
	release
	end

Faraway_Text_Chart::
	.string "A chart falls out of the diary!\nA ship sailed to MEW's island.\pTell the sailor on the right\nat SLATEPORT HARBOR the route.$"

Faraway_Text_Clue::
	.string "After the LEAGUE, read the\ndiary on 3F of the POKéMON\lMANSION on CINNABAR ISLAND.$"

Faraway_Text_Sail::
	.string "I know this chart!\nSail to FARAWAY ISLAND?$"

Faraway_Recall::
    .string "I can follow the course you\ncopied from the diary.\pSail to FARAWAY ISLAND?$"
