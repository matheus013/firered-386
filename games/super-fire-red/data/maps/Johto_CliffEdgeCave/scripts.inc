Johto_CliffEdgeCave_MapScripts::
	.byte 0

CliffNorth::
	msgbox CliffNorth_Text, MSGBOX_SIGN
	end

CliffNorth_Text::
	.string "North ledge of ROUTE 47.\pThe ladder leads to two more\nexits. Look for the fork.$"

CliffFork::
	msgbox CliffFork_Text, MSGBOX_SIGN
	end

CliffFork_Text::
	.string "Middle ledge of ROUTE 47.\pLeft ladder: north ledge.\nRight ladder: south ledge.$"

CliffSouth::
	msgbox CliffSouth_Text, MSGBOX_NPC
	end

CliffSouth_Text::
	.string "This is the south exit.\pFrom here I hear three echoes.\nOne for each ledge on ROUTE 47!$"
