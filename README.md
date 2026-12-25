# Markiezenhof, Bergen op Zoom - FreeCAD

<a href="https://nelleke-3d-modelleke.github.io/markiezenhof/"><img src="https://raw.githubusercontent.com/nelleke-3d-modelleke/.github/main/profile/beeld/logo.png" align="right" width="130" alt="Nelleke 3D Modelleke"></a>

**[Vlieg rond dit model in je browser](https://nelleke-3d-modelleke.github.io/markiezenhof/)**

![markiezenhof](renders/binnenplaats.png)

Laatgotisch stadspaleis (1485-1514, tuingevel 1709, gerestaureerd 1963-87), buitenkant in de huidige toestand. Met het Koetshuis (1508-14, Hofstraat 2B, nu West-Brabants Archief), de Hofstraatmuur en de poort ernaast, en de bibliotheek aan de Franse tuin (leeszaal uit 1978) met terras en noordvleugel.

- `model/Markiezenhof.FCStd` - model. mm; x = oost (langs de grote zaal), y = noord, z = 0 = NAP + 6,4 m. Oorsprong = zuidwesthoek grote zaal (RD 78449 / 390203), 22,5 graden gedraaid t.o.v. RD.
- `scripts/bouw.sh` - bouwt alles opnieuw uit `bouw_hof.py` (ca. 35 s; FreeCAD moet draaien). OVERSCHRIJFT het FCStd: document eerst sluiten. Daarna in FreeCAD `exec(open('.../scripts/inkleuren.py').read())`.
- `scripts/render.sh --camera straat|straat_zuid|binnenplaats|galerij|toren|tuin|tuin_noord|poort|nis|baldakijn|galerij_binnen|spits|windvaan|achterplaats|kleine_plaats|lucht_west|lucht_oost|koetshuis|koetshuis_tuin|koetshuis_poort|koetshuis_lucht|bibliotheek|bibliotheek_terras|bibliotheek_oost|bibliotheek_noord|bibliotheek_lucht --zon richting,hoogte`; `proef.sh` = meerdere kleine proefrenders naast elkaar.
- `scripts/controle_hoogte.py` - vergelijking met de laserhoogtemeting; `scripts/lokaal/` = de meetgegevens (AHN, BAG, luchtfoto) in lokale assen.
- `scripts/download.py` - foto's en tekeningen van Wikimedia Commons (herkomst en licentie: `referentie/commons.json`). Wacht zolang de server vraagt; niet sneller maken.
- Vensters, deuren, dakkapellen, zuilen, bogen, ankers en balustrades zijn een keer getekend (`0 Onderdelen`) en als koppeling geplaatst.

- Het bouwscript meldt `DUBBEL: 0` als er nergens twee bekledingen in hetzelfde vlak liggen (anders zwarte vlekken in beeld).

## Herkomst maten
- Omtrek: BAG. Goten, nokken en torens: AHN-laserhoogte (0,5 m raster).
- Vensters, trapgevels, waterlijsten: opmeting van de Genie uit de 19e eeuw (1:200, reproducties RCE, `referentie/2003192x-2003194x.jpg`), aflezing +-0,15 m. Indeling na de restauratie uit foto's (+-0,3 m).
- Koetshuis (`scripts/koetshuis.py`): omtrek BAG, dakvlakken uit de laserhoogte; Hofstraatgevel met drie laadluiken teruggerekend uit een [foto uit 1967](https://commons.wikimedia.org/wiki/File:Gebouw_D_(bibliotheek)_vanuit_het_oosten_-_Bergen_op_Zoom_-_20032053_-_RCE.jpg) (RCE, CC BY-SA 4.0); plaats van vensters, poort en kelderkoekoeken uit de plattegronden in [Het Markiezenhof te Bergen op Zoom](https://www.geschiedkundigekringboz.nl/wp-content/uploads/Het-Markiezenhof-te-Bergen-op-Zoom.pdf) (1986); dakkapellen en hijskapel uit luchtfoto's.
- Bibliotheek (`scripts/bibliotheek.py`): omtrek en dak uit BAG en laserhoogte; tuingevel, dakkapellen, terras, trap en fontein uit foto's van Hans en Menno Fokke (Wiki Loves Art Nederland, zie `referentie/commons.json`); noordvleugel, traptoren en binnenplaats uit luchtfoto's 2016-2024; bouwjaar uit [Het Markiezenhof te Bergen op Zoom](https://www.geschiedkundigekringboz.nl/wp-content/uploads/Het-Markiezenhof-te-Bergen-op-Zoom.pdf).
## Aangenomen of vereenvoudigd
- Bibliotheek: vensters van de oost-, zuid- en noordgevel van de leeszaal (gelijk aan de tuingevel) en alle vensters en deuren van de noordvleugel; daar is geen foto van gevonden. De schelpfontein is vereenvoudigd.
- Koetshuis: vorm van de vensters en de deur aan de west- en tuinzijde (herbouwd na de brand van 1935, geen foto gevonden), de voorkant van de dakkapellen en de kleur van de luiken.
- Hofstraatzijde (noordmuur galerij), westgevel van de noordelijke straatvleugel aan de Hofstraat, zuidgevel van het bakhuis, oostgevel van het noordelijke keukendeel, muren tegen de buren: vensters geschat.
- Aantal en plaats van de korfvensters in de galerijmuur aan de straat (7) en de dakkapellen achter.
- Beelden en maaswerk van balustrades vereenvoudigd; netgewelf volgt het patroon, niet elke rib. Terrein vlak getekend, behalve de oplopende achterplaats en Hofstraat bij het Koetshuis; straatnamen en meubilair ontbreken. Interieur niet gemodelleerd.
- Kleine binnenplaats: galerijen open getekend. Tussenlid, bijgebouw, poortmuur, schoorsteenmaten en tuinindeling vereenvoudigd.

## Vergelijking met de laserhoogte (24-12-2026)
Koetshuis en bibliotheek: mediaan per dakvlak binnen 0,15 m (`python3 scripts/controle_bibliotheek.py`).
Mediaan per dakdeel binnen 0,35 m, behalve de zuidelijke traptoren (+0,42 m). De spreiding is groter (80% binnen 0,1-1,3 m), vooral bij dakranden, dakkapellen en smalle torens. Nieuw draaien: `python3 scripts/controle_hoogte.py scripts/lokaal kaart.png`.

## Renders
- Buurpanden: echte bouwmassa's uit 3D BAG (3dbag.nl), `scripts/buurt.py` zet `scripts/lokaal/buurt_3dbag.json` om. Hun ramen en kleuren zijn verzonnen.
- Buurpanden, bomen, lantaarns, wolken, vocht- en verweringsvlekken zijn alleen aankleding in `render.py`; ze zitten niet in het FreeCAD-model. `--kaal` laat de aankleding weg, `--licht` regelt de belichting.
- `scripts/beelden.py`: de beelden als vloeiende vorm, vrij naar de foto's (geen scan).
- Windvaan: omtrek en relief afgeleid (`scripts/windvaan.py`) van de foto 'RM 9244 Markiezenhof windvaan' van Hans Wareman, Wikimedia Commons, CC BY-SA 3.0 nl. Vermeld dit bij verspreiden van model of renders.

## Licentie
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.nl): vrij te gebruiken en aan te passen met naamsvermelding (*nelleke-3d-modelleke*), niet commercieel. Gemaakt met hulp van Claude.

Uitgezonderd zijn gegevens van anderen, die hun eigen voorwaarden houden: hoogtekaart AHN en BAG (open data), luchtfoto's van Beeldmateriaal.nl via PDOK (CC BY 4.0, uitsnede) en buurpanden 3DBAG (CC BY 4.0, 3D geoinformation / 3DGI).
De windvaan (`scripts/windvaan.npz` en het bijbehorende onderdeel in model en renders) is afgeleid van een foto van Hans Wareman en valt onder CC BY-SA 3.0 NL.

De foto's in `referentie/` zijn niet opgenomen, omdat de rechten bij de makers liggen. Herkomst en licentie van de Commons-foto's staan in `referentie/commons.json`.

## Bijwerken
Het FreeCAD-bestand in `model/` is de bron. Na een push leest GitHub het opnieuw in en werkt het de [pagina op de site](https://nelleke-3d-modelleke.github.io/markiezenhof/) bij, met de 3D-weergave. De beelden in `renders/` maak je zelf opnieuw met de [tooling](https://github.com/nelleke-3d-modelleke/tooling) (`scene`, daarna `render` of `renders`); FreeCAD en Blender zitten daarin. Let op: `bouw` maakt het model opnieuw uit de scripts en overschrijft wijzigingen die met de hand in FreeCAD zijn gedaan.
