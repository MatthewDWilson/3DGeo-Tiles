# Landmark model policy: rights in buildings and in models of them

- **Status:** draft for the owner. Nothing here is in force until the owner approves it.
- **Date:** 23 December 2026. All sources were opened on that date ([Sources](#10-sources)).
- **Applies to:** a possible future stage that replaces the reconstructed shape of a famous
  building with a detailed third-party 3D model ("landmark replacement"). The stage does not exist
  yet (see [3D building reference](3d-buildings.md) and its
  [landmark table](3d-buildings-landmarks.md): 396 models surveyed). It also covers models that we
  make ourselves ([section 6.4](#64-models-we-make-ourselves),
  [ADR 0156](../decisions/0156-models-of-single-buildings.md)), added on 31 December 2026.
- **Not legal advice.** This page records what the project intends to publish and why. It was
  written by desk research, not by a lawyer. A lawyer should review it before any landmark stage
  ships in a commercial product ([section 9](#9-limits-and-open-questions)).

Words used for certainty throughout:

- **settled**: the statute or an official statement says so in plain words, and we read it;
- **varies**: the answer depends on the country;
- **untested**: no statute wording or court decision that we found deals with 3D models.

## 1. Summary and the recommended rule

### "We're safe if the building is old": half right

An old building clears **one** layer of rights out of several.

| Layer | Does "old" clear it? |
|---|---|
| Copyright in the building's design (the architect's) | **Yes**, once the term has run out. Usually the architect's life plus 70 years; 50 in some countries, 100 in Mexico ([section 3](#3-copyright-term-for-architecture)). In the United States, a building built before 1 December 1990 has no architectural-work copyright at all. |
| The architect's moral rights | **Mostly.** In most countries they end with the copyright. In France they never end. |
| Copyright and licence in the 3D model itself | **No.** A model of a 2,000-year-old ruin made last year is a new object with its own author, licence and provenance. This is where most candidate models fail ([section 6](#6-provenance-check-for-each-model)). |
| Modern parts of an old building | **No.** A new roof, a glass pyramid, a restoration design or a lighting scheme has its own, recent, author. |
| Cultural-heritage laws | **No, and this is the main catch.** Italy, Greece, Egypt and Mexico (at least) require permission, and often a fee, for commercial reproduction of monuments however old they are ([section 5.3](#53-cultural-heritage-laws-the-main-qualifier-to-old-is-safe)). |
| Trademarks, venue terms, owner policies | **No.** These depend on the owner, not on age. |
| Indigenous, sacred and security-sensitive sites | **No.** These are about respect and, in places, regulation. |

So: **"old" is necessary for most landmarks, but it is not enough.** The plain version of the
owner's reading is: *old building + clean model + no heritage-law country + no owner objection =
safe*.

### The rule: three checks, then the extras

A landmark model goes into published tiles only when **every** check passes. When a check fails
or is unknown, the project's own reconstructed building stays. Landmark replacement is **off by
default** and each landmark is listed by hand ([section 7](#7-how-this-applies-to-3dgeo-tiles-products)).

Apply these in order to one candidate model. Stop at the first "do not use".

1. **Is the model's licence one we can use?**
   - CC BY, CC0, Public Domain Mark, or an official open licence (for example PLATEAU's): go on.
   - Share-alike: **do not use**, in builds or in the library. The owner decided this on 30 December
     2026 (hub #65, [ADR 0156](../decisions/0156-models-of-single-buildings.md)), because the terms
     don't fit with OpenStreetMap's (ODbL).
   - Non-commercial: **do not use**. ADR 0156 allows only CC BY, CC0 and the public domain.
   - No-derivatives, view-only, store terms, or no stated licence: **do not use**.
2. **Did the uploader have the right to grant that licence?** ([section 6](#6-provenance-check-for-each-model))
   - Any red flag (game rip, map-service capture, re-upload, store asset) that evidence does not
     clear: **do not use**.
   - Provenance unknown: **do not use**. Unknown is not clean.
3. **Is the building's design free of copyright in the countries that matter?**
   - Every architect of the part shown died long enough ago for the longest term we care about
     (we use life + 70 as the default test, life + 100 for buildings in Mexico): go on.
     Life + 70 everywhere is a deliberate default: it is simpler than a term per country, and it
     protects a product that is used abroad.
   - Building in the United States, built before 1 December 1990: free in the United States; for
     publication elsewhere also check the architects' death years
     ([section 3.2](#32-the-united-states-1-december-1990)).
   - Still in copyright: **do not use**, unless (a) the rights holder gives written permission,
     or (b) the building is in a country whose freedom of panorama plainly reaches 3D models and
     commercial use, and a lawyer has confirmed it (today only Japan looks close;
     [section 4](#4-freedom-of-panorama-by-country)).
   - Architect or death year unknown: treat as in copyright, unless the building was finished
     before 1880. The 1880 shortcut does not apply in Mexico (life + 100): there, use 1850.
4. **Do any other rights attach to the place?** ([section 5](#5-other-rights))
   - A heritage law that restricts commercial reproduction (Italy, Greece, Egypt, Mexico; check
     others): **use with conditions** at best: permission, or keep the model out of commercial
     distributions. Without either, **do not use**.
   - The owner publishes a policy forbidding commercial use of the building's image, or holds a
     trademark that covers 3D or software goods: **do not use** without permission.
   - A protected lighting design or artwork on the building: use the daytime building only,
     with no night textures: **use with conditions**.
   - A sacred, Indigenous or security-sensitive site: **do not use** without the consent of the
     people or body concerned.
5. **All clear:** **use**. Record the evidence ([section 6.3](#63-what-to-record-for-each-model)),
   credit the model in the tileset, keep it as separate content that can be withdrawn.

## 2. The separate layers of rights

A model of a building can carry three independent layers. Clearing one says nothing about the
others. A Creative Commons licence, for example, says of itself that it does not license moral
rights, publicity or privacy rights, and that it comes with no warranty that the licensor had
the rights [71].

### 2.1 Layer (a): copyright in the building's design

- **Settled:** buildings are protected as works in every country we looked at. Typical wording:
  "a building or a model of a building" is an artistic work (Australia [2]); "works of
  architecture" (Berne Convention [49]).
- **Settled:** the first owner is normally the architect, or the architect's employer. The
  building's owner usually does **not** own the design copyright.
- **Varies:** how much originality is needed. A plain box has little to protect. France's courts
  ask for "a definite artistic character" (from a secondary summary [44]; not checked against the
  judgments).
- **Settled:** making a 3D model of a protected building is a reproduction of it. New Zealand's
  Act, for example, says copying an artistic work includes making "a copy in 3 dimensions of a
  two-dimensional work" and the reverse (s 2 [1]). That is why the freedom-of-panorama exceptions
  in section 4 matter.

### 2.2 Layer (b): copyright and licence in the 3D model

Who owns the model depends on how it was made.

| How the model was made | Is there copyright in it? |
|---|---|
| Hand-modelled, with choices about detail, simplification and texture | Yes, almost everywhere. The modeller owns it. |
| Photogrammetry or laser scan made to be as faithful as possible | **Varies.** See below. |
| Textures made from photographs | The photographs are usually protected; in some countries even plain ones have a shorter related right. |
| A collection of scans or a city model | In the EU, possibly a separate database right. |

A faithful scan is the contested case:

- **United States:** probably no copyright in the bare geometry. In *Meshwerks v. Toyota* (10th
  Cir. 2008) the court held that unadorned digital wire-frame models of cars were "not so much
  independent creations as (very good) copies", and so not original. It stressed that the result
  could differ where the modeller adds lighting, setting or other choices [50].
- **European Union:** for a building whose copyright has expired, Article 14 of Directive
  2019/790 says material that results from reproducing a public-domain "work of visual art" is not
  protected unless it is the author's own intellectual creation [46]. **Untested:** whether a
  building counts as a "work of visual art" here, and how each member state applied it.
- **Switzerland:** the opposite tendency. Since 2020 "photographic depictions and depictions of
  three-dimensional objects produced by a process similar to that of photography" are protected
  even without individual character, for 50 years from production [17].
- **Germany** and some others give plain photographs a related right. We did not verify the
  current wording.
- **Database right (EU):** the maker of a database with substantial investment can stop
  extraction of a substantial part [47]. This can matter for a whole collection of scans, less for
  one model.

**What this means in practice:** never rely on "a scan has no copyright". Treat every model as
protected and require a licence. The no-copyright argument is a possible defence, not a plan.

Two more points on the licence itself:

- **The licence is only as good as the uploader's rights.** Sketchfab's terms make the uploader
  promise that they own or control the rights [70]. The platform does not check. See section 6.
- **Licences are versioned.** Record the exact licence and version on the day (CC BY 4.0 is not
  CC BY-SA 3.0).

### 2.3 Layer (c): other rights attached to the place or its image

These do not depend on copyright and mostly do not expire: heritage laws, trademarks, lighting
and artworks on the building, sacred and Indigenous sites, security restrictions, privacy, and
the venue's contract terms. Section 5 covers each.

## 3. Copyright term for architecture

### 3.1 The general rule and the national terms

The term runs from the architect's death to the end of a calendar year. "Verified" means we read
the statute text (official site, or the copy on WIPO Lex).

| Country | Term after the author's death | Source | Verified |
|---|---|---|---|
| New Zealand | 50 years | Copyright Act 1994 s 22(1) [1] | yes |
| Australia | 70 years | Copyright Act 1968 s 33 [2] | yes (consolidation of 1 July 2022) |
| United States | 70 years; 95 years from publication or 120 from creation for anonymous works and works made for hire | 17 U.S.C. § 302 [5] | yes; see 3.2 for buildings |
| Canada | 70 years | Copyright Act s 6 [7] | yes. The change from 50 was made by 2022, c. 10, s. 276. We believe it took effect on 30 December 2022 and did not revive expired copyrights: **not verified**. |
| United Kingdom | 70 years | CDPA 1988 s 12(2) [8] | yes |
| EU member states | 70 years | Directive 2006/116/EC art. 1(1) [45] | yes (the directive; national laws spot-checked for Spain [12]) |
| Switzerland | 70 years | CopA art. 29 [17] | yes |
| Japan | 70 years | Copyright Act art. 51(2) [33] | yes (CRIC translation). We believe the change from 50 dates from December 2018 without revival: **not verified**. |
| Brazil | 70 years | Lei 9.610/1998 art. 41 [39] | yes |
| China | 50 years | Copyright Law art. 23 [35] | yes (WIPO English text) |
| India | 60 years | Copyright Act 1957 s 22 [38] | yes (WIPO French translation) |
| Mexico | 100 years | Ley Federal del Derecho de Autor art. 29 [40] | yes |

Notes:

- **Hong Kong** (50), **South Africa** (50), **UAE** (50) and **South Korea** (70) are commonly
  stated terms that we did **not** verify.
- **Spain:** authors who died before 7 December 1987 keep the longer term of the 1879 law
  (transitional provision 4 [12]). That term is usually given as 80 years; we read the
  transitional provision but not the 1879 law.
- **New Zealand** is the short one among the project's first-tier countries. Trade agreements
  are reported to commit it to 70 years later; **not verified**, and the Act read today says 50.
- **Which term applies** to a foreign building is the term of the country where protection is
  claimed, capped (unless that country says otherwise) by the term in the work's country of
  origin (Berne art. 7(8) [49]). In practice: use the longest term among the countries where the
  product is offered. Our default test is life + 70.

### 3.2 The United States: 1 December 1990

- **Settled:** before the Architectural Works Copyright Protection Act (AWCPA), United States
  law did not protect a building's design as such. The Act applies to "any architectural work
  created on or after" 1 December 1990, and to a work that on that date was "unconstructed and
  embodied in unpublished plans or drawings", but protection for those ends on 31 December 2002
  unless the building was constructed by then [4][6].
- **Exactly:** there is no architectural-work copyright in a building that was **constructed
  before 1 December 1990**, or whose plans were **published before that date**. The Copyright
  Office's regulation (37 CFR 202.11) is the usual citation for "constructed or published in
  plans before"; we could not open it and rely on the statute note and Circular 41 [4][6].
- **Plans and drawings are separate.** They may still be protected as pictorial or graphic
  works. A model built from old blueprints could copy the drawings even where the building is
  free. A model made by scanning or measuring the building does not.
- **Outside the United States** the same building may still be protected. The Empire State
  Building's last named architect died in 1958 ([section 8](#8-worked-examples)).
- **17 U.S.C. § 120(a)** covers protected (post-1990) buildings: copyright "does not include the
  right to prevent the making, distributing, or public display of pictures, paintings,
  photographs, or other pictorial representations of the work", if the building is in or
  ordinarily visible from a public place [3]. **Untested:** whether a 3D model is a "pictorial
  representation". The plain wording points to 2D pictures. Do not rely on § 120(a) for a 3D
  model.

### 3.3 Joint, corporate and anonymous authors

- **Joint works:** the term runs from the death of the **last surviving** author (United States
  § 302(b) [5]; Canada s 9 [7]; Switzerland art. 30 [17]; Mexico art. 29 [40]). Large buildings
  often have several architects, and engineers who may count as authors. Find all of them.
- **Firms and works made for hire:** in the United States the term is 95 years from publication
  or 120 from creation [5]. Elsewhere the term usually still follows the human authors.
- **Anonymous works:** typically 70 years (or the local term) from publication [5][12][33].
- **Government works in New Zealand (Crown copyright):** a work made by someone employed by the
  New Zealand government in the course of that work belongs to the Crown. Crown copyright lasts
  **100 years from the end of the calendar year in which the work was made**, not the author's
  life plus 50 (Copyright Act 1994 s 26, as IPONZ states it [78]). So for a building designed in
  a government office, such as the Public Works Department's post offices, courthouses and
  police stations, use the year the design was made: anything made before 1927 is out of
  copyright in 2027, **whoever drew it in that office**, even where the listing names only the
  head of the office. The test in [section 1](#the-rule-three-checks-then-the-extras) still
  applies to a named architect, and the building passes if either test does. Later parts made
  by the government are Crown works too, each counted from its own year; parts by outside
  architects follow their own authors' terms. We read IPONZ's summary and not the statute
  text, because legislation.govt.nz refused our automated reads: **statute wording not
  verified**.
- **A firm with no named architect:** treat the author as unknown, so the building as protected,
  unless it was finished before 1880 (before 1850 in Mexico, where the term is life + 100).

### 3.4 Restorations and modern additions

An old building is rarely all old.

- A **modern addition** is a separate work with its own author: the glass pyramid in the
  Louvre's court (I. M. Pei, died 2019) stands in a palace centuries old
  ([section 8](#8-worked-examples)).
- A **restoration or rebuild** can carry new copyright where it involved creative choices (a new
  spire design, a new roof). A faithful rebuild of the old design adds little.
- **Artworks on the building** (sculpture, murals, stained glass, signs) and **lighting designs**
  have their own authors and terms ([section 5.2](#52-lighting-displays-and-artworks-on-buildings)).

Rule: date the **part the model shows**, not the building's foundation.

### 3.5 Moral rights

- **Settled:** the Berne Convention gives authors the right to be named and to object to
  "distortion, mutilation or other modification" that harms their honour or reputation (art.
  6bis [49]). Creative Commons licences do not license moral rights [71].
- **Varies:** how long they last. In France the moral right is "perpétuel, inaliénable et
  imprescriptible" (CPI art. L121-1 [11]): it outlives the copyright. In New Zealand the moral
  rights start at s 94 of the Act, and the right to object to derogatory treatment is cut
  back for "a work of architecture in the form of a building" (s 99 [1]).
- **Why it matters here:** the pipeline simplifies meshes, recolours textures, and may show a
  building in winter, at night or flooded. For a building still in copyright (or any building in
  France), a crude or altered model could be argued to be derogatory. **Untested** for 3D city
  models. Practical answer: name the architect and the modeller where known, and do not publish a
  landmark below the detail level at which it stops being a fair likeness.

## 4. Freedom of panorama by country

**The owner's direction (27 December 2026, hub #24):** freedom-of-panorama questions are decided
by the Wikimedia Commons table, *Freedom of panorama by country (must allow commercial use)* [77].
A building still in copyright may be represented in a product when the table's **Buildings**
column shows ✓ for the country it stands in. The table already counts only exceptions that allow
commercial use. Where it shows ✗ or ?, the working rule below stays: permission is needed. Our own
reading of each statute (4.2) is kept as background and as a cross-check. Where the two differ,
the Commons table decides, and the difference is noted in the landmark's record.

On the Commons table as read on 27 December 2026 (page last edited 8 October 2026), **Buildings**
shows ✓ for, among others, the United Kingdom, New Zealand, Australia, the United States, Canada,
Ireland, Germany, Spain, the Netherlands, Belgium, Switzerland, Japan, China, India, Brazil,
Mexico and Malaysia. It shows ✗ for France, Italy and South Africa. Check the live table, not this
list, before each decision.

This changes only the design-copyright check (section 1, check 3). It changes nothing about the
model's own licence and provenance (checks 1 and 2), heritage laws (section 5.3), trademarks,
or sacred and security-sensitive sites.

### 4.1 What it is and where it stops

Freedom of panorama (FoP) is an exception in copyright law that lets people depict protected
works that stand permanently in public places, without permission. It only matters for buildings
**still in copyright**. For an expired building it is not needed.

Three limits decide whether it helps a 3D tileset:

1. **Medium.** Most statutes were written for pictures and list them: paintings, drawings,
   engravings, photographs, film, broadcasts. A textured 3D mesh is none of these. Some statutes
   exclude 3D copies in so many words: Switzerland ("the depiction may not be three-dimensional"
   [17]) and Czechia (no "three-dimensional reproduction" [28]). Many exclude "reproducing a
   building as a building". A few are open-worded (Japan, Belgium, Portugal, Poland, Austria; Austria's, like Japan's, does not cover rebuilding the work as a building).
   **No court decision on a digital 3D city model was found for any country.**
2. **Commercial use.** Several countries allow only non-commercial use, or exclude use where the
   work is the main subject. 3DGeo-Tiles products are open and may be reused commercially, so we
   count them as commercial.
3. **Viewpoint.** Some laws cover only what is seen from the street. Germany's § 59 covers
   buildings' "äußere Ansicht" (outside view) only, and the Federal Court of Justice ruled on
   23 October 2024 (I ZR 67/23) that drone photographs of protected works are **not** covered
   (reported in [74][75]; we did not read the judgment). A model built from aerial data shows
   roofs and courtyards that the street does not.

### 4.2 The table

How to read it:

- **Buildings:** does the exception cover works of architecture?
- **Commercial:** may the depiction be used commercially?
- **3D model:** on the statute's wording, could a 3D model fall inside? `no (2D list)` means the
  statute lists picture media only. `open wording` means nothing in the text limits the medium;
  it is still **untested**.
- **Verified:** `statute` = we read the provision (official site or the WIPO Lex copy, which may
  not be the latest version); `secondary` = from a secondary summary only, **not verified**. The
  Wikimedia Commons country pages [44] were used as a finding aid only.

| Country | Buildings | Commercial | 3D model | Statute | Verified |
|---|---|---|---|---|---|
| NZL | yes, any building | yes | no (2D list: graphic work, photograph, film, communicating a visual image) | Copyright Act 1994 s 73 [1] | statute |
| AUS | yes | yes | no (2D list: painting, drawing, engraving, photograph, film, TV) | Copyright Act 1968 s 66 [2] | statute |
| USA | yes, if visible from a public place | yes | untested ("pictorial representations"); buildings before 1 Dec 1990 need no exception | 17 U.S.C. § 120(a) [3] | statute |
| CAN | yes | yes | no (2D list: painting, drawing, engraving, photograph, cinematographic work) | Copyright Act s 32.2(1)(b) [7] | statute |
| GBR | yes | yes | no (2D list: graphic work, photograph, film, broadcast) | CDPA 1988 s 62 [8] | statute |
| IRL | yes | yes | no (2D list) | CRRA 2000 s 93 [9] | statute (as enacted) |
| DEU | outside view only | yes | no (painting, graphics, photograph, film); aerial views excluded by the 2024 ruling | UrhG § 59 [10] | statute; ruling secondary |
| FRA | yes | **no**: individuals only, no commercial use | no | CPI art. L122-5 11° [11] | statute |
| ITA | **no exception** | no | no | Law 633/1941 (no provision) | secondary |
| ESP | yes | yes | no (2D list: paintings, drawings, photographs, audiovisual) | TRLPI art. 35.2 [12] | statute |
| PRT | yes | not excluded in the text; three-step test applies | open wording ("use of works") | CDADC art. 75(2)(q) [13] | statute; limits secondary |
| NLD | yes | yes | unsettled ("afbeeldingen", depictions of the work as it stands there) | Auteurswet art. 18 [14] | statute |
| BEL | yes (added in 2016; date from a secondary source) | not excluded; must not harm normal exploitation | open wording ("reproduction and communication ... as it is found there") | CDE art. XI.190 2/1° [15] | statute |
| LUX | only when not the main subject | no | no | Law of 18 April 2001 art. 10(7°) [16] | statute |
| CHE | yes | yes | **no, stated**: "may not be three-dimensional" | CopA art. 27 [17] | statute |
| AUT | yes | yes | open wording; rebuilding a building is excluded | UrhG § 54(1) no. 5 [18] | statute |
| DNK | yes | yes | no ("in pictorial form") | Copyright Act § 24(3) [19] | statute (2014 consolidation) |
| SWE | yes | yes | untested ("avbildas", depicted) | Act 1960:729 § 24 [20] | statute |
| NOR | yes | yes | untested ("avbildes", depicted) | Copyright Act 2018 § 31 [21] | statute |
| FIN | yes | yes | untested ("avbildas", depicted) | Copyright Act § 25 a [22] | statute |
| ISL | yes | author is owed payment if the building is the main motif and the use is for marketing | no (photographs) | Copyright Act art. 16 [23] | statute |
| EST | yes | **no**, if the work is the main subject and the use is directly commercial | any means except contact copying | Copyright Act § 20¹ [24] | statute (2017 consolidation) |
| LVA | yes | **no** | no | Copyright Law s 25 [25] | statute |
| LTU | yes | **no**, if the work is the main subject and there is commercial advantage | not stated | Law VIII-1185 art. 28 [26] | statute |
| POL | yes (roads, streets, squares, gardens) | yes | open wording ("not for the same use") | Act of 4 Feb 1994 art. 33(1) [27] | statute (2015 consolidation) |
| CZE | yes | yes | **no, stated**: no "three-dimensional reproduction" | Act 121/2000 § 33 [28] | statute |
| GRC | occasional use by mass media only | no | no | Law 2121/1993 art. 26 [29] | statute |
| TUR | exterior only | yes | no (drawings, graphics, photographs "and the like") | Law 5846 art. 40 [30] | statute |
| RUS | yes | yes for architecture | no ("in the form of images") | Civil Code art. 1276(2) [31] | statute (WIPO copy; version date unclear) |
| UKR | yes | **no**: no "independent economic value" | no (images) | Law 2811-IX art. 22(10) [32] | statute |
| JPN | yes | yes | **open, the broadest**: "in any way whatsoever" except rebuilding it as a building | Copyright Act art. 46 [33] | statute |
| KOR | yes | **no** where copies are made to be sold | "by any means", except building into a building | Copyright Act art. 35(2) [34] | statute |
| CHN | "work of art ... displayed in public places"; buildings by reading | not stated | no (copying, drawing, photographing, video) | Copyright Law art. 24(10) [35] | statute; buildings point secondary |
| HKG | yes | yes | no (2D list) | Cap. 528 s 71 [36] | statute |
| SGP | yes | yes | no (2D list: painting, drawing, engraving, photograph) | Copyright Act 2021 s 265 [37] | statute |
| IND | yes | yes | no (2D list: painting, drawing, engraving, photograph) | Copyright Act 1957 s 52(1)(s) [38] | statute |
| BRA | yes | yes | no (2D list) | Lei 9.610/1998 art. 48 [39] | statute |
| MEX | yes; source must be named, no alteration | yes | no (2D list) | LFDA art. 148 VII [40] | statute |
| ARG | no written exception; a practice for photographs is reported | unknown | no | Law 11.723 [41] | secondary (we found no provision in the text) |
| ZAF | film and broadcast only, on the usual reading | no | no | Copyright Act 1978 s 15(3) [42] | statute (2002 consolidation); reading secondary |
| ARE | no usable exception (broadcasts only) | no | no | Federal Decree-Law 38/2021 | secondary (official text opened only in Arabic, not read) |
| EGY | unclear; treat as none | no | no | Law 82/2002 art. 171 [43] | statute, wording ambiguous |

### 4.3 What the table means

- **For almost every country, freedom of panorama does not cover a 3D model of a building in
  copyright**, either on its wording or because nobody has tested it.
- **Japan** is the one country where the text plainly allows it. Belgium, Portugal, Poland and
  Austria are open-worded but untested, and the Atomium's owner still asserts rights despite the
  Belgian exception ([section 8](#8-worked-examples)).
- That was the working rule of the first draft: **a landmark still in copyright needs permission**.
  The owner's direction at the top of this section replaces it: the Commons table's Buildings
  column decides. The statute readings above stay as background, and they show where the table
  is generous (for example New Zealand, the United Kingdom and Switzerland, whose statutes list
  pictures or exclude 3D copies).

## 5. Other rights

### 5.1 Trademarks in building shapes and names

- **What a trademark does:** it stops others using a sign in trade in a way that suggests the
  goods or services come from, or are endorsed by, the owner. It does **not** give a general
  right over every picture of the building.
- ***Rock and Roll Hall of Fame v. Gentile Productions*** (6th Cir., 20 January 1998): a
  photographer sold a poster of the museum. The court vacated the injunction against him. It was
  "not persuaded that the Museum uses its building design as a trademark", and saw the building in
  the poster "not as a separate and distinct mark on the good, but, rather, as the good itself"
  [51]. A depiction of a building is not automatically trademark use.
- **Sydney Opera House:** the Trust holds a registered **shape** mark, "the 3-dimensional shape
  of the Sydney Opera House", for class 9 "computer programs for video games", registered from
  19 February 2024 (no. 2428864 [55]). It also has its own by-law (the Sydney Opera House Trust
  By-law 2026, one of whose stated aims is "protection of the Opera House brand and its image"
  [53]) and New South Wales agencies must ask the Trust before using its image [54]. The by-law
  governs conduct **on the site**; we could not open its text and did not verify its reach. A
  secondary source says the Trust holds over 40 marks: **not verified**.
- **Empire State Building:** its owner is reported to hold 42 registered marks, 17 of them
  protecting the building's design and silhouette, and to oppose others' marks actively (a law
  firm's summary [56]; we did not check the register).
- **For the project:** a landmark shown in place, as one building in a city model, is unlikely
  to be trademark use. Risk rises when the landmark is the **selling point**: in the product
  name, logo, thumbnail, marketing, or as a stand-alone asset. Rule: never use a trademarked
  landmark in branding, and do a register search for each landmark (the Opera House mark covers
  software goods, which is close to what we publish).

### 5.2 Lighting displays and artworks on buildings

- **The Eiffel Tower** is the standard example. The operating company SETE says: images taken
  during the day "are in the public domain" and "may be used freely"; "the Eiffel Tower's lighting
  is protected: golden illumination, twinkling lights, the beacon, and event lighting"; "any
  professional use of images showing the illuminated Eiffel Tower therefore requires prior
  authorization from SETE and may be subject to the payment of fees"; "private use does not
  require prior approval" [52]. This is SETE's stated position. Popular accounts that night
  photographs are "illegal" overstate it.
- **For the project:** a mesh has no lighting in it. Keep it that way for such buildings: no
  night-time textures, no baked or animated light show. The same goes for murals, sculpture and
  signs on a facade: a photogrammetric texture copies them along with the wall.

### 5.3 Cultural-heritage laws: the main qualifier to "old is safe"

Some countries control the **commercial reproduction of monuments** by a law that has nothing to
do with copyright and never expires. These laws bite exactly on the old, famous buildings that
"old is safe" would wave through.

**Italy** (Codice dei beni culturali, Legislative Decree 42/2004):

- **Settled (statute):** art. 107 lets the Ministry, regions and other public bodies "permit the
  reproduction" of cultural property in their care; art. 108 sets fees according to the use and
  the economic benefit, and waives them for private individuals for personal use or study, and for
  public or private bodies promoting the heritage, "provided they act without profit" [57].
- **Court practice (secondary sources):**
  - Florence, 2023: the publisher of a magazine that put Michelangelo's *David* on its cover was
    ordered to pay EUR 20,000 as a fee and EUR 30,000 for distorting the image. The court spoke of
    a "right to the image" of cultural property, by analogy with a person's image [58][60].
  - Venice, 24 October 2022: an order against a puzzle of Leonardo's *Vitruvian Man*, including
    against the German parent companies [58].
  - Bologna Court of Appeal, 2024: the same for a painting on a vinegar bottle; the protection
    was said to extend to digital reproductions [59].
  - A German regional court (Stuttgart) is reported to have held that the Italian code does not
    apply outside Italy [59].
- **Untested:** all the cases we found concern artworks in museums, not buildings, and none
  concerns a 3D city model. But the code covers cultural property in general, and the Colosseum,
  the Pantheon and most historic centres are cultural property. Italy also has no freedom of
  panorama.

**Greece:** permission and a fee are required for commercial use of depictions of monuments that
belong to the State (Law 4858/2021 art. 46, as summarised in [61]; the copyright law's
public-domain rule is said to apply "without prejudice" to it). We did **not** read Law 4858/2021
itself.

**Egypt:** under the Antiquities Protection Law (Law 117 of 1983 as amended), art. 36 gives the
Supreme Council of Antiquities "all intellectual property rights, trademarks, and protection of
exploitation" in the replicas it produces and in "images of archaeological pieces and sites owned
by it" (unofficial translation by a law firm [62]; official text not read). Reports that Egypt
claims royalties on copies of the pyramids come from the press and were not checked.

**Mexico:** "for the reproduction of archaeological, historical or artistic monuments, for
commercial purposes, a permit from the competent Institute is required" (Ley Federal sobre
Monumentos y Zonas Arqueológicos, Artísticos e Históricos art. 17; read on an unofficial site
[63], the official text did not load).

**Others:** a policy paper lists France, Greece, Italy, Portugal and Slovenia as requiring
permission and payment for some uses of public-domain heritage [61]. We did not check France,
Portugal or Slovenia. Expect more such laws (Turkey, Peru, China and others were not checked).

**For the project:**

- Treat any landmark in these countries as **use with conditions at best**, however old it is.
- The conditions: written permission from the authority, or keep the model out of any
  distribution that allows commercial reuse. Our products normally allow commercial reuse, so in
  practice this means **permission or leave it out**.
- The risk is highest when the product is offered in that country. The reported German decision
  suggests these laws stop at the border, but the Italian courts have acted against foreign
  companies.
- The project's own LiDAR-based reconstruction of such a monument is also a "reproduction" in the
  wide sense these laws use. See [section 7](#7-how-this-applies-to-3dgeo-tiles-products) and the
  open questions.

### 5.4 Indigenous and sacred sites

This is first a matter of respect, and in places of regulation.

- **Uluṟu-Kata Tjuṯa National Park (Australia):** a permit is needed for "filming, taking photos,
  journalism, recording audio or artworks depicting Uluṟu or Kata Tjuṯa for commercial and public
  purposes" [64]. The park's media guidelines list sacred and sensitive sites and ask that no
  detailed or close-up images of them be captured [65]. These rules apply to capture in the park,
  under the EPBC Act framework. The regulation number was not verified.
- **Aotearoa New Zealand:** the Heritage New Zealand Pouhere Taonga Act 2014 defines **wāhi
  tapu** as "a place sacred to Māori in the traditional, spiritual, religious, ritual, or
  mythological sense", and also recognises wāhi tūpuna [66]. We found no statute that forbids
  images of a marae or wāhi tapu as such. That does not make it right to publish a detailed model
  of one. Wharenui, their carvings and urupā carry tikanga about depiction that belongs to the
  hapū or iwi.
- **Rule:** no detailed landmark model of a marae, urupā, wāhi tapu, or any Indigenous sacred
  site anywhere, without the consent of the people it belongs to. The ordinary reconstructed
  building (plain massing, generic facade) stays. Where a community asks, lower the detail or
  leave the site out.

### 5.5 Security-restricted sites

Many countries restrict detailed imagery or models of military sites, prisons, some government
buildings and critical infrastructure. The project's country pages record legal limits on
fine-resolution geodata in eighteen countries ([reference index](README.md)). Rule: no landmark
replacement for such sites. They are not candidates.

### 5.6 Private houses, privacy and publicity

A famous private house is still someone's home. Some countries protect the owner's interest in
the image of their property, and privacy law can apply to detailed models that show windows,
gardens and security features. This was **not researched by country**. Rule: landmark
replacement is for public landmarks, not private houses in use.

### 5.7 Venue and owner terms

- Photographs or scans made **inside** a venue or grounds are often subject to the ticket or
  entry terms (no commercial photography, no tripods, no drones). A breach is a contract matter
  between the venue and the person who captured the data, and it taints provenance.
- Some owners publish image policies that go beyond what the law clearly gives them. Emaar says
  that use of visuals of its buildings, "including Burj Khalifa", "in any form of advertising,
  media or branding campaigns (including but not limited to CGI Videos ...) is strictly
  prohibited" without approval [73]. The Atomium's operator says its image needs permission "for
  commercial purposes or for non-profit use" [72]. Whether such a policy is enforceable is a legal
  question. Whether to pick that fight is the owner's decision. Default: **do not use**.
- **Venue terms bind people on site, not open data.** The owner's ruling (27 December 2026, on
  Carlisle Castle): where the project takes no photographs and flies no drones at the site, and
  works only from open LiDAR, map data and its own generic looks, a venue's photography or drone
  terms do not apply. They matter only for a third-party model whose capture may have broken them
  (section 6).

## 6. Provenance check for each model

**A licence chosen by an uploader is only as good as the uploader's rights.** The survey judged
27 "CC BY" landmark uploads to be captures from Google or taken from others, and notes that some
CC0 models on 3dmr.eu came from commercial stores ([3D building reference](3d-buildings.md)).
More will have been missed.

### 6.1 Red flags

Any one means **do not use**, unless evidence clears it.

1. **Captures from Google Earth, Google Maps, Apple Maps or Bing.**
   - How to recognise them: aerial textures baked onto the mesh, with blurred or smeared walls;
     "melted" geometry (rounded edges, trees and cars fused to the building, drooping
     overhangs); a square or tile-shaped patch of terrain with cut seams; no underside and no
     interior; many small texture pages; the words "Google Earth", "Google Maps", "RenderDoc",
     "ripped" or an importer add-on in the description, tags or comments; an uploader with dozens
     of world landmarks from many countries in a short time.
   - Why it fails: Google's terms forbid it. Users may not "copy the content", nor "mass download
     or create bulk feeds of the content" [67], and the Geo guidelines say "you may not use
     output, or use third party tools to capture output, from Google Earth, Google Earth Pro, or
     Earth Studio to reconstruct 3D models" [68]. The uploader has nothing to license.
2. **Rips from games.** A game's name in the title or tags; game-style low-polygon meshes with
   one tidy texture atlas; level-of-detail chains; collision meshes.
3. **Re-uploads of heritage scans under a looser licence.** CyArk, Open Heritage 3D and Global
   Digital Heritage data are mostly non-commercial: "most datasets are not available for
   commercial use" [69]. The same scan under "CC BY" on another account is a re-upload. Compare
   with the source project page. The same applies to heritage-agency models that are view-only on
   the agency's own account.
4. **Store assets re-released as CC0 or CC BY.** Check the model's name and a rendered view
   against the asset stores and 3D Warehouse.
5. **"CC BY" with no word on how the model was made.** No capture details, no source photos, a
   default description.
6. **Kit-bashed or AI-generated models.** Parts taken from other people's models keep their
   licences. A model generated from others' photographs or by a generative tool has unclear
   authorship and often no real-world accuracy. Treat as unknown. Our own models are written with
   an AI agent's help too: [section 6.4](#64-models-we-make-ourselves) says what clears them.
7. **Models built from other people's photographs or video** (tourist video, stock photos)
   without their licence.
   The same goes for a model whose maker worked from share-alike photographs. Whether a shape measured
   from a photograph is derived from it is not settled, so an open label on such a model may not be the
   maker's to give. **Do not use** such a model; make our own from open sources instead (owner, hub #65,
   30 December 2026).
8. **A licence that changed** after the model became popular, or one stated only in a comment.

### 6.2 What counts as good provenance

- The person or body that **captured** the data is the uploader.
- The **method** is described: photogrammetry or laser scan, device, number of photographs,
  software; raw data or source photographs are available or offered.
- A **capture date** is stated and fits the building's known state.
- An **institutional account**: a city, mapping agency, heritage agency, museum or university
  publishing on its own site or verified account (PLATEAU; the Finnish Heritage Agency; the
  National Trust).
- A **publication record** with named authors (a paper, a Zenodo record with a DOI).
- The model is **to scale** or georeferenced, and matches the building's known dimensions. **Before a
  third-party model is used, it is fitted to our LiDAR.** The fit gives its position, turn and scale. The
  record keeps the median distance, the distance that 90% of the points are within, and the RMSE.
- For hand-built models: a known author with an edit history, and no match in the stores.

### 6.3 What to record for each model

One row per model, kept with the region's landmark list.

| Field | Content |
|---|---|
| Landmark | name, country, building id it replaces, Wikidata id |
| Source URL | the model's own page |
| Author | name or account, and whether it is the capturer |
| Licence | identifier **and version**, licence URL |
| Date checked | the day the page was read |
| Archived copy | an archived copy or screenshot of the model page and licence as they stood on the day of the check, kept outside the repository (licences on model sites can change later) |
| Capture method | photogrammetry, laser scan, hand-modelled, unknown; with the evidence |
| Architects | every architect of the part shown, with death years; or the construction date if unknown |
| Building copyright | expired (which term), United States pre-1990, permission (reference), or in copyright |
| Country FoP status | the row from section 4, and the date it was re-checked against the statute |
| Heritage law | none known, or which law and what permission was obtained |
| Trademark check | registers searched, marks found |
| Other rights | lighting, artworks, sacred or sensitive site, owner policy |
| Provenance | clear, flagged (which flags), unknown |
| Decision | use, use with conditions (which), do not use; one-line reason |
| Decided by | who filled the row in, who made the second check, and when |

### 6.4 Models we make ourselves

The owner asked for these on hub #65 (30 December 2026).
[ADR 0156](../decisions/0156-models-of-single-buildings.md) has the rules for making one. Making the
model ourselves settles checks 1 and 2 of section 1, because the licence and the origin are ours to
state. **It settles nothing about the building:** checks 3 and 4 apply in full.

**Red flag 6, AI-generated models.** Our models are written as code by an AI agent, so the flag has to
be answered for each one. It is about models whose origin and accuracy nobody can check. Ours is
cleared when all of these hold, and the record shows it:

- **The sources are named.** Each measurement and photograph is listed with its author, licence, address
  and date, and what it was used for.
- **The shape can be traced.** The model is readable code with its dimensions in it, not the output of a
  generator that makes a mesh from a picture or a sentence. Anyone can compare a number with the LiDAR.
- **The fit is measured,** and the record says which parts were read from photographs instead.
- **No one else's 3D model was used,** unless it has an open licence and a clear origin and the record
  names it.
- **The AI's part is stated:** which model wrote the code, and when.

**Who owns such a model** is not settled everywhere: some countries give no copyright to work without a
human author. Offering it under CC BY 4.0 does no harm where there is nothing to license.

**Red flag 7, other people's photographs.** Only photographs under CC BY of any version (2.0 to 4.0,
including national ones such as 3.0 PL), CC0 or in the public domain are used, never share-alike ones
(owner, hub #65, 00:00 UTC 31 December 2026). They are only to look at: for shapes that LiDAR can't
see, and for colours. None is copied into the
model as a texture. We credit every photograph in the record, including those whose licence doesn't ask
for it. The licence on Wikimedia Commons is the uploader's statement, so the record also keeps the
file's checksum and the day we read it.

**Buildings still in copyright.** The owner decided on 30 December 2026 (hub #65) that the Commons table
([section 4](#4-freedom-of-panorama-by-country)) covers our own detailed models too. The conditions are:

- opt-in, and removed on request ([section 7.4](#74-takedown));
- no signs, logos, artworks or night lighting;
- the building's name and shape not used in our branding, product names, logos or thumbnails, which is
  also our answer to a picture mark ([section 5.1](#51-trademarks-in-building-shapes-and-names));
- the building owner's terms read ([section 5.7](#57-venue-and-owner-terms));
- not released on its own, for example on Zenodo, before letters to the architects and the building's
  owner;
- the national trade mark register searched first, by name and by the owner's picture and shape marks, as
  far as the register allows. A picture mark without words can't be found by its look, so the record says
  what could not be searched. A live mark that shows the building goes to the project's owner;
- no use in a build before the owner's approval, or while the record has open points or lacks its second
  check.

This replaces, for our own models only, the stricter wording of section 1, check 3, and of section 7.2.

**The risk that remains:** the table is about photographs and other pictures of buildings. New Zealand's
section 73, for example, lists graphic works, photographs, films and visual images, and doesn't name 3D
models [1]. We found no court decision on a 3D city model. The owner accepted this for the pilot, with
the risk noted.

**Where the project is going** (owner, hub #65, 30 December 2026): users can add models of their own, and we make a range
of models that go into the tiles. A building doesn't need a site of ours first, so a model is ready
when someone builds there. Neither step is in the pipeline yet.

**Which buildings.** The owner's key rule (hub #65, 30 December 2026): a building qualifies if it is a
landmark that matters for recognising its place. Buildings with something to check go on the
[issues register](https://github.com/MatthewDWilson/3DGeo-Tiles/issues/361).

**Everyone who shaped the design counts,** not only the architect usually named. The Church of the Good
Shepherd at Lake Tekapo is credited to Richard Harman, who died in 1953, but he worked from sketches by
Esther Hope, who died in 1975. Life + 70 therefore runs to the end of 2045, not 2023. Look for artists,
partners, successors and later alterations to the outside.

### 6.5 Where to search

Before a model is made or a building is proposed, search for an open one by name, by other spellings
and by place, with the licence set to CC BY, CC0 or public domain:

- **Sketchfab:** search by hand or through its official search API, to learn which buildings others have
  modelled. The label is the uploader's own; section 6.1 applies. Its terms forbid scraping (read by
  the owner, hub #65, 30 December 2026, 22:16 UTC), and a download needs the user's own account, so
  nothing from it goes into builds or the library automatically. We don't shape our own models from
  models there ([ADR 0156](../decisions/0156-models-of-single-buildings.md)).
- **ImmersiveMap** (<https://immersivemap.dev/models/>): made by AI agents from OpenStreetMap outlines and
  photographs, mostly CC0. Its public API (`/api/models`) gives each model's position, licence and, for
  many, its photographs. Read on 31 December 2026: 3,591 models, 3,444 of them CC0. 1,335 have no
  photograph list, 503 list one without a licence, and 1,775 list a share-alike one. All the listed
  photographs are CC0, CC BY or public domain for 101 (the groups overlap: 127 models have both an
  unlicensed and a share-alike photograph); only those can be considered. OpenStreetMap's own
  licence stays with the outlines. The whole list is still useful for choosing buildings to model
  ourselves.
- **Trimble 3D Warehouse: not used.** Its terms restrict redistribution in any form (read by the owner,
  same comment).
- **The OpenStreetMap 3D Model Repository** and **Wikimedia Commons** (3D files).

The survey of 23 December 2026 missed two openly labelled models of the Sky Tower, so it is a start,
not the answer.

## 7. How this applies to 3DGeo-Tiles products

### 7.1 Two different things

**(i) The project's own reconstruction.** The pipeline measures a building's shape from open
LiDAR and footprints and gives it generic generated facades.

- The shape is a **measurement**: roof planes and wall positions. The facades are **generic**,
  not copied from the building. No model of anyone else's is reused.
- Copyright protects an architect's original expression, not facts or function. A LoD2 block
  model carries little of that expression, and governments publish such models openly for whole
  countries ([3D building reference](3d-buildings.md)).
- **Not settled:** for a building whose whole identity is its shape (shell roofs, a twisted
  tower), even plain massing reproduces the design. No case on this was found. The risk is low and
  shared with every open city model, but it is not zero.
- **Aerial imagery textures**, where a profile uses them, copy what is on the roof and facade,
  including artworks. Germany's 2024 drone ruling [74][75] shows that aerial views can fall
  outside freedom of panorama. This is an existing, wider question than landmarks
  ([section 9](#9-limits-and-open-questions)).
- This policy does **not** change the reconstruction pipeline.

**(ii) Inserting a detailed third-party model.** This adds everything in sections 2 to 6: a
second author, a licence, provenance, and a far more complete copy of the design. It is a
deliberate choice to feature one building. All four checks in section 1 apply.

**(iii) Inserting a detailed model that we made** ([section 6.4](#64-models-we-make-ourselves)). The second
author falls away, but the copy of the design is just as complete, so checks 3 and 4 apply as in (ii).

### 7.2 Published in many countries at once

- A tileset on the web can be opened anywhere. Under the Berne Convention the extent of
  protection is "governed exclusively by the laws of the country where protection is claimed"
  (art. 5(2) [49]); the EU's Rome II Regulation says the same for infringement claims (art. 8(1)
  [48]). A rights holder can therefore choose a country where the law favours them, if the
  product is offered there.
- It is **not** enough that the use is lawful where the building stands, or where the project
  is based.
- Practical rule: for copyright, test each landmark against the **strictest term we care about**
  (life + 70; life + 100 for Mexican buildings) and assume **no** freedom of panorama. For
  heritage laws, the building's own country matters most.

### 7.3 Process

1. **Off by default.** Landmark replacement is opt-in per build. No registered profile turns it
   on.
2. **One list per region.** Every landmark the builder may use is a row in a list file for the
   region, with the record in section 6.3. The builder reads only that list and never fetches a
   model that is not on it.
3. **Two people.** One agent or contributor fills in the row. A `use` decision needs a second
   check by someone who did not fill it in. The first rows for each country go to the owner.
4. **Open licences only.** Share-alike and non-commercial models never go on the list (section 1,
   check 1), so the licence gate of [ADR 0105](../decisions/0105-licence-gate.md) has none to ask about.
5. **Separable content.** Each landmark is its own tile content with its own metadata: source,
   author, licence, attribution text and placement error. The reconstructed building it replaces
   is kept, flagged, so a correction can switch back without a full rebuild.
6. **Attribution.** Each landmark is credited in the tileset credits and the product's
   attribution file: model name, author, licence, URL, and "used with permission of ..." where
   that applies. Name the architect where known.
7. **QA.** A landmark in a product that is not on the list, or whose row lacks its second check,
   blocks the release.
8. **Re-check.** A row is re-checked when its source page changes, and at least once a year.
   Licences and uploads disappear.

### 7.4 Takedown

1. **How to complain:** the README and the reference pages name a public route (an issue titled
   `Landmark model: <name>`) and a private contact for the owner.
2. **On a credible claim**, from a rights holder, an authority or a community: set the row to
   `do not use` **at once**, before arguing the point. Remove the landmark content from published
   products that the project hosts, and switch back to the reconstructed building.
3. **Reply** to the complainant with what was done, within a few working days.
4. **Then decide:** the owner, with legal advice if needed, decides whether to restore it.
5. **Record** the claim and the outcome in the row. Tell downstream users through the
   changelog: the project cannot recall copies others have made, which is one more reason to be
   strict before publishing.

## 8. Worked examples

Life dates are from Wikipedia [76] unless stated, and should be re-checked before a real
decision. "Models" refers to the rows in the [landmark table](3d-buildings-landmarks.md).

| Landmark | Design copyright | Other rights | Models found | Outcome |
|---|---|---|---|---|
| **Christchurch Cathedral** (NZ, built 1864 to 1904) | Expired. G. G. Scott died 1878, B. Mountfort 1898; New Zealand's term is 50 years [1]. | A church under reinstatement after the 2011 earthquake; any new design work is recent. | Two, both under proprietary terms. | **Do not use** the models found (licence). A clean, openly licensed scan of the historic fabric would be **use**. |
| **Sydney Opera House** (AUS) | In copyright. Jørn Utzon died 2008, so until the end of 2078 [2]. Section 66 covers pictures only. | Registered 3D shape mark for video-game software [55]; the Trust's by-law and image controls [53][54]. | Three; one marked `no` despite its CC BY label. | **Do not use** without the Trust's (and the estate's) permission. The plain reconstruction stays. |
| **Eiffel Tower by day** (FRA, 1889) | Expired. Eiffel died 1923, Sauvestre 1919. SETE: daytime images "are in the public domain" [52]. | France's moral rights never expire [11]; low risk for a faithful model. | Five; one marked `no` despite its CC BY label; one CC0. | **Use**, if the model passes provenance. Daytime textures only. |
| **Eiffel Tower by night** | The tower is free; the lighting is claimed as protected [52]. | SETE requires authorisation for professional use of night images. | n/a | **Use with conditions:** no night textures, no reproduction of the light show. |
| **Louvre pyramid** (FRA, 1989) | In copyright. I. M. Pei died 2019, so until the end of 2089. France's exception is for individuals and non-commercial use only [11]. | The palace around it is old and free. | Not checked. | **Do not use** a detailed model of the pyramid. The palace is a separate, possible candidate. |
| **Colosseum** (ITA, 1st century) | None. | Italian heritage code arts. 107 and 108: reproduction for profit needs permission and a fee [57]; courts enforce it for artworks [58][59]. No freedom of panorama. | Three; one marked `no` despite its CC BY label; one CC0 on OSM footprints. | **Use with conditions:** permission from the Italian authority, or keep it out of products that allow commercial reuse. Otherwise leave it out. |
| **Empire State Building** (USA, 1931) | United States: none as an architectural work (built before 1 December 1990) [4][6]. Elsewhere: the last of the three named partners (Harmon) died in 1958, so a life + 70 term would run to the end of 2028; whether foreign law protects it at all is untested. | Owner reported to hold many marks, including on the building's image [56]. *Gentile* suggests a depiction in context is not trademark use [51]. | Four; three marked `no` despite open labels. | **Use with conditions:** a clean model only; never in branding, thumbnails or as a stand-alone asset; trademark search first. Simplest to wait until 2029. |
| **A United States tower finished after 1990** | In copyright. § 120(a) covers "pictorial representations" [3]; a 3D model is untested. | Often a trademark too. | n/a | **Do not use** without permission. |
| **Sky Tower, Auckland** (NZ, 1997) | In copyright. Designed by Gordon Moller of Craig Craig Moller. Section 73 lists graphic works, photographs and films, not 3D models [1]. The Commons table shows ✓ for buildings in New Zealand [77], which decides (section 4). | SkyCity has a live picture mark of the tower's silhouette, 1116462, and SKY TOWER as a word mark (New Zealand register, searched 31 December 2026). No 3D shape mark was found; other countries' registers were not searched. SkyCity's website terms say nothing about images or models of the building (read by the owner, 30 December 2026). | Two under proprietary terms: **do not use**. ImmersiveMap (CC0): its only listed photographs, on the websites of Beca and SkyCity, have no licence: **do not use**. Sketchfab, "City campus with Skytower" (CC BY 4.0): it doesn't say where the tower came from, so its provenance is unknown, and the owner judged it not worth taking: **do not use**. | **Use with conditions,** for our own model only (owner, hub #65, 30 December 2026): opt-in, removed on request, its name and shape not used in our branding, product names, logos or thumbnails, and not released on its own before letters to the architects and SkyCity. The owner approved it knowing of the picture mark. It is the pilot of [ADR 0156](../decisions/0156-models-of-single-buildings.md). |
| **Atomium** (BEL, 1958) | In copyright. André Waterkeyn died 2005; the architects André and Jean Polak also count (death years not verified). Belgium's 2016 exception is open-worded [15]. | The operator states that every use of the image needs its permission [72], which sits badly with the 2016 exception. Past worldwide claims by the collecting society are reported. | Two (CC BY). | **Do not use** by default. A hard case: possible **use with conditions** after legal advice or with permission. |
| **Burj Khalifa** (ARE) | In copyright (SOM; lead designer Adrian Smith, born 1944). No usable exception in UAE law (not verified against the statute). | Emaar prohibits use of its buildings' visuals in advertising, media or branding, including CGI [73]. | Three (CC0, CC BY). | **Do not use** without Emaar's permission. |

| **Carlisle Castle** (GBR, 12th to 16th centuries; English Heritage guardianship) | Expired for the medieval fabric. The 19th- and 20th-century barracks may be in Crown copyright (not verified); the Commons table shows ✓ for buildings in the United Kingdom in any case [77]. | No English heritage-reproduction law found. English Heritage's photography and drone terms bind visitors; the project takes no photographs and flies no drones there, so they do not apply (owner, 27 December 2026). | One whole-castle model on Sketchfab, CC BY 4.0, with no description or capture method: provenance unknown, **do not use**. | **Owner's choice (hub #24):** plain LoD2 from Environment Agency LiDAR (OGL), plus an opt-in generic "fortified masonry" look with battlements in the GBR pack, applied by OSM tag ([ADR 0133](../decisions/0133-landmark-looks.md)). No third-party model, for generality. |

What the examples show:

- The **clear yes** cases are old buildings, outside the heritage-law countries, with a clean
  model. They exist, but the clean model is the scarce part.
- **Most famous modern landmarks are a no** without permission, unless the Commons table allows them
  and we make the model ourselves.
- **Old does not rescue** the Colosseum (heritage law), the Louvre court (modern addition) or
  the Eiffel Tower at night (lighting).

## 9. Limits and open questions

**This is not legal advice.** It is a desk study made in one day by an AI agent from statutes and
public statements. Have a lawyer with copyright and cultural-heritage experience review it before
any landmark stage ships, and certainly before one ships in a product offered for commercial
reuse.

Limits of this study:

- **Statutes change.** Several texts were read as WIPO Lex copies that may be out of date
  (Denmark 2014, Estonia 2017, Poland 2015, South Africa 2002, Ireland as enacted in 2000).
  Re-check a country's row against the current statute before its first landmark is used.
- **Translations differ.** The official English translation of Germany's § 59 omits the list of
  media that the German text contains [10]. Where a point matters, read the original.
- **Wording is not case law.** "No (2D list)" is our reading of the words. Courts may read
  "graphic work" or "pictorial representation" more widely or more narrowly.
- **Not researched:** design rights, unfair-competition law, personality and property-image
  rights by country, export and security rules in detail, and most countries' heritage laws.

Untested for 3D models, as far as we found:

1. Whether any freedom-of-panorama exception outside Japan covers a digital 3D model.
2. Whether a faithful photogrammetric scan has copyright, country by country.
3. Whether Italy's and Greece's heritage laws reach a city model that includes a monument among
   thousands of buildings, and whether they reach a publisher outside the country.
4. Whether plain LiDAR massing of a distinctive building reproduces its design.
5. Whether simplifying or restyling a model of a protected building touches moral rights.

### Open questions for the owner

1. **One rule or country exceptions?** Keep "permission needed for anything in copyright"
   everywhere, or allow recent buildings in Japan (and perhaps Belgium, Poland, Portugal,
   Austria) once a lawyer confirms the 3D point?
2. **Our own reconstructions.** Do LoD2 reconstructions of recent, distinctive buildings need a
   rule of their own? Our view: no, but record the reasoning in an ADR. The related question of
   aerial imagery textures on protected buildings (Germany's 2024 ruling) deserves a separate
   look.
3. **Heritage-law countries.** For Italy, Greece, Egypt and Mexico: ask for permission, leave
   landmarks out, or publish those regions without a commercial-reuse grant? Does the answer also
   apply to the plain reconstruction of a monument?
4. **The pre-1880 default.** Is "finished before 1880, architect unknown: treat as expired"
   acceptable, or should every building need an architect lookup?
5. **Which term to test against.** Life + 70 everywhere (our proposal), or the term of the
   building's own country (which would free New Zealand buildings 20 years earlier)?
6. **Permission letters.** Will the project ask architects, estates or owners for permission
   for prominent recent buildings (Sky Tower is the obvious first), and who signs?
7. **Second check.** Is a check by a second agent enough, or must the owner approve every `use`
   row?
8. **Takedown contact.** Which private address goes in the notice, besides GitHub issues?
9. **Legal review.** Who reviews this page and the first landmark list: the university's
   copyright office, or outside counsel?
10. **Indigenous sites.** Who does the project ask, and how, before raising the detail of any
    marae or wāhi tapu, and should such sites be flagged in the ordinary pipeline too?

## 10. Sources

All opened on 23 December 2026. "WIPO Lex copy" means the text held by WIPO, which may not be the
latest consolidation. Where a page could not be opened, the text above says "not verified".

**Statutes: copyright**

1. New Zealand, Copyright Act 1994 (ss 2, 22, 73, 94 to 99): <https://www.legislation.govt.nz/act/public/1994/0143/latest/DLM346202.html>
2. Australia, Copyright Act 1968, consolidation of 1 July 2022 (ss 10, 33, 65, 66), WIPO Lex copy: <https://www.wipo.int/edocs/lexdocs/laws/en/au/au416en.pdf> (redirects to the WIPO Lex record and its PDF)
3. United States, 17 U.S.C. § 120: <https://www.law.cornell.edu/uscode/text/17/120>
4. United States, 17 U.S.C. § 101, notes (Architectural Works Copyright Protection Act, effective date): <https://www.law.cornell.edu/uscode/text/17/101>
5. United States, 17 U.S.C. § 302: <https://www.law.cornell.edu/uscode/text/17/302>
6. U.S. Copyright Office, Circular 41, Copyright Registration of Architectural Works: <https://www.copyright.gov/circs/circ41.pdf>
7. Canada, Copyright Act (ss 6, 9, 32.2), WIPO Lex copy: <https://www.wipo.int/edocs/lexdocs/laws/en/ca/ca203en.pdf> (redirects to the WIPO Lex record and its PDF). The Justice Laws site refused automated access.
8. United Kingdom, Copyright, Designs and Patents Act 1988, s 62: <https://www.legislation.gov.uk/ukpga/1988/48/section/62>; s 12: <https://www.legislation.gov.uk/ukpga/1988/48/section/12>
9. Ireland, Copyright and Related Rights Act 2000, s 93 (as enacted): <https://www.irishstatutebook.ie/eli/2000/act/28/section/93/enacted/en/html>
10. Germany, Urheberrechtsgesetz § 59, German text: <https://www.gesetze-im-internet.de/urhg/__59.html>; official English translation: <https://www.gesetze-im-internet.de/englisch_urhg/englisch_urhg.html>
11. France, Code de la propriété intellectuelle (arts. L121-1, L122-5), WIPO Lex copy: <https://www.wipo.int/wipolex/en/text/484194>. Légifrance refused automated access.
12. Spain, Texto refundido de la Ley de Propiedad Intelectual (arts. 26, 35; transitional provision 4): <https://www.boe.es/buscar/act.php?id=BOE-A-1996-8930>
13. Portugal, Código do Direito de Autor e dos Direitos Conexos (art. 75), WIPO Lex copy: <https://www.wipo.int/wipolex/en/legislation/details/17387>
14. Netherlands, Auteurswet (art. 18), WIPO Lex copy: <https://www.wipo.int/wipolex/en/text/468398>
15. Belgium, Code de droit économique, Book XI (art. XI.190), WIPO Lex copy: <https://www.wipo.int/wipolex/en/legislation/details/18388>
16. Luxembourg, Loi du 18 avril 2001 sur les droits d'auteur (art. 10), WIPO Lex copy: <https://www.wipo.int/edocs/lexdocs/laws/fr/lu/lu043fr.pdf>
17. Switzerland, Copyright Act (arts. 2, 27, 29, 30), Fedlex English text: <https://www.fedlex.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/1993/1798_1798_1798/20220101/en/html/fedlex-data-admin-ch-eli-cc-1993-1798_1798_1798-20220101-en-html.html>
18. Austria, Urheberrechtsgesetz (§ 54), WIPO Lex copy: <https://www.wipo.int/wipolex/en/text/481825>
19. Denmark, Consolidated Act on Copyright 2014 (§ 24), WIPO Lex copy: <https://www.wipo.int/edocs/lexdocs/laws/en/dk/dk091en.pdf>
20. Sweden, Lag (1960:729) om upphovsrätt (§ 24): <https://www.riksdagen.se/sv/dokument-och-lagar/dokument/svensk-forfattningssamling/lag-1960729-om-upphovsratt-till-litterara-och_sfs-1960-729/>
21. Norway, Copyright Act 2018 (§ 31), WIPO Lex copy: <https://www.wipo.int/wipolex/en/legislation/details/18687>
22. Finland, Copyright Act (§ 25 a, Swedish text), WIPO Lex copy: <https://www.wipo.int/wipolex/en/text/466938>
23. Iceland, Copyright Act No. 73/1972 (art. 16), WIPO Lex copy: <https://www.wipo.int/wipolex/en/legislation/details/18497>
24. Estonia, Copyright Act (§ 20¹), WIPO Lex copy: <https://www.wipo.int/edocs/lexdocs/laws/en/ee/ee222en.pdf>
25. Latvia, Copyright Law (s 25), official English text: <https://likumi.lv/ta/en/en/id/5138>
26. Lithuania, Law No. VIII-1185 on Copyright and Related Rights (art. 28), WIPO Lex copy: <https://www.wipo.int/wipolex/en/legislation/details/15422>
27. Poland, Act of 4 February 1994 on Copyright and Related Rights (arts. 33 to 35), WIPO Lex copy: <https://www.wipo.int/wipolex/en/legislation/details/16154>
28. Czechia, Act No. 121/2000 (§ 33): <https://www.zakonyprolidi.cz/cs/2000-121>
29. Greece, Law 2121/1993 (art. 26), Hellenic Copyright Organization: <https://www.opi.gr/en/library/law-2121-1993>
30. Türkiye, Law No. 5846 (art. 40), WIPO Lex copy: <https://www.wipo.int/edocs/lexdocs/laws/en/tr/tr174en.pdf>
31. Russian Federation, Civil Code Part Four (art. 1276), WIPO Lex copy: <https://www.wipo.int/wipolex/en/legislation/details/23256>
32. Ukraine, Law No. 2811-IX on Copyright and Related Rights (art. 22): <https://zakon.rada.gov.ua/laws/show/2811-20/print>
33. Japan, Copyright Act (arts. 46, 51, 52), CRIC translation: <https://www.cric.or.jp/english/clj/cl2.html>; Japanese text, WIPO Lex copy: <https://www.wipo.int/wipolex/en/text/479970>
34. Republic of Korea, Copyright Act (art. 35), WIPO Lex copy: <https://www.wipo.int/wipolex/en/legislation/details/22258>
35. China, Copyright Law as amended 2020 (arts. 23, 24), WIPO Lex copy: <https://www.wipo.int/wipolex/en/legislation/details/21065>
36. Hong Kong, Copyright Ordinance Cap. 528 (s 71), WIPO Lex copy: <https://www.wipo.int/edocs/lexdocs/laws/en/hk/hk215en.pdf>
37. Singapore, Copyright Act 2021 (s 265): <https://sso.agc.gov.sg/Act/CA2021?ProvIds=P15->
38. India, Copyright Act 1957 (ss 22, 52), French translation, WIPO Lex copy: <https://www.wipo.int/edocs/lexdocs/laws/en/in/in107en.pdf>
39. Brazil, Lei 9.610/1998 (arts. 41, 48): <https://www.planalto.gov.br/ccivil_03/leis/l9610.htm>
40. Mexico, Ley Federal del Derecho de Autor (arts. 29, 148), WIPO Lex copy: <https://www.wipo.int/wipolex/en/legislation/details/18077>
41. Argentina, Ley 11.723: <http://servicios.infoleg.gob.ar/infolegInternet/anexos/40000-44999/42755/texact.htm>
42. South Africa, Copyright Act 98 of 1978 (s 15), WIPO Lex copy: <https://www.wipo.int/wipolex/en/legislation/details/4067>
43. Egypt, Law No. 82 of 2002 (art. 171), WIPO Lex copy: <https://www.wipo.int/edocs/lexdocs/laws/en/eg/eg001en.pdf>
44. Wikimedia Commons, "Copyright rules by territory" pages for the countries above (finding aid only; no text or table copied), for example: <https://commons.wikimedia.org/wiki/Commons:Copyright_rules_by_territory/Italy>

**Treaties and EU law**

45. Directive 2006/116/EC (term of protection): <https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32006L0116>
46. Directive (EU) 2019/790, art. 14: <https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32019L0790>
47. Directive 96/9/EC (databases), art. 7: <https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:31996L0009>
48. Regulation (EC) No 864/2007 (Rome II), art. 8: <https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32007R0864>
49. Berne Convention (arts. 5, 6bis, 7): <https://www.wipo.int/wipolex/en/text/283698>

**Cases**

50. *Meshwerks, Inc. v. Toyota Motor Sales U.S.A., Inc.*, 528 F.3d 1258 (10th Cir. 2008), opinion text: <https://en.wikisource.org/wiki/Meshwerks,_Inc._v._Toyota_Motor_Sales_U.S.A.,_Inc./Opinion_of_the_Court>
51. *Rock and Roll Hall of Fame and Museum, Inc. v. Gentile Productions*, 134 F.3d 749 (6th Cir. 1998), opinion text: <https://cyber.harvard.edu/bridge/Philosophy/1998rock.txt.htm>

**Owners, authorities and other rights**

52. SETE, "The Eiffel Tower image", archived copy of 15 December 2026 (the live page refused automated access): <https://web.archive.org/web/20261215081956/https://www.toureiffel.paris/en/business/use-image-of-eiffel-tower>
53. Sydney Opera House, "By-Law" (Sydney Opera House Trust By-law 2026): <https://sydneyoperahouse.com/law>
54. New South Wales, Premier's Memorandum M2025-05: <https://arp.nsw.gov.au/m2025-05-sydney-opera-house-use-of-sydney-opera-house-site-image-or-brand>
55. IP Australia, trade mark 2428864: <https://search.ipaustralia.gov.au/trademarks/search/view/2428864/details>
56. Gerben IP, "Trademark Enforcement Strategies: How the Empire State Building Protects Its Brand" (secondary): <https://www.gerbenlaw.com/blog/trademark-enforcement-strategies-how-the-empire-state-building-protects-its-brand/>
57. Italy, Legislative Decree 42/2004, art. 107: <https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2004-01-22;42~art107>; art. 108: <https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2004-01-22;42~art108>
58. Communia, "Tales of public domain protection in Italy" (2023, secondary): <https://communia-association.org/2023/07/10/tales-of-public-domain-protection-in-italy/>
59. Communia, "A case as sweet and sour as balsamic vinegar" (2024, secondary): <https://communia-association.org/2024/11/25/a-case-as-sweet-and-sour-as-balsamic-vinegar/>
60. Kluwer Copyright Blog, "Michelangelo's David and cultural heritage images" (2023, secondary): <https://legalblogs.wolterskluwer.com/copyright-blog/michelangelos-david-and-cultural-heritage-images-the-italian-pseudo-intellectual-property-and-the-end-of-public-domain/>
61. Communia, Policy Paper 20 on the right to use public-domain heritage (2024, secondary): <https://communia-association.org/wp-content/uploads/2024/06/Policy-Paper-20-on-the-right-to-use-Public-Domain-heritage.pdf>
62. Egypt, Law No. 117 of 1983 (Antiquities Protection Law), unofficial English translation by Andersen Egypt: <https://eg.andersen.com/wp-content/uploads/2026/07/Law-No.-117-of-1983.pdf>
63. Mexico, Ley Federal sobre Monumentos y Zonas Arqueológicos, Artísticos e Históricos, art. 17 (unofficial site): <https://mley.mx/LFMZAAH/articulo/17/>
64. Parks Australia, Uluṟu-Kata Tjuṯa National Park, permits: <https://parksaustralia.gov.au/uluru/plan/permits>
65. Uluṟu-Kata Tjuṯa National Park media guidelines (April 2022): <https://uluru.gov.au/static/27cb169f475f558b006a4173fbd846f0/uktnp-document-uktnp-media-guidelines-apr22.pdf>
66. New Zealand, Heritage New Zealand Pouhere Taonga Act 2014 (s 6): <https://www.legislation.govt.nz/act/public/2014/0026/latest/whole.html>
67. Google Maps/Google Earth Additional Terms of Service: <https://www.google.com/help/terms_maps/>
68. Google, Geo guidelines: <https://about.google/brand-resource-center/products-and-services/geo-guidelines/>
69. Open Heritage 3D, FAQ: <https://openheritage3d.org/faq>
70. Sketchfab, Terms of Use (s 4.4): <https://sketchfab.com/terms>
71. Creative Commons Attribution 4.0 International, legal code: <https://creativecommons.org/licenses/by/4.0/legalcode.en>
72. Atomium, "Copyright": <https://atomium.be/copyright>
73. Emaar, asset usage policy, archived copy of 24 October 2026 (the live page refused automated access): <https://web.archive.org/web/20261024160145/https://www.emaar.com/en/emaar-asset-usage-policy>
74. Legal Tribune Online, report on BGH I ZR 67/23 (secondary): <https://www.lto.de/recht/nachrichten/n/izr6723-bgh-drohnen-urheberrecht-bilder-vg-bild-kunst>
75. heise online, "Bundesgerichtshof: Freedom of panorama does not apply to all drone footage" (secondary): <https://heise.de/-9993735>
76. Wikipedia, for life dates and construction dates (tertiary; re-check before a decision), for example: <https://en.wikipedia.org/wiki/Sky_Tower_(Auckland)>
77. Wikimedia Commons, "Commons:Freedom of panorama/table", read 27 December 2026 (page last edited 8 October 2026; permanent link oldid=1284646654): <https://commons.wikimedia.org/wiki/Commons:Freedom_of_panorama/table>
78. IPONZ (Intellectual Property Office of New Zealand), "Crown copyright", read 2 January 2027: <https://www.iponz.govt.nz/get-ip/copyright/crown-copyright/>
