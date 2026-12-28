Hoenn_SkyPillar_Top_MapScripts::
	.byte 0

Hoenn_SkyPillar_Top_Guide::
	lock
	faceplayer
	goto_if_eq VAR_SKY_PILLAR_LOG, 1, Hoenn_SkyPillar_Top_Return
	setvar VAR_SKY_PILLAR_LOG, 1
	msgbox Hoenn_SkyPillar_Top_Text_First, MSGBOX_DEFAULT
	release
	end

Hoenn_SkyPillar_Top_Return::
	msgbox Hoenn_SkyPillar_Top_Text_Return, MSGBOX_DEFAULT
	release
	end

Hoenn_SkyPillar_Top_Text_First::
	.string "{PLAYER} signed the summit log!\n"
	.string "SKY PILLAR, above ROUTE 131.$"

Hoenn_SkyPillar_Top_Text_Return::
	.string "Your name is still here, {PLAYER}!\n"
	.string "You can see PACIFIDLOG to the west.$"
