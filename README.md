# Star Wars D6 – GM screen

Landscape-vennlig skjerm for iPad: sveip mellom slides, ingen vertikal scrolling.

- `build.py` – tabeller, skip og slides → `index.html`
- `heroes.py` – helter og NPC-typer (Sourcebook)
- `style.css`, `app.js` – utseende og sveipe/autotilpasning (ES5, gammel Safari-vennlig)
- `deploy.sh` – bygger og `scp`-er til `knubo@shell.domeneshop.no:www/sw/`

Kilder: Core Rulebook (tabeller, s. 54-55, 84-85, 135-138), Tramp Freighters (s. 77-80), Star Wars Sourcebook (helter, droider, stormtroopers).


## Xeneon Edge på Mac (`edge/`)

Edge brukes som utvidet skjerm. macOS støtter ikke berøringsskjermer, og legger trykkene på feil skjerm.
`edge/EdgeTouch` tar berøringsskjermen (USB 27C0:0859) for seg selv og sender trykkene til riktig sted.

- `edge/run.sh` – bygger `EdgeTouch` ved behov og viser `edge.html` i fullskjerm på Edge. Trykk går rett inn i siden (musepekeren flytter seg ikke).
- `edge/EdgeTouch` uten `--show` – gjør trykk om til museklikk/-dra på Edge-skjermen, og musepekeren hopper tilbake etterpå.
- Valg: `--debug` (vis hvert trykk), `--debug-raw` (også rådata fra berøringsskjermen), `--swap-xy --invert-x --invert-y` (rotert/speilet), `--keep-cursor`, `--no-seize`.
- `edge.html` – GM-skjermen for 2560×720: meny til venstre, sveip til venstre/høyre, piltaster fungerer også. Test-lenker: `edge.html#t5`, `#c3`.
- Første gang: gi Terminal (eller appen som kjører det) **Input Monitoring** (og **Accessibility** hvis du bruker den uten `--show`) under Systeminnstillinger → Personvern og sikkerhet.
- Sett Edge til 2560×720 i Systeminnstillinger → Skjermer (den står nå på 1920×1080).
