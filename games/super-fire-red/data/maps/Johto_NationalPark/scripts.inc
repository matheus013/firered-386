Johto_NationalPark_MapScripts::
	.byte 0

@ One attempt per visit. VAR_TEMP_E resets on exit.
Park_Judge::
	goto_if_ne VAR_TEMP_E, 0, Park_JudgeDone
	msgbox Park_Rules, MSGBOX_NPC
	end

Park_JudgeDone::
	msgbox Park_Done, MSGBOX_NPC
	end

Park_Butterfree::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_ne VAR_TEMP_E, 0, Park_AlreadyPlayed
	msgbox Park_AskButterfree, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Park_End
	specialvar VAR_RESULT, IsPlayerPartyAndPokemonStorageFull
	goto_if_eq VAR_RESULT, TRUE, Park_Full
	checkitemspace ITEM_NET_BALL, 3
	goto_if_eq VAR_RESULT, FALSE, Park_Bag
	closemessage
	setwildbattle SPECIES_BUTTERFREE, 25
	goto Park_Battle

Park_Pinsir::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_ne VAR_TEMP_E, 0, Park_AlreadyPlayed
	msgbox Park_AskPinsir, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Park_End
	specialvar VAR_RESULT, IsPlayerPartyAndPokemonStorageFull
	goto_if_eq VAR_RESULT, TRUE, Park_Full
	checkitemspace ITEM_NET_BALL, 3
	goto_if_eq VAR_RESULT, FALSE, Park_Bag
	closemessage
	setwildbattle SPECIES_PINSIR, 30
	goto Park_Battle

Park_Scyther::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_ne VAR_TEMP_E, 0, Park_AlreadyPlayed
	msgbox Park_AskScyther, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Park_End
	specialvar VAR_RESULT, IsPlayerPartyAndPokemonStorageFull
	goto_if_eq VAR_RESULT, TRUE, Park_Full
	checkitemspace ITEM_NET_BALL, 3
	goto_if_eq VAR_RESULT, FALSE, Park_Bag
	closemessage
	setwildbattle SPECIES_SCYTHER, 35
	goto Park_Battle

Park_Battle::
	dowildbattle
	specialvar VAR_RESULT, GetBattleOutcome
	setvar VAR_TEMP_E, 1
	goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, Park_AlreadyPlayed
	msgbox Park_Won, MSGBOX_DEFAULT
	giveitem ITEM_NET_BALL, 3
Park_End::
	release
	end

Park_AlreadyPlayed::
	msgbox Park_Done, MSGBOX_DEFAULT
	goto Park_End

Park_Full::
	msgbox Park_NoRoom, MSGBOX_DEFAULT
	goto Park_End

Park_Bag::
	msgbox Park_NoBag, MSGBOX_DEFAULT
	goto Park_End

Park_AskButterfree::
	.string "One try per visit. Catch\nBUTTERFREE at Lv. 25?$"

Park_AskPinsir::
	.string "One try per visit. Catch\nPINSIR at Lv. 30?$"

Park_AskScyther::
	.string "One try per visit. Catch\nSCYTHER at Lv. 35?$"

Park_Rules::
	.string "NATIONAL PARK Bug Contest!\nPick one of three catchers.\pUse your own balls. A catch\nearns three NET BALLS!$"

Park_Done::
	.string "Your round is over. Visit\nagain for another try!$"

Park_Won::
	.string "Nice catch! Here is your prize.$"

Park_NoRoom::
	.string "Make space for a new Pokémon.$"

Park_NoBag::
	.string "Make room for three NET BALLS.$"
