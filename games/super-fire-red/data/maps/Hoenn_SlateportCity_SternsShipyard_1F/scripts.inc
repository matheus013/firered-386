Hoenn_SlateportCity_SternsShipyard_1F_MapScripts::
	.byte 0

Hoenn_SlateportCity_SternsShipyard_1F_Builder::
	msgbox Hoenn_SlateportCity_SternsShipyard_1F_Text_Builder, MSGBOX_NPC
	end

Hoenn_SlateportCity_SternsShipyard_1F_Engineer::
	goto_if_eq VAR_HOENN_STORY, 5, Hoenn_Beacon_Trace
	goto_if_eq VAR_HOENN_STORY, 6, Hoenn_Beacon_Clue
	msgbox Hoenn_SlateportCity_SternsShipyard_1F_Text_Engineer, MSGBOX_NPC
	end

Hoenn_SlateportCity_SternsShipyard_1F_Text_Builder::
	.string "For DEWFORD, surf west along\nROUTE 109 and ROUTE 108.$"

Hoenn_SlateportCity_SternsShipyard_1F_Text_Engineer::
	.string "The OCEANIC MUSEUM has a\nmodel of our submarine.$"

Hoenn_Beacon_Trace::
	setvar VAR_HOENN_STORY, 6
Hoenn_Beacon_Clue::
	msgbox Hoenn_Beacon_Text_Trace, MSGBOX_NPC
	end

Hoenn_Beacon_Text_Trace::
	.string "Two flashes? TEAM AQUA set up\na decoy that flashes three!\pWarn our navigator upstairs.\nHe is by the east wall.$"
