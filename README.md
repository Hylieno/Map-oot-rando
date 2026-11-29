# Map-oot-rando

Map-oot-rando is a local interactive map for the Ocarina of Time Remake Randomizer (OotrR). It covers Kokiri Forest, the Lost Woods, the Sacred Forest Meadow, Hyrule Field, Kakariko Village, the Graveyard, Death Mountain Trail, Goron City, Dodongo's Cavern, Death Mountain Crater, and the Fire Temple, with additional areas described below.

From the welcome screen, import your game and seed or open a saved map through **Carte** (Map). The app reads OotrR check states from game memory or a save file. Checks with unconfirmed positions are still searchable.

[Download the Windows x64 portable release](https://github.com/Hylieno/Map-oot-rando/releases/latest)

This guide is in English. Button and menu names are shown as they appear in the French desktop app.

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

Field Atlas plans load automatically and are cached for offline use. When a saved map opens, the app selects the Field Atlas plan for the current view or uses a matching schematic when no plan is available. Older Questfern and custom backgrounds switch to the current plan when reopened. The Hyrule overview illustration is by Nintendúo and is published by Field Atlas. Ocarina Atlas uses the same illustration. [Field Atlas](https://oot.gousse.cool/) · [Ocarina Atlas](https://github.com/antonioalvromero/Ocarina-Atlas)

Arrow markers on the Hyrule overview open a menu. In a narrow window, **Zones voisines** (Nearby areas) groups the destinations that usually appear in the map toolbar, and the tracking controls can wrap onto their own line. Kokiri links to the village, the bridge, and the Dream World. Hyrule Castle Town links to the Temple of Time and the Chamber of Sages.

Choose Child or Adult before opening an area. Hover over a marker to show its name above the map. Reimporting the same seed keeps the selected view when it is still available, as well as your age-following preference. While the tracker reconnects, the map keeps the last verified check states, even if the game is briefly writing the save file. The tracking bar shows the last synchronization time.

### Kokiri, the Lost Woods, and Zora's River

In the Lost Woods, the gold line traces the normal route from Kokiri Forest to the Sacred Forest Meadow. Arrows show the direction and crosses mark the nine exits that return to Kokiri. Reimport your game and seed to add these crosses to an older saved map. Passage markers show where Link appears and cover the western branch and its checks near the bridge.

From Hyrule Field, the forest entrance opens the Kokiri Bridge view at Link's arrival point. The passages from the field to Hyrule Castle Town, Kakariko Village, Zora's River, and Gerudo Valley also show their arrival points. The underground Business Scrub chest appears at its grotto entrance.

The Lost Woods shortcut markers open Goron City and Zora's River, with return passages into the woods. A gold ring shows where Link arrives. In Goron City, the map shows both arrivals from the game. When a check and a passage overlap, click the marker to choose between them.

Zora's River links to Hyrule Field and shows its child and adult checks. Grotto chests and pots appear at their entrances. The river connects to Zora's Domain, where the map includes shop shelves and the diving minigame. The adult variants share a view. Passages from the Domain to the river, Zora's Fountain, and Lake Hylia show their arrival points.

Zora's Fountain has a Field Atlas plan for each age and a passage marker for checks behind the wall. The adult view connects to the Ice Cavern, which has its own plan. Each of the two passages has a separate arrival point.

### Forest dungeons, Kakariko, and the Graveyard

As a child, enter Inside Jabu-Jabu's Belly from Zora's Fountain. Field Atlas covers its three floors. Barinade, the heart container, and the pots in the boss room have a dedicated schematic. Markers for the drops, Big Octo's lift, and Barinade's door connect all four views.

Kokiri Forest links to Inside the Deku Tree, which has five plans including the entrance hall, plus an arena view for Gohma. The Kokiri passage shows arrival points in both directions. From the Sacred Forest Meadow, the Forest Temple also has five Field Atlas plans and a dedicated Phantom Ganon arena.

From Kakariko Village, the Bottom of the Well has two plans and preserves the selected age when returning to the village. The Graveyard links to the Shadow Temple. Its four floors and Bongo Bongo's arena are available in the floor selector. Passage markers connect the floors and arena, and an arrow on the fourth basement level traces the boat route.

The two Deku Theater rewards share a marker at the entrance. In the Sacred Forest Meadow, two underground chests are marked at their grotto entrances, and check details retain the chest's XYZ coordinates.

Kakariko's adult and post-burning variants share the same icon-free background, with separate checks for each variant. The Graveyard also has its own Field Atlas plan. [Kakariko Village](https://oot.gousse.cool/kakariko-village) · [Graveyard](https://oot.gousse.cool/graveyard)

Use **Souterrains** (Underground) to open schematic views for underground checks. Search results show the check's destination view. Selecting a result centers its marker while the background loads. If its position is unknown, the selection opens its area when available.

As an adult, the Kakariko windmill passage opens Dampé's grave in the underground Graveyard view and shows arrivals in both directions. This view shows both race routes and their legend. The grave marker connects the surface to the race start, and the return marker leads back to the Graveyard. Reimport your game and seed to add these passages and routes to an older saved map.

### Death Mountain and the Fire Temple

Death Mountain Trail is accessible from Kakariko Village. Its background is aligned for both ages, and **Souterrains** opens its grotto checks. Passages between Kakariko, the Graveyard, Death Mountain Trail, Goron City, and Death Mountain Crater show their arrival points. [Death Mountain Trail](https://oot.gousse.cool/death-mountain-trail)

From Death Mountain Trail, Goron City offers four galleries and a grotto schematic. Its floor selector limits markers to the current floor. Dodongo's Cavern has separate backgrounds for the ground and upper floors, plus a schematic that shows the boss and heart container separately. [Goron City](https://oot.gousse.cool/goron-city) · [Dodongo's Cavern](https://oot.gousse.cool/dodongos-cavern)

Death Mountain Crater connects the trail to the ground floor of Goron City. The Business Scrub is on the child map, and underground checks are under **Souterrains**. The crater leads to the Fire Temple. Its five levels use Field Atlas plans and a floor selector. Volvagia and the heart container have a separate schematic. [Death Mountain Crater](https://oot.gousse.cool/death-mountain-crater) · [Fire Temple](https://oot.gousse.cool/fire-temple)

Checks outside a background are still in the check list. Selecting one shows its actual position. Enable **Afficher les checks hors du fond** (Show checks outside the map background) to show them all together.

### Hyrule Castle Town and Ganon's Castle

Hyrule Castle Town is accessible from Hyrule Field and has a separate plan for each age. Its games, shops, and guardhouse use their in-game positions. As a child, the town leads to Hyrule Castle. The outskirts have a map, and Zelda's Letter and the courtyard crates have their own schematic.

As an adult, the town leads to the outside of Ganon's Castle. The castle selector also opens the collapse schematic, where the four pots from the catalogue appear. The entrance marker leads inside. Use the floor selector to switch between the six trials, the tower, and Ganondorf's room. These schematics use in-game landmarks.

Trial routes also appear in saved maps that include the original door and barrier landmarks. For exports made before the door landmarks were available, the six trial barriers and the tower barrier are sufficient when their coordinates match the game. From Ganondorf's room, the passage opens the collapse scene at the starting point of the escape. Arrows trace Zelda's path. The exit opens Ganon's arena at its arrival point, and Link tracking can follow these scene changes.

### Gerudo Valley, the desert, and the Spirit Temple

Hyrule Field links to Gerudo Valley at both ages. Its Field Atlas plan loads automatically. Grotto checks appear at the entrance, with item coordinates shown in the check details. The western passage from the adult valley leads to Gerudo's Fortress. Both horseback archery prizes appear at the organizer, and the Gerudo Membership Card may appear near each cell.

Gerudo Training Ground is accessible from the fortress. Its schematic shows the game's rooms. The floor selector opens the walkway above the maze, where the hidden ceiling chest is located. The alcove marker links the two views at its entrance. The upper view also shows the scarecrow. Searching for the chest near the scarecrow or the freestanding key opens the floor identified by OotrR and shows the relevant sector in the details.

The northwest fortress gate leads to the Haunted Wasteland. Its schematic shows the ruins, checks, and the guide's route from the game scene. Passages between the valley, the fortress, the Training Ground, the Haunted Wasteland, and the Desert Colossus show their arrival points.

The western passage from the Haunted Wasteland leads to the Desert Colossus at both ages. Its Field Atlas plan loads automatically, and the underground chest appears at the grotto entrance. The Colossus leads to the Spirit Temple through the main entrance and the two hand passages. A gold ring marks Link's arrival in both directions. The Sacred Forest Meadow and Lake Hylia passages to their temples also show arrival rings.

The Spirit Temple has four Field Atlas backgrounds and two schematics for the corridor and Twinrova's arena. Clickable markers connect floors through the game's climbable walls and doors. Reimport your game and seed to add these markers to a saved map.

The arena portal offers both cutscene routes. A direct return to the adult Colossus or a return via the Chamber of Sages shows the arrival point of the Requiem of Spirit. The Gohma, King Dodongo, and Barinade portals show their arrival points at Kokiri, Death Mountain Trail, and Zora's Fountain. The adult temple portals show the returns for Phantom Ganon, Volvagia, Morpha, and Bongo Bongo. Their menus show cutscene stops, including Volvagia's route through Kakariko and the Chamber of Sages before the crater.

### Lake Hylia and the Water Temple

Lake Hylia has a Field Atlas plan. Reach it from Hyrule Field or Gerudo Valley at either age, or from Zora's Domain as a child. Link tracking can switch from Hyrule Field to the lake while the game keeps the same scene loaded.

As an adult, the submerged passage opens the second floor of the Water Temple. The four Field Atlas plans include Morpha's room north of the ground floor. Link tracking switches to that plan in the approach corridor. Imported chests and Skulltulas listed in the game's floor table appear on their corresponding Field Atlas plans.

### Temple of Time, Dream World, and Lon Lon Ranch

The Temple of Time is accessible from Hyrule Castle Town at both ages. The town passages to Hyrule Castle and Ganon's Castle show arrival points. On the Temple of Time map, the sword pedestal opens the Chamber of Sages. The marker at the center of the platform returns to the temple. Both views show the cutscene arrival points.

Link's bed in Kokiri Forest opens the Dream World map. At the museum, the organizer marker offers a return to Kokiri or entry to the boss challenge's waiting room. These passages show their in-game arrival points, including the waiting room entrance. The ten challenge chests share a marker. Click it to choose a chest.

The Dream World selector opens 25 boss arenas. The schematics show the challenge and rematch arrival points. Link tracking can open the current arena and display his position. Reimport your game and seed to add these views to a saved map. Ganondorf's arena and rematch show the 80 tiles from the original layout.

Lon Lon Ranch is accessible from Hyrule Field at both ages. Talon's cucco minigame appears in the child view. Link tracking switches between the ranch and the field at the gate.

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

[Architecture](docs/ARCHITECTURE.md) · [Progress](docs/PROGRESS.md) · [Decisions](docs/DECISIONS.md) · [Testing](docs/TESTING.md)

Test artifacts are available for 14 days and require a GitHub sign-in. [Windows x64 builds](https://github.com/Hylieno/Map-oot-rando/actions/workflows/windows.yml)

## Import a seed in the Windows portable app

Extract the ZIP and run `Map-oot-rando.exe`. **Importer mon jeu et ma seed…** opens a guide that asks for the game's updated `.nup` and the `checks.json` in the OotrR seed folder. Keep `manifest.json` and `tracking.json` beside `checks.json` for tracking. Click **Importer la carte** (Import map) to start the local scan. The portable app includes Python and the OotrR scanner.

Use **Carte → Enregistrer la carte…** (Map → Save map) to reopen the result later without rescanning the game. The welcome artwork is an original image generated for Map-oot-rando.

## Export OotrR check coordinates from the command line

Check out revision `d3fe85e79e31000ce4aeae268c5152608d17419e` in a local copy of the OotrR repository. Install its dependencies with `python -m pip install -r /path/to/OotrR/requirements.txt`. [OotrR repository](https://github.com/Mozencaz/OotrR)

From this repository, run the following commands with the updated local game NUP and the seed's `checks.json`. The tracker supports the logic in OotrR 0.8.0, 0.8.4, and 0.8.5 seeds.

```sh
python -m map_oot_rando.export --ootrr "OotrR" --nup "game.nup" --checks "seed/checks.json" --output "kokiri.json"
python -m map_oot_rando kokiri.json
```

The exporter reads the game and catalogue locally and creates a new file. The map plots rooms and landmarks on the X/Z plane. Views without landmarks use a grid, including those in older JSON exports. Reimport the NUP and catalogue to refresh coordinates and add song markers to a saved map. Checks with unconfirmed positions remain searchable.
