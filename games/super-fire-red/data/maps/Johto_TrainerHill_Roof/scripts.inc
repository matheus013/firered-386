Johto_TrainerHill_Roof_MapScripts::
	.byte 0

Hill_Won::
	setflag FLAG_TEMP_1
	removeobject 1
	release
	end

Hill_Prize::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_set FLAG_0x8EF, Hill_Done
	goto_if_not_defeated TRAINER_JOHTO_HILL_1, Hill_End
	goto_if_not_defeated TRAINER_JOHTO_HILL_2, Hill_End
	goto_if_not_defeated TRAINER_JOHTO_HILL_3, Hill_End
	goto_if_not_defeated TRAINER_JOHTO_HILL_4, Hill_End
	msgbox Hill_Text_Prize, MSGBOX_DEFAULT
	giveitem ITEM_LEFTOVERS, 1
	goto_if_eq VAR_RESULT, FALSE, Hill_End
	setflag FLAG_0x8EF
Hill_Done:
	msgbox Hill_Text_Done, MSGBOX_DEFAULT
Hill_End:
	release
	end

Hill_Text_Lost::
	.string "The next stairs are yours!$"

Hill_Text_Pair::
	.string "Bring two ready to battle.$"

Hill_Text_Prize::
	.string "Four wins! Here is your prize.$"

Hill_Text_Done::
	.string "Your team conquered the hill!$"

Hill_Descend::
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	warp MAP_JOHTO_TRAINER_HILL_ENTRANCE, 17, 9
	waitstate
	releaseall
	end
