@ Hoenn batch 2: FireRed Mart layout; pokeemerald SootopolisCity_Mart list.
Hoenn_SootopolisCity_Mart_MapScripts::
	.byte 0

Hoenn_SootopolisCity_Mart_EventScript_Clerk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	message Text_MayIHelpYou
	waitmessage
	pokemart Hoenn_SootopolisCity_Mart_Items
	msgbox Text_PleaseComeAgain
	release
	end

	.align 2
Hoenn_SootopolisCity_Mart_Items::
	.2byte ITEM_ULTRA_BALL
	.2byte ITEM_HYPER_POTION
	.2byte ITEM_MAX_POTION
	.2byte ITEM_FULL_HEAL
	.2byte ITEM_REVIVE
	.2byte ITEM_MAX_REPEL
	.2byte ITEM_X_ATTACK
	.2byte ITEM_X_DEFEND
	.2byte ITEM_SHADOW_MAIL
	.2byte ITEM_NONE
	release
	end
