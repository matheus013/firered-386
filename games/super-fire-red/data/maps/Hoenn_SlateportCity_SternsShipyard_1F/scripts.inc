Hoenn_SlateportCity_SternsShipyard_1F_MapScripts::
	.byte 0

Hoenn_SlateportCity_SternsShipyard_1F_Builder::
	msgbox Hoenn_SlateportCity_SternsShipyard_1F_Text_Builder, MSGBOX_NPC
	end

Hoenn_SlateportCity_SternsShipyard_1F_Engineer::
	goto_if_eq VAR_HOENN_STORY, 5, Hoenn_Beacon_Trace
	goto_if_eq VAR_HOENN_STORY, 6, Hoenn_Beacon_Clue
	goto_if_lt VAR_HOENN_STORY, 17, ReefDrill_Model
	goto_if_set FLAG_0x145, ReefDrill_Start
ReefDrill_Model:
	msgbox Hoenn_SlateportCity_SternsShipyard_1F_Text_Engineer, MSGBOX_NPC
	end

ReefDrill_Start:
	goto_if_questlog EventScript_ReleaseEnd
	lock
	faceplayer
	msgbox ReefDrill_Text_Question, MSGBOX_YESNO
	goto_if_ne VAR_RESULT, YES, ReefDrill_Caution
	msgbox ReefDrill_Text_Clear, MSGBOX_DEFAULT
	release
	end

ReefDrill_Caution:
	msgbox ReefDrill_Text_Caution, MSGBOX_DEFAULT
	release
	end

ReefDrill_Text_Question::
	.string "I saw your name on the plaque!\nHelp train our new crew.\p"
	.string "Fog ahead. Two flashes from\nthe reef. Follow the light?$"

ReefDrill_Text_Clear::
	.string "Aye! Two flashes guide us home.\p"
	.string "The new crew just brought the\nlast ship in on the simulator!$"

ReefDrill_Text_Caution::
	.string "Good to check! Three flashes\nwere TEAM AQUA's decoy.\p"
	.string "Two mark the safe channel.\nTry the drill again anytime.$"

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
