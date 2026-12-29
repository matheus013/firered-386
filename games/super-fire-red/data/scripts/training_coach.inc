EventScript_RaidLootBag::
EventScript_RaidLootPC::
EventScript_RaidLootFull::
	lockall
	msgbox Text_RaidLoot
	releaseall
	end

Text_RaidLoot::
	.string "{STR_VAR_2}\n"
	.string "{STR_VAR_1}.$"
