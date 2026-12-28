Johto_EcruteakCity_House1_MapScripts::
	.byte 0

Johto_EcruteakCity_House1_Resident::
	lock
	faceplayer
	msgbox Johto_EcruteakCity_House1_Text_Tip, MSGBOX_DEFAULT
	release
	end

Johto_EcruteakCity_House1_Read::
	msgbox Johto_EcruteakCity_House1_Text_Note, MSGBOX_SIGN
	end

Johto_EcruteakCity_House1_Text_Tip::
	.string "I walked to OLIVINE by taking\nROUTE 38 west, then 39 south.$"

Johto_EcruteakCity_House1_Text_Note::
	.string "Travel log\nROUTE 42 leads to MAHOGANY.$"
