@ 8004 = raid tier or 4 for a legendary. 8005 = Brazilian Portuguese.
EventScript_RaidOffer::
	lockall
	goto_if_eq VAR_0x8005, TRUE, RaidOffer_PT
	goto_if_eq VAR_0x8004, 4, RaidOffer_EN4
	goto_if_eq VAR_0x8004, 3, RaidOffer_EN3
	goto_if_eq VAR_0x8004, 2, RaidOffer_EN2
RaidOffer_EN1:
	msgbox RaidOffer_Text_EN1, MSGBOX_YESNO
	goto RaidOffer_Decide
RaidOffer_EN2:
	msgbox RaidOffer_Text_EN2, MSGBOX_YESNO
	goto RaidOffer_Decide
RaidOffer_EN3:
	msgbox RaidOffer_Text_EN3, MSGBOX_YESNO
	goto RaidOffer_Decide
RaidOffer_EN4:
	msgbox RaidOffer_Text_EN4, MSGBOX_YESNO
	goto RaidOffer_Decide
RaidOffer_PT:
	goto_if_eq VAR_0x8004, 4, RaidOffer_PT4
	goto_if_eq VAR_0x8004, 3, RaidOffer_PT3
	goto_if_eq VAR_0x8004, 2, RaidOffer_PT2
RaidOffer_PT1:
	msgbox RaidOffer_Text_PT1, MSGBOX_YESNO
	goto RaidOffer_Decide
RaidOffer_PT2:
	msgbox RaidOffer_Text_PT2, MSGBOX_YESNO
	goto RaidOffer_Decide
RaidOffer_PT3:
	msgbox RaidOffer_Text_PT3, MSGBOX_YESNO
	goto RaidOffer_Decide
RaidOffer_PT4:
	msgbox RaidOffer_Text_PT4, MSGBOX_YESNO
	goto RaidOffer_Decide

RaidOffer_Decide:
	closemessage
	goto_if_ne VAR_RESULT, YES, RaidOffer_Cancel
	releaseall
	special StartWildBattle
	end

RaidOffer_Cancel:
	special DeclineRaid
	releaseall
	end

RaidOffer_Text_EN1:
	.string "RAID 1 - ALPHA\nJoin the battle?$"
RaidOffer_Text_EN2:
	.string "RAID 2 - ALPHA\nJoin the battle?$"
RaidOffer_Text_EN3:
	.string "RAID 3 - ALPHA\nJoin the battle?$"
RaidOffer_Text_EN4:
	.string "LEGENDARY RAID - Lv. 85\nJoin the battle?$"
RaidOffer_Text_PT1:
	.string "RAID 1 - ALPHA\nEntrar na batalha?$"
RaidOffer_Text_PT2:
	.string "RAID 2 - ALPHA\nEntrar na batalha?$"
RaidOffer_Text_PT3:
	.string "RAID 3 - ALPHA\nEntrar na batalha?$"
RaidOffer_Text_PT4:
	.string "RAID LENDÁRIA - Nv. 85\nEntrar na batalha?$"
