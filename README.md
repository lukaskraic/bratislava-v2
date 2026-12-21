# Bratislavský hrad a Staré Mesto v 3D

Prechádzka po Bratislavskom hrade, jeho sálach, Podhradí a centre s Dómom sv. Martina. Geometriu generujú skripty v Blenderi z verejných meraní, prechádza sa v Godote 4.8.

**Hrať v prehliadači:** https://lukaskraic.github.io/bratislava-v2/ (počítač s klávesnicou a myšou, stiahne sa asi 250 MB)

**Hrať na počítači v plnej kvalite:** nainštaluj [Godot 4.8](https://godotengine.org), stiahni repozitár a spusti `./hraj.sh`. Prvé spustenie trvá dlhšie, lebo sa importujú textúry.

| Kláves | Funkcia |
|---|---|
| W A S D, myš | chôdza a pohľad |
| Shift, medzerník | beh, skok |
| F | lietanie (medzerník hore, C dole) |
| Tab | zoznam miest |
| 1 až 0, so Shift, Alt alebo Ctrl | skok na miesto zo zoznamu |
| F1, F2, F3 | kvalita, denná doba, premávka a ľudia |
| H, Esc | skryť popisy, uvoľniť myš |

## Čo je namerané a čo odhad
- **Namerané:** terén, pôdorysy, výšky budov a striech, múry, cesty, koľaje, stromy, polohy kostolných veží a lodí, obzor do 12,8 km.
- **Podľa fotiek:** hrad, Dóm, Michalská brána, Stará radnica, divadlo, kostoly, dlažby a asi 150 fasád v centre.
- **Odvodené:** ostatné fasády. Majú správny rozmer, ale okná, dvere a farby doplnil generátor podľa okolia.
- **Interiér hradu je čiastočne odhad.** Verejný pôdorys sa nenašiel, takže rozmiestnenie priečok, poloha čestného schodiska, Rytierska sieň, zariadenie a exponáty nezodpovedajú presne skutočnosti.
- **Vymyslené:** hustota premávky, chodci a zaparkované autá.

## Webová verzia
Beží vo WebGL 2. Má menšie textúry, menej ľudí a áut, kratšiu dohľadnosť detailov a jednoduchšie svetlo než verzia na počítač.

## Ako sa to stavia
| Príkaz | Čo robí |
|---|---|
| `./build.sh [prep] [tprep] [leaf]` | spracuje dáta a prestaví exteriér v Blenderi |
| `blender -b -P gen/build_int.py -- spp 128`, potom `gen/lm.py` | interiér a jeho svetlo (Cycles) |
| `gen/routes.py`, `gen/traffic.py`, `gen/people_pack.py` | testovacie trasy, premávka, postavy |
| `web.py` | webová verzia do `build/web` (treba šablónu exportu v `assets/web_sablony`) |
| `web/skuska.py <url> <priečinok>` | prejde webovú verziu v Chrome a uloží zábery |
| `./run.py test`, `./run.py life 90` | automatický test chôdze a premávky |

`gen/prep.py`, `gen/town_prep.py` a `gen/routes.py` čítajú surové dáta (výškové modely, ortofoto, OSM) z lokálneho disku. V repozitári nie sú, hotová hra ich nepotrebuje.

## Zdroje a licencie
- ZBGIS, DMR, DMP a ortofotomozaika: © ÚGKK SR, GKÚ Bratislava, NLC, CC BY 4.0
- © prispievatelia [OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL
- Satelitná snímka obzoru: Sentinel-2 cloudless 2016 © [EOX](https://s2maps.eu), CC BY 4.0, obsahuje upravené údaje Copernicus Sentinel 2016
- Výškopis obzoru: Terrain Tiles na AWS (Mapzen, EU-DEM, SRTM)
- Textúry, oblohy a modely rekvizít: [Poly Haven](https://polyhaven.com), CC0
- Postavy: [MakeHuman](http://www.makehumancommunity.org), CC0
- Obrazy v sálach: voľné diela z Wikimedia Commons, zoznam v `assets/paintings/manifest.json`

Fotografie, podľa ktorých sa model ladil, v repozitári ani v hre nie sú.
