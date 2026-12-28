// Exact pairs own their complete door table; no per-ID fallback to Kanto.
extern const struct Tileset gTileset_HoennPilotGeneral;
extern const struct Tileset gTileset_HoennPilotPetalburg;
extern const struct Tileset gTileset_HoennPilotRustboro;
extern const struct Tileset gTileset_HoennPilotMauville;
extern const struct Tileset gTileset_HoennPilotSlateport;
extern const struct Tileset gTileset_HoennPilotLavaridge;
extern const struct Tileset gTileset_HoennPilotFallarbor;
extern const struct Tileset gTileset_HoennPilotFortree;
extern const struct Tileset gTileset_HoennPilotLilycove;
extern const struct Tileset gTileset_HoennPilotDewford;
extern const struct Tileset gTileset_HoennPilotPacifidlog;
extern const struct Tileset gTileset_HoennPilotMossdeepCity;
extern const struct Tileset gTileset_HoennPilotSootopolis;
extern const struct Tileset gTileset_HoennPilotEverGrande;
#include "hoenn_pilot_doors.h"
extern const struct Tileset gTileset_JohtoPilotGeneral;
extern const struct Tileset gTileset_JohtoPilotNewBarkTown;
extern const struct Tileset gTileset_JohtoPilotCherrygroveCity;
extern const struct Tileset gTileset_JohtoPilotVioletCity;
extern const struct Tileset gTileset_JohtoPilotRoute32;
extern const struct Tileset gTileset_JohtoPilotSouth;
extern const struct Tileset gTileset_JohtoPilotAzaleaTown;
extern const struct Tileset gTileset_JohtoPilotGoldenrod;
extern const struct Tileset gTileset_JohtoPilotNorthWest;
extern const struct Tileset gTileset_JohtoPilotEcruteakCity;
extern const struct Tileset gTileset_JohtoPilotOlivineCity;
extern const struct Tileset gTileset_JohtoPilotViridianCity;
extern const struct Tileset gTileset_JohtoPilotNorthEast;
extern const struct Tileset gTileset_JohtoPilotMahoganyTown;
extern const struct Tileset gTileset_JohtoPilotBlackthorn;
extern const struct Tileset gTileset_JohtoPilotCianwoodCity;
#include "johto_pilot_doors.h"
static const struct DoorTilesetBinding sDoorTilesetBindings[] = {
    {&gTileset_HoennPilotGeneral, &gTileset_HoennPilotPetalburg, sHoennPilotDoors},
    {&gTileset_JohtoPilotGeneral, &gTileset_JohtoPilotNewBarkTown, sJohtoPilotDoors},
    {&gTileset_JohtoPilotGeneral, &gTileset_JohtoPilotCherrygroveCity, sJohtoPilotDoors_Cherrygrove},
    {&gTileset_JohtoPilotGeneral, &gTileset_JohtoPilotVioletCity, sJohtoPilotDoors_Violet},
    {&gTileset_JohtoPilotGeneral, &gTileset_JohtoPilotRoute32, sJohtoPilotDoors_Route32},
    {&gTileset_JohtoPilotSouth, &gTileset_JohtoPilotAzaleaTown, sJohtoPilotDoors_Azalea},
    {&gTileset_JohtoPilotGeneral, &gTileset_JohtoPilotGoldenrod, sJohtoPilotDoors_Goldenrod},
    {&gTileset_HoennPilotGeneral, &gTileset_HoennPilotRustboro, sHoennPilotDoors_Rustboro},
    {&gTileset_JohtoPilotNorthWest, &gTileset_JohtoPilotEcruteakCity, sJohtoPilotDoors_Ecruteak},
    {&gTileset_HoennPilotGeneral, &gTileset_HoennPilotMauville, sHoennPilotDoors_Mauville},
    {&gTileset_JohtoPilotGeneral, &gTileset_JohtoPilotOlivineCity, sJohtoPilotDoors_Olivine},
    {&gTileset_JohtoPilotNorthEast, &gTileset_JohtoPilotMahoganyTown, sJohtoPilotDoors_Mahogany},
    {&gTileset_HoennPilotGeneral, &gTileset_HoennPilotSlateport, sHoennPilotDoors_Slateport},
    {&gTileset_JohtoPilotNorthEast, &gTileset_JohtoPilotBlackthorn, sJohtoPilotDoors_Blackthorn},
    {&gTileset_HoennPilotGeneral, &gTileset_HoennPilotLavaridge, sHoennPilotDoors_Lavaridge},
    {&gTileset_JohtoPilotNorthEast, &gTileset_JohtoPilotCianwoodCity, sJohtoPilotDoors_Cianwood},
    {&gTileset_HoennPilotGeneral, &gTileset_HoennPilotFallarbor, sHoennPilotDoors_Fallarbor},
    {&gTileset_HoennPilotGeneral, &gTileset_HoennPilotFortree, sHoennPilotDoors_Fortree},
    {&gTileset_HoennPilotGeneral, &gTileset_HoennPilotLilycove, sHoennPilotDoors_Lilycove},
    {&gTileset_HoennPilotGeneral, &gTileset_HoennPilotDewford, sHoennPilotDoors_Dewford},
    {&gTileset_JohtoPilotGeneral, &gTileset_JohtoPilotViridianCity, sJohtoPilotDoors_Goldenrod},
    {&gTileset_JohtoPilotNorthEast, &gTileset_JohtoPilotViridianCity, sJohtoPilotDoors_Goldenrod},
    {&gTileset_HoennPilotGeneral, &gTileset_HoennPilotPacifidlog, sHoennPilotDoors_Pacifidlog},
    {&gTileset_HoennPilotGeneral, &gTileset_HoennPilotMossdeepCity, sHoennPilotDoors_MossdeepCity},
    {&gTileset_HoennPilotGeneral, &gTileset_HoennPilotSootopolis, sHoennPilotDoors_Sootopolis},
    {&gTileset_HoennPilotGeneral, &gTileset_HoennPilotEverGrande, sHoennPilotDoors_EverGrande},
    {NULL, NULL, NULL}
};
