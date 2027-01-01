# Viewer

A web page for looking at a 3DGeo-Tiles product, built on CesiumJS **1.148.1**. It needs no Cesium ion token. The browser needs WebGL and internet access to `cdn.jsdelivr.net`, where it loads CesiumJS from. The base map is Natural Earth II, which comes with CesiumJS.

## Run it

From the repository's folder:

```bash
pixi run 3dgeo-tiles serve build/<aoi_id>
```

Open <http://127.0.0.1:8080/>. Ctrl-C stops the server.

- **Which product:** `build/<aoi_id>` shows the newest product of a site. To see another one, give its own folder, `build/<aoi_id>/<product id>`.
- **Another port:** add `--port 8090`, for example. Two products can run side by side on two ports.
- **WSL2:** a browser on Windows can open the same address. If it can't, see [below](#if-localhost8080-does-not-answer-on-windows).
- **Who can reach it:** only your own computer, unless you change `--host`. The server is for looking at products, not for publishing them.
- **After a new build:** reload the page. The server tells the browser not to keep old files.

No product yet? [Getting started](../docs/GETTING-STARTED.md) builds a small one in under a minute.

## Use it

- **Move:** drag with the left button to pan, scroll or drag with the right button to zoom, and drag with the middle button (or Ctrl and the left button) to tilt.
- **View:** choose a viewpoint from the list. *Overview* fits the whole product in the window.
- **Layers:** turn each layer on and off.
- **Season:** moves the trees through the year, in a product built with `--season time-slider` ([seasons.md](../docs/seasons.md)).
- **Feature:** click a building, tree or road to list its properties. The full records are in the product's `metadata/features.parquet` ([PRODUCTS.md](../docs/PRODUCTS.md)).
- **Attribution:** the sources of the product, with their licences.

## Options in the web address

Add them after a `?`, with `&` between them: `http://127.0.0.1:8080/?view=overview&time=2026-06-21T02:00:00Z`.

| Option | Meaning | Default |
|---|---|---|
| `view=<id>` | Start at a viewpoint. The ids are in the site's viewpoints file (below) | The whole product |
| `time=<date and time>` | Where the sun stands, for example `2026-06-21T02:00:00Z`. The `Z` means UTC | 20 March 2026, about 11:00 by the sun at the site |
| `season=<MM-DD>` | Start on this day of the year. `clock` follows the viewer's clock, and `off` leaves the trees uncoloured. [seasons.md](../docs/seasons.md) has more options for the trees | The peak of the autumn colours, or 1 January where there is no autumn |
| `sse=<number>` | How coarse a tile may look before a finer one replaces it, in pixels. A lower number shows more detail and is slower | 16 |
| `tileset=<address>` | Another `tileset.json` to show | `tiles/tileset.json` |
| `bench=1` | Measure how fast the product draws ([below](#measure-the-speed)) | Off |
| `test=1` | Gives the automated checks a way in, as `window.__test` | Off |

## Viewpoints for your own site

A site gets its own viewpoints from `viewer/viewpoints/<aoi_id>.json`. **Without that file, the list shows the viewpoints of Kaiapoi**, which are of no use elsewhere: choosing one flies the camera to Kaiapoi.

To add a file:

1. Copy one that exists, such as `viewer/viewpoints/porirua.json`, to `viewer/viewpoints/<aoi_id>.json`, and change its `aoi_id`.
2. Give each viewpoint an `id`, a `name`, a `type` (any word; it is shown after the name), and the position of the camera:
   - `lon` and `lat` in degrees;
   - `height` in metres **above the ellipsoid**, not above sea level;
   - `heading` in degrees (0 is north, 90 is east);
   - `pitch` in degrees (0 is level, −90 is straight down).
3. Add the `aoi_id` to the list in `viewer/viewpoints/index.json`.

## Measure the speed

`?bench=1` times a product in your own browser. The project aims for at least 45 frames a second on a fast desktop graphics card, an RTX 5070 ([ADR 0101](../docs/decisions/0101-vegetation-detail-distance.md)).

1. Serve the product, and open the viewer with `?bench=1` in Chrome or Edge.
2. Close other tabs, and keep the window at one size. Both change the result.
3. Wait for the table. For each viewpoint, the page waits until the tiles have loaded, then draws 90 frames and times them. It does all of them twice, the second time in reverse order.
4. **Copy results** copies the numbers as JSON, with the name of the graphics card and the size of the window.

It needs viewpoints on the site itself (above). Without them it times the views of Kaiapoi, and the page warns you: those numbers mean nothing for your site. Compare two products only on the same computer, window size and viewpoints.

| Option | Meaning | Default |
|---|---|---|
| `views=<id,id,...>` | Which viewpoints to time | All |
| `limit=<n>` | Only the first n | No limit |
| `rounds=<n>` | How often to go through them | 2 |
| `frames=<n>` | Frames for each viewpoint and round. The first third isn't counted | 90 |

## If `localhost:8080` does not answer on Windows

WSL2 (NAT mode) forwards Windows `localhost` to sockets bound to `127.0.0.1` or `0.0.0.0`
inside WSL. If the forwarding is missing, bind to all interfaces and use the WSL address instead:

```bash
pixi run 3dgeo-tiles serve build/<aoi_id> --host 0.0.0.0 --port 8080
hostname -I | cut -d' ' -f1     # e.g. 172.19.224.3 (changes after a reboot)
```

Then open `http://<that address>:8080` on the Windows desktop. Other computers on your network may now be able to open the page too, so go back to the normal command when you are done.

## Automated checks

`pixi run test-viewer` runs `packages/core/tests/viewer` with headless Chromium
(SwiftShader WebGL): it loads the product, checks there are no console errors, picks
buildings by projecting their roof centres to the screen, and takes screenshots from every
viewpoint. Set `THREEDGEO_SCREENSHOT_DIR` to keep the screenshots. First-time setup:
`pixi run playwright-install` (and once, with sudo, the system libraries:
`sudo $(pixi run which python) -m playwright install-deps chromium`).

## Files

| File | What it is |
|---|---|
| `index.html`, `app.js`, `style.css` | The page |
| `season.js` | The **Season** panel and the colours of the trees |
| `bench.js` | The timing behind `?bench=1` |
| `viewpoints.json` | Viewpoints of the first site, Kaiapoi, written by `scripts/propose_viewpoints.py` |
| `viewpoints/` | Viewpoints of the other sites |
| `gallery/`, `building-gallery/` | Pages that show the [plant library](../docs/catalogue/vegetation-gallery.md) and the [building styles](../docs/catalogue/building-gallery.md) |
