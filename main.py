#!/usr/bin/env python3
"""THE WORLD IN ONE DAY -- Saturday 5 December 2026.

Stdlib-only news-image generator. Writes one 1024x1024 newspaper page to
/output/entry.png. One font is embedded as base64 in this file and parsed from
memory; it is DejaVu Serif Regular subset to only the glyphs used on the page,
and bold text is the same glyphs stamped twice with a +1px shift (faux-bold).
The program reads no external file at all and writes only the output
PNG. Fully deterministic: no randomness, no clock, no network.
"""
import base64
import math
import os
import struct
import zlib

FONT_SERIF_B64 = (
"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"
"a/xEAxv85QO8a2v9LQM+AAABABkAAARqBCcAGwAAARMjNSEVIwkBMxUhNTMLATMVITUzCQEjNSEV"
"IwJU348BmY3+4wFMi/4Vh+foiv5sjQEl/r2DAdt/AokBM2tr/nf+N2pqAT7+wmpqAZQBvmtrAAAB"
"//r+OQR/BCcAHAAABTcBIzUhFSMJASM1IRUjAQ4BIyImJzUzHgEzMjYBukb+c3kB6aoBKwErnwGP"
"d/4ZMnpvL2MyXgY5PDdDw7EDzmtr/SUC22tr+1R8WxAPy0Q7PQABAFIAAAPsBCcADQAAMzUBIRUj"
"ESEVASE1MxFSApr98WoDZv1mAkJrVgNmuAEjVvyZwf7VAAABALD9/ANQB5IACwAAASM1EBMSEzMA"
"AwIRAXPDoLqmoP78Wn/9/OoDlwHiAjABA/3z/ob97vztAAEAsP38AXMHiQADAAATMxEjsMPDB4n2"
"cwAAAQCw/hQDUAeJAAsAAAEVEBMSEyMCAwIRNQFzf5PLoNCQoAeJ6vyl/lf+FP5lAUUB7gImAzLq"
"AAABALD9/ANQB5IACwAAATUQAwIBMxITEhEVAo1/Wv78oKa6oP386gMTAhIBeQIO/v390P4e/Gnq"
"AAECjf38A1AHiQAEAAABESMRMANQwweJ9nMJjQABALD+FANQB4kACwAAATMVEAMCAyMSExIRAo3D"
"oJDQoMuTfweJ6vzN/dv+Ev67AZsB7AGpA1sAAAEAAABUAgkAKwCYAAgAAQAAAAAAAAAAAAAAAAAI"
"AAQAAAAAAAAAUACeAKwAywDpAPwBCQEfAS0BXQF0AaUB4wIHAjoCeAKOAtUDFAM5A1wDbwODA6kD"
"4gQWBEIEZwSJBMEE6gUABSEFSgViBYwFrQXoBhMGUgaMBssG5gcSBzAHWAeJB64HyQfWCBIIRghz"
"CKcI1wkCCUQJbwmTCcIJ7goCCkYKcQqbCtELCAsvC2sLkQu6C9gMAgwyDGIMfQyZDKYMwgzeDOwN"
"CAAAAAEAAAACXri9uJrSXw889QAfCAAAAAAA4PrROQAAAADg+tE5+dj9OhDYCOAAAAAIAAIAAAAA"
"AAAEzQBmAosAAAUXAK4HmgBxAjMAyQMfAKIDHwCRAosASgK0AFoCiwDBArIAAAUXAIcFFwD6BRcA"
"iwUXAJwFFwA/BRcArgUXAIkFFwCsBRcAiQUXAIECsgDVArIASga0ANkGtADZBcf/9AXhAHEGHwBz"
"BmoAcQXXAHEFjQBxBmQAcwb6AHEDKQBxAzX/VAX6AHEFUABxCDEAZgcAAGQGjwBzBWIAcQaPAHMG"
"BgBxBXsArAVWABQGvgBgBcf/7Ag5AAoFsgAMBUj/6QWPAFwEAAAABMUAZgUfADsEewBmBR8AZgS8"
"AGYC9gBKBR8AZgUnAEoCjwBKAnv/OwTZADsCjwA7B5YASgUnAEoE0QBmBR8AOwUfAGYD0wBKBBsA"
"cwM3ADsFJwA3BIX/+gbZACEEgwAZBIX/+gQ3AFIEAACwALAAsACwAo0AsAAAAAEAAAdt/h0AABEd"
"+dj8cBDYAAEAAAAAAAAAAAAAAAAAAABPAAEEGgGQAAUAAAUzBZkAAAEeBTMFmQAAA9cAZgISAAAC"
"BgYDBQYFAgIEAAAAAQAAAAAAAAAAAAAAAFBmRWQAQAAgAHoGFP4UAZoHbQHjAAAAAQAAAAAAAAAA"
"AAIAAAADAAAAFAADAAEAAAAUAAQAWAAAABIAEAADAAIAIAAlACkAOwA+AFoAXwB6//8AAAAgACQA"
"JwAsAD0AQQBfAGH////h/97/3f/b/9r/2P/U/9MAAQAAAAAAAAAAAAAAAAAAAAAAAAAAAA0AogAD"
"AAEECQAAAL4AAAADAAEECQABABgAvgADAAEECQACAAgA1gADAAEECQADABgAvgADAAEECQAEABgA"
"vgADAAEECQAFABgA3gADAAEECQAGABYA9gADAAEECQAIACIBDAADAAEECQALADoBLgADAAEECQAN"
"EyYBaAADAAEECQAOAGgUjgADAAEECQAQABgAvgADAAEECQARAAgA1gBDAG8AcAB5AHIAaQBnAGgA"
"dAAgACgAYwApACAAMgAwADAAMwAgAGIAeQAgAEIAaQB0AHMAdAByAGUAYQBtACwAIABJAG4AYwAu"
"ACAAQQBsAGwAIABSAGkAZwBoAHQAcwAgAFIAZQBzAGUAcgB2AGUAZAAuAAoARABlAGoAYQBWAHUA"
"IABjAGgAYQBuAGcAZQBzACAAYQByAGUAIABpAG4AIABwAHUAYgBsAGkAYwAgAGQAbwBtAGEAaQBu"
"AAoARABlAGoAYQBWAHUAIABTAGUAcgBpAGYAQgBvAG8AawBWAGUAcgBzAGkAbwBuACAAMgAuADMA"
"NwBEAGUAagBhAFYAdQBTAGUAcgBpAGYARABlAGoAYQBWAHUAIABmAG8AbgB0AHMAIAB0AGUAYQBt"
"AGgAdAB0AHAAOgAvAC8AZABlAGoAYQB2AHUALgBzAG8AdQByAGMAZQBmAG8AcgBnAGUALgBuAGUA"
"dABGAG8AbgB0AHMAIABhAHIAZQAgACgAYwApACAAQgBpAHQAcwB0AHIAZQBhAG0AIAAoAHMAZQBl"
"ACAAYgBlAGwAbwB3ACkALgAgAEQAZQBqAGEAVgB1ACAAYwBoAGEAbgBnAGUAcwAgAGEAcgBlACAA"
"aQBuACAAcAB1AGIAbABpAGMAIABkAG8AbQBhAGkAbgAuAAoACgBCAGkAdABzAHQAcgBlAGEAbQAg"
"AFYAZQByAGEAIABGAG8AbgB0AHMAIABDAG8AcAB5AHIAaQBnAGgAdAAKAC0ALQAtAC0ALQAtAC0A"
"LQAtAC0ALQAtAC0ALQAtAC0ALQAtAC0ALQAtAC0ALQAtAC0ALQAtAC0ALQAtAAoACgBDAG8AcAB5"
"AHIAaQBnAGgAdAAgACgAYwApACAAMgAwADAAMwAgAGIAeQAgAEIAaQB0AHMAdAByAGUAYQBtACwA"
"IABJAG4AYwAuACAAQQBsAGwAIABSAGkAZwBoAHQAcwAgAFIAZQBzAGUAcgB2AGUAZAAuACAAQgBp"
"AHQAcwB0AHIAZQBhAG0AIABWAGUAcgBhACAAaQBzACAAYQAgAHQAcgBhAGQAZQBtAGEAcgBrACAA"
"bwBmACAAQgBpAHQAcwB0AHIAZQBhAG0ALAAgAEkAbgBjAC4ACgAKAFAAZQByAG0AaQBzAHMAaQBv"
"AG4AIABpAHMAIABoAGUAcgBlAGIAeQAgAGcAcgBhAG4AdABlAGQALAAgAGYAcgBlAGUAIABvAGYA"
"IABjAGgAYQByAGcAZQAsACAAdABvACAAYQBuAHkAIABwAGUAcgBzAG8AbgAgAG8AYgB0AGEAaQBu"
"AGkAbgBnACAAYQAgAGMAbwBwAHkAIABvAGYAIAB0AGgAZQAgAGYAbwBuAHQAcwAgAGEAYwBjAG8A"
"bQBwAGEAbgB5AGkAbgBnACAAdABoAGkAcwAgAGwAaQBjAGUAbgBzAGUAIAAoACIARgBvAG4AdABz"
"ACIAKQAgAGEAbgBkACAAYQBzAHMAbwBjAGkAYQB0AGUAZAAgAGQAbwBjAHUAbQBlAG4AdABhAHQA"
"aQBvAG4AIABmAGkAbABlAHMAIAAoAHQAaABlACAAIgBGAG8AbgB0ACAAUwBvAGYAdAB3AGEAcgBl"
"ACIAKQAsACAAdABvACAAcgBlAHAAcgBvAGQAdQBjAGUAIABhAG4AZAAgAGQAaQBzAHQAcgBpAGIA"
"dQB0AGUAIAB0AGgAZQAgAEYAbwBuAHQAIABTAG8AZgB0AHcAYQByAGUALAAgAGkAbgBjAGwAdQBk"
"AGkAbgBnACAAdwBpAHQAaABvAHUAdAAgAGwAaQBtAGkAdABhAHQAaQBvAG4AIAB0AGgAZQAgAHIA"
"aQBnAGgAdABzACAAdABvACAAdQBzAGUALAAgAGMAbwBwAHkALAAgAG0AZQByAGcAZQAsACAAcAB1"
"AGIAbABpAHMAaAAsACAAZABpAHMAdAByAGkAYgB1AHQAZQAsACAAYQBuAGQALwBvAHIAIABzAGUA"
"bABsACAAYwBvAHAAaQBlAHMAIABvAGYAIAB0AGgAZQAgAEYAbwBuAHQAIABTAG8AZgB0AHcAYQBy"
"AGUALAAgAGEAbgBkACAAdABvACAAcABlAHIAbQBpAHQAIABwAGUAcgBzAG8AbgBzACAAdABvACAA"
"dwBoAG8AbQAgAHQAaABlACAARgBvAG4AdAAgAFMAbwBmAHQAdwBhAHIAZQAgAGkAcwAgAGYAdQBy"
"AG4AaQBzAGgAZQBkACAAdABvACAAZABvACAAcwBvACwAIABzAHUAYgBqAGUAYwB0ACAAdABvACAA"
"dABoAGUAIABmAG8AbABsAG8AdwBpAG4AZwAgAGMAbwBuAGQAaQB0AGkAbwBuAHMAOgAKAAoAVABo"
"AGUAIABhAGIAbwB2AGUAIABjAG8AcAB5AHIAaQBnAGgAdAAgAGEAbgBkACAAdAByAGEAZABlAG0A"
"YQByAGsAIABuAG8AdABpAGMAZQBzACAAYQBuAGQAIAB0AGgAaQBzACAAcABlAHIAbQBpAHMAcwBp"
"AG8AbgAgAG4AbwB0AGkAYwBlACAAcwBoAGEAbABsACAAYgBlACAAaQBuAGMAbAB1AGQAZQBkACAA"
"aQBuACAAYQBsAGwAIABjAG8AcABpAGUAcwAgAG8AZgAgAG8AbgBlACAAbwByACAAbQBvAHIAZQAg"
"AG8AZgAgAHQAaABlACAARgBvAG4AdAAgAFMAbwBmAHQAdwBhAHIAZQAgAHQAeQBwAGUAZgBhAGMA"
"ZQBzAC4ACgAKAFQAaABlACAARgBvAG4AdAAgAFMAbwBmAHQAdwBhAHIAZQAgAG0AYQB5ACAAYgBl"
"ACAAbQBvAGQAaQBmAGkAZQBkACwAIABhAGwAdABlAHIAZQBkACwAIABvAHIAIABhAGQAZABlAGQA"
"IAB0AG8ALAAgAGEAbgBkACAAaQBuACAAcABhAHIAdABpAGMAdQBsAGEAcgAgAHQAaABlACAAZABl"
"AHMAaQBnAG4AcwAgAG8AZgAgAGcAbAB5AHAAaABzACAAbwByACAAYwBoAGEAcgBhAGMAdABlAHIA"
"cwAgAGkAbgAgAHQAaABlACAARgBvAG4AdABzACAAbQBhAHkAIABiAGUAIABtAG8AZABpAGYAaQBl"
"AGQAIABhAG4AZAAgAGEAZABkAGkAdABpAG8AbgBhAGwAIABnAGwAeQBwAGgAcwAgAG8AcgAgACAA"
"bwByACAAYwBoAGEAcgBhAGMAdABlAHIAcwAgAG0AYQB5ACAAYgBlACAAYQBkAGQAZQBkACAAdABv"
"ACAAdABoAGUAIABGAG8AbgB0AHMALAAgAG8AbgBsAHkAIABpAGYAIAB0AGgAZQAgAGYAbwBuAHQA"
"cwAgAGEAcgBlACAAcgBlAG4AYQBtAGUAZAAgAHQAbwAgAG4AYQBtAGUAcwAgAG4AbwB0ACAAYwBv"
"AG4AdABhAGkAbgBpAG4AZwAgAGUAaQB0AGgAZQByACAAdABoAGUAIAB3AG8AcgBkAHMAIAAiAEIA"
"aQB0AHMAdAByAGUAYQBtACIAIABvAHIAIAB0AGgAZQAgAHcAbwByAGQAIAAiAFYAZQByAGEAIgAu"
"AAoACgBUAGgAaQBzACAATABpAGMAZQBuAHMAZQAgAGIAZQBjAG8AbQBlAHMAIABuAHUAbABsACAA"
"YQBuAGQAIAB2AG8AaQBkACAAdABvACAAdABoAGUAIABlAHgAdABlAG4AdAAgAGEAcABwAGwAaQBj"
"AGEAYgBsAGUAIAB0AG8AIABGAG8AbgB0AHMAIABvAHIAIABGAG8AbgB0ACAAUwBvAGYAdAB3AGEA"
"cgBlACAAdABoAGEAdAAgAGgAYQBzACAAYgBlAGUAbgAgAG0AbwBkAGkAZgBpAGUAZAAgAGEAbgBk"
"ACAAaQBzACAAZABpAHMAdAByAGkAYgB1AHQAZQBkACAAdQBuAGQAZQByACAAdABoAGUAIAAiAEIA"
"aQB0AHMAdAByAGUAYQBtACAAVgBlAHIAYQAiACAAbgBhAG0AZQBzAC4ACgAKAFQAaABlACAARgBv"
"AG4AdAAgAFMAbwBmAHQAdwBhAHIAZQAgAG0AYQB5ACAAYgBlACAAcwBvAGwAZAAgAGEAcwAgAHAA"
"YQByAHQAIABvAGYAIABhACAAbABhAHIAZwBlAHIAIABzAG8AZgB0AHcAYQByAGUAIABwAGEAYwBr"
"AGEAZwBlACAAYgB1AHQAIABuAG8AIABjAG8AcAB5ACAAbwBmACAAbwBuAGUAIABvAHIAIABtAG8A"
"cgBlACAAbwBmACAAdABoAGUAIABGAG8AbgB0ACAAUwBvAGYAdAB3AGEAcgBlACAAdAB5AHAAZQBm"
"AGEAYwBlAHMAIABtAGEAeQAgAGIAZQAgAHMAbwBsAGQAIABiAHkAIABpAHQAcwBlAGwAZgAuAAoA"
"CgBUAEgARQAgAEYATwBOAFQAIABTAE8ARgBUAFcAQQBSAEUAIABJAFMAIABQAFIATwBWAEkARABF"
"AEQAIAAiAEEAUwAgAEkAUwAiACwAIABXAEkAVABIAE8AVQBUACAAVwBBAFIAUgBBAE4AVABZACAA"
"TwBGACAAQQBOAFkAIABLAEkATgBEACwAIABFAFgAUABSAEUAUwBTACAATwBSACAASQBNAFAATABJ"
"AEUARAAsACAASQBOAEMATABVAEQASQBOAEcAIABCAFUAVAAgAE4ATwBUACAATABJAE0ASQBUAEUA"
"RAAgAFQATwAgAEEATgBZACAAVwBBAFIAUgBBAE4AVABJAEUAUwAgAE8ARgAgAE0ARQBSAEMASABB"
"AE4AVABBAEIASQBMAEkAVABZACwAIABGAEkAVABOAEUAUwBTACAARgBPAFIAIABBACAAUABBAFIA"
"VABJAEMAVQBMAEEAUgAgAFAAVQBSAFAATwBTAEUAIABBAE4ARAAgAE4ATwBOAEkATgBGAFIASQBO"
"AEcARQBNAEUATgBUACAATwBGACAAQwBPAFAAWQBSAEkARwBIAFQALAAgAFAAQQBUAEUATgBUACwA"
"IABUAFIAQQBEAEUATQBBAFIASwAsACAATwBSACAATwBUAEgARQBSACAAUgBJAEcASABUAC4AIABJ"
"AE4AIABOAE8AIABFAFYARQBOAFQAIABTAEgAQQBMAEwAIABCAEkAVABTAFQAUgBFAEEATQAgAE8A"
"UgAgAFQASABFACAARwBOAE8ATQBFACAARgBPAFUATgBEAEEAVABJAE8ATgAgAEIARQAgAEwASQBB"
"AEIATABFACAARgBPAFIAIABBAE4AWQAgAEMATABBAEkATQAsACAARABBAE0AQQBHAEUAUwAgAE8A"
"UgAgAE8AVABIAEUAUgAgAEwASQBBAEIASQBMAEkAVABZACwAIABJAE4AQwBMAFUARABJAE4ARwAg"
"AEEATgBZACAARwBFAE4ARQBSAEEATAAsACAAUwBQAEUAQwBJAEEATAAsACAASQBOAEQASQBSAEUA"
"QwBUACwAIABJAE4AQwBJAEQARQBOAFQAQQBMACwAIABPAFIAIABDAE8ATgBTAEUAUQBVAEUATgBU"
"AEkAQQBMACAARABBAE0AQQBHAEUAUwAsACAAVwBIAEUAVABIAEUAUgAgAEkATgAgAEEATgAgAEEA"
"QwBUAEkATwBOACAATwBGACAAQwBPAE4AVABSAEEAQwBUACwAIABUAE8AUgBUACAATwBSACAATwBU"
"AEgARQBSAFcASQBTAEUALAAgAEEAUgBJAFMASQBOAEcAIABGAFIATwBNACwAIABPAFUAVAAgAE8A"
"RgAgAFQASABFACAAVQBTAEUAIABPAFIAIABJAE4AQQBCAEkATABJAFQAWQAgAFQATwAgAFUAUwBF"
"ACAAVABIAEUAIABGAE8ATgBUACAAUwBPAEYAVABXAEEAUgBFACAATwBSACAARgBSAE8ATQAgAE8A"
"VABIAEUAUgAgAEQARQBBAEwASQBOAEcAUwAgAEkATgAgAFQASABFACAARgBPAE4AVAAgAFMATwBG"
"AFQAVwBBAFIARQAuAAoACgBFAHgAYwBlAHAAdAAgAGEAcwAgAGMAbwBuAHQAYQBpAG4AZQBkACAA"
"aQBuACAAdABoAGkAcwAgAG4AbwB0AGkAYwBlACwAIAB0AGgAZQAgAG4AYQBtAGUAcwAgAG8AZgAg"
"AEcAbgBvAG0AZQAsACAAdABoAGUAIABHAG4AbwBtAGUAIABGAG8AdQBuAGQAYQB0AGkAbwBuACwA"
"IABhAG4AZAAgAEIAaQB0AHMAdAByAGUAYQBtACAASQBuAGMALgAsACAAcwBoAGEAbABsACAAbgBv"
"AHQAIABiAGUAIAB1AHMAZQBkACAAaQBuACAAYQBkAHYAZQByAHQAaQBzAGkAbgBnACAAbwByACAA"
"bwB0AGgAZQByAHcAaQBzAGUAIAB0AG8AIABwAHIAbwBtAG8AdABlACAAdABoAGUAIABzAGEAbABl"
"ACwAIAB1AHMAZQAgAG8AcgAgAG8AdABoAGUAcgAgAGQAZQBhAGwAaQBuAGcAcwAgAGkAbgAgAHQA"
"aABpAHMAIABGAG8AbgB0ACAAUwBvAGYAdAB3AGEAcgBlACAAdwBpAHQAaABvAHUAdAAgAHAAcgBp"
"AG8AcgAgAHcAcgBpAHQAdABlAG4AIABhAHUAdABoAG8AcgBpAHoAYQB0AGkAbwBuACAAZgByAG8A"
"bQAgAHQAaABlACAARwBuAG8AbQBlACAARgBvAHUAbgBkAGEAdABpAG8AbgAgAG8AcgAgAEIAaQB0"
"AHMAdAByAGUAYQBtACAASQBuAGMALgAsACAAcgBlAHMAcABlAGMAdABpAHYAZQBsAHkALgAgAEYA"
"bwByACAAZgB1AHIAdABoAGUAcgAgAGkAbgBmAG8AcgBtAGEAdABpAG8AbgAsACAAYwBvAG4AdABh"
"AGMAdAA6ACAAZgBvAG4AdABzACAAYQB0ACAAZwBuAG8AbQBlACAAZABvAHQAIABvAHIAZwAuACAA"
"CgBoAHQAdABwADoALwAvAGQAZQBqAGEAdgB1AC4AcwBvAHUAcgBjAGUAZgBvAHIAZwBlAC4AbgBl"
"AHQALwB3AGkAawBpAC8AaQBuAGQAZQB4AC4AcABoAHAALwBMAGkAYwBlAG4AcwBlAAMAAAAAAAD/"
"2ABaAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAAgAAv//AAMAAQAAAAwAAAAAAAAAAgABAAEATQAB"
"AAAAAQAAAAoAMAA+AARERkxUABpjeXJsABpncmVrABpsYXRuABoABAAAAAD//wABAAAAAWtlcm4A"
"CAAAAAEAAAABAAQAAgAAAAEACAACCLwABAAACPYJZAAeACUAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
"/7cAAP9r/5D/t/8fAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
"AAAAAAAAAAAAAAAAAAAAAAD/kAAA/5r/rQAA/60AAAAAAAAAAP/cAAAAAAAAAAAAAAAAAAAAAP/c"
"AAD/rf+kAAD/rQAAAAAAAAAmAAAAAAAAACYAJgAAACYAAAAAAAAAAAAAAAD/3AAAAAAAAAAAAAAA"
"AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAP+3AAD/twAAAAAAAAAAAAAAAAAAAAAAAAAA"
"AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/7cAJv+3AAAA"
"AAAAAAAAAAAAAAAAAAAA/9wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
"AAAAAAAAAAAAAAAmAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
"AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAP7B/6T+wf+3/04AAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
"/3UAAAAA/5AAAAAAAAAAAAAA/5AAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/7cAJv+3AAAAAAAAAAAA"
"AAAAAAAAAAAAAAAAAAAA/9wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
"AAD/iAAA/2H/rQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
"AAAAAAAAAAAAAAAAAAAAAAAAAAAA/2sAAAAA/63/yQAAAAD/yQAAAAD/twAA/7cAAP/JAAAAAAAA"
"/8kAAAAAAAAAAAAA/8kAAAAAAAAAAP/TAAAAAAAA/30AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD/"
"Wf+Q/w3/TgAA/30AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD/3AAAAAD/fQAA"
"/33/twAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
"AAAAAAAAAAAAAAAAAP+IAEv/iAAAAAAAAAAAAAAAAAAAAAAAAP/cAAD/3AAAAAAAAAAAAAAAAAAA"
"AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/mH/kP5h/7f/RAAAAAAAAAAAAAAAAP/cAAAA"
"AAAAAAD/pAAAAAD/pAAAAAAAAAAAAAD/rQAAAAD/yQAAAAAAAAAAAAAAAAAAAAD/mgBL/5oAAAAA"
"AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
"AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/9wAAP+3/9MAAP/BAC8AAAAAAAAAAAAAAAAAAAAA"
"AAAAAAAAAAAAAAAAAAAAAAAA/9wAAAAA/7cAS/+3AAAAAAAAAAAAAAAA/9wAAAAAAAAAAAAAAAAA"
"AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD+0/74/tP/t/+QAAAAAAAA"
"AAAAAAAmAAAAAAAAAAAAAP9h/2EAAP9hAAAAAAAAAAAAAP9hAAAAAP9rAAAAAAAA/7cAAAAAAAAA"
"AP9E/9z/RP+3/8EAAAAA/8kAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
"AAAAAAAAAAAAAAAAAAAAAAAA/pr/RP6a/zL/dQAAAAAAAP/cAAAAAAAAAAAAAAAAAAD/RAAAAAD/"
"RAAA/9wAAAAAAAD/RAAAAAAAAAAA/30AAAAAAAD/rQAAAAD+mv9r/pr/Tv+aAAAAAAAAAAAAAAAA"
"AAAAAAAAAAAAAP9OAAAAAP9ZAAD/3AAAAAAAAP91AAD/pAAAAAD/rQAAAAAAAP/TAAAAAAAA/7cA"
"AAAA/7f/3AAAAAD/3AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
"AAAAAAAAAAAAAAAA/vj/H/74/wP/Yf/cAAAAAAAAAAAAAAAAAAAAAAAAAAD/YQAAAAD/TgAA/9wA"
"AAAAAAD/TgAAAAAAAAAA/04AAAAAAAAAAAAAAAD/3AAA/9wAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
"AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAP+3/7f/twAAAAAA"
"AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
"AAAAAAAAAAD/3AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
"AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/9wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
"AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAP8fAAD/HwAAAAAAAAAAAAAA"
"AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
"/w0AAP8NAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
"AAAAAAAAAAAAAAAAAAAAAAD+8AAA/vAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
"AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgAJAAgACAAAABkAHwABACIAJAAIACYA"
"MgALADkAOQAYAD4APgAZAEIAQgAaAEUARQAbAEkATAAcAAEAGQA0AAEAAgADAAQABQAGAAcAAAAA"
"AAgACQAKAAAACwAMAA0ADgAPABAAEQASABMAFAAVABYAFwAAAAAAAAAAAAAAAAAYAAAAAAAAAAAA"
"GQAAAAAAAAAaAAAAAAAbAAAAAAAAABwAHAAZAB0AAQAHAEcAAQACAAMAAAAAAAAAAAAAAAAAAAAA"
"AAAAAAAAAAQABAAAAAAABQAAAAYAAAAAAAAABwAAAAAACAAAAAAAAAAAAAkAAAAAAAAACgALAAwA"
"DQAOAA8AEAAAAAAAEQAAABIAEwAUABUAEwAAABYAFwAAABgAGQAZABoAGwATABwAHQAeAB8AIAAh"
"ACIAIwAkAAAAAQAAAAoAOAA6AAVERkxUACBjeXJsACpncmVrACpsYXRuACptYXRoACoABAAAAAD/"
"/wAAAAAAAAAAAAAAAQAAAAoA4ADoAFAAPAwAB90AAAAAAoIAAAQnAAAF1QAAAAAAAAQnAAAAAAAA"
"AAAAAAAAAAAEJwAAAAAAAAFoAAAEJwAAAFUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
"AAAAAQ4AAAJ2AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABaAAABDgAAAFoAAABa"
"AAABDgAAAAAAAAAAAAABDgAAAFoAAABaAAABDgAAAFoAAABaAAAAWgAAAWMAAABaAAAAWgAAAjgA"
"APuPAAAAPAAAAAAAAAAAACgAEgAaAAIAAgAiAEoAcgCQAAEAAgAFAAYAAQACABcAMwAEAAAAAAAA"
"AAMAUAAAACgJdQAAAE8AKAAoCY0AAQBOACgAAAmWAAAABAAAAAAAAAADAFMAAAAoCXUAAABSACgA"
"KAmNAAEAUQAoAAAJlgAAAAQAAAAAAAAAAgAXAAAAKAUCAAAAFwAoAAAFAgABAAQAAAAAAAAAAgAz"
"AAAAKAQAAAAAMwAoAAAEAAABAAA="
)

W, H = 1024, 1024
OUT = "/output/entry.png"

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 232)
INK = (20, 20, 20)
INK_SOFT = (58, 58, 54)
GREY = (107, 107, 102)
RULE = (180, 172, 152)
RED = (176, 30, 36)
NAVY = (27, 58, 92)
GOLD = (201, 162, 39)
WHITE = (255, 255, 255)
CARD_BG = (255, 255, 255)
CARD_LINE = (196, 188, 168)
SKY = (214, 232, 240)
SKY_DUSK = (238, 214, 178)
SEA = (168, 205, 224)
LAND = (216, 208, 178)
LAND2 = (196, 206, 170)


def rgb(c):
    return bytes(c)


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(bytes(bg) * (w * h))

    def set_px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i] = c[0]
            self.buf[i + 1] = c[1]
            self.buf[i + 2] = c[2]

    def fill_rect(self, x, y, w, h, c):
        x = int(x)
        y = int(y)
        w = int(w)
        h = int(h)
        if w <= 0 or h <= 0:
            return
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def hline(self, x, y, w, c):
        self.fill_rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.fill_rect(x, y, 1, h, c)

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def fill_circle(self, cx, cy, r, c):
        cx = int(cx)
        cy = int(cy)
        r = int(r)
        if r <= 0:
            return
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(r * r - dy * dy))
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def fill_ellipse(self, cx, cy, rx, ry, c):
        cx = int(cx)
        cy = int(cy)
        rx = int(rx)
        ry = int(ry)
        if rx <= 0 or ry <= 0:
            return
        for dy in range(-ry, ry + 1):
            t = 1.0 - (dy * dy) / float(ry * ry)
            dx = int(rx * math.sqrt(max(0.0, t)))
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def fill_poly(self, pts, c):
        if len(pts) < 3:
            return
        pts = [(int(px), int(py)) for px, py in pts]
        ymin = max(0, min(p[1] for p in pts))
        ymax = min(self.h - 1, max(p[1] for p in pts))
        n = len(pts)
        for y in range(ymin, ymax + 1):
            xs = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                if (y1 <= y < y2) or (y2 <= y < y1):
                    x = x1 + (y - y1) * (x2 - x1) / float(y2 - y1)
                    xs.append(x)
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k]))
                xb = int(math.floor(xs[k + 1]))
                if xb >= xa:
                    self.fill_rect(xa, y, xb - xa + 1, 1, c)

    def line(self, x1, y1, x2, y2, c, width=1):
        x1 = int(x1)
        y1 = int(y1)
        x2 = int(x2)
        y2 = int(y2)
        if width <= 1:
            dx = abs(x2 - x1)
            dy = -abs(y2 - y1)
            sx = 1 if x1 < x2 else -1
            sy = 1 if y1 < y2 else -1
            err = dx + dy
            while True:
                self.set_px(x1, y1, c)
                if x1 == x2 and y1 == y2:
                    break
                e2 = 2 * err
                if e2 >= dy:
                    err += dy
                    x1 += sx
                if e2 <= dx:
                    err += dx
                    y1 += sy
            return
        length = math.hypot(x2 - x1, y2 - y1)
        if length == 0:
            self.fill_circle(x1, y1, width // 2, c)
            return
        nx = -(y2 - y1) / length * width / 2.0
        ny = (x2 - x1) / length * width / 2.0
        self.fill_poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
                        (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], c)

    def rounded_rect(self, x, y, w, h, r, c):
        x = int(x)
        y = int(y)
        w = int(w)
        h = int(h)
        r = int(min(r, w // 2, h // 2))
        self.fill_rect(x + r, y, w - 2 * r, h, c)
        self.fill_rect(x, y + r, w, h - 2 * r, c)
        for cx, cy in ((x + r, y + r), (x + w - r - 1, y + r),
                       (x + r, y + h - r - 1), (x + w - r - 1, y + h - r - 1)):
            self.fill_circle(cx, cy, r, c)


def write_png(path, cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.buf[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)

# ---------------------------------------------------------------- TTF font
class Font:
    def __init__(self, data):
        self.data = data
        n = struct.unpack(">H", data[4:6])[0]
        self.tables = {}
        for i in range(n):
            off = 12 + i * 16
            tag = data[off:off + 4].decode("latin1")
            toff, tlen = struct.unpack(">II", data[off + 8:off + 16])
            self.tables[tag] = (toff, tlen)
        head = self.tables["head"][0]
        self.upem = struct.unpack(">H", data[head + 18:head + 20])[0]
        self.loc_fmt = struct.unpack(">h", data[head + 50:head + 52])[0]
        maxp = self.tables["maxp"][0]
        self.num_glyphs = struct.unpack(">H", data[maxp + 4:maxp + 6])[0]
        hhea = self.tables["hhea"][0]
        self.ascent = struct.unpack(">h", data[hhea + 4:hhea + 6])[0]
        self.descent = struct.unpack(">h", data[hhea + 6:hhea + 8])[0]
        self.line_gap = struct.unpack(">h", data[hhea + 8:hhea + 10])[0]
        self.num_hmetrics = struct.unpack(">H", data[hhea + 34:hhea + 36])[0]
        self._cmap4 = None
        self._cmap12 = None
        self._parse_cmap()
        self.cache = {}

    def _parse_cmap(self):
        off = self.tables["cmap"][0]
        d = self.data
        count = struct.unpack(">H", d[off + 2:off + 4])[0]
        for i in range(count):
            sub = struct.unpack(">I", d[off + 4 + i * 8 + 4:off + 4 + i * 8 + 8])[0]
            fmt = struct.unpack(">H", d[off + sub:off + sub + 2])[0]
            if fmt == 4 and self._cmap4 is None:
                seg_count = struct.unpack(">H", d[off + sub + 6:off + sub + 8])[0] // 2
                end_off = off + sub + 14
                start_off = end_off + 2 * seg_count + 2
                delta_off = start_off + 2 * seg_count
                range_off = delta_off + 2 * seg_count
                self._cmap4 = (seg_count, end_off, start_off, delta_off, range_off)
            elif fmt == 12 and self._cmap12 is None:
                ng = struct.unpack(">I", d[off + sub + 12:off + sub + 16])[0]
                groups = []
                for j in range(ng):
                    s, e, g = struct.unpack(">III", d[off + sub + 16 + j * 12:off + sub + 28 + j * 12])
                    groups.append((s, e, g))
                self._cmap12 = groups

    def glyph_index(self, cp):
        d = self.data
        if self._cmap12 is not None:
            for s, e, g in self._cmap12:
                if s <= cp <= e:
                    return g + (cp - s)
        if self._cmap4 is not None:
            seg_count, end_off, start_off, delta_off, range_off = self._cmap4
            for i in range(seg_count):
                end = struct.unpack(">H", d[end_off + 2 * i:end_off + 2 * i + 2])[0]
                if cp > end:
                    continue
                start = struct.unpack(">H", d[start_off + 2 * i:start_off + 2 * i + 2])[0]
                if cp < start:
                    return 0
                delta = struct.unpack(">h", d[delta_off + 2 * i:delta_off + 2 * i + 2])[0]
                ro = struct.unpack(">H", d[range_off + 2 * i:range_off + 2 * i + 2])[0]
                if ro == 0:
                    return (cp + delta) & 0xFFFF
                addr = range_off + 2 * i + ro + 2 * (cp - start)
                gid = struct.unpack(">H", d[addr:addr + 2])[0]
                if gid:
                    gid = (gid + delta) & 0xFFFF
                return gid
        return 0

    def advance(self, gid):
        off = self.tables["hmtx"][0]
        if gid < self.num_hmetrics:
            return struct.unpack(">H", self.data[off + 4 * gid:off + 4 * gid + 2])[0]
        return struct.unpack(">H", self.data[off + 4 * (self.num_hmetrics - 1):off + 4 * (self.num_hmetrics - 1) + 2])[0]

    def text_width(self, text, size):
        total = 0
        for ch in text:
            total += self.advance(self.glyph_index(ord(ch)))
        return total * size / float(self.upem)

    def _glyph_range(self, gid):
        off, _ = self.tables["loca"]
        if self.loc_fmt == 1:
            o1 = struct.unpack(">I", self.data[off + 4 * gid:off + 4 * gid + 4])[0]
            o2 = struct.unpack(">I", self.data[off + 4 * gid + 4:off + 4 * gid + 8])[0]
        else:
            o1 = struct.unpack(">H", self.data[off + 2 * gid:off + 2 * gid + 2])[0] * 2
            o2 = struct.unpack(">H", self.data[off + 2 * gid + 2:off + 2 * gid + 4])[0] * 2
        return o1, o2

    def outline(self, gid, depth=0):
        glyf = self.tables["glyf"][0]
        o1, o2 = self._glyph_range(gid)
        if o2 <= o1 or depth > 4:
            return []
        d = self.data
        o = glyf + o1
        n_contours = struct.unpack(">h", d[o:o + 2])[0]
        if n_contours >= 0:
            return self._simple(d, o, n_contours)
        contours = []
        p = o + 10
        while True:
            flags, cgid = struct.unpack(">HH", d[p:p + 4])
            p += 4
            if flags & 0x0001:
                a1, a2 = struct.unpack(">hh", d[p:p + 4])
                p += 4
            else:
                a1 = d[p]
                a2 = d[p + 1]
                p += 2
            dx, dy = (a1, a2) if (flags & 0x0002) else (0, 0)
            sx = sy = 1.0
            x01 = x10 = 0.0
            if flags & 0x0008:
                s = struct.unpack(">h", d[p:p + 2])[0] / 16384.0
                p += 2
                sx = sy = s
            elif flags & 0x0040:
                sx = struct.unpack(">h", d[p:p + 2])[0] / 16384.0
                sy = struct.unpack(">h", d[p + 2:p + 4])[0] / 16384.0
                p += 4
            elif flags & 0x0080:
                sx = struct.unpack(">h", d[p:p + 2])[0] / 16384.0
                x01 = struct.unpack(">h", d[p + 2:p + 4])[0] / 16384.0
                x10 = struct.unpack(">h", d[p + 4:p + 6])[0] / 16384.0
                sy = struct.unpack(">h", d[p + 6:p + 8])[0] / 16384.0
                p += 8
            sub = self.outline(cgid, depth + 1)
            for contour in sub:
                nc = []
                for (x, y, on) in contour:
                    nc.append((x * sx + y * x10 + dx, x * x01 + y * sy + dy, on))
                contours.append(nc)
            if not (flags & 0x0020):
                break
        return contours

    def _simple(self, d, o, n_contours):
        end_pts = [struct.unpack(">H", d[o + 10 + 2 * i:o + 12 + 2 * i])[0]
                   for i in range(n_contours)]
        n_points = (end_pts[-1] + 1) if end_pts else 0
        instr_len = struct.unpack(">H", d[o + 10 + 2 * n_contours:o + 12 + 2 * n_contours])[0]
        p = o + 10 + 2 * n_contours + 2 + instr_len
        flags = []
        while len(flags) < n_points:
            f = d[p]
            p += 1
            flags.append(f)
            if f & 0x08:
                rep = d[p]
                p += 1
                flags.extend([f] * rep)
        xs = []
        x = 0
        for f in flags:
            if f & 0x02:
                dx = d[p]
                p += 1
                if not (f & 0x10):
                    dx = -dx
            elif f & 0x10:
                dx = 0
            else:
                dx = struct.unpack(">h", d[p:p + 2])[0]
                p += 2
            x += dx
            xs.append(x)
        ys = []
        y = 0
        for f in flags:
            if f & 0x04:
                dy = d[p]
                p += 1
                if not (f & 0x20):
                    dy = -dy
            elif f & 0x20:
                dy = 0
            else:
                dy = struct.unpack(">h", d[p:p + 2])[0]
                p += 2
            y += dy
            ys.append(y)
        contours = []
        start = 0
        for end in end_pts:
            contours.append([(xs[i], ys[i], bool(flags[i] & 0x01))
                             for i in range(start, end + 1)])
            start = end + 1
        return contours


def _expand_contour(contour):
    n = len(contour)
    if n < 2:
        return []
    exp = []
    for i in range(n):
        x, y, on = contour[i]
        if on:
            exp.append((x, y, True))
        else:
            if exp and not exp[-1][2]:
                px, py, _ = exp[-1]
                exp.append(((px + x) / 2.0, (py + y) / 2.0, True))
            exp.append((x, y, False))
    # wrap-around: first and last both off-curve -> midpoint between them
    if len(exp) >= 2 and not exp[0][2] and not exp[-1][2]:
        mx = (exp[-1][0] + exp[0][0]) / 2.0
        my = (exp[-1][1] + exp[0][1]) / 2.0
        exp.insert(0, (mx, my, True))
    start = None
    for i, p in enumerate(exp):
        if p[2]:
            start = i
            break
    if start is None:
        return []
    exp = exp[start:] + exp[:start]
    segs = []
    cur = exp[0][:2]
    m = len(exp)
    i = 1
    while i < m:
        x, y, on = exp[i]
        if on:
            segs.append(("line", cur[0], cur[1], x, y))
            cur = (x, y)
            i += 1
        else:
            nx, ny, _ = exp[(i + 1) % m]
            segs.append(("quad", cur[0], cur[1], x, y, nx, ny))
            cur = (nx, ny)
            i += 2
    # close the contour: last point back to the first point
    if cur != exp[0][:2]:
        segs.append(("line", cur[0], cur[1], exp[0][0], exp[0][1]))
    return segs


def _flatten(segs, scale, ss, left, top):
    """Flatten outline segments to line segments in supersampled pixels."""
    out = []
    for s in segs:
        if s[0] == "line":
            _, x1, y1, x2, y2 = s
            out.append(((x1 * scale - left) * ss, (-y1 * scale - top) * ss,
                        (x2 * scale - left) * ss, (-y2 * scale - top) * ss))
        else:
            _, x1, y1, cx, cy, x2, y2 = s
            px1 = (x1 * scale - left) * ss
            py1 = (-y1 * scale - top) * ss
            pcx = (cx * scale - left) * ss
            pcy = (-cy * scale - top) * ss
            px2 = (x2 * scale - left) * ss
            py2 = (-y2 * scale - top) * ss
            chord = math.hypot(px2 - px1, py2 - py1) + math.hypot(pcx - px1, pcy - py1)
            steps = max(4, min(32, int(chord / 5.0) + 2))
            ox, oy = px1, py1
            for k in range(1, steps + 1):
                t = k / float(steps)
                mt = 1.0 - t
                x = mt * mt * px1 + 2 * mt * t * pcx + t * t * px2
                y = mt * mt * py1 + 2 * mt * t * pcy + t * t * py2
                out.append((ox, oy, x, y))
                ox, oy = x, y
    return out


def _render_glyph(font, gid, size):
    """Return (alpha_bytes, w, h, left, top, advance_px) or None."""
    key = (gid, size)
    if key in font.cache:
        return font.cache[key]
    contours = font.outline(gid)
    scale = size / float(font.upem)
    adv = font.advance(gid) * scale
    if not contours:
        res = (None, 0, 0, 0, 0, adv)
        font.cache[key] = res
        return res
    xs = [p[0] for c in contours for p in c]
    ys = [p[1] for c in contours for p in c]
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    left = int(math.floor(xmin * scale))
    top = int(math.floor(-ymax * scale))
    right = int(math.ceil(xmax * scale))
    bottom = int(math.ceil(-ymin * scale))
    w = max(1, right - left)
    h = max(1, bottom - top)
    ss = 3
    segs = []
    for contour in contours:
        segs.extend(_flatten(_expand_contour(contour), scale, ss, left, top))
    sw, sh = w * ss, h * ss
    grid = bytearray(sw * sh)
    for row in range(sh):
        cy = row + 0.5
        xs_int = []
        for (x1, y1, x2, y2) in segs:
            if (y1 <= cy < y2) or (y2 <= cy < y1):
                xs_int.append(x1 + (cy - y1) * (x2 - x1) / (y2 - y1))
        xs_int.sort()
        for k in range(0, len(xs_int) - 1, 2):
            xa = max(0, int(math.ceil(xs_int[k] - 0.5)))
            xb = min(sw, int(math.floor(xs_int[k + 1] - 0.5)) + 1)
            base = row * sw
            for xx in range(xa, xb):
                grid[base + xx] = 1
    alpha = bytearray(w * h)
    for yy in range(h):
        for xx in range(w):
            s = 0
            for dy in range(ss):
                base = (yy * ss + dy) * sw + xx * ss
                for dx in range(ss):
                    s += grid[base + dx]
            alpha[yy * w + xx] = int(s * 255 / (ss * ss))
    res = (bytes(alpha), w, h, left, top, adv)
    font.cache[key] = res
    return res


def draw_text(cv, font, size, x, y_top, text, color, align="left", max_w=None):
    """Draw text; y_top is the top of the ascender box. Returns width used."""
    if not text:
        return 0
    tw = font.text_width(text, size)
    if align == "center":
        x = x - tw / 2.0
    elif align == "right":
        x = x - tw
    if max_w is not None:
        x = int(x)
    scale = size / float(font.upem)
    baseline = int(round(y_top + font.ascent * scale))
    pen = float(x)
    r, g, b = color
    bold = getattr(font, "bold", False)

    def _blit(alpha, w, h, bx, by):
        for yy in range(h):
            cy = by + yy
            if cy < 0 or cy >= cv.h:
                continue
            row = yy * w
            for xx in range(w):
                a = alpha[row + xx]
                if a == 0:
                    continue
                cx = bx + xx
                if cx < 0 or cx >= cv.w:
                    continue
                i = (cy * cv.w + cx) * 3
                if a == 255:
                    cv.buf[i] = r
                    cv.buf[i + 1] = g
                    cv.buf[i + 2] = b
                else:
                    cv.buf[i] = (r * a + cv.buf[i] * (255 - a)) // 255
                    cv.buf[i + 1] = (g * a + cv.buf[i + 1] * (255 - a)) // 255
                    cv.buf[i + 2] = (b * a + cv.buf[i + 2] * (255 - a)) // 255

    for ch in text:
        gid = font.glyph_index(ord(ch))
        alpha, w, h, left, top, adv = _render_glyph(font, gid, size)
        if alpha is not None:
            bx = int(round(pen)) + left
            by = baseline + top
            _blit(alpha, w, h, bx, by)
            if bold:
                # Faux-bold: second stamp shifted +1px thickens every stem.
                _blit(alpha, w, h, bx + 1, by)
        pen += adv
    return tw


def wrap_text(font, size, text, max_w):
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if font.text_width(trial, size) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_block(cv, font, size, x, y, text, color, max_w, lh, align="left"):
    lines = wrap_text(font, size, text, max_w)
    for i, ln in enumerate(lines):
        draw_text(cv, font, size, x, y + i * lh, ln, color, align=align)
    return len(lines) * lh

# ---------------------------------------------------------------- scene helpers
def sky_band(cv, x, y, w, h, top, mid, bot):
    cv.fill_rect(x, y, w, h // 3 + 1, top)
    cv.fill_rect(x, y + h // 3, w, h // 3 + 1, mid)
    cv.fill_rect(x, y + 2 * h // 3, w, h - 2 * h // 3, bot)


def draw_sun(cv, cx, cy, r, c=(240, 186, 60)):
    cv.fill_circle(cx, cy, r, c)
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        x1 = cx + int((r + 2) * math.cos(a))
        y1 = cy + int((r + 2) * math.sin(a))
        x2 = cx + int((r + 6) * math.cos(a))
        y2 = cy + int((r + 6) * math.sin(a))
        cv.line(x1, y1, x2, y2, c, 1)


def draw_cloud(cv, cx, cy, s, c=(255, 255, 255)):
    cv.fill_ellipse(cx, cy, int(7 * s), int(4 * s), c)
    cv.fill_circle(cx - int(5 * s), cy + 1, int(3 * s), c)
    cv.fill_circle(cx + int(5 * s), cy + 1, int(3 * s), c)
    cv.fill_circle(cx, cy - int(2 * s), int(4 * s), c)


def draw_person(cv, x, y, s, shirt, pants, skin=(214, 178, 140)):
    # y = feet baseline; s = scale
    cv.fill_circle(x, int(y - 11 * s), max(2, int(3 * s)), skin)
    cv.fill_poly([(x - int(3 * s), int(y - 8 * s)), (x + int(3 * s), int(y - 8 * s)),
                  (x + int(2 * s), int(y - 2 * s)), (x - int(2 * s), int(y - 2 * s))], shirt)
    cv.line(x - 1, int(y - 2 * s), x - 2, int(y), pants, 2)
    cv.line(x + 1, int(y - 2 * s), x + 2, int(y), pants, 2)


def draw_building(cv, x, y, w, h, c, win=(255, 244, 200)):
    cv.fill_rect(x, y, w, h, c)
    for wy in range(y + 3, y + h - 3, 7):
        for wx in range(x + 3, x + w - 3, 9):
            cv.fill_rect(wx, wy, 4, 4, win)


def draw_flag_us(cv, x, y, w, h):
    # pole + US flag (stripes + canton)
    cv.vline(x, y, h + 14, (60, 60, 60))
    for i in range(7):
        col = (176, 30, 36) if i % 2 == 0 else (255, 255, 255)
        cv.fill_rect(x + 1, y + i * max(1, h // 7), w, max(1, h // 7), col)
    cv.fill_rect(x + 1, y, w // 2, h // 2 + 1, NAVY)
    for dy in range(1, h // 2, 3):
        for dx in range(3, w // 2 - 1, 4):
            cv.set_px(x + dx, y + dy, WHITE)


def draw_flag_stripes(cv, x, y, w, h, colors):
    cv.vline(x, y, h + 12, (60, 60, 60))
    n = len(colors)
    for i, col in enumerate(colors):
        cv.fill_rect(x + 1, y + i * h // n, w, h // n + 1, col)


def draw_tree(cv, x, y, s, leaf=(46, 110, 62)):
    cv.fill_rect(x - 1, int(y - 5 * s), 3, int(5 * s), (110, 82, 52))
    cv.fill_circle(x, int(y - 8 * s), int(5 * s), leaf)
    cv.fill_circle(x - int(3 * s), int(y - 6 * s), int(3 * s), leaf)
    cv.fill_circle(x + int(3 * s), int(y - 6 * s), int(3 * s), leaf)


def draw_wave_band(cv, x, y, w, h, c):
    pts = [(x, y + h)]
    for i in range(0, w + 1, 8):
        pts.append((x + i, y + int(h * 0.45 * (1 + math.sin(i / 9.0)) / 2) + 1))
    pts.append((x + w, y + h))
    cv.fill_poly(pts, c)


def draw_tent(cv, x, y, w, h, c):
    cv.fill_poly([(x, y + h), (x + w // 2, y), (x + w, y + h)], c)
    cv.fill_poly([(x + w // 2 - 3, y + h), (x + w // 2, y + h // 2),
                  (x + w // 2 + 3, y + h)], (40, 40, 40))
    cv.line(x + w // 2, y, x + w // 2, y - 4, (90, 70, 40), 1)


def draw_explosion(cv, cx, cy, r):
    pts = []
    for i in range(16):
        ang = math.pi * i / 8.0
        rr = r if i % 2 == 0 else int(r * 0.45)
        pts.append((cx + int(rr * math.cos(ang)), cy + int(rr * math.sin(ang))))
    cv.fill_poly(pts, (240, 130, 30))
    cv.fill_circle(cx, cy, max(2, r // 2), (250, 200, 60))
    cv.fill_circle(cx - r, cy - r // 2, r // 3, (120, 120, 120))
    cv.fill_circle(cx + r, cy - r // 2, r // 4, (150, 150, 150))


def draw_jet(cv, x, y, s, c=(70, 80, 95)):
    cv.fill_poly([(x, y), (x + int(26 * s), y - int(2 * s)),
                  (x + int(30 * s), y), (x + int(26 * s), y + int(2 * s))], c)
    cv.fill_poly([(x + int(8 * s), y), (x + int(14 * s), y - int(9 * s)),
                  (x + int(18 * s), y - int(9 * s)), (x + int(16 * s), y)], c)
    cv.fill_poly([(x + int(8 * s), y), (x + int(14 * s), y + int(9 * s)),
                  (x + int(18 * s), y + int(9 * s)), (x + int(16 * s), y)], c)
    cv.fill_poly([(x + int(24 * s), y - int(2 * s)), (x + int(27 * s), y - int(8 * s)),
                  (x + int(29 * s), y - int(8 * s)), (x + int(28 * s), y)], c)
    cv.fill_circle(x + int(22 * s), y - 1, 2, (180, 220, 240))
    cv.line(x - int(6 * s), y, x - int(14 * s), y, (220, 220, 220), 1)
    cv.line(x - int(6 * s), y + 1, x - int(12 * s), y + 2, (220, 220, 220), 1)


def draw_boat(cv, x, y, w, c=(120, 60, 30)):
    cv.fill_poly([(x, y), (x + w, y), (x + w - 4, y + 7), (x + 4, y + 7)], c)
    cv.fill_rect(x + w // 3, y - 7, w // 3, 7, (230, 230, 230))
    cv.vline(x + w // 2, y - 16, 10, (60, 60, 60))
    cv.fill_poly([(x + w // 2, y - 16), (x + w // 2 + 9, y - 13), (x + w // 2, y - 10)], RED)


def draw_silicon_chip(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (30, 34, 44))
    cv.fill_rect(x + 4, y + 4, w - 8, h - 8, (52, 96, 140))
    for i in range(4):
        cv.fill_rect(x + 5 + i * 7, y + 8, 4, h - 16, (200, 220, 240))
    for i in range(3):
        cv.fill_rect(x - 3, y + 4 + i * 6, 3, 2, (180, 180, 180))
        cv.fill_rect(x + w, y + 4 + i * 6, 3, 2, (180, 180, 180))


def draw_arrow_down(cv, x, y, w, h, c=RED):
    cv.line(x + w // 2, y, x + w // 2, y + h - 6, c, 3)
    cv.fill_poly([(x + w // 2 - 6, y + h - 8), (x + w // 2 + 6, y + h - 8),
                  (x + w // 2, y + h)], c)


def draw_arrow_up(cv, x, y, w, h, c=(34, 139, 60)):
    cv.line(x + w // 2, y + 6, x + w // 2, y + h, c, 3)
    cv.fill_poly([(x + w // 2 - 6, y + 8), (x + w // 2 + 6, y + 8),
                  (x + w // 2, y)], c)


def draw_globe(cv, cx, cy, r):
    cv.fill_circle(cx, cy, r, (120, 180, 220))
    cv.fill_ellipse(cx - r // 3, cy - r // 4, r // 3, r // 5, (90, 160, 90))
    cv.fill_ellipse(cx + r // 3, cy + r // 4, r // 4, r // 5, (90, 160, 90))
    cv.fill_ellipse(cx, cy + r // 2, r // 3, r // 6, (120, 170, 100))
    for k in (-1, 0, 1):
        cv.line(cx - r + 2, cy + k * r // 2, cx + r - 2, cy + k * r // 2, (255, 255, 255), 1)


def draw_wheat(cv, x, y, h, c=(201, 162, 39)):
    cv.line(x, y, x, y - h, (150, 120, 50), 2)
    for i in range(5):
        yy = y - h + 3 + i * max(2, (h - 6) // 5)
        cv.fill_ellipse(x - 3, yy, 3, 2, c)
        cv.fill_ellipse(x + 3, yy, 3, 2, c)
    cv.fill_ellipse(x, y - h - 1, 3, 4, c)


def draw_aid_box(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (196, 150, 90))
    cv.fill_rect(x, y, w, 3, (150, 110, 60))
    cv.fill_rect(x + w // 2 - 2, y + 4, 4, h - 8, WHITE)
    cv.fill_rect(x + 4, y + h // 2 - 2, w - 8, 4, WHITE)


def draw_mine_entrance(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (70, 60, 50))
    cv.fill_ellipse(x + w // 2, y + h // 2, w // 2 - 2, h // 2 - 1, (12, 10, 8))
    cv.fill_rect(x - 3, y - 3, w + 6, 3, (90, 78, 60))
    cv.fill_circle(x + w // 2, y + 3, 2, (250, 220, 80))


def draw_helmet(cv, x, y, r, c=(250, 200, 40)):
    cv.fill_circle(x, y, r, c)
    cv.fill_rect(x - r - 2, y, 2 * r + 4, 2, c)


# ---------------------------------------------------------------- card scenes
# Every scene fills >=70% of the band width with >=3 linked elements.
def scene_kim(cv, x, y, w, h):
    sky_band(cv, x, y, w, h, (250, 214, 150), (238, 200, 140), (214, 178, 120))
    draw_sun(cv, x + w - 18, y + 9, 6)
    cv.fill_poly([(x, y + h), (x + w // 3, y + 4), (x + 2 * w // 3, y + h)], (140, 120, 90))
    cv.fill_poly([(x + w // 2, y + h), (x + 5 * w // 6, y + 8), (x + w, y + h)], (120, 102, 78))
    # Great Wall: stepped band + towers
    cv.fill_rect(x + 6, y + h - 12, w - 12, 6, (150, 120, 80))
    for tx in (x + 30, x + w // 2, x + w - 50):
        cv.fill_rect(tx, y + h - 20, 14, 14, (140, 110, 70))
        cv.fill_rect(tx - 2, y + h - 22, 18, 3, (120, 95, 60))
    # armoured train
    cv.fill_rect(x + w // 4, y + h - 22, 90, 9, (60, 90, 60))
    cv.fill_rect(x + w // 4 + 92, y + h - 22, 26, 9, (50, 80, 50))
    for wx in range(x + w // 4 + 4, x + w // 4 + 112, 10):
        cv.fill_rect(wx, y + h - 20, 6, 4, (220, 235, 240))
    # Chinese flag
    cv.fill_rect(x + 8, y + 4, 22, 13, (222, 40, 30))
    cv.fill_circle(x + 13, y + 8, 2, (250, 220, 60))
    cv.fill_circle(x + 19, y + 7, 1, (250, 220, 60))


def scene_gaza(cv, x, y, w, h):
    sky_band(cv, x, y, w, h, (150, 170, 190), (170, 185, 200), (190, 200, 210))
    draw_cloud(cv, x + 30, y + 7, 1.0, (240, 240, 240))
    draw_cloud(cv, x + w - 60, y + 5, 0.8, (235, 235, 235))
    for rx in range(x + 10, x + w - 6, 14):
        cv.line(rx, y + 2, rx - 3, y + 9, (120, 150, 180), 1)
    draw_tent(cv, x + 8, y + h - 16, 34, 15, (220, 205, 170))
    draw_tent(cv, x + 52, y + h - 18, 40, 17, (200, 180, 140))
    draw_tent(cv, x + 104, y + h - 15, 30, 14, (225, 210, 175))
    cv.fill_ellipse(x + w - 70, y + h - 6, 46, 5, (120, 165, 200))
    cv.fill_ellipse(x + w - 40, y + h - 4, 26, 4, (140, 180, 210))
    draw_person(cv, x + w - 16, y + h - 2, 1.0, (90, 90, 110), (50, 50, 60))
    draw_person(cv, x + 150, y + h - 2, 0.9, (140, 60, 60), (60, 60, 70))


def scene_sarov(cv, x, y, w, h):
    sky_band(cv, x, y, w, h, (210, 190, 170), (225, 205, 180), (235, 220, 195))
    draw_building(cv, x + 6, y + h - 20, 60, 19, (120, 110, 100))
    cv.fill_rect(x + 12, y + h - 30, 6, 11, (100, 95, 85))
    cv.fill_rect(x + 48, y + h - 28, 6, 9, (100, 95, 85))
    draw_explosion(cv, x + w // 2 + 10, y + 12, 11)
    cv.fill_circle(x + w // 2 - 22, y + 8, 6, (140, 140, 140))
    cv.fill_circle(x + w // 2 + 34, y + 6, 5, (160, 160, 160))
    # fence + warning triangle
    for fx in range(x + w - 70, x + w - 4, 12):
        cv.vline(fx, y + h - 12, 11, (80, 80, 80))
    cv.hline(x + w - 72, y + h - 10, 66, (80, 80, 80))
    cv.fill_poly([(x + w - 30, y + 2), (x + w - 18, y + 16), (x + w - 42, y + 16)], (250, 200, 40))
    cv.fill_rect(x + w - 25, y + 7, 2, 5, INK)
    cv.fill_rect(x + w - 25, y + 13, 2, 2, INK)


def scene_kyiv(cv, x, y, w, h):
    sky_band(cv, x, y, w, h, (200, 200, 205), (215, 210, 200), (228, 222, 205))
    draw_building(cv, x + 6, y + h - 24, 34, 23, (140, 130, 120))
    draw_building(cv, x + 46, y + h - 28, 30, 27, (110, 105, 100))
    draw_building(cv, x + 82, y + h - 20, 36, 19, (150, 140, 128))
    cv.fill_circle(x + 60, y + 4, 5, (130, 130, 130))
    cv.fill_circle(x + 64, y + 10, 7, (150, 150, 150))
    cv.fill_circle(x + 58, y + 16, 6, (170, 170, 170))
    # German flag on embassy building
    draw_flag_stripes(cv, x + 96, y + 2, 26, 11, [(20, 20, 20), (200, 30, 30), (240, 200, 60)])
    cv.fill_circle(x + w - 30, y + 8, 3, (250, 210, 60))
    cv.fill_circle(x + w - 18, y + 14, 2, (250, 210, 60))
    draw_person(cv, x + w - 48, y + h - 2, 0.9, (40, 80, 140), (40, 40, 50))


def scene_hormuz(cv, x, y, w, h):
    sky_band(cv, x, y, w, h, (190, 215, 230), (205, 225, 235), (220, 232, 240))
    draw_sun(cv, x + 22, y + 8, 6)
    draw_cloud(cv, x + w - 40, y + 6, 0.8)
    draw_jet(cv, x + 70, y + 12, 1.0)
    draw_wave_band(cv, x, y + h - 10, w, 10, SEA)
    cv.fill_rect(x, y + h - 4, w, 4, (90, 150, 185))
    draw_boat(cv, x + w - 90, y + h - 12, 34)
    cv.fill_circle(x + 40, y + h - 6, 2, WHITE)
    cv.fill_circle(x + 150, y + h - 5, 2, WHITE)
    cv.fill_circle(x + 230, y + h - 7, 2, WHITE)


def scene_nvidia(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (24, 30, 44))
    draw_silicon_chip(cv, x + 10, y + 5, 52, 20)
    draw_arrow_down(cv, x + 76, y + 3, 22, 24)
    # capitol dome
    cv.fill_rect(x + 118, y + h - 12, 60, 11, (220, 220, 215))
    cv.fill_ellipse(x + 148, y + h - 12, 16, 9, (225, 225, 220))
    cv.vline(x + 148, y + h - 24, 4, (200, 200, 200))
    # document
    cv.fill_rect(x + w - 62, y + 4, 48, 22, WHITE)
    for ly in range(y + 8, y + 24, 4):
        cv.hline(x + w - 57, ly, 38, (150, 150, 150))
    cv.fill_rect(x + w - 57, y + 6, 10, 3, RED)


def scene_rbi(cv, x, y, w, h):
    sky_band(cv, x, y, w, h, (235, 225, 195), (240, 232, 205), (245, 238, 215))
    # bank building with columns
    cv.fill_rect(x + 10, y + h - 20, 90, 19, (170, 150, 120))
    cv.fill_poly([(x + 8, y + h - 20), (x + 55, y + h - 28), (x + 102, y + h - 20)], (150, 130, 100))
    for cx in range(x + 16, x + 100, 14):
        cv.fill_rect(cx, y + h - 18, 5, 16, (235, 228, 210))
    # coins stack + upward arrow
    cv.fill_circle(x + 130, y + h - 5, 7, GOLD)
    cv.fill_circle(x + 146, y + h - 5, 7, (216, 178, 55))
    cv.fill_circle(x + 162, y + h - 5, 7, GOLD)
    cv.fill_circle(x + 138, y + h - 13, 6, (226, 188, 70))
    draw_arrow_up(cv, x + 178, y + 4, 20, 22)
    # big percent
    draw_text(cv, FONT_BOLD, 15, x + w - 62, y + 2, "6%", (176, 30, 36))
    draw_flag_stripes(cv, x + w - 30, y + h - 20, 20, 10,
                      [(255, 153, 51), (255, 255, 255), (19, 136, 8)])


def scene_parliament(cv, x, y, w, h):
    sky_band(cv, x, y, w, h, (215, 228, 238), (228, 236, 242), (238, 240, 242))
    cv.fill_rect(x + 8, y + h - 18, 150, 17, (178, 160, 130))
    cv.fill_ellipse(x + 83, y + h - 18, 22, 12, (150, 132, 105))
    cv.vline(x + 83, y + h - 32, 4, (140, 122, 95))
    for cx in range(x + 18, x + 155, 16):
        cv.fill_rect(cx, y + h - 16, 5, 14, (240, 235, 220))
    draw_flag_stripes(cv, x + 168, y + 2, 26, 12, [(255, 153, 51), (255, 255, 255), (19, 136, 8)])
    draw_person(cv, x + 210, y + h - 2, 1.0, (176, 30, 36), (40, 40, 50))
    draw_person(cv, x + 232, y + h - 2, 1.0, (27, 58, 92), (40, 40, 50))
    draw_person(cv, x + 254, y + h - 2, 0.9, (201, 162, 39), (40, 40, 50))
    draw_sun(cv, x + w - 16, y + 8, 6)


def scene_chess(cv, x, y, w, h):
    # board strip
    bx, by = x + 6, y + 3
    sq = 8
    for r in range(3):
        for c in range(16):
            col = (245, 240, 225) if (r + c) % 2 == 0 else (60, 60, 70)
            cv.fill_rect(bx + c * sq, by + r * sq, sq, sq, col)
    cv.rect(bx, by, 16 * sq, 3 * sq, INK, 1)
    # pieces on the board
    cv.fill_circle(bx + 20, by + 12, 5, (20, 20, 20))
    cv.fill_rect(bx + 15, by + 15, 10, 4, (20, 20, 20))
    cv.fill_circle(bx + 52, by + 12, 5, WHITE)
    cv.fill_rect(bx + 47, by + 15, 10, 4, WHITE)
    cv.fill_circle(bx + 84, by + 12, 4, (20, 20, 20))
    cv.fill_circle(bx + 108, by + 12, 4, WHITE)
    # clock
    cv.fill_circle(x + w - 60, y + 14, 11, WHITE)
    cv.line(x + w - 60, y + 14, x + w - 60, y + 6, INK, 1)
    cv.line(x + w - 60, y + 14, x + w - 54, y + 17, INK, 1)
    cv.fill_circle(x + w - 60, y + 14, 1, RED)
    # players
    draw_person(cv, x + w - 26, y + h - 2, 1.0, (27, 58, 92), (40, 40, 50))
    draw_person(cv, x + 150, y + h - 2, 0.9, (176, 30, 36), (40, 40, 50))


def scene_pakistan(cv, x, y, w, h):
    sky_band(cv, x, y, w, h, (228, 210, 180), (235, 222, 195), (240, 230, 205))
    cv.fill_poly([(x, y + h), (x + 40, y + 6), (x + 90, y + h)], (150, 130, 105))
    cv.fill_poly([(x + 70, y + h), (x + 120, y + 2), (x + 170, y + h)], (130, 112, 88))
    draw_mine_entrance(cv, x + 180, y + h - 20, 44, 19)
    draw_helmet(cv, x + 30, y + h - 6, 6)
    draw_helmet(cv, x + 52, y + h - 6, 6, (230, 180, 40))
    cv.fill_circle(x + 240, y + h - 5, 4, (120, 110, 100))
    cv.fill_circle(x + 256, y + h - 4, 3, (100, 95, 88))
    cv.line(x + 270, y + h - 16, x + 284, y + h - 4, (90, 70, 50), 2)
    cv.line(x + 284, y + h - 16, x + 270, y + h - 4, (90, 70, 50), 2)
    draw_person(cv, x + 140, y + h - 2, 0.9, (60, 90, 60), (50, 50, 55))


def scene_horn(cv, x, y, w, h):
    sky_band(cv, x, y, w, h, (240, 225, 190), (244, 232, 200), (246, 238, 210))
    draw_sun(cv, x + 18, y + 8, 6, (240, 170, 60))
    # Horn of Africa shape (stylised)
    cv.fill_poly([(x + 120, y + 4), (x + 150, y + 2), (x + 168, y + 8),
                  (x + 160, y + 18), (x + 140, y + 24), (x + 122, y + 18)], (196, 180, 130))
    cv.fill_circle(x + 150, y + 12, 3, RED)
    draw_wheat(cv, x + 60, y + h - 2, 18)
    draw_wheat(cv, x + 74, y + h - 2, 22)
    draw_wheat(cv, x + 88, y + h - 2, 18)
    draw_aid_box(cv, x + 190, y + h - 18, 30, 17)
    draw_aid_box(cv, x + 226, y + h - 15, 26, 14)
    cv.fill_ellipse(x + 250, y + h - 4, 30, 4, (150, 185, 210))


def scene_elnino(cv, x, y, w, h):
    sky_band(cv, x, y, w, h, (250, 220, 170), (245, 205, 150), (238, 195, 140))
    draw_globe(cv, x + 46, y + h // 2 + 2, 13)
    draw_sun(cv, x + 110, y + 8, 8, (250, 160, 40))
    draw_cloud(cv, x + 160, y + 7, 0.9, (255, 240, 220))
    draw_wave_band(cv, x + 120, y + h - 9, 90, 9, (200, 120, 60))
    # thermometer
    cv.fill_rect(x + w - 46, y + 3, 7, 20, WHITE)
    cv.fill_circle(x + w - 42, y + 25, 6, WHITE)
    cv.fill_rect(x + w - 44, y + 10, 3, 12, RED)
    cv.fill_circle(x + w - 42, y + 24, 4, RED)
    cv.fill_circle(x + 200, y + h - 5, 2, (250, 200, 60))
    cv.fill_circle(x + 215, y + h - 6, 2, (250, 200, 60))


def scene_hero(cv, x, y, w, h):
    sky_band(cv, x, y, w, h, (250, 205, 150), (238, 190, 140), (220, 175, 130))
    draw_sun(cv, x + w - 46, y + 26, 20, (250, 190, 70))
    # courthouse with columns + pediment
    bx, by = x + 24, y + h - 92
    cv.fill_rect(bx, by + 26, 190, 64, (214, 198, 182))
    cv.fill_poly([(bx - 8, by + 28), (bx + 95, by), (bx + 198, by + 28)], (190, 172, 150))
    cv.fill_circle(bx + 95, by + 14, 7, (90, 90, 90))
    for cx in range(bx + 16, bx + 180, 26):
        cv.fill_rect(cx, by + 30, 9, 58, (240, 234, 218))
    cv.fill_rect(bx - 6, by + 88, 202, 4, (170, 152, 128))
    cv.fill_rect(bx + 82, by + 58, 26, 30, (70, 60, 50))
    # clock tower
    tx = x + w - 96
    cv.fill_rect(tx, y + 18, 34, h - 40, (196, 178, 152))
    cv.fill_poly([(tx - 4, y + 20), (tx + 17, y + 2), (tx + 38, y + 20)], (160, 140, 115))
    cv.fill_circle(tx + 17, y + 42, 12, WHITE)
    cv.line(tx + 17, y + 42, tx + 17, y + 34, INK, 1)
    cv.line(tx + 17, y + 42, tx + 23, y + 45, INK, 1)
    cv.fill_circle(tx + 17, y + 42, 1, RED)
    # US flag
    draw_flag_us(cv, x + 14, y + 8, 34, 20)
    # fence + trees + road + figures
    for fx in range(x + 6, x + w - 6, 22):
        cv.vline(fx, y + h - 22, 14, (90, 80, 66))
    cv.hline(x + 6, y + h - 18, w - 12, (90, 80, 66))
    draw_tree(cv, x + w - 130, y + h - 8, 1.6)
    draw_tree(cv, x + 12, y + h - 8, 1.3)
    cv.fill_rect(x, y + h - 8, w, 8, (120, 115, 108))
    draw_person(cv, x + 250, y + h - 8, 1.5, (40, 60, 90), (40, 40, 50))
    draw_person(cv, x + 274, y + h - 8, 1.5, (90, 60, 40), (40, 40, 50))

# ---------------------------------------------------------------- content
# One subset font only: DejaVu Serif Regular, subset to the glyphs actually
# used on the page. Bold is faux-bold: the same glyphs stamped twice, the
# second pass shifted +1px (see draw_text), so no second font is embedded.
FONT_DATA = base64.b64decode(FONT_SERIF_B64)
FONT = Font(FONT_DATA)
FONT_BOLD = Font(FONT_DATA)
FONT_BOLD.bold = True

HERO = {
    "kicker": "THE DAY'S BIGGEST STORY",
    "headline": "FIRING SQUAD AT FORT HOOD",
    "sub": "FIRST U.S. MILITARY EXECUTION IN 65 YEARS",
    "body": ("Nidal Hasan was executed by firing squad at Fort Hood, Texas, at 1 p.m. CT "
             "on Saturday, after the Supreme Court cleared the way on Friday. It was the "
             "first U.S. military execution since 1961 - and the first by firing squad "
             "since World War II."),
    "why": ("WHY IT MATTERS: It ends a 17-year wait since the 2009 attack that killed 13 "
            "and wounded 31 - and reopens the debate on military justice."),
    "source": "Sources: U.S. Army / Supreme Court",
    "chip": "TODAY",
}

CARDS = [
    {"n": 1, "h": "KIM CONCLUDES CHINA VISIT",
     "b": "Kim Jong Un ended a state visit to China after talks with Xi Jinping in Beijing. He arrived by armoured train.",
     "w": "Closer Beijing-Pyongyang ties amid regional tension.",
     "s": "KCNA / Xinhua", "c": "TODAY", "scene": scene_kim, "pin": (116.4, 39.9)},
    {"n": 2, "h": "GAZA CAMPS SWAMPED BY RAINS",
     "b": "Torrential winter rains swamped displacement camps across Gaza, soaking tents as storms battered the enclave.",
     "w": "Winter turns shelter into a survival crisis.",
     "s": "UN aid agencies", "c": "TODAY", "scene": scene_gaza, "pin": (34.5, 31.5)},
    {"n": 3, "h": "BLAST AT NUCLEAR CENTRE KILLS 5",
     "b": "A fire and blast at the Sarov nuclear research centre killed five. Officials said there was no radiation risk.",
     "w": "Sarov is the heart of Russia's nuclear research.",
     "s": "Russian officials", "c": "OFFICIAL", "scene": scene_sarov, "pin": (43.3, 54.9)},
    {"n": 4, "h": "KYIV STRIKES KILL 25, HIT EMBASSY",
     "b": "Russian airstrikes on Kyiv killed 25 people and damaged the German embassy. Germany summoned the Russian ambassador.",
     "w": "Hitting an embassy raises the diplomatic stakes.",
     "s": "Kyiv / Berlin", "c": "CONFIRMED", "scene": scene_kyiv, "pin": (30.5, 50.45)},
    {"n": 5, "h": "F-16 DOWN OVER STRAIT OF HORMUZ",
     "b": "An F-16 fighter jet went down over the Strait of Hormuz. The pilot was rescued with help of a drone boat.",
     "w": "The strait carries a fifth of the world's oil.",
     "s": "U.S. Navy", "c": "CONFIRMED", "scene": scene_hormuz, "pin": (56.5, 26.6)},
    {"n": 6, "h": "NVIDIA MISSES SEC FILING DEADLINE",
     "b": "Nvidia missed its SEC deadline for its quarterly report amid a probe of CEO Jensen Huang, due at a House panel Dec 10.",
     "w": "A probe of the top chipmaker rattles investors.",
     "s": "SEC filings", "c": "OFFICIAL", "scene": scene_nvidia, "pin": (-122.0, 37.4)},
    {"n": 7, "h": "INDIA HIKES RATES TO TAME INFLATION",
     "b": "India's central bank raised its repo rate 50 basis points to 6% to tame inflation - sharper than markets expected.",
     "w": "Higher rates cool prices but lift borrowing costs.",
     "s": "Reserve Bank of India", "c": "OFFICIAL", "scene": scene_rbi, "pin": (72.8, 19.1)},
    {"n": 8, "h": "INDIA PASSES WOMEN'S QUOTA BILLS",
     "b": "Parliament passed women's reservation and delimitation bills after Rajya Sabha approval, reserving seats for women.",
     "w": "The largest democracy just rewrote who gets a seat.",
     "s": "Parliament of India", "c": "OFFICIAL", "scene": scene_parliament, "pin": (77.2, 28.6)},
    {"n": 9, "h": "GUKESH DRAWS GAME 8, STILL TRAILS",
     "b": "Gukesh drew Game 8 against Sindarov at the World Chess Championship and still trails in the match as it nears its end.",
     "w": "The young champion is fighting to keep his crown.",
     "s": "FIDE", "c": "TODAY", "scene": scene_chess, "pin": (80.3, 13.1)},
    {"n": 10, "h": "11 COAL MINERS SHOT DEAD",
     "b": "Eleven coal miners were shot dead in Pakistan days after a security promise. No group immediately claimed the attack.",
     "w": "Miners work one of the world's deadliest jobs.",
     "s": "Pakistani officials", "c": "CONFIRMED", "scene": scene_pakistan, "pin": (66.9, 30.2)},
    {"n": 11, "h": "UN APPEALS FOR $2.8B FOR HORN",
     "b": "The UN appealed for $2.8 billion to fight hunger and famine risk across the Horn of Africa, where millions face shortages.",
     "w": "Without funding, aid groups warn famine could follow.",
     "s": "United Nations", "c": "OFFICIAL", "scene": scene_horn, "pin": (46.0, 5.0)},
    {"n": 12, "h": "WMO: EL NINO COULD RUN INTO 2027",
     "b": "The World Meteorological Organization warned El Nino could run into 2027, shifting rainfall and heat worldwide.",
     "w": "A long El Nino means more deluge and drought.",
     "s": "WMO", "c": "OFFICIAL", "scene": scene_elnino, "pin": (6.1, 46.2)},
]

NUMBERS = [
    ("65 YRS", "FIRST U.S. MILITARY EXECUTION SINCE 1961"),
    ("25", "KILLED IN RUSSIAN STRIKES ON KYIV"),
    ("11", "COAL MINERS SHOT DEAD IN PAKISTAN"),
    ("5", "KILLED IN BLAST AT SAROV CENTRE"),
    ("$2.8B", "UN APPEAL FOR HORN OF AFRICA"),
    ("50 BP", "RBI RATE HIKE - REPO RATE NOW 6%"),
]

ALSO_ON = [
    "Germany summons Russian ambassador",
    "Huang faces House intel panel Dec 10",
    "Rajya Sabha approves women's quota bill",
    "Sindarov leads title match after Game 8",
    "F-16 pilot rescued with help of drone boat",
    "Sarov officials: no radiation risk",
    "Kim arrived by armoured train",
    "Macron urges firms to keep hiring youth",
    "Burkina Faso, Mali, Niger plan ICC exit",
    "UN appeals $2.8B for Horn of Africa",
    "Bolton sentenced to 6 months (Fri 4 Dec)",
    "23 migrants die as boat sinks off Tunisia (Fri 4 Dec)",
    "First U.S. military execution since 1961",
    "First firing squad since WWII 1945",
    "Hasan killed 13, wounded 31 in 2009",
    "German embassy damaged in Kyiv",
]

TIMELINE = [
    ("03:00", "KYIV STRIKES"),
    ("05:30", "RBI HIKE"),
    ("06:00", "SAROV BLAST"),
    ("08:00", "F-16 DOWN"),
    ("13:00", "GUKESH DRAWS"),
    ("19:00", "FORT HOOD"),
]

CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 80), (-80, 73),
     (-75, 72), (-70, 62), (-65, 60), (-60, 47), (-70, 42), (-75, 35), (-80, 26),
     (-84, 30), (-90, 21), (-97, 16), (-105, 20), (-110, 23), (-117, 33), (-125, 40),
     (-124, 48), (-135, 58), (-150, 60), (-165, 60)],
    [(-80, 10), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18), (-70, -23),
     (-70, -30), (-73, -37), (-73, -44), (-70, -52), (-66, -55), (-65, -48), (-62, -41),
     (-58, -35), (-52, -32), (-48, -28), (-41, -23), (-35, -9), (-40, -3), (-44, 0),
     (-50, 0), (-55, 5), (-60, 8), (-70, 11), (-77, 8)],
    [(-17, 15), (-16, 21), (-10, 31), (-5, 35), (0, 36), (10, 37), (11, 34), (20, 32),
     (30, 31), (32, 31), (35, 28), (37, 22), (39, 18), (43, 12), (48, 11), (51, 10),
     (46, 5), (41, 0), (40, -10), (36, -18), (33, -26), (28, -33), (20, -35), (17, -32),
     (15, -27), (12, -18), (13, -10), (12, -5), (9, 0), (9, 4), (-8, 5), (-13, 8), (-17, 12)],
    [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-1, 50), (3, 51), (8, 54),
     (8, 57), (10, 59), (5, 60), (5, 62), (12, 65), (18, 69), (25, 71), (30, 70),
     (32, 68), (35, 66), (40, 64), (44, 60), (42, 56), (38, 52), (35, 50), (30, 48),
     (28, 45), (23, 40), (22, 37), (19, 42), (15, 44), (12, 44), (8, 44), (3, 42),
     (0, 38), (-2, 37), (-6, 36)],
    [(30, 36), (35, 36), (42, 41), (45, 44), (50, 46), (55, 50), (60, 55), (65, 60),
     (70, 68), (75, 72), (80, 73), (90, 75), (100, 77), (110, 76), (120, 73), (130, 72),
     (140, 72), (150, 70), (158, 66), (162, 60), (158, 52), (155, 48), (150, 42),
     (142, 38), (140, 35), (135, 33), (130, 31), (127, 35), (122, 38), (120, 32),
     (118, 25), (110, 20), (108, 12), (105, 9), (103, 7), (100, 8), (98, 12), (95, 16),
     (92, 21), (89, 22), (86, 20), (83, 17), (80, 13), (77, 8), (75, 15), (72, 20),
     (70, 22), (66, 25), (62, 25), (58, 26), (56, 27), (52, 28), (50, 29), (48, 30),
     (44, 30), (40, 31), (36, 36)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (126, -32), (129, -32), (132, -32),
     (135, -35), (137, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -23), (146, -19), (142, -11), (140, -17), (136, -15), (135, -12), (132, -11),
     (130, -13), (126, -14), (122, -17), (118, -20), (114, -22)],
]

PIN_OFFSETS = {2: (12, 12), 8: (-16, -12), 9: (16, 12), 10: (-18, -10)}
CHIP_COLORS = {"TODAY": RED, "OFFICIAL": NAVY, "CONFIRMED": (34, 139, 60)}


def draw_chip(cv, x_right, y, text):
    w = int(FONT_BOLD.text_width(text, 8)) + 10
    x = x_right - w
    cv.fill_rect(x, y, w, 11, CHIP_COLORS.get(text, NAVY))
    draw_text(cv, FONT_BOLD, 8, x + w // 2, y + 1, text, WHITE, align="center")
    return x


def fit_one_line(font, size, text, max_w):
    if font.text_width(text, size) <= max_w:
        return text
    words = text.split(" ")
    while len(words) > 1 and font.text_width(" ".join(words) + "...", size) > max_w:
        words.pop()
    return " ".join(words) + "..."


def draw_card(cv, x, y, card):
    cw, ch = 326, 112
    cv.fill_rect(x, y, cw, ch, CARD_BG)
    cv.rect(x, y, cw, ch, CARD_LINE, 1)
    cv.fill_circle(x + 14, y + 14, 10, RED)
    draw_text(cv, FONT_BOLD, 11, x + 14, y + 8, str(card["n"]), WHITE, align="center")
    draw_block(cv, FONT_BOLD, 12.5, x + 30, y + 5, card["h"], INK, 288, 14)
    card["scene"](cv, x + 6, y + 35, cw - 12, 30)
    cv.rect(x + 6, y + 35, cw - 12, 30, CARD_LINE, 1)
    draw_block(cv, FONT, 9, x + 6, y + 67, card["b"], INK_SOFT, cw - 12, 11)
    draw_text(cv, FONT_BOLD, 8, x + 6, y + 90, "WHY IT MATTERS: ", RED)
    wwhy = FONT_BOLD.text_width("WHY IT MATTERS: ", 8)
    why = fit_one_line(FONT, 8, card["w"], cw - 12 - wwhy)
    draw_text(cv, FONT, 8, x + 6 + wwhy, y + 90, why, INK_SOFT)
    draw_text(cv, FONT, 8, x + 6, y + 101, card["s"], GREY)
    draw_chip(cv, x + cw - 6, y + 100, card["c"])


def draw_map(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (188, 214, 226))
    mx, my, mw, mh = x + 6, y + 12, w - 12, h - 16

    def proj(lon, lat):
        return (mx + (lon + 180) / 360.0 * mw, my + (75 - lat) / 130.0 * mh)

    for lon in range(-150, 181, 30):
        px, _ = proj(lon, 0)
        cv.vline(int(px), my, mh, (205, 222, 230))
    for lat in range(-30, 76, 30):
        _, py = proj(0, lat)
        cv.hline(mx, int(py), mw, (205, 222, 230))
    for poly in CONTINENTS:
        cv.fill_poly([proj(lon, lat) for lon, lat in poly], LAND)
    draw_text(cv, FONT_BOLD, 10, x + 8, y + 2, "WHERE IT HAPPENED - WORLD MAP", NAVY)
    draw_text(cv, FONT, 8, x + w - 8, y + 2, "NUMBERED PINS = CARD NUMBERS", INK_SOFT, align="right")
    for card in CARDS:
        lon, lat = card["pin"]
        px, py = proj(lon, lat)
        dx, dy = PIN_OFFSETS.get(card["n"], (0, 0))
        qx, qy = px + dx, py + dy
        if dx or dy:
            cv.line(px, py, qx, qy, RED, 1)
            cv.fill_circle(int(px), int(py), 2, RED)
        cv.fill_circle(int(qx), int(qy), 9, RED)
        draw_text(cv, FONT_BOLD, 9, int(qx), int(qy) - 5, str(card["n"]), WHITE, align="center")


def main():
    cv = Canvas(W, H, PAPER)
    # ---- masthead
    draw_text(cv, FONT_BOLD, 40, W // 2, 10, "THE WORLD IN ONE DAY", INK, align="center")
    cv.fill_rect(14, 62, 996, 2, INK)
    cv.fill_rect(14, 65, 996, 1, INK)
    draw_text(cv, FONT_BOLD, 12, 14, 70, "SATURDAY, 5 DECEMBER 2026", INK)
    draw_text(cv, FONT, 11, 1010, 70, "13 STORIES  -  4 CONTINENTS  -  ALL VERIFIED TODAY",
              INK_SOFT, align="right")
    # ---- hero
    hx, hy, hw, hh = 14, 84, 996, 174
    cv.fill_rect(hx, hy, hw, hh, CARD_BG)
    cv.rect(hx, hy, hw, hh, CARD_LINE, 1)
    draw_text(cv, FONT_BOLD, 10, hx + 12, hy + 8, HERO["kicker"], RED)
    draw_text(cv, FONT_BOLD, 27, hx + 12, hy + 22, HERO["headline"], INK)
    draw_text(cv, FONT_BOLD, 14, hx + 12, hy + 54, HERO["sub"], RED)
    draw_block(cv, FONT, 11.5, hx + 12, hy + 74, HERO["body"], INK_SOFT, 574, 14)
    draw_block(cv, FONT, 10.5, hx + 12, hy + 122, HERO["why"], INK, 574, 13)
    draw_text(cv, FONT, 9, hx + 12, hy + 154, HERO["source"], GREY)
    draw_chip(cv, hx + 586, hy + 152, HERO["chip"])
    scene_hero(cv, hx + 612, hy + 8, 372, 158)
    cv.rect(hx + 612, hy + 8, 372, 158, CARD_LINE, 1)
    # ---- day in numbers
    ny = 264
    for i, (num, label) in enumerate(NUMBERS):
        bx = 14 + i * 167
        cv.fill_rect(bx, ny, 159, 52, CARD_BG)
        cv.rect(bx, ny, 159, 52, CARD_LINE, 1)
        draw_text(cv, FONT_BOLD, 19, bx + 79, ny + 5, num, RED, align="center")
        lines = wrap_text(FONT, 8, label, 150)
        for j, ln in enumerate(lines[:2]):
            draw_text(cv, FONT, 8, bx + 79, ny + 27 + j * 10, ln, INK_SOFT, align="center")
    # ---- cards grid 3 x 4
    for idx, card in enumerate(CARDS):
        row, col = divmod(idx, 3)
        cx = 14 + col * 335
        cy = 322 + row * 120
        draw_card(cv, cx, cy, card)
    # ---- map
    draw_map(cv, 14, 800, 996, 98)
    # ---- also on
    ay = 902
    draw_text(cv, FONT_BOLD, 10, 14, ay, "ALSO ON - SATURDAY 5 DECEMBER", INK)
    items_text = "   -   ".join(ALSO_ON)
    draw_block(cv, FONT, 9, 14, ay + 13, items_text, INK_SOFT, 996, 11)
    # ---- timeline
    ty = 962
    cv.fill_rect(14, ty, 996, 1, RULE)
    draw_text(cv, FONT_BOLD, 9, 14, ty + 5, "TIMELINE", RED)
    draw_text(cv, FONT, 9, 14 + FONT_BOLD.text_width("TIMELINE  ", 9), ty + 5,
              "ALL TIMES UTC (APPROX.)     " + "     ".join(
                  "%s %s" % (t, label) for t, label in TIMELINE), INK_SOFT)
    # ---- footer
    fy = 986
    cv.fill_rect(14, fy, 996, 2, INK)
    draw_block(cv, FONT, 9, 14, fy + 6,
               "DATE-CHECK - Every main story on this page was reported on Saturday 5 December 2026. "
               "Stories dated Friday 4 December (Bolton sentencing; Tunisia boat sinking) appear in the "
               "strip only, never in the main grid.", INK_SOFT, 996, 11)
    draw_text(cv, FONT, 9, 14, fy + 30,
              "THE WORLD IN ONE DAY  -  Sources cited per card  -  make.fun news-image-20261205",
              GREY)
    write_png(OUT, cv)
    print("WROTE " + OUT)


if __name__ == "__main__":
    main()
