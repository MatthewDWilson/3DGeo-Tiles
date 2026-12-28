# SPDX-License-Identifier: AGPL-3.0-or-later
"""The building style gallery (workstream I, ADR 0115 section 8): every look of every style
pack on a grid, for review.

A static folder, viewable with no server-side code (``docs/catalogue/building-gallery.md``):

- ``models/<pack id>.glb``: one glTF per pack. Each look stands as its *typical* building
  (ADR 0115, ``typical``: storeys, width, depth, roof form), once per wall colour shown.
- ``gallery.json``: the layout of each pack and every look's record, read by the page.
- the page (``viewer/building-gallery/``): CesiumJS, no base map, the viewer's fixed sun.

**This is a preview, not the products' facade renderer.** That renderer (workstream H) does
not exist yet. Here each wall is drawn by :func:`preview_cell`: one bay by one storey with
the look's wall material, window, frame and trim in their final colours. Roofs use today's
generated roof textures (the material's ``legacy_pattern``), tinted as products tint them.
Shapes come from :mod:`three_dgeo_tiles.buildings.templates`. ``gallery.json`` records
``renderer: "preview"`` so the page can say so.
"""

from __future__ import annotations

import io
import json
import shutil
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
from PIL import Image

from three_dgeo_tiles import __version__, textures
from three_dgeo_tiles.buildings import balcony as balcony_mod
from three_dgeo_tiles.buildings import packs as packs_mod
from three_dgeo_tiles.buildings import porch as porch_mod
from three_dgeo_tiles.buildings import roofs as roofs_mod
from three_dgeo_tiles.buildings import templates as tp
from three_dgeo_tiles.buildings import walls as walls_mod
from three_dgeo_tiles.buildings.looks_colour import TRIM_DEFAULT, hex_of, rgb_of, shifted, tone
from three_dgeo_tiles.gltf.writer import MaterialSpec, PrimitiveSpec, TextureSpec, build_glb

FloatArray = npt.NDArray[np.float64]

GALLERY_FORMAT = 1
#: Where the gallery stands (lon, lat), as the tree gallery: the viewer's fixed sun lights
#: the south fronts, behind a camera looking north.
ANCHOR = (5.0, 45.0)
EARTH_RADIUS_M = 6_371_000.0
FIGURE_HEIGHT_M = 1.8
FIGURE_SPACE_M = 2.5
GAP_M = 5.0
ROW_GAP_M = 14.0
LABEL_DEPTH_M = 6.0
#: Wall colours shown per look (the heaviest of its palette).
COLOURS_PER_LOOK = 2
CELL_PX = 256
GLASS = (0.16, 0.21, 0.27)
#: Door leaf sizes by kind (width, height), where a look gives none.
DOOR_SIZES_M = {
    "single": (1.0, 2.1),
    "double": (1.8, 2.2),
    "glazed": (1.8, 2.3),
    "shopfront": (3.2, 2.6),
    "roller": (4.0, 4.2),
}
DOOR_FRAME_M = 0.14
PORCH_DEPTH_M = {
    "stoop": 1.2,
    "porch": 1.5,
    "veranda": 1.8,
    "recessed": 1.0,
    "canopy": 2.4,
    "arcade": 3.0,
}
STEP = (0.62, 0.61, 0.58)
#: Rows of the grid, and their headings.
ARCHETYPE_LABELS: dict[str, str] = {
    "detached_house": "Detached houses",
    "attached_house": "Terraces and row houses",
    "apartment_block": "Apartment blocks",
    "shop_office_lowrise": "Shops and low-rise commercial",
    "commercial_midrise": "Offices, mid-rise",
    "tower": "Towers",
    "industrial_shed": "Industrial",
    "farm_building": "Rural and farm",
    "civic": "Civic",
    "outbuilding": "Outbuildings",
    "residential": "Residential (other)",
    "commercial": "Commercial (other)",
    "industrial": "Industrial (other)",
    "other": "Other",
}
ROOF_TILE_M = {"corrugated": 1.2, "tile": 1.2, "membrane": 4.0, "gravel": 2.0}
PREVIEW_NOTE = (
    "Preview: walls are drawn by the gallery (one bay by one storey per look, in final "
    "colours); roofs use today's generated roof textures; doors, porches, verandas, "
    "balconies and eaves are simple blocks. The products' facade renderer (workstream H) "
    "will replace this drawing."
)


class GalleryError(ValueError):
    """The gallery cannot be built from the library."""


# -- colour ----------------------------------------------------------------------------------


# -- the preview cell --------------------------------------------------------------------------


def _wall_pattern(
    material: Mapping[str, Any], bay_m: float, storey_m: float, px: int, seed: int
) -> FloatArray:
    """(px, px) joint mask of the wall material over one bay by one storey: 0 on the face,
    up to 1 on a joint, groove or frame member. Repeats are snapped to whole numbers per
    bay and storey, so the cell tiles."""
    p = material["params"]
    gen = material["generator"]
    rng = np.random.Generator(np.random.PCG64(seed))
    v = (np.arange(px)[::-1, None] + 0.5) / px * storey_m  # metres up from the floor
    u = (np.arange(px)[None, :] + 0.5) / px * bay_m  # metres along the wall
    texel = max(bay_m, storey_m) / px

    def lines(coord: FloatArray, pitch: float, span: float, width: float) -> FloatArray:
        n = max(1, round(span / pitch))
        phase = (coord / (span / n)) % 1.0
        half = max(width, 1.5 * texel) / (span / n) / 2
        return ((phase < half) | (phase > 1 - half)).astype(np.float64)

    def bond(length: float, course: float, joint: float) -> FloatArray:
        rows = max(1, round(storey_m / course))
        cols = max(1, round(bay_m / length))
        row = np.floor(v / (storey_m / rows)).astype(int)
        horiz = lines(v, storey_m / rows, storey_m, joint) * np.ones_like(u)
        shift = (row % 2) * 0.5 * (bay_m / cols)
        phase = ((u + shift) / (bay_m / cols)) % 1.0
        half = max(joint, 1.5 * texel) / (bay_m / cols) / 2
        vert = ((phase < half) | (phase > 1 - half)).astype(np.float64)
        return np.maximum(horiz, vert)

    if gen == "boards" and p.get("direction") == "vertical":
        mask = lines(u, float(p["course_m"]), bay_m, 0.02) * np.ones_like(v)
    elif gen == "boards":
        mask = lines(v, float(p["course_m"]), storey_m, 0.012) * np.ones_like(u)
    elif gen == "brick":
        mask = bond(float(p["length_m"]), float(p["course_m"]), float(p["joint_m"]))
    elif gen == "ashlar":
        mask = bond(float(p["length_m"]), float(p["course_m"]), float(p["joint_m"]) * 1.5)
    elif gen == "rubble":
        mask = bond(float(p["stone_m"]) * 1.3, float(p["stone_m"]), float(p["joint_m"]))
        mask = np.clip(mask + 0.5 * (rng.random((px, px)) > 0.93), 0, 1)
    elif gen == "panels":
        pw, ph = p["panel_m"]
        mask = np.maximum(
            lines(u, float(pw), bay_m, float(p["joint_m"])) * np.ones_like(v),
            lines(v, float(ph), storey_m, float(p["joint_m"])) * np.ones_like(u),
        )
    elif gen == "ribs":
        n = max(1, round(bay_m / float(p["pitch_m"])))
        mask = (0.5 - 0.5 * np.cos(2 * np.pi * u / (bay_m / n))) * np.ones_like(v)
    elif gen == "timber_frame":
        mask = np.maximum(
            lines(u, float(p["bay_m"]), bay_m, float(p["post_m"])) * np.ones_like(v),
            lines(v, storey_m, storey_m, float(p["post_m"])) * np.ones_like(u),
        )
    elif gen in ("render", "curtain"):
        mask = np.zeros((px, px))
    else:
        raise GalleryError(f"no preview for the wall generator {gen!r}")
    return np.asarray(mask, dtype=np.float64)


def preview_cell(
    look: Mapping[str, Any],
    material: Mapping[str, Any],
    wall_colour: str,
    px: int = CELL_PX,
    seed: int = 0,
    window: bool = True,
) -> bytes:
    """One bay by one storey of ``look`` in ``wall_colour``, as a JPEG whose bottom row is
    the storey's floor: the wall material's pattern, the window with its frame and panes,
    and shutters where the look has them on most buildings. ``window=False`` gives the
    plain wall, for gables and for the bay a door stands in."""
    w = look["windows"]
    bay_m, storey_m = float(w["bay_m"]), float(w["storey_m"])
    wall = rgb_of(wall_colour)
    rng = np.random.Generator(np.random.PCG64(seed + 7))
    joint = shifted(wall, float((material.get("joint") or {}).get("lightness", 0.0)))
    mask = _wall_pattern(material, bay_m, storey_m, px, seed)
    grain = 1.0 + 0.035 * (rng.random((px, px)) - 0.5)
    rgb = np.empty((px, px, 3))
    for c in range(3):
        rgb[..., c] = (wall[c] * (1 - mask) + joint[c] * mask) * grain
    v = (np.arange(px)[::-1, None] + 0.5) / px * storey_m
    u = (np.arange(px)[None, :] + 0.5) / px * bay_m
    if material["generator"] == "curtain":
        mullion = shifted(wall, -0.1)
        pm, ph = material["params"]["panel_m"]
        m_w = float(material["params"]["mullion_m"])
        nu, nv = max(1, round(bay_m / float(pm))), 1
        on = (np.abs(((u / (bay_m / nu)) % 1.0) - 0.5) > 0.5 - m_w / (bay_m / nu)) | (
            np.abs(((v / (storey_m / nv)) % 1.0) - 0.5) > 0.5 - m_w / (storey_m / nv)
        )
        spandrel = (v < 0.9) * np.ones_like(u) > 0
        for c in range(3):
            glass = GLASS[c] * (0.9 + 0.2 * (v / storey_m)) * np.ones_like(u)
            body = np.where(spandrel, wall[c] * 0.75 + GLASS[c] * 0.25, glass)
            rgb[..., c] = np.where(on, mullion[c], body)
        _ = ph
    elif window and w["shape"] != "none" and w["width"] > 0 and w["height"] > 0:
        ww, wh = float(w["width"]) * bay_m, float(w["height"]) * storey_m
        sill = min(float(w["sill_m"]), storey_m - wh - 0.05)
        u0, u1 = (bay_m - ww) / 2, (bay_m + ww) / 2
        v0, v1 = sill, sill + wh
        fr = float(w.get("frame_m", 0.06))
        frame = tone(w.get("frame") or look.get("trim"), wall, TRIM_DEFAULT)
        inside = (u >= u0) & (u <= u1) & (v >= v0) & (v <= v1)
        surround = (u >= u0 - fr) & (u <= u1 + fr) & (v >= v0 - fr) & (v <= v1 + fr)
        nx, ny = w.get("panes", [1, 1])
        bar = max(fr * 0.5, 1.2 * max(bay_m, storey_m) / px)
        bars = np.zeros((px, px), dtype=bool)
        for k in range(1, int(nx)):
            bars |= np.abs(u - (u0 + ww * k / nx)) < bar / 2
        for k in range(1, int(ny)):
            bars |= (np.abs(v - (v0 + wh * k / ny)) < bar / 2) & np.ones_like(u, dtype=bool)
        shade = 0.85 + 0.3 * (v - v0) / max(wh, 1e-6)  # darker at the sill
        for c in range(3):
            rgb[..., c] = np.where(surround, frame[c], rgb[..., c])
            rgb[..., c] = np.where(inside, GLASS[c] * shade, rgb[..., c])
            rgb[..., c] = np.where(inside & bars, frame[c], rgb[..., c])
        if float(w.get("shutters", 0.0)) >= 0.5:
            sw = min(ww / 2, (bay_m - ww) / 2 - 2 * fr)
            if sw > 0.1:
                shut = shifted(wall, -0.3)
                left = (u >= u0 - fr - sw) & (u < u0 - fr) & (v >= v0) & (v <= v1)
                right = (u > u1 + fr) & (u <= u1 + fr + sw) & (v >= v0) & (v <= v1)
                slat = 0.9 + 0.1 * (np.floor(v / 0.07) % 2)
                for c in range(3):
                    rgb[..., c] = np.where(left | right, shut[c] * slat, rgb[..., c])
    img = Image.fromarray((np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")
    out = io.BytesIO()
    img.save(out, "JPEG", quality=textures.JPEG_QUALITY, optimize=False)
    return out.getvalue()


# -- layout ------------------------------------------------------------------------------------


def drop_m(e: float, n: float) -> float:
    """How far the ground falls below the anchor's tangent plane at (e, n)."""
    return (e * e + n * n) / (2 * EARTH_RADIUS_M)


def look_colours(look: Mapping[str, Any], n: int = COLOURS_PER_LOOK) -> list[str]:
    """The look's ``n`` heaviest wall colours, heaviest first (ties by colour)."""
    pal = sorted(look["wall"]["palette"], key=lambda c: (-float(c["weight"]), c["colour"]))
    return [str(c["colour"]).lower() for c in pal[:n]]


def roof_material(look: Mapping[str, Any], k: int) -> str:
    """The roof material of the look's ``k``-th building: its materials in weight order,
    cycled, so a second material appears when the look has one."""
    names = sorted(look["roof"]["materials"], key=lambda m: (-look["roof"]["materials"][m], m))
    return str(names[k % len(names)])


def _plan_depth(t: Mapping[str, Any]) -> float:
    """The row depth a typical building needs: its depth, plus room for wings in front."""
    d = float(t["depth_m"])
    if t.get("plan", "rect") == "rect":
        return d
    proj = float(t["wing_m"][1]) if "wing_m" in t else tp.WING_SHARE[1] * d
    return d + 2 * proj


def pack_layout(pack: Mapping[str, Any]) -> dict[str, Any]:
    """Slots (one building each), row headings and the extent of a pack's grid. Rows run
    east; the first row is the southernmost, nearest the camera."""
    slots: list[dict[str, Any]] = []
    labels: list[dict[str, Any]] = []
    n0 = 0.0
    width = 0.0
    keys = [k for k in ARCHETYPE_LABELS if k in pack["looks"]]
    for key in keys:
        looks = pack["looks"][key]
        depth = max(_plan_depth(look["typical"]) for look in looks)
        e = 0.0
        row_n = n0 + LABEL_DEPTH_M + depth / 2
        for look in looks:
            t = look["typical"]
            for k, colour in enumerate(look_colours(look)):
                w = float(t["width_m"])
                slots.append(
                    {
                        "key": key,
                        "look": look["id"],
                        "colour": colour,
                        "variant": k,
                        "e": round(e + w / 2, 3),
                        "n": round(row_n, 3),
                        "width_m": w,
                        "depth_m": float(t["depth_m"]),
                        "front_m": round((_plan_depth(t) - float(t["depth_m"])) / 2, 3),
                    }
                )
                e += w + FIGURE_SPACE_M + GAP_M
            e += GAP_M  # a wider gap between looks
        labels.append(
            {
                "key": key,
                "label": ARCHETYPE_LABELS[key],
                "e": -4.0,
                "n": round(n0 + 1.0, 3),
                "count": len(looks),
            }
        )
        width = max(width, e)
        n0 += LABEL_DEPTH_M + depth + ROW_GAP_M
    return {"slots": slots, "labels": labels, "extent": [-6.0, 0.0, round(width, 3), round(n0, 3)]}


# -- geometry ----------------------------------------------------------------------------------


def _gltf(tri: FloatArray, e: float, n: float) -> tuple[FloatArray, FloatArray]:
    """Vertices and flat normals of local triangles (x east, y north, z up) placed at
    (e, n), in glTF axes (east, up, south)."""
    p = tri.reshape(-1, 3)
    east, north = p[:, 0] + e, p[:, 1] + n
    up = p[:, 2] - (east * east + north * north) / (2 * EARTH_RADIUS_M)
    pos = np.column_stack([east, up, -north])
    nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
    nrm = np.repeat(np.column_stack([nrm[:, 0], nrm[:, 2], -nrm[:, 1]]), 3, axis=0)
    return pos, nrm


def _face(x0: float, x1: float, y: float, z0: float, z1: float) -> FloatArray:
    """A south-facing rectangle at ``y``."""
    a, b, c, d = (x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)
    return np.asarray([[a, b, c], [a, c, d]], dtype=np.float64)


def _prim(
    label: str,
    material: MaterialSpec,
    parts: list[tuple[FloatArray, FloatArray, FloatArray | None, tuple[int, int, int] | None]],
) -> PrimitiveSpec:
    pos = np.concatenate([p[0] for p in parts]).astype(np.float32)
    nrm = np.concatenate([p[1] for p in parts]).astype(np.float32)
    uv = None
    if parts[0][2] is not None:
        uv = np.concatenate([p[2] for p in parts if p[2] is not None]).astype(np.float32)
    col = None
    if parts[0][3] is not None:
        col = np.concatenate(
            [
                np.tile(np.asarray([*p[3], 255], dtype=np.uint8), (len(p[0]), 1))
                for p in parts
                if p[3] is not None
            ]
        )
    return PrimitiveSpec(
        positions=pos,
        indices=np.arange(len(pos), dtype=np.uint32),
        feature_ids=np.zeros(len(pos), dtype=np.uint32),
        material=material,
        label=label,
        normals=nrm,
        colors=col,
        texcoords=uv,
    )


def pack_glb(
    pack: Mapping[str, Any],
    materials: Mapping[str, Mapping[str, Any]],
    layout: Mapping[str, Any],
    key: str | None = None,
) -> tuple[bytes, list[dict[str, Any]]]:
    """The glTF of the pack's buildings (of one class row when ``key`` is given) and, per
    slot, what was drawn (heights and materials)."""
    looks = {(k, look["id"]): look for k, group in pack["looks"].items() for look in group}
    wall_parts: dict[tuple[str, str, str, bool], list[Any]] = {}
    roof_parts: dict[str, list[Any]] = {}
    detail_parts: list[Any] = []
    drawn: list[dict[str, Any]] = []
    for slot in layout["slots"]:
        if key is not None and slot["key"] != key:
            continue
        look = looks[(slot["key"], slot["look"])]
        t, w = look["typical"], look["windows"]
        eaves = int(t["storeys"]) * float(w["storey_m"])
        width, depth = float(t["width_m"]), float(t["depth_m"])
        form, pitch = str(t["roof_form"]), float(t.get("pitch_deg", 25.0))
        plan = str(t.get("plan", "rect"))
        wing = (float(t["wing_m"][0]), float(t["wing_m"][1])) if "wing_m" in t else None
        e, n = float(slot["e"]), float(slot["n"])
        rmat = roof_material(look, int(slot["variant"]))
        pattern = str(materials[rmat].get("legacy_pattern", "membrane"))
        pal = sorted(
            look["roof"]["fallback_palette"], key=lambda c: (-float(c["weight"]), c["colour"])
        )
        roof_colour = str(pal[int(slot["variant"]) % len(pal)]["colour"]).lower()
        mean = textures.roof_mean(pattern, 0)
        rgb = tuple(min(255, round(255 * c / mean)) for c in rgb_of(roof_colour))
        over = float(look["roof"].get("eaves_m", 0.0)) if form != "flat" else 0.0
        glazed = w["shape"] != "none" and w["width"] > 0 and w["height"] > 0
        # The roof's edge comes down past the wall top by the eaves' fall. Where that would
        # cut the top windows, the wall is carried up by the difference (a plain band).
        wall_top = eaves
        if over > 0 and glazed:
            sm = float(w["storey_m"])
            head = min(float(w["sill_m"]), sm * (1 - float(w["height"])) - 0.05) + sm * float(
                w["height"]
            )
            wall_top = eaves + min(0.9, max(0.0, tp.rise_m(over, pitch) - (sm - head - 0.05)))
        height = eaves
        wkey = (slot["key"], slot["look"], slot["colour"])
        blocks = tp.plan_blocks(width, depth, plan, wing)
        for cx, cy, bw, bd in blocks:
            shape = tp.template(bw, bd, wall_top, form, pitch)
            height = max(height, shape.height_m)
            walls = tp.moved(shape.walls, cx, cy)
            uv, _ = walls_mod.fitted_wall_uv(walls, 0.0, float(w["bay_m"]), float(w["storey_m"]))
            # No windows above the line where the roof slope begins (gables): plain wall.
            above = walls[:, :, 2].min(axis=1) >= wall_top - 1e-6
            for plain in (False, True):
                sel = above == plain
                if sel.any():
                    pos, nrm = _gltf(walls[sel], e, n)
                    wall_parts.setdefault((*wkey, plain), []).append(
                        (pos, nrm, uv[sel].reshape(-1, 2), None)
                    )
            roof = shape.roof
            if over > 0:  # the same roof planes, carried out past the walls
                low = wall_top - tp.rise_m(over, pitch)
                roof = tp.template(bw + 2 * over, bd + 2 * over, low, form, pitch).roof
            roof = tp.moved(roof, cx, cy)
            axis = np.asarray([1.0, 0.0] if bw >= bd else [0.0, 1.0])
            ruv = roofs_mod.roof_uv(roof, axis, ROOF_TILE_M[pattern])
            rpos, rnrm = _gltf(roof, e, n)
            roof_parts.setdefault(pattern, []).append((rpos, rnrm, ruv.reshape(-1, 2), rgb))
        wall_rgb = rgb_of(slot["colour"])
        trim = tone(look.get("trim"), wall_rgb, TRIM_DEFAULT)

        def add(tri: FloatArray, colour: Sequence[float]) -> None:
            dpos, dnrm = _gltf(tri, e, n)  # noqa: B023
            detail_parts.append((dpos, dnrm, None, tuple(round(255 * v) for v in colour)))

        x0, x1 = tp.front_span(width, plan, wing)
        xc, front = (x0 + x1) / 2, -depth / 2
        storey = float(w["storey_m"])
        door_colour = None
        door_w = 0.0
        if look.get("door"):
            door = look["door"]
            dpal = sorted(door["palette"], key=lambda c: (-float(c["weight"]), c["colour"]))
            door_colour = str(dpal[int(slot["variant"]) % len(dpal)]["colour"]).lower()
            kind = str(door.get("kind", "single"))
            dw0, dh0 = DOOR_SIZES_M[kind]
            door_w = min(float(door.get("width_m", dw0)), (x1 - x0) - 0.6)
            door_h = min(float(door.get("height_m", dh0)), eaves - 0.25)
            fr = DOOR_FRAME_M
            if glazed:
                # A window the door would cut is left out: the bays of the front wall that
                # the door stands in are covered with plain wall up to the first floor.
                mcx, mw = blocks[0][0], blocks[0][2]
                nb = max(1, round(mw / float(w["bay_m"])))
                bay = mw / nb
                sfit = wall_top / max(1, round(wall_top / storey))
                half = float(w["width"]) * bay / 2 + 0.25
                for b in range(nb):
                    bx0 = mcx - mw / 2 + b * bay
                    if (
                        abs(bx0 + bay / 2 - xc) < half + door_w / 2 + fr
                        and bx0 + bay > x0
                        and bx0 < x1
                    ):
                        patch = _face(
                            max(bx0, x0), min(bx0 + bay, x1), front - 0.015, 0, min(sfit, wall_top)
                        )
                        puv = np.stack(
                            [(patch[..., 0] - bx0) / bay, -patch[..., 2] / sfit], axis=-1
                        )
                        ppos, pnrm = _gltf(patch, e, n)
                        wall_parts.setdefault((*wkey, True), []).append(
                            (ppos, pnrm, puv.reshape(-1, 2), None)
                        )
            add(
                _face(xc - door_w / 2 - fr, xc + door_w / 2 + fr, front - 0.03, 0, door_h + fr),
                trim,
            )
            leaf = rgb_of(door_colour)
            add(_face(xc - door_w / 2, xc + door_w / 2, front - 0.06, 0, door_h), leaf)
            if kind in ("glazed", "shopfront"):
                g = 0.1
                add(
                    _face(xc - door_w / 2 + g, xc + door_w / 2 - g, front - 0.08, g, door_h - g),
                    GLASS,
                )
            elif kind == "double":
                add(_face(xc - 0.02, xc + 0.02, front - 0.08, 0, door_h), shifted(leaf, -0.15))
            if kind != "roller":
                add(
                    tp.box(
                        xc - door_w / 2 - 0.3, xc + door_w / 2 + 0.3, front - 0.6, front, 0, 0.14
                    ),
                    STEP,
                )
        porch = look.get("porch")
        if porch:
            kind = str(porch["kind"])
            pd = float(porch.get("depth_m", PORCH_DEPTH_M[kind]))
            if kind in porch_mod.KINDS:  # the products' limits (ADR 0141 and its amendment)
                pd = min(pd, porch_mod.MAX_DEPTH_M[kind])
                share = float(porch.get("width_share", porch_mod.WIDTH_SHARE[kind]))
                if kind in porch_mod.ENTRANCE_KINDS:
                    share = min(share, porch_mod.MAX_ENTRANCE_SHARE)
                asked = min((x1 - x0) * share, porch_mod.MAX_WIDTH_M[kind])
                pw = min(max(asked, porch_mod.MIN_WIDTH_M), x1 - x0)
            else:  # stoop and recessed: the gallery's own
                share = float(porch.get("width_share", 0.0))
                pw = min(max((x1 - x0) * share, door_w + 1.2), x1 - x0)
            px0, px1 = max(x0, xc - pw / 2), min(x1, xc + pw / 2)
            if px1 - px0 < pw - 1e-9:  # keep the full width against an end of the front
                px0, px1 = (x0, x0 + pw) if px0 == x0 else (x1 - pw, x1)
            top = min(storey, eaves) - porch_mod.HEAD_GAP_M
            if kind == "recessed":
                add(_face(px0, px1, front - 0.02, 0, top), shifted(wall_rgb, -0.3))
            elif kind == "stoop":
                add(tp.box(px0, px1, front - pd, front, 0, 0.45), STEP)
                add(tp.box(px0, px1, front - pd - 0.3, front - pd, 0, 0.3), STEP)
                add(tp.box(px0, px1, front - pd - 0.6, front - pd - 0.3, 0, 0.15), STEP)
            else:
                slab = rgb_of(roof_colour) if kind in ("porch", "veranda") else trim
                o = porch_mod.OVERSAIL_M
                add(tp.box(px0 - o, px1 + o, front - pd, front, top, top + porch_mod.SLAB_M), slab)
                if kind != "canopy":
                    posts = min(
                        porch_mod.MAX_POSTS,
                        max(2, round((px1 - px0) / porch_mod.POST_SPACING_M) + 1),
                    )
                    h = porch_mod.POST_M / 2
                    for k in range(posts):
                        x = px0 + (px1 - px0) * k / (posts - 1)
                        add(tp.box(x - h, x + h, front - pd, front - pd + 2 * h, 0, top), trim)
        balcony = look.get("balcony")
        if balcony and float(balcony.get("share", 0)) > 0 and int(t["storeys"]) > 1:
            # As the products draw it (ADR 0139): a house (few bays, one or two upper
            # storeys) gets one balcony over the door on the first upper floor; a block
            # gets one on every bay of every upper floor. ``share`` is the share of the
            # look's buildings with balconies, so the one building drawn here has them.
            bm = balcony_mod
            bays = max(1, round((x1 - x0) / float(w["bay_m"])))
            bay = (x1 - x0) / bays
            uppers = list(range(1, int(t["storeys"])))
            house = bays <= bm.HOUSE_MAX_BAYS and len(uppers) <= bm.HOUSE_MAX_UPPER_STOREYS
            enclosed = str(balcony.get("form", "open")) == "enclosed"
            if enclosed:
                bw = min(bm.ENCLOSED_WIDTH_BAYS * bay, bm.ENCLOSED_MAX_WIDTH_M, bay)
                bd = bm.ENCLOSED_DEPTH_M
            else:
                bw = bm.OPEN_WIDTH_BAYS * bay
                bd = bm.OPEN_DEPTH_HOUSE_M if house else bm.OPEN_DEPTH_BLOCK_M
            if house:
                k = min(bays - 1, max(0, int((xc - x0) // bay)))
                spots = [(uppers[0], x0 + bay * (k + 0.5))]
            else:
                spots = [(f, x0 + bay * (k + 0.5)) for f in uppers for k in range(bays)]
            rail = shifted(wall_rgb, -0.3 if sum(wall_rgb) > 1.2 else 0.3)
            for floor, bx in spots:
                z = floor * storey
                if enclosed:
                    add(
                        tp.box(
                            bx - bw / 2,
                            bx + bw / 2,
                            front - bd,
                            front,
                            z,
                            z + storey - bm.ENCLOSED_HEAD_GAP_M,
                        ),
                        rail,
                    )
                    continue
                add(tp.box(bx - bw / 2, bx + bw / 2, front - bd, front, z - bm.SLAB_M, z), STEP)
                add(
                    tp.box(
                        bx - bw / 2,
                        bx + bw / 2,
                        front - bd,
                        front - bd + bm.RAIL_THICK_M,
                        z,
                        z + bm.RAIL_M,
                    ),
                    rail,
                )
        drawn.append(
            {
                **slot,
                "height_m": round(height, 2),
                "eaves_m": round(eaves, 2),
                "roof_material": rmat,
                "roof_colour": roof_colour,
                "door_colour": door_colour,
            }
        )
    prims: list[PrimitiveSpec] = []
    for (key, look_id, colour, plain), parts in sorted(wall_parts.items()):
        look = looks[(key, look_id)]
        mat = materials[look["wall"]["material"]]
        cell = preview_cell(look, mat, colour, window=not plain)
        name = f"walls-{key}-{look_id}-{colour[1:]}" + ("-plain" if plain else "")
        spec = MaterialSpec(
            name, roughness=float(mat["roughness"]), texture=TextureSpec(cell, repeat=True)
        )
        prims.append(_prim(name, spec, parts))
    for pattern, parts in sorted(roof_parts.items()):
        spec = MaterialSpec(
            f"roofs-{pattern}",
            roughness=0.8,
            texture=TextureSpec(textures.roof(pattern, 0), repeat=True),
        )
        prims.append(_prim(f"roofs-{pattern}", spec, parts))
    if detail_parts:
        prims.append(_prim("details", MaterialSpec("details", roughness=0.7), detail_parts))
    return build_glb(prims, None), drawn


# -- the gallery -------------------------------------------------------------------------------


def _look_record(
    key: str,
    look: Mapping[str, Any],
    materials: Mapping[str, Mapping[str, Any]],
    described: Mapping[str, Any],
) -> dict[str, Any]:
    wall = look["wall"]
    wall_rgb = rgb_of(look_colours(look, 1)[0])
    return {
        "id": look["id"],
        "key": key,
        "label": look["label"],
        "weight": look["weight"],
        "eras": look.get("eras"),
        "note": look.get("note"),
        "when": look.get("when"),
        "wall_material": wall["material"],
        "wall_label": materials[wall["material"]]["label"],
        "wall_palette": wall["palette"],
        "trim": hex_of(tone(look.get("trim"), wall_rgb, TRIM_DEFAULT)),
        "windows": look["windows"],
        "roof_materials": {
            m: {"share": s, "label": materials[m]["label"]}
            for m, s in look["roof"]["materials"].items()
        },
        "roof_palette": look["roof"]["fallback_palette"],
        "eaves_m": look["roof"].get("eaves_m"),
        "door_palette": (look.get("door") or {}).get("palette"),
        "balcony": look.get("balcony"),
        "porch": look.get("porch"),
        "door_kind": (look.get("door") or {}).get("kind"),
        "base": look.get("base"),
        "typical": look["typical"],
        "shared": bool(look.get("shared")),
        "catalogue": dict(described),
    }


def build_gallery(
    out: Path, page_dir: Path, library: Path = packs_mod.LIBRARY_DIR
) -> dict[str, Any]:
    """Write the gallery of every pack in ``library`` into ``out`` and return
    ``gallery.json``'s content."""
    ids = packs_mod.check_library(library)
    if not ids:
        raise GalleryError("the library has no packs")
    materials = packs_mod.load_materials(library)
    catalogue = packs_mod.load_catalogue(library)
    out.mkdir(parents=True, exist_ok=True)
    (out / "models").mkdir(exist_ok=True)
    doc: dict[str, Any] = {
        "format": GALLERY_FORMAT,
        "library": packs_mod.LIBRARY_NAME,
        "version": packs_mod.library_version(library),
        "generator": f"3dgeo-tiles {__version__}",
        "renderer": "preview",
        "renderer_note": PREVIEW_NOTE,
        "anchor": {"lon": ANCHOR[0], "lat": ANCHOR[1]},
        "earth_radius_m": EARTH_RADIUS_M,
        "figure_height_m": FIGURE_HEIGHT_M,
        "figure_space_m": FIGURE_SPACE_M,
        "archetype_labels": ARCHETYPE_LABELS,
        "packs": {},
    }
    for pid in ids:
        pack = packs_mod.load_pack(pid, library)
        layout = pack_layout(pack)
        # one model per class row, so the page can show a row on its own
        glbs: dict[str, str] = {}
        drawn: list[dict[str, Any]] = []
        size = 0
        for key in dict.fromkeys(slot["key"] for slot in layout["slots"]):
            glb, part = pack_glb(pack, materials, layout, key)
            glbs[key] = f"models/{pid}-{key}.glb"
            (out / glbs[key]).write_bytes(glb)
            drawn += part
            size += len(glb)
        described = catalogue["packs"][pid]
        doc["packs"][pid] = {
            "id": pid,
            "name": pack["name"],
            "version": pack["version"],
            "description": pack.get("description"),
            "evidence": pack["evidence"],
            "licence": described.get("licence"),
            "credits": described.get("credits", []),
            "glbs": glbs,
            "bytes": size,
            "slots": drawn,
            "labels": layout["labels"],
            "extent": layout["extent"],
            "looks": {
                f"{key}/{look['id']}": _look_record(
                    key,
                    look,
                    materials,
                    described["looks"].get(look["id"])
                    or (catalogue.get("shared") or {}).get(look["id"])
                    or ((catalogue.get("national") or {}).get(pid[:3]) or {}).get(look["id"], {}),
                )
                for key, group in pack["looks"].items()
                for look in group
            },
            "no_lidar": pack.get("no_lidar", {}),
        }
    (out / "gallery.json").write_text(
        json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    for f in sorted(page_dir.iterdir()):
        if f.is_file():
            shutil.copyfile(f, out / f.name)
    return doc
