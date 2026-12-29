##############################################################################
#
#  PROJEKT:   GeoSynthy 1.1.4 fuer FreeGEOS
#  DATEI:     geosynth.gp  -  Geode-Parameter fuer den GLUE-Linker
#
##############################################################################

name     geosynth.app
longname "GeoSynthy"

# Kennung SYNT mit eigener Hersteller-ID 16506 (Programm und Icon)
tokenchars "SYNT"
tokenid    16506

type   appl, process, single
class  SProcessClass
appobj SApp

heapspace 3000
stack     4000

library geos
library ui
library ansic
library sound

resource AppResource  ui-object
resource Interface    ui-object
# Das Bedienfeld laeuft im UI-Thread; der Prozess-Thread rechnet den Klang
# und kann beim Uebergeben an die Soundkarte kurz blockieren.
resource Content      ui-object
resource ICONRESOURCE ui-object
resource StringsUI    lmem read-only shared
resource DrawCode     code read-only shared
resource SynthCode    code read-only shared
resource DatCode      code read-only shared

export SContentClass
export SSynthClass
