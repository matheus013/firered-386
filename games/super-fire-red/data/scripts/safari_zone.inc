SafariZone_EventScript_OutOfBallsMidBattle::
	specialvar VAR_RESULT, IsHoennSafariHabitat
	goto_if_eq VAR_RESULT, TRUE, HoennSafari_SetExit
	specialvar VAR_RESULT, IsJohtoSafariHabitat
	goto_if_eq VAR_RESULT, TRUE, JohtoSafari_SetExit
	setvar VAR_MAP_SCENE_FUCHSIA_CITY_SAFARI_ZONE_ENTRANCE, 3
	special ExitSafariMode
	setwarp MAP_FUCHSIA_CITY_SAFARI_ZONE_ENTRANCE, 4, 1
	end

SafariZone_EventScript_Exit::
	specialvar VAR_RESULT, IsHoennSafariHabitat
	goto_if_eq VAR_RESULT, TRUE, HoennSafari_Exit
	specialvar VAR_RESULT, IsJohtoSafariHabitat
	goto_if_eq VAR_RESULT, TRUE, JohtoSafari_Exit
	setvar VAR_MAP_SCENE_FUCHSIA_CITY_SAFARI_ZONE_ENTRANCE, 1
	special ExitSafariMode
	warp MAP_FUCHSIA_CITY_SAFARI_ZONE_ENTRANCE, 4, 1
	waitstate
	end

JohtoSafari_SetExit::
	special ExitSafariMode
	setwarp MAP_JOHTO_SAFARI_ZONE_ENTERANCE, 14, 8
	end

JohtoSafari_Exit::
	special ExitSafariMode
	warp MAP_JOHTO_SAFARI_ZONE_ENTERANCE, 14, 8
	waitstate
	end

SafariZone_EventScript_RetirePrompt::
	lockall
	msgbox SafariZone_Text_WouldYouLikeToExit, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, SafariZone_EventScript_Retire
	releaseall
	end

SafariZone_EventScript_Retire::
	goto SafariZone_EventScript_Exit

SafariZone_EventScript_TimesUp::
	lockall
	playse SE_DING_DONG
	msgbox SafariZone_Text_TimesUp
	goto SafariZone_EventScript_Exit
	end

SafariZone_EventScript_OutOfBalls::
	lockall
	playse SE_DING_DONG
	msgbox SafariZone_Text_OutOfBalls
	goto SafariZone_EventScript_Exit
	end

HoennSafari_SetExit::
	special ExitSafariMode
	setwarp MAP_HOENN_ROUTE121_SAFARI_ZONE_ENTRANCE, 3, 4
	end

HoennSafari_Exit::
	special ExitSafariMode
	warp MAP_HOENN_ROUTE121_SAFARI_ZONE_ENTRANCE, 3, 4
	waitstate
	end
