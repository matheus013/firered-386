Hoenn_MauvilleCity_GameCorner_MapScripts::
	.byte 0

Hoenn_MauvilleCity_GameCorner_Clerk::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_unset FLAG_GOT_COIN_CASE, Hoenn_MauvilleCity_GameCorner_Case
	showmoneybox 0, 0
	showcoinsbox 0, 5
	message Hoenn_MauvilleCity_GameCorner_Text_Coins
	waitmessage
	multichoice 13, 0, MULTICHOICE_GAME_CORNER_COIN_PURCHASE_COUNTER, FALSE
	copyvar VAR_0x8009, VAR_RESULT
	goto_if_le VAR_RESULT, 1, CeladonCity_GameCorner_EventScript_BuyCoins
	goto CeladonCity_GameCorner_EventScript_ClerkEnd

Hoenn_MauvilleCity_GameCorner_Case::
	msgbox Hoenn_MauvilleCity_GameCorner_Text_Case, MSGBOX_DEFAULT
	release
	end

Hoenn_MauvilleCity_GameCorner_Text_Case::
    .string "Bring a COIN CASE from the\nrestaurant in CELADON CITY.$"

Hoenn_MauvilleCity_GameCorner_Text_Coins::
    .string "Welcome to the GAME CORNER!\nWould you like some coins?$"

Hoenn_MauvilleCity_GameCorner_Text_Play::
    .string "Play this slot machine?$"

Hoenn_MauvilleCity_GameCorner_Tables::
	msgbox Hoenn_MauvilleCity_GameCorner_Text_Tables, MSGBOX_SIGN
	end

Hoenn_MauvilleCity_GameCorner_Text_Tables::
    .string "Roulette is closed. Try the\nmachines on the left.$"

Hoenn_MauvilleCity_GameCorner_Slots::
	lockall
	goto_if_unset FLAG_GOT_COIN_CASE, Hoenn_MauvilleCity_GameCorner_NeedCase
	msgbox Hoenn_MauvilleCity_GameCorner_Text_Play, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, CeladonCity_GameCorner_EventScript_DontPlaySlotMachine
	specialvar VAR_RESULT, GetRandomSlotMachineId
	playslotmachine VAR_RESULT
	releaseall
	end

Hoenn_MauvilleCity_GameCorner_NeedCase::
	msgbox Hoenn_MauvilleCity_GameCorner_Text_Case, MSGBOX_DEFAULT
	releaseall
	end

