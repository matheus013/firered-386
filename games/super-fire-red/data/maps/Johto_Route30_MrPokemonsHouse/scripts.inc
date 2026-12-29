Johto_Route30_MrPokemonsHouse_MapScripts::
	.byte 0

Johto_Route30_MrPokemonsHouse_Host::
	lock
	faceplayer
	goto_if_lt VAR_JOHTO_STORY, 3, Shell_Friendship
	goto_if_eq VAR_0x40FE, 1, Shell_Remind
	goto_if_eq VAR_0x40FE, 2, Shell_ToBirch
	goto_if_eq VAR_0x40FE, 3, Shell_BackToElm
	goto_if_ge VAR_0x40FE, 4, Shell_Thanks
	msgbox Shell_Text_Start, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, Shell_Friendship
	setvar VAR_0x40FE, 1
	msgbox Shell_Text_Notes, MSGBOX_DEFAULT
	release
	end

Shell_Friendship:
	specialvar VAR_RESULT, GetLeadMonFriendship
	goto_if_eq VAR_RESULT, 6, Johto_Route30_MrPokemonsHouse_Best
	goto_if_ge VAR_RESULT, 5, Johto_Route30_MrPokemonsHouse_Close
	goto_if_ge VAR_RESULT, 3, Johto_Route30_MrPokemonsHouse_Partner
	msgbox Johto_Route30_MrPokemonsHouse_Text_Visitor, MSGBOX_DEFAULT
	release
	end

Johto_Route30_MrPokemonsHouse_Partner::
	msgbox Johto_Route30_MrPokemonsHouse_Text_Partner, MSGBOX_DEFAULT
	release
	end

Johto_Route30_MrPokemonsHouse_Close::
	msgbox Johto_Route30_MrPokemonsHouse_Text_Close, MSGBOX_DEFAULT
	release
	end

Johto_Route30_MrPokemonsHouse_Best::
	msgbox Johto_Route30_MrPokemonsHouse_Text_Best, MSGBOX_DEFAULT
	release
	end

Johto_Route30_MrPokemonsHouse_Shelf::
	msgbox Johto_Route30_MrPokemonsHouse_Text_Notes, MSGBOX_SIGN
	end

Johto_Route30_MrPokemonsHouse_Text_Visitor::
	.string "Your partner is still shy.\nTry going on walks together!$"

Johto_Route30_MrPokemonsHouse_Text_Partner::
	.string "Your partner matches your pace.\nYour friendship is growing!$"

Johto_Route30_MrPokemonsHouse_Text_Close::
	.string "Your partner trusts you.\nWhat a team you make!$"

Johto_Route30_MrPokemonsHouse_Text_Best::
	.string "Best friends! Your partner knows\nthe sound of your footsteps.$"

Johto_Route30_MrPokemonsHouse_Text_Notes::
	.string "Mr. Pokémon's journal\nShared walks build friendship.$"

@ The field notes travel with the player. The egg stays here until ELM can receive it.

Shell_Text_Start::
	.string "An EGG turned warm overnight!\nTake my notes to PROF. ELM?$"

Shell_Text_Notes::
	.string "Red and blue triangles cover\nthe shell. Remember that!\pI will send the EGG to the lab\nin NEW BARK TOWN.$"

Shell_Remind::
	msgbox Shell_RemindText, MSGBOX_DEFAULT
	goto Shell_Friendship

Shell_RemindText::
	.string "Red and blue triangles!\nTake my notes to PROF. ELM\lin NEW BARK TOWN.$"

Shell_ToBirch::
	msgbox Shell_ToBirchText, MSGBOX_DEFAULT
	goto Shell_Friendship

Shell_ToBirchText::
	.string "ELM read my notes! Help the\nchild of PROF. BIRCH, then\lvisit his lab in LITTLEROOT.$"

Shell_BackToElm::
	msgbox Shell_BackToElmText, MSGBOX_DEFAULT
	goto Shell_Friendship

Shell_BackToElmText::
	.string "BIRCH identified the shell!\nGo back to ELM in NEW BARK.$"

Shell_Thanks::
	msgbox Shell_ThanksText, MSGBOX_DEFAULT
	goto Shell_Friendship

Shell_ThanksText::
	.string "Thanks for helping ELM! I knew\nyou would care for that EGG.$"
