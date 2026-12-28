Hoenn_Route113_GlassWorkshop_MapScripts::
	.byte 0

Hoenn_Route113_GlassWorkshop_Talk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart Hoenn_Route113_GlassWorkshop_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Hoenn_Route113_GlassWorkshop_Items::
	.2byte ITEM_BLUE_FLUTE
	.2byte ITEM_YELLOW_FLUTE
	.2byte ITEM_RED_FLUTE
	.2byte ITEM_BLACK_FLUTE
	.2byte ITEM_WHITE_FLUTE
	.2byte ITEM_NONE
