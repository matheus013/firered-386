Hoenn_SkyPillar_4F_MapScripts::
	.byte 0

Hoenn_SkyPillar_4F_Fall::
	lockall
	playse SE_FALL
	warphole MAP_HOENN_SKY_PILLAR_3F
	waitstate
	releaseall
	end
