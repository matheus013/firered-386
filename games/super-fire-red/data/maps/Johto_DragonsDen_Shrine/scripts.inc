Johto_DragonsDen_Shrine_MapScripts::
	.byte 0

DragonRadio_Elder::
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	goto_if_eq VAR_0x402F, 0, DragonRadio_Silent
	goto_if_ge VAR_0x402F, 2, DragonRadio_Taught
	msgbox DragonRadio_Text_Question, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, DragonRadio_Doubt
	giveitem ITEM_DRAGON_FANG
	goto_if_eq VAR_RESULT, FALSE, DragonRadio_Full
	setvar VAR_0x402F, 2
DragonRadio_Taught::
	goto_if_eq VAR_0x402F, 3, DragonRadio_After
	msgbox DragonRadio_Text_Lesson, MSGBOX_DEFAULT
	release
	end

DragonRadio_Silent::
	msgbox DragonRadio_Text_Silent, MSGBOX_DEFAULT
	release
	end

DragonRadio_Doubt::
	msgbox DragonRadio_Text_Doubt, MSGBOX_DEFAULT
	release
	end

DragonRadio_Full::
	msgbox DragonRadio_Text_Full, MSGBOX_DEFAULT
	release
	end

DragonRadio_After::
	msgbox DragonRadio_Text_After, MSGBOX_DEFAULT
	release
	end

DragonRadio_Text_Silent::
	.string "I listen to the DJ on 5F of\nGOLDENROD's RADIO TOWER.$"

DragonRadio_Text_Question::
	.string "Your rival falls in the lake.\nDo you stop racing to help?$"

DragonRadio_Text_Doubt::
	.string "What is a victory worth if\nyour rival never comes home?$"

DragonRadio_Text_Full::
	.string "Make room in your BAG for\nthe DRAGON FANG.$"

DragonRadio_Text_Lesson::
	.string "Strength protects others.\nTell the DJ on 5F of the\lGOLDENROD RADIO TOWER.$"

DragonRadio_Text_After::
	.string "I heard your show. Even the\nDRATINI stopped to listen!$"
