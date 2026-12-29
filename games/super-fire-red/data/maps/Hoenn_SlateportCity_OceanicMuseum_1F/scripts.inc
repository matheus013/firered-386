Hoenn_SlateportCity_OceanicMuseum_1F_MapScripts::
	.byte 0

Hoenn_SlateportCity_OceanicMuseum_1F_WhirlpoolExperiment::
	goto_if_lt VAR_HOENN_STORY, 17, ReefPlaque_Exhibit
	goto_if_set FLAG_0x145, ReefPlaque_Signed
	goto_if_questlog EventScript_ReleaseEnd
	lockall
	msgbox ReefPlaque_Text_Offer, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, ReefPlaque_Leave
	setflag FLAG_0x145
	msgbox ReefPlaque_Text_Signed, MSGBOX_DEFAULT
	releaseall
	end

ReefPlaque_Leave:
	releaseall
ReefPlaque_Exhibit:
	msgbox Hoenn_SlateportCity_OceanicMuseum_1F_WhirlpoolExperiment_Text, MSGBOX_SIGN
	end

ReefPlaque_Signed:
	msgbox ReefPlaque_Text_Signed, MSGBOX_SIGN
	end

ReefPlaque_Text_Offer::
	.string "A plaque by the whirlpool!\pTo the one who brought our\nconvoy home through the fog.\pSign your name?$"

ReefPlaque_Text_Signed::
	.string "A swirl of foam marks the reef.\pTwo flashes in the mist.\nEvery ship came home.\pOur thanks to {PLAYER}!\nFrom the last ship's crew.$"

Hoenn_SlateportCity_OceanicMuseum_1F_WhirlpoolExperiment_Text::
	.string "A swirl of foam traces the\ncurrent around a reef.$"

Hoenn_SlateportCity_OceanicMuseum_1F_WaterfallExperiment::
	msgbox Hoenn_SlateportCity_OceanicMuseum_1F_WaterfallExperiment_Text, MSGBOX_SIGN
	end

Hoenn_SlateportCity_OceanicMuseum_1F_WaterfallExperiment_Text::
	.string "A tiny waterfall. A label marks\nthe climb to EVER GRANDE.$"

Hoenn_SlateportCity_OceanicMuseum_1F_OceanSoilDisplay::
	msgbox Hoenn_SlateportCity_OceanicMuseum_1F_OceanSoilDisplay_Text, MSGBOX_SIGN
	end

Hoenn_SlateportCity_OceanicMuseum_1F_OceanSoilDisplay_Text::
	.string "This strip of volcanic rock\ncame from ROUTE 126.$"

Hoenn_SlateportCity_OceanicMuseum_1F_BeachSandDisplay::
	msgbox Hoenn_SlateportCity_OceanicMuseum_1F_BeachSandDisplay_Text, MSGBOX_SIGN
	end

Hoenn_SlateportCity_OceanicMuseum_1F_BeachSandDisplay_Text::
	.string "Under a lens, the white grains\nlook like broken shells.$"

Hoenn_SlateportCity_OceanicMuseum_1F_OceanicMinifact1::
	msgbox Hoenn_SlateportCity_OceanicMuseum_1F_OceanicMinifact1_Text, MSGBOX_SIGN
	end

Hoenn_SlateportCity_OceanicMuseum_1F_OceanicMinifact1_Text::
	.string "At sea, look for dark water.\nSome patches lead below.$"

Hoenn_SlateportCity_OceanicMuseum_1F_OceanicMinifact2::
	msgbox Hoenn_SlateportCity_OceanicMuseum_1F_OceanicMinifact2_Text, MSGBOX_SIGN
	end

Hoenn_SlateportCity_OceanicMuseum_1F_OceanicMinifact2_Text::
	.string "While surfing on a dive spot,\npress A to go underwater.$"

Hoenn_SlateportCity_OceanicMuseum_1F_OceanicMinifact3::
	msgbox Hoenn_SlateportCity_OceanicMuseum_1F_OceanicMinifact3_Text, MSGBOX_SIGN
	end

Hoenn_SlateportCity_OceanicMuseum_1F_OceanicMinifact3_Text::
	.string "Underwater, press B to rise\nat a surface opening.$"

Hoenn_SlateportCity_OceanicMuseum_1F_FossilDisplay::
	msgbox Hoenn_SlateportCity_OceanicMuseum_1F_FossilDisplay_Text, MSGBOX_SIGN
	end

Hoenn_SlateportCity_OceanicMuseum_1F_FossilDisplay_Text::
	.string "A fossil rests in gray stone.\nIts spiral winds to the left.$"

Hoenn_SlateportCity_OceanicMuseum_1F_DepthMeasuringMachine::
	msgbox Hoenn_SlateportCity_OceanicMuseum_1F_DepthMeasuringMachine_Text, MSGBOX_SIGN
	end

Hoenn_SlateportCity_OceanicMuseum_1F_DepthMeasuringMachine_Text::
	.string "The gauge drops sharply near\nthe ring on ROUTE 126.$"
