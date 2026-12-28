Hoenn_Route124_DivingTreasureHuntersHouse_MapScripts::
	.byte 0

Hoenn_Route124_DivingTreasureHuntersHouse_Talk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	setvar VAR_0x8008, 0
	checkitem ITEM_RED_SHARD
	goto_if_eq VAR_RESULT, FALSE, Hoenn_Route124_DivingTreasureHuntersHouse_SkipRED
	setvar VAR_0x8008, 1
	msgbox Hoenn_Route124_DivingTreasureHuntersHouse_Text_RED, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, Hoenn_Route124_DivingTreasureHuntersHouse_SkipRED
	additem ITEM_FIRE_STONE
	goto_if_eq VAR_RESULT, FALSE, Hoenn_Route124_DivingTreasureHuntersHouse_Full
	removeitem ITEM_RED_SHARD
	goto Hoenn_Route124_DivingTreasureHuntersHouse_Done
Hoenn_Route124_DivingTreasureHuntersHouse_SkipRED::
	checkitem ITEM_BLUE_SHARD
	goto_if_eq VAR_RESULT, FALSE, Hoenn_Route124_DivingTreasureHuntersHouse_SkipBLUE
	setvar VAR_0x8008, 1
	msgbox Hoenn_Route124_DivingTreasureHuntersHouse_Text_BLUE, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, Hoenn_Route124_DivingTreasureHuntersHouse_SkipBLUE
	additem ITEM_WATER_STONE
	goto_if_eq VAR_RESULT, FALSE, Hoenn_Route124_DivingTreasureHuntersHouse_Full
	removeitem ITEM_BLUE_SHARD
	goto Hoenn_Route124_DivingTreasureHuntersHouse_Done
Hoenn_Route124_DivingTreasureHuntersHouse_SkipBLUE::
	checkitem ITEM_YELLOW_SHARD
	goto_if_eq VAR_RESULT, FALSE, Hoenn_Route124_DivingTreasureHuntersHouse_SkipYELLOW
	setvar VAR_0x8008, 1
	msgbox Hoenn_Route124_DivingTreasureHuntersHouse_Text_YELLOW, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, Hoenn_Route124_DivingTreasureHuntersHouse_SkipYELLOW
	additem ITEM_THUNDER_STONE
	goto_if_eq VAR_RESULT, FALSE, Hoenn_Route124_DivingTreasureHuntersHouse_Full
	removeitem ITEM_YELLOW_SHARD
	goto Hoenn_Route124_DivingTreasureHuntersHouse_Done
Hoenn_Route124_DivingTreasureHuntersHouse_SkipYELLOW::
	checkitem ITEM_GREEN_SHARD
	goto_if_eq VAR_RESULT, FALSE, Hoenn_Route124_DivingTreasureHuntersHouse_SkipGREEN
	setvar VAR_0x8008, 1
	msgbox Hoenn_Route124_DivingTreasureHuntersHouse_Text_GREEN, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, Hoenn_Route124_DivingTreasureHuntersHouse_SkipGREEN
	additem ITEM_LEAF_STONE
	goto_if_eq VAR_RESULT, FALSE, Hoenn_Route124_DivingTreasureHuntersHouse_Full
	removeitem ITEM_GREEN_SHARD
	goto Hoenn_Route124_DivingTreasureHuntersHouse_Done
Hoenn_Route124_DivingTreasureHuntersHouse_SkipGREEN::
	goto_if_eq VAR_0x8008, 1, Hoenn_Route124_DivingTreasureHuntersHouse_End
	msgbox Hoenn_Route124_DivingTreasureHuntersHouse_Text_Bring, MSGBOX_DEFAULT
Hoenn_Route124_DivingTreasureHuntersHouse_End::
	release
	end

Hoenn_Route124_DivingTreasureHuntersHouse_Full::
	msgbox Hoenn_Route124_DivingTreasureHuntersHouse_Text_Full, MSGBOX_DEFAULT
	goto Hoenn_Route124_DivingTreasureHuntersHouse_End

Hoenn_Route124_DivingTreasureHuntersHouse_Done::
	msgbox Hoenn_Route124_DivingTreasureHuntersHouse_Text_Done, MSGBOX_DEFAULT
	goto Hoenn_Route124_DivingTreasureHuntersHouse_End

Hoenn_Route124_DivingTreasureHuntersHouse_Text_Bring::
	.string "Bring a colored SHARD and I can\ntrade you an Evolution stone.$"

Hoenn_Route124_DivingTreasureHuntersHouse_Text_Full::
	.string "Make space in your BAG first.$"

Hoenn_Route124_DivingTreasureHuntersHouse_Text_Done::
	.string "Thanks! Your stone is in the BAG.$"

Hoenn_Route124_DivingTreasureHuntersHouse_Text_RED::
	.string "Trade a RED SHARD\nfor a FIRE STONE?$"

Hoenn_Route124_DivingTreasureHuntersHouse_Text_BLUE::
	.string "Trade a BLUE SHARD\nfor a WATER STONE?$"

Hoenn_Route124_DivingTreasureHuntersHouse_Text_YELLOW::
	.string "Trade a YELLOW SHARD\nfor a THUNDER STONE?$"

Hoenn_Route124_DivingTreasureHuntersHouse_Text_GREEN::
	.string "Trade a GREEN SHARD\nfor a LEAF STONE?$"
