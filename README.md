# fo76map: Fallout 76 interactive map

A fan-made interactive map of Appalachia (Fallout 76). It's a **single static HTML page** with no backend, served by GitHub Pages.

**Live:** https://hanks42.github.io/fo76map/

![Screenshot: the map with the Pipe Run Route layer on](docs/screenshot.jpg)

> ⚠ Work in progress: the map isn't complete yet. Ideas, corrections and new layers are welcome:
> **[open an issue](https://github.com/hanks42/fo76map/issues)** or send a pull request.

## Features

- The in-game paper map, Burning Springs update (4096 × 4096). You can pan, zoom (mouse wheel or pinch) and fit the whole map.
- Search box that finds any marker on any layer and opens its popup.
- Every marker has a popup with its region, notes, a wiki link and a source link.
- Click empty map to copy that spot's pixel coordinates, which is handy for adding data.
- The URL keeps a **permalink** of the active layers, the fast-travel style and the current view.

| Layer | Default | Markers | Source |
|---|---|---|---|
| Fast travel locations | on | 428 map markers. A **Dots / Game icons** switch shows the in-game icon for each location type, with a legend. | [Nukapedia: Fallout 76 world map](https://fallout.fandom.com/wiki/Fallout_76_world_map) |
| Spices | off | 27 locations, 55 spices | [Nukapedia: Spices](https://fallout.fandom.com/wiki/Spices) |
| Military grade duct tape | off | 10 locations, 17 rolls | [Nukapedia: Military grade duct tape (Fallout 76)](https://fallout.fandom.com/wiki/Military_grade_duct_tape_(Fallout_76)) |
| Unusual Pipe (The Pipe) | off | 69 random-encounter spawn points at 63 locations | [Nukes & Dragons: Unusual Pipe](https://nukesdragons.com/fallout-76/db/world-objects/unusual-pipe) |
| Pipe Run Route | off | 12 numbered stops (14 spawns) joined by a dashed route | [r/fallout76casual: "The Pipe Run Route"](https://www.reddit.com/r/fallout76casual/comments/1ww3p93/the_pipe_run_route/) |
| Squirrels | off | 267 spawn groups (760 spawn points) at 181 locations | [Nukes & Dragons: Squirrels](https://nukesdragons.com/fallout-76/db/npcs/squirrels) |
| Possums (opossums) | off | 261 spawn groups (750 spawn points) at 181 locations | [Nukes & Dragons: Opossums](https://nukesdragons.com/fallout-76/db/npcs/opossums) |
| Prickeye plants | off | 107 plants in 40 clusters at 20 locations (Burning Springs) | [Nukes & Dragons: Prickeye Plant](https://nukesdragons.com/fallout-76/db/flora/prickeye-plant), cross-checked with [Nukapedia: Prickeye plant](https://fallout.fandom.com/wiki/Prickeye_plant) |

## Quick start

To view it locally, the map image and icons must load next to the page, so serve the folder:

```bash
git clone https://github.com/hanks42/fo76map.git && cd fo76map
python3 -m http.server 8000      # then open http://localhost:8000/
```

Opening `index.html` directly from disk mostly works too. Leaflet comes from the unpkg CDN, so you need to be online.

## Repository layout

```
index.html                              the whole site (generated; see "Rebuild")
FO76_Map_Burning_Springs_Update.webp    base map image (4096x4096)
icons/                                  81 fast-travel icons (40x40 PNG)
tools/                                  build script, page template, layer data, data fetchers, tests
docs/                                   README assets
AGENTS.md                               detailed developer / AI-agent guide (architecture, data, recipes)
```

## Rebuild

`index.html` is generated from `tools/template.html` plus the data in `tools/`. Don't hand-edit `index.html`.
Edit the template or the data, then run:

```bash
python3 tools/build.py            # regenerates index.html (Python 3, standard library only)
python3 tools/build.py --check    # fails if index.html is out of date
```

To run the tests (Playwright + headless Chromium):

```bash
pip install playwright && python3 -m playwright install chromium
python3 tools/tests/test_site.py                                   # local copy
python3 tools/tests/test_site.py https://hanks42.github.io/fo76map/   # live site
```

How to add a new layer, where every coordinate comes from, and the project rules are all in **[AGENTS.md](AGENTS.md)**.

## Deploy

GitHub Pages serves the `main` branch root. Push to `main` and the site updates in about a minute; nothing else is needed.

## Credits & disclaimer

- Map art: Bethesda Softworks (in-game paper map), via [The Independent Fallout Wiki](https://fallout.wiki/wiki/File:FO76_Map_Burning_Springs_Update.webp).
- Locations, spices, duct tape and map icons: [Nukapedia (Fallout Wiki on Fandom)](https://fallout.fandom.com/).
- Unusual Pipe, Prickeye plant, squirrel and opossum positions: [Nukes & Dragons](https://nukesdragons.com/fallout-76/db/).
- Pipe run route: [r/fallout76casual](https://www.reddit.com/r/fallout76casual/comments/1ww3p93/the_pipe_run_route/).
- Built with [Leaflet](https://leafletjs.com).

Fallout and Fallout 76 are trademarks or registered trademarks of Bethesda Softworks LLC, a ZeniMax Media company.
Map art © Bethesda Softworks. This is a fan-made project and is not affiliated with or endorsed by Bethesda Softworks.

Code is under the [MIT License](LICENSE). Third-party data and art remain their owners'.
