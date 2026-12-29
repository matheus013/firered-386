Johto_AzaleaTown_House1_MapScripts::
	.byte 0

Johto_AzaleaTown_House1_Resident::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_eq VAR_0x40F9, 2, AzaleaRain_Report
	goto_if_ge VAR_0x40F9, 3, AzaleaRain_Trail
	setvar VAR_0x40F9, 1
	msgbox AzaleaRain_Text_Request, MSGBOX_DEFAULT
	release
	end

AzaleaRain_Report::
	msgbox AzaleaRain_Text_Thanks, MSGBOX_DEFAULT
	giveitem ITEM_NET_BALL, 3
	goto_if_eq VAR_RESULT, FALSE, AzaleaRain_End
	setvar VAR_0x40F9, 3
AzaleaRain_End::
	release
	end

AzaleaRain_Trail::
	msgbox Johto_AzaleaTown_House1_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_AzaleaTown_House1_Read::
	msgbox Johto_AzaleaTown_House1_Text_Note, MSGBOX_SIGN
	end

Johto_AzaleaTown_House1_Text_Tip::
	.string "The west gate leads to ILEX\nFOREST. I pack ANTIDOTEs.$"

Johto_AzaleaTown_House1_Text_Note::
	.string "Trail guide\nHead east for UNION CAVE.$"

AzaleaRain_Text_Request::
	.string "They say a SLOWPOKE's yawn\nonce brought rain to AZALEA.\pCan you hear one? Check the\nwest bank near the ladder on\lB1F of SLOWPOKE WELL.$"

AzaleaRain_Text_Thanks::
	.string "You heard it, too! I'll tell\nKURT the old story lives on.\pTake these NET BALLS for your\nnext trip to the well.$"
