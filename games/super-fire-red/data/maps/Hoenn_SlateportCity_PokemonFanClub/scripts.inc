Hoenn_SlateportCity_PokemonFanClub_MapScripts::
	.byte 0

Hoenn_SlateportCity_PokemonFanClub_Chair::
	lock
	faceplayer
	specialvar VAR_RESULT, LeadMonHasEffortRibbon
	goto_if_eq VAR_RESULT, TRUE, Hoenn_SlateportCity_PokemonFanClub_Celebrate
	msgbox Hoenn_SlateportCity_PokemonFanClub_Text_Invite, MSGBOX_DEFAULT
	release
	end

Hoenn_SlateportCity_PokemonFanClub_Celebrate::
	msgbox Hoenn_SlateportCity_PokemonFanClub_Text_Celebrate, MSGBOX_DEFAULT
	release
	end

Hoenn_SlateportCity_PokemonFanClub_Neighbor::
	msgbox Hoenn_SlateportCity_PokemonFanClub_Text_Neighbor, MSGBOX_NPC
	end

Hoenn_SlateportCity_PokemonFanClub_Text_Invite::
	.string "Bring your lead here after it\nearns a ribbon at DEVON!$"

Hoenn_SlateportCity_PokemonFanClub_Text_Celebrate::
	.string "An Effort Ribbon! Everyone,\ncheer for our guest!$"

Hoenn_SlateportCity_PokemonFanClub_Text_Neighbor::
	.string "Our NAME RATER lives north\nof the club, west of the Center.$"
