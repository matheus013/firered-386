Johto_Route39_Barn_MapScripts::
    .byte 0

Johto_Route39_Barn_Talk::
    lock
    faceplayer
    playmoncry SPECIES_MILTANK, CRY_MODE_NORMAL
    waitmoncry
    msgbox Johto_Route39_Barn_Text_Greeting, MSGBOX_DEFAULT
    release
    end

Johto_Route39_Barn_Text_Greeting::
    .string "Hear that? Our herd is awake!\nWe sell milk next door.$"
