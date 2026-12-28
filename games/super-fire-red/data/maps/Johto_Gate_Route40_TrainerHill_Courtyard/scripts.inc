Johto_Gate_Route40_TrainerHill_Courtyard_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, Hill_GateOpen
	.byte 0

Hill_GateOpen::
	setobjectxyperm 1, 8, 2
	end

Johto_Gate_Route40_TrainerHill_Courtyard_Talk::
	lock
	faceplayer
	msgbox Hill_Text_Gate, MSGBOX_DEFAULT
	release
	end

Hill_Text_Gate::
	.string "TRAINER HILL is up ahead!\nFour floors of double battles.$"
