Hoenn_ScorchedSlab_MapScripts::
	.byte 0

SlabStudy::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_set FLAG_SLAB_STUDY, SlabStudy_Done
	msgbox SlabStudy_Text, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SlabStudy_Retry
	msgbox SlabStudy_Solved, MSGBOX_DEFAULT
	giveitem ITEM_SUN_STONE
	goto_if_eq VAR_RESULT, FALSE, SlabStudy_Full
	setflag FLAG_SLAB_STUDY
	release
	end

SlabStudy_Full:
	msgbox SlabStudy_Bag, MSGBOX_DEFAULT
	release
	end

SlabStudy_Retry:
	msgbox SlabStudy_Hint, MSGBOX_DEFAULT
	release
	end

SlabStudy_Done:
	msgbox SlabStudy_After, MSGBOX_DEFAULT
	release
	end

SlabStudy_Solved::
	.string "East! That explains the marks\pon this slab. Take the stone\nI found between them.$"
SlabStudy_Bag::
	.string "Make room in your BAG and\ncome back for the stone.$"
SlabStudy_Hint::
	.string "Stand with your back to the\psetting sun. Which way do\nyou face?$"
SlabStudy_After::
	.string "When the sun goes down, the\nshadow reaches the east mark.$"

SlabStudy_Text::
	.string "A shadow points west at dawn.\pWill it point east\nat sunset?$"
