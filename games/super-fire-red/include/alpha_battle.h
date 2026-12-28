#ifndef GUARD_ALPHA_BATTLE_H
#define GUARD_ALPHA_BATTLE_H

#include "alpha.h"

// The two guards precede the only capturable member of a horde.
#define HORDE_LEADER_SLOT 2

bool8 IsHordeGuardActive(void);
void RestoreAlphaHp(void);

#endif
