# Map-oot-rando

Map-oot-rando is a local interactive map for the Ocarina of Time Remake Randomizer (OotrR).

From the welcome screen, import your game and seed or open a saved map through **Carte** (Map). The app reads OotrR check states from game memory or a save file. Checks with unconfirmed positions are still searchable.

[Download the Windows x64 portable release](https://github.com/Hylieno/Map-oot-rando/releases/latest)

This guide is in English. Button and menu names are shown as they appear in the French desktop app.

## Update the app

The app checks GitHub for a newer stable release at startup. If the check fails, you can keep using the map. Click **Rechercher des mises à jour** (Check for updates) at the bottom of the window to check again at any time.

In the portable Windows app, accepting an update downloads and verifies the ZIP, then restarts the map to install it in the same folder. The folder must be writable. Keep the extracted bundle together. Versions earlier than v0.2.2 need to be updated once by downloading the current ZIP manually. When running from source, the prompt can open the release page.

## Test Skulltula tracking

Close the game before preparing a mod for the first time. In **Importer mon jeu et ma seed** (Import my game and seed), select the game's NUP and the `checks.json` in the OotrR folder that contains `romfs`. Select **Activer le suivi des déclenchements dans ce mod** (Enable check-trigger tracking in this mod) to prepare the folder in place. If the mod is already installed, select the `checks.json` in the folder the game uses.

Backups of the modified original files are saved in `map-oot-rando-backup/originaux`. The `changes.json` file records which resources were newly added. Import again with the same option selected to update an older preparation in place when this backup is available, or to recover an interrupted preparation. To prepare a separate copy for testing, use **Carte → Préparer une seed de test (expérimental)**.

When the selected mod is already prepared and no update is available, the import dialog shows the tracking option checked and locked. Importing then loads the map without running preparation again.

Restart the game to load the prepared mod and begin a new game. For a routine import while the game is running, leave preparation unchecked. Enable **Mémoire du jeu** (Game memory) and defeat a Gold Skulltula. The check should stay open while the reward is on the ground and switch to **Récupéré** (Collected) when Link picks it up, even at full capacity. Save and reload to verify that it remains complete. For a preview prepared without an in-place backup, start from the original mod folder.

The map can show that a source was broken while its reward is still unconfirmed. Prepare the original mod with the current build to enable pickup tracking for checks whose native flag can be set as soon as the reward appears.

## Run locally

Use Python with Tkinter to run the app from source. On Windows x64, install Python with Tcl/Tk and run these commands in the repository.

```sh
python -m pip install -r requirements.txt
python -m map_oot_rando
```

- Use the mouse wheel to zoom, drag the background to pan, and click **Ajuster la vue** (Fit view) to reset the frame.
- Search by name or ID, then press Enter or select an entry to center it on the map.
- When markers overlap, click their shared position to choose a check.
- Use **Enfant** (Child) and **Adulte** (Adult) next to the area selector. Static and Dynamic layers are combined.
- Zoom out to the **Carte d’Hyrule** (Hyrule Map) or open it with its button. Click an area to open it. Passage markers link nearby maps directly.
- Reimport the NUP and `checks.json` if a saved map is missing newer passages.
- Filter by category or status. Clear **Récupéré** to hide collected checks.

## Maps

- Zoom out to the Hyrule overview or use passage markers to move between areas. The Lost Woods map shows the route to the Sacred Forest Meadow.
- Use the floor selector for dungeons and **Souterrains** (Underground) for grottos. Reimport your game and seed to refresh older saved maps.

Field Atlas backgrounds load automatically and are cached for offline use. Areas without a background use schematics. The Hyrule overview uses Nintendúo artwork. [Field Atlas](https://oot.gousse.cool/) · [Ocarina Atlas](https://github.com/antonioalvromero/Ocarina-Atlas)

## Track your progress

Enable **Afficher la position de Link** (Show Link's position). This turns on **Mémoire du jeu** (Game memory) and reuses OotrR's tracking connection for the seed. **Suivre Link entre les zones** (Follow Link between areas) opens his current area whenever his scene or age changes. You can keep the marker visible with area following turned off. The app remembers that preference locally. The marker disappears if the game closes or the active seed changes.

Click Link's marker on the Hyrule Map to open his current area and floor. You can also click the area name in the sidebar.

Click **Choisir le dossier de sauvegardes…** (Choose save folder) and select the folder containing the game's saves. The app searches its subfolders and watches the latest `progress.sav` that the bundled OotrR engine identifies as belonging to the seed. If the file is briefly unreadable, the map keeps the last verified state until the next read. If you open a saved map JSON with no local profile, also select `checks.json` from the complete seed folder.

To use **Mémoire du jeu**, stop memory tracking in the separate OotrR tracker first if it is active. The map uses the first save for the seed to identify the current run. The tracking bar shows when memory tracking is active and whether chest status still depends on the save file. If the game closes or the active run changes, the app falls back to the recognized save. Memory access is read-only.

The app remembers the save folder after validation. **Arrêter le suivi** (Stop tracking) turns off automatic reconnection. For checks that expose no usable signal, use the manual control in their details. Manual marks are stored separately for each save and seed.

**Suivre l’âge sauvegardé** (Follow saved age) selects the Child or Adult view when the information is available from memory or the save file. Selecting an age manually pauses automatic switching. In Kakariko, this setting also picks the confirmed adult variant. Use the zone menu to pick the post-burning variant when the tracker has no signal for it.

**Carte → Exporter le diagnostic…** (Map → Export diagnostic) exports check IDs and coordinates for troubleshooting. For loaded Field Atlas backgrounds, it reports markers that project outside the image or away from mapped features. It excludes the image, seed ID, and save file. The view list distinguishes verified, loading, pending, and unavailable backgrounds, as well as schematic and local plans. For an unavailable background, the report identifies whether the image is inaccessible or invalid, landmarks are missing, or alignment failed.

## Local metadata

Use **Carte → Ouvrir une carte enregistrée…** (Map → Open saved map) or run `python -m map_oot_rando map.json` to load the v1 format validated by `model.load_metadata`. Checks with no confirmed position remain searchable. When tracking is connected, it supplies check status.

`metadata.export_scan` consumes labelled chest groups and additional sources from `oot_rando.game.extra_sources.scan_world`. The export command below uses the local OotrR scanner to read the NUP. Keep game resources out of commits and label test fixtures as synthetic.

## Tests and Windows builds

```sh
python -m unittest discover -s tests -v
```

Tk tests are skipped when no display is available. Set `MAP_REQUIRE_DISPLAY=1` to require them, as the Windows workflow does.

Development takes place on `dev`. The **Windows portable** workflow runs tests on pull requests that touch code, tests, or build files. It runs the tests and builds the Windows x64 portable app automatically on `main`. A manual run or a pull request whose latest commit ends with `[preview]` also produces a build. Published versions are available under Releases.

Before building a release, set its tag in `map_oot_rando/VERSION`. **Publish Windows release** requires the selected build to contain that version.

[Architecture](docs/ARCHITECTURE.md) · [Progress](docs/PROGRESS.md) · [Decisions](docs/DECISIONS.md) · [Testing](docs/TESTING.md)

Test artifacts are available for 14 days and require a GitHub sign-in. [Windows x64 builds](https://github.com/Hylieno/Map-oot-rando/actions/workflows/windows.yml)

## Import a seed in the Windows portable app

Extract the ZIP and run `Map-oot-rando.exe`. **Importer mon jeu et ma seed…** opens a guide that asks for the game's updated `.nup` and the `checks.json` in the OotrR seed folder. Keep `manifest.json` and `tracking.json` beside `checks.json` for tracking. Click **Importer la carte** (Import map) to start the local scan. The portable app includes Python and the OotrR scanner.

Use **Carte → Enregistrer la carte…** (Map → Save map) to reopen the result later without rescanning the game. The welcome artwork is an original image generated for Map-oot-rando.

## Export OotrR check coordinates from the command line

Check out OotrR v0.8.8 at revision `1a01d6051f66ee8805205a39f9d9bca288aa8210` in a local copy of the OotrR repository. Install its dependencies with `python -m pip install -r /path/to/OotrR/requirements.txt`. [OotrR v0.8.8](https://github.com/Mozencaz/OotrR/releases/tag/v0.8.8)

From this repository, run the following commands with the updated local game NUP and the seed's `checks.json`. The tracker supports the logic in OotrR 0.8.0 and 0.8.4 through 0.8.8 seeds.

```sh
python -m map_oot_rando.export --ootrr "OotrR" --nup "game.nup" --checks "seed/checks.json" --output "kokiri.json"
python -m map_oot_rando kokiri.json
```

The exporter reads the game and catalogue locally and creates a new file. The map plots rooms and landmarks on the X/Z plane. Views without landmarks use a grid, including those in older JSON exports. Reimport the NUP and catalogue to refresh coordinates and add song markers to a saved map. Checks with unconfirmed positions remain searchable.
