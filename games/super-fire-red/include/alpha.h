#ifndef GUARD_ALPHA_H
#define GUARD_ALPHA_H

#define ALPHA_NONE 0
#define ALPHA_SOLO 1
#define ALPHA_HORDE 2
#define ALPHA_RAID 3
#define ALPHA_LEGENDARY_RAID 4

extern u8 gAlphaEncounter;
extern u8 gAlphaStars;

void AlphaPrepareEncounter(u16 roll);
void StartLandWildBattle(void);

#endif
