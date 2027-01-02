# Shared international looks (first ten packs)
27 shared looks in `shared.json`; 116 of the 446 pack looks are now `use` entries (105 `intl-` looks, Canterbury's ten older looks, and `block-workshop` in New South Wales, which was the same building without the prefix). All ten packs pass the checker; no class lost a look, because no pack had two ids that merged into one.
## Shared looks: class, packs using it, old ids merged in
- `intl-precast-slab-block` (apartment_block, 3): precast-panel-slab-block
- `intl-precast-apartment-block` (apartment_block, 1): precast-panel-apartment-block
- `intl-glazed-apartment-block` (apartment_block, 1): same id
- `intl-rainscreen-apartment-block` (apartment_block, 1): same id
- `intl-metal-clad-retail-shed` (shop_office_lowrise, 8): metal-clad-retail-box, metal-retail-shed, retail-shed, retail-shed-metal
- `intl-precast-retail-box` (shop_office_lowrise, 4): concrete-glass-retail, tilt-slab-retail, tilt-slab-retail (nzl)
- `intl-big-box-store` (shop_office_lowrise, 2): big-box-retail
- `intl-glazed-showroom` (shop_office_lowrise, 5): glazed-retail, glazed-retail (nzl)
- `intl-block-shop` (shop_office_lowrise, 1): block-strip-retail
- `intl-lowrise-office` (shop_office_lowrise, 1): glazed-lowrise-office
- `intl-curtain-wall-office` (commercial_midrise, 10): curtain-wall-office (nzl)
- `intl-precast-ribbon-office` (commercial_midrise, 10): precast-office, precast-ribbon-office (nzl)
- `intl-metal-panel-office` (commercial_midrise, 6): metal-panel-office (nzl)
- `intl-concrete-frame-office` (commercial_midrise, 1): same id
- `intl-midrise-hotel` (commercial_midrise, 1): same id
- `intl-curtain-wall-tower` (tower, 10): curtain-wall-tower (nzl)
- `intl-precast-office-tower` (tower, 7): precast-tower, ribbon-window-tower
- `intl-precast-residential-tower` (tower, 5): concrete-tower-block, precast-tower, precast-tower (nzl)
- `intl-glass-condo-tower` (tower, 1): same id
- `intl-rainscreen-tower` (tower, 1): same id
- `intl-steel-portal-shed` (industrial_shed, 10): steel-shed (nzl)
- `intl-tilt-slab-warehouse` (industrial_shed, 10): precast-concrete-warehouse, precast-warehouse, tilt-slab-warehouse (nzl)
- `intl-block-workshop` (industrial_shed, 6): block-workshop (aus), block-workshop (nzl)
- `intl-distribution-shed` (industrial_shed, 2): dark-clad-distribution-shed, logistics-box
- `intl-flat-roof-metal-hall` (industrial_shed, 1): flat-metal-clad-hall
- `intl-shed-with-office-annex` (industrial_shed, 1): steel-shed-office-annex
- `intl-steel-farm-shed` (farm_building, 7): metal-farm-shed, sheet-farm-shed
## How it was done
- By script (`share.py`, in the scratch directory): commonest wall material, window shape, door and roof form; median sizes and window figures; palettes are the packs' colours with near-equal colours joined (at most six). Fixed by hand: metal retail shed is `metal_ribbed` (three packs had `metal_panel`); big-box store is `concrete_panel` (the Midwest copy was concrete block); distribution shed is `metal_ribbed` (the German copy was `metal_panel`).
- `intl-precast-tower` was two buildings: ribbon-window office towers (deu, esp) went to `intl-precast-office-tower`; towers with separate windows (lux, usa, and nzl `precast-tower`, gbr `concrete-tower-block`) to `intl-precast-residential-tower`.
- Override `typical` on 29 entries, set where storeys differ by over a quarter, the footprint by over a half, or the roof form differs. Examples: curtain-wall tower 26 storeys, but 35 aus, 40 can, 12 gbr, lux, nzl; tilt-slab warehouse 60 by 42 m, but 120 by 70 can, 150 by 80 usa, 60 by 100 bra, and a low gable in aus, bra, nzl; metal retail shed flat-roofed in che, deu, lux; block workshop flat in can, usa.
- Override `wall_palette` on 3 entries: the distribution shed (pale in deu, dark in gbr) and Luxembourg's dark farm shed. Override `note` carries each pack's old catalogue evidence for the look (how its weight was set), since the catalogue entry is removed, plus the pack's old note.
- Left regional: nothing with an `intl-` id. Not touched, though close to shared looks: nzl `farm-shed` and aus `corrugated-machinery-shed` (near `intl-steel-farm-shed`), esp `med-block-workshop`, nzl `block-shop` and aus `block-shop-or-office` (near `intl-block-shop`), bra `torre-residencial-vidro` (near `intl-glass-condo-tower`), usa `metal-building-store`. The task did not list them and their packs treat them as regional.
## For the owner to look at
- Eleven shared looks are used by one pack only (three apartment blocks, block shop, low-rise office, concrete-frame office, mid-rise hotel, glass condo tower, panel-clad tower, flat-roof metal hall, shed with annex). They are generic buildings kept for later packs; any could go back to being regional.
- An override cannot remove a key: an entry that overrides `roof_form` to `flat` still inherits the shared `pitch_deg`. The checker accepts it. An override cannot change wall material, windows or roof materials, so regional differences there are lost (for example Swiss green roofs on the retail shed, the brick base on the gbr retail shed, concrete-block bases on some sheds).
- Canterbury ids changed for ten looks (for example `steel-shed` to `intl-steel-portal-shed`); anything that refers to the old ids needs updating. The per-region `<region>.report.md` files still name the old ids.
