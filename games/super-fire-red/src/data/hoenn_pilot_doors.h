// Hoenn pilot doors. Source: pret/pokeemerald.
static const u8 sHoennDoorTiles_Littleroot[] = INCBIN_U8("graphics/door_anims/hoenn/littleroot.4bpp");
static const u8 sHoennDoorPalettes_Littleroot[] = {11, 11, 7, 7, 7, 7, 7, 7};
static const u8 sHoennDoorTiles_BirchsLab[] = INCBIN_U8("graphics/door_anims/hoenn/birchs_lab.4bpp");
static const u8 sHoennDoorPalettes_BirchsLab[] = {9, 9, 9, 9, 9, 9, 9, 9};
static const u8 sHoennDoorTiles_PokeCenter[] = INCBIN_U8("graphics/door_anims/hoenn/poke_center.4bpp");
static const u8 sHoennDoorPalettes_PokeCenter[] = {1, 1, 1, 1, 1, 1, 1, 1};
static const u8 sHoennDoorTiles_PokeMart[] = INCBIN_U8("graphics/door_anims/hoenn/poke_mart.4bpp");
static const u8 sHoennDoorPalettes_PokeMart[] = {0, 0, 1, 1, 1, 1, 1, 1};
static const struct DoorGraphics sHoennPilotDoors[] = {
    {0x2C8, DOOR_SOUND_NORMAL, DOOR_SIZE_1x2, sHoennDoorTiles_Littleroot, sHoennDoorPalettes_Littleroot},
    {0x2C9, DOOR_SOUND_NORMAL, DOOR_SIZE_1x2, sHoennDoorTiles_BirchsLab, sHoennDoorPalettes_BirchsLab},
    {0x061, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeCenter, sHoennDoorPalettes_PokeCenter},
    {0x041, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeMart, sHoennDoorPalettes_PokeMart},
    {}
};
static const struct DoorGraphics sHoennPilotDoors_Rustboro[] = {
    {0x061, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeCenter, sHoennDoorPalettes_PokeCenter},
    {0x041, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeMart, sHoennDoorPalettes_PokeMart},
    {}
};
static const struct DoorGraphics sHoennPilotDoors_Mauville[] = {
    {0x061, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeCenter, sHoennDoorPalettes_PokeCenter},
    {0x041, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeMart, sHoennDoorPalettes_PokeMart},
    {}
};
static const struct DoorGraphics sHoennPilotDoors_Slateport[] = {
    {0x061, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeCenter, sHoennDoorPalettes_PokeCenter},
    {0x041, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeMart, sHoennDoorPalettes_PokeMart},
    {}
};
static const struct DoorGraphics sHoennPilotDoors_Lavaridge[] = {
    {0x061, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeCenter, sHoennDoorPalettes_PokeCenter},
    {0x041, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeMart, sHoennDoorPalettes_PokeMart},
    {}
};
static const struct DoorGraphics sHoennPilotDoors_Fallarbor[] = {
    {0x061, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeCenter, sHoennDoorPalettes_PokeCenter},
    {0x041, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeMart, sHoennDoorPalettes_PokeMart},
    {}
};
static const struct DoorGraphics sHoennPilotDoors_Fortree[] = {
    {0x061, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeCenter, sHoennDoorPalettes_PokeCenter},
    {0x041, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeMart, sHoennDoorPalettes_PokeMart},
    {}
};
static const struct DoorGraphics sHoennPilotDoors_Lilycove[] = {
    {0x061, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeCenter, sHoennDoorPalettes_PokeCenter},
    {0x041, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeMart, sHoennDoorPalettes_PokeMart},
    {}
};
static const struct DoorGraphics sHoennPilotDoors_Dewford[] = {
    {0x061, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeCenter, sHoennDoorPalettes_PokeCenter},
    {0x041, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeMart, sHoennDoorPalettes_PokeMart},
    {}
};
static const struct DoorGraphics sHoennPilotDoors_Pacifidlog[] = {
    {0x061, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeCenter, sHoennDoorPalettes_PokeCenter},
    {0x041, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeMart, sHoennDoorPalettes_PokeMart},
    {}
};
static const struct DoorGraphics sHoennPilotDoors_MossdeepCity[] = {
    {0x061, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeCenter, sHoennDoorPalettes_PokeCenter},
    {0x041, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeMart, sHoennDoorPalettes_PokeMart},
    {}
};
static const struct DoorGraphics sHoennPilotDoors_Sootopolis[] = {
    {0x061, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeCenter, sHoennDoorPalettes_PokeCenter},
    {0x041, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeMart, sHoennDoorPalettes_PokeMart},
    {}
};
static const struct DoorGraphics sHoennPilotDoors_EverGrande[] = {
    {0x061, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeCenter, sHoennDoorPalettes_PokeCenter},
    {0x041, DOOR_SOUND_SLIDING, DOOR_SIZE_1x2, sHoennDoorTiles_PokeMart, sHoennDoorPalettes_PokeMart},
    {}
};
