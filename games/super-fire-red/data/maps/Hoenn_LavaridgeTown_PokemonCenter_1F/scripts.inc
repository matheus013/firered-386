@ Hoenn batch 2: FireRed Pokemon Center layout (scripts/install_hoenn_batch2.py).
Hoenn_LavaridgeTown_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, Hoenn_LavaridgeTown_PokemonCenter_1F_OnLoad
	map_script MAP_SCRIPT_ON_TRANSITION, Hoenn_LavaridgeTown_PokemonCenter_1F_OnTransition
	map_script MAP_SCRIPT_ON_RESUME, CableClub_OnResume
	.byte 0

Hoenn_LavaridgeTown_PokemonCenter_1F_OnTransition::
	setrespawn HEAL_LOCATION_LAVARIDGE_TOWN
	end

Hoenn_LavaridgeTown_PokemonCenter_1F_EventScript_Nurse::
	lock
	faceplayer
	call EventScript_PkmnCenterNurse
	release
	end

Hoenn_LavaridgeTown_PokemonCenter_1F_OnLoad::
	setmetatile 1, 1, 0x2DE, FALSE
	end
