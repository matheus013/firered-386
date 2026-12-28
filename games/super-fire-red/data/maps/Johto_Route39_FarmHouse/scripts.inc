Johto_Route39_FarmHouse_MapScripts::
    .byte 0

Johto_Route39_FarmHouse_Talk::
    goto_if_questlog EventScript_ReleaseEnd
    lock
    faceplayer
    message Johto_Route39_FarmHouse_Text_Greeting
    waitmessage
    pokemart Johto_Route39_FarmHouse_Items
    msgbox Text_PleaseComeAgain
    release
    end

    .align 2
Johto_Route39_FarmHouse_Items::
    .2byte ITEM_MOOMOO_MILK
    .2byte ITEM_NONE

Johto_Route39_FarmHouse_Text_Greeting::
    .string "Fresh MOOMOO MILK!\nA bottle restores 100 HP.$"
