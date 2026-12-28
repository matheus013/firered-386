Johto_BurnedTower_1F_MapScripts::
	.byte 0

Johto_BurnedTower_1F_Fall::
	lockall
	playse SE_FALL
	warphole MAP_JOHTO_BURNED_TOWER_B1F
	waitstate
	releaseall
	end
