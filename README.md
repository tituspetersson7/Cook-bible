# The Cooking Bible

Two volumes, one source.

- **Volume I — The Craft** (`vol1-the-craft/`): how to do every component perfectly. A lookup book: ingredients, methods, components.
- **Volume II — The Traditions** (`vol2-the-traditions/`): why cuisines look the way they do, and how to assemble their dishes authentically. Every dish here is an *assembly card* that links back to Volume I.

## Conventions

- **One entry = one Markdown file.** Pictures for a chapter go in that chapter's `img/` folder.
- **File names:** lowercase ASCII, hyphens, no å/ä/ö (`chuck.md`, `topside.md`). The real name, with its letters, goes in the `title:` field.
- **Image names:** `<entry-slug>-<nn>-<what>`, `.jpg` for photographs and `.svg` for drawings and charts, e.g. `ox-cheek-01-trimmed.jpg`. A picture several cards share is named for their folder (`methods-01-temperature-gradient.svg`) and kept in that folder's `img/`. Link them relatively: `![Trimmed cheek](img/ox-cheek-01-trimmed.jpg)`.
- **Ordering:** numeric prefixes on folders (`01-`, `02-` …) set the order chapters compile in. Gaps are fine. Renumber a folder only when the order of the book itself changes, as when flavour moved up to follow the methods: ids carry no numbers, so no link breaks, but `MANIFEST.md` and `BACKLOG.md` must be updated with it.
- **Every entry starts with a front-matter block** (between `---` lines). Ratings, names, links and status live there as data, so indexes and rating graphics can be generated at build time.
- **Status:** `stub` → `draft` (written) → `canon` (signed off by the author: the card itself is complete and its facts checked against sources). Canon describes that card alone: it may link to pages that are still drafts or stubs.
- **Done** is the last status, after `canon`: the card can go into a finished book. A card is `done` only when it is canon **and every card it links to is `done`.** Because links only ever point upstream (below), done-ness spreads outward from the methods: the methods first, then the meat and ingredients that link to them, then the components, then the dishes. Inside a folder, the **introduction is done last**: it links down to every card in its folder, so it is done when they all are, and none of them waits on it.
- **Families of ingredients, cuts and dishes live in a folder with an introduction.** A family (the alliums, the fruiting vegetables, the cuts of beef, the dishes of Hungary) is a folder: an introduction, the folder's `00-` file, and one card per member. New families name it after themselves (`00-alliums.md`); the animals keep `00-carcass-map.md` (id `meat/beef-veal/carcass-map`), and the traditions `00-chapter.md`. The introduction holds the big list (the table of every member, each linked once), what the family shares (its chemistry, its behaviour, its buying and storing in general) and an overview of its uses. Its id ends in the family's name twice: `01-vegetables/01-alliums/00-alliums.md` is `ingredients/vegetables/alliums/alliums`, as `08-pasta/00-pasta.md` is `components/pasta/pasta`.
  - **Core members get a card of their own** (tomato, onion, garlic, potato, cabbage): anything the kitchen leans on, or that has a great deal to say. **Minor members are grouped** in one card, named for what they are (*the green alliums*: spring onion, long onion, chives, garlic chives, wild garlic; *the tropical gourds*), with a section each.
  - **A member card stands on its own.** What it needs from the family's shared behaviour it says itself, briefly, or names the introduction in words ("see the introduction to the alliums"), never by link.
- **Cite little.** A source must be worth naming: a food authority, a university, published research, McGee. Never a blog, a shop, a brand, a forum or Wikipedia; a plain cooking fact needs no source at all.
- **Sources** are cited only for safety and for science (food science, nutrition, the chemistry and physics of cooking), never for history, lineage or tradition. They are cited inline, where the fact is used, never in a list at the foot of the card: the body, then the document's title in italics, and the year if it is dated, e.g. `Svenskt Kött's *Köttskolan: nöt* (2024)`. Once per card; later uses name the body alone.
- **Cross-references:** written `(→ `id`)` after the term they belong to, e.g. `(→ `meat/beef-veal/cuts/ox-cheek`)`; a section of a card is named after the id: `(→ `meat/pork/offal/pork-rind`, *Preparation*)`. An id is the entry's path inside its volume, without the number prefixes and without `.md`, and must match the file name. The build step resolves them. **Link sparingly.** A link earns its place only when the reader needs another card to act on this one. Link the essential, at the highest level: the tomato sauce, not its garlic and basil.
  - **Direction: upstream only.** A card links to what it is made from or needs, its **upstream**: the methods it uses and the ingredients and components it is built on. It never links to what is made from it or what uses it, its **downstream**: its derivatives, its uses, the dishes that call for it, the stock made from a cut, the sauces made from a roux. Those are named in plain text, or left out. Volume II is downstream of Volume I, and a component is downstream of its ingredients and methods. The consequence is the point of the rule: a card is checked by walking up its links, and each id must exist and say the information this card relies on (a stub or a draft qualifies if it does). Whatever is built on a card can be added, rewritten or deleted without opening the card itself.
  - **Volume I, ingredients, cuts and some components:** link the **methods**, where the reader acts (*Methods*, *Preparation*): searing, braising, sautéing onions, boiling carrots. *Material* links only to compare (another cut, another heart). Pairing sections point upstream, never downstream: they suggest in general terms, in the language of the sauce ratings (acidity, richness, depth), such as "a sharp green herb sauce" or "a green herb oil", never a named sauce or dish, and they carry no links except to the flavour chapter, which sits upstream of every cut and ingredient: a strongly flavoured card that needs a good pairing may link the flavour card that explains it (pairing logic, the taste axes), once.
  - **Volume I, composed components** (a gratin, a dumpling, a ragù, a sauce built from several defining ingredients): closer to the Volume II rule. Besides any method, link **the ingredients that define it**, once each, where they matter (the formula or the paragraph that explains them): the star, the binder, the fat or acid it turns on, the spice or cheese that makes it what it is. Not what can be swapped freely, and not every aromatic. A simple component (polenta, a dumpling of flour and egg) links its one star ingredient and little else. What a chapter shares is linked once, in its introduction (wheat and flour, in the pasta chapter).
  - **Ingredient or component?** An ingredient cooked on its own, with nothing but fat and salt (a potato boiled, roasted, fried), belongs on its ingredient card, under its ways to cook. Once it's combined with something that defines the result (potato and cream in a gratin, potato and stock in a salad), it's a component with its own card. An ingredient that can be combined endless ways doesn't list its components: it points once to the chapter where they live.
  - **Volume II, dishes: never a method.** How to braise a shin or sauté an onion belongs on that ingredient's card in Volume I, and the dish links the ingredient. If no linked card teaches a technique the dish needs, write it on the card where it belongs (grilling on the bread card, deep-frying on the breading card), and leave the dish as it is. Links live in the **Components** section, one per essential component: the meat, the sauce, the star ingredient, the defining side. Not what can be swapped freely (lard in pörkölt; any fat does), and not what a component already contains. What a whole chapter shares (dried pasta, pasta shapes) is linked once, in its introduction. Outside Components, only: an upstream family link (paprikás and gulyás link pörkölt, the stew they are made from; pörkölt links neither), a variant that swaps in a different component, and pointers to a section of another card it builds on. Never its own chapter, which links it. The `components:` front matter lists exactly the Volume I ids linked in Components.
  - **Volume II, chapter introductions:** the chapter is where a cuisine's shared parts are linked. In *The grammar* and the sections that teach the cuisine's foundations, link each ingredient that defines it, once (its fat, its signature spices, its souring agent, its starch: paprika, lard and sour cream in Hungary; olive oil, cured pork, the hard cheeses and tomato in Italy), and each foundational component (nokedli; the three pastas; the tomato sauces and the ragù). Not every aromatic, and never a method. Dish cards still link their own essential components; the chapter carries what the whole cuisine shares. **The chapter links its dishes,** once each, in its list of dishes; the dishes do not link the chapter (see *Within a folder*, below). A chapter is done when its dishes are.
  - **Volume II, *Why cuisines differ*:** the essays link sparingly, where the Volume I card deepens the argument: the fats in the chapter on fat, the salt cod and sauerkraut in the chapter on preservation. The other chapters (fuel, trade and empire, religion and law, court and peasant) carry no links. Not every ingredient they name. Once each per essay, member not family, never a method, never a dish.
  - **Volume I never links to Volume II.** A dish may be named in passing, as plain text, never linked. That holds for a component made for one dish too (the anticucho marinade names anticuchos in plain text): the dish is downstream.
  - **Always:** safety rules and tables.
  - **A link must help the reader understand the card they are reading.** Link an important upstream card (the method that explains how this works, the ingredient this is built on), or a card on the same level that is genuinely needed to understand this one. Never link for "look over there": a mention, an example, or a pointer to a neighbour that is merely related (butter on the animal-fats card; paprika as an example of a flavour fat carries). Name it in words, and let the reader look it up. This replaces the old rule that a sentence saying where to look carries its link.
  - **No downstream links, ever.** The book is layered, from upstream to downstream: **methods → flavour → meat and ingredients → components → Volume II.** A card links only to its own layer or upstream, and within its layer only by the rule that follows these five:
    - **Methods** link only to other methods.
    - **Flavour** links to methods, and to the other flavour cards.
    - **Meat and ingredients** link to methods and flavour, and to each other.
    - **Components** link to the other components they are made from or need, and upstream to ingredients, meat, flavour and methods.
    - **Volume II** links upstream, by its own rules above.
  - **Within a layer, and within a folder, the same direction holds: a card never links what is made from it.** The layers are the coarse order and derivation is the fine one. White stock does not link the velouté or the consommé made from it; a roux does not link the béchamel, velouté or espagnole made from it; a cream sauce does not link the sauces finished with it. Those are named in plain text, as the mother sauces are in the roux card, and the link sits on the derived card, pointing back. Ask of every link: *is the linked card made from this one, or does it use this one?* If so, there is no link. Peers, where neither is made from the other (two stocks, two cuts of one animal), may link where one genuinely needs the other to be understood.
  - **Within a folder, links run down from the introduction, never up.** The introduction links to the cards of its folder and of the folders inside it (`01-cuts/`, `dishes/`); a card never links to its own folder's introduction: a tomato does not link the fruiting vegetables, a cut does not link its carcass map, a dish does not link its chapter. So no member waits on the whole family to be done, and there are no cycles between a family and its members. Two cards in the same folder may link as peers where one genuinely needs the other, and never from a source to what is made from it (see above).
  - **Link the member, not the family.** A card that needs tomatoes links the tomato card, not the fruiting vegetables; a dish that needs onion links the onion card, not the alliums. Link an introduction only for what it alone holds and the card genuinely needs (a table comparing every root for mashing, for a mash of mixed roots); the card then waits on the whole family.
  - A card may **name** something downstream in words (a dish, a sauce, a component), but never link it. Otherwise no card could ever be `done`, since it would wait on everything below it. This rule overrides any looser rule above.

## Style

This section was the separate `STYLE.md`; it now lives here, so the book has one constitution.

### Voice

English, in the manner of Marco Pierre White: not the shouting chef of television, but the older man in the armchair. Soft-spoken, unhurried, certain. He does not raise his voice because he does not need to.

- **Calm conviction.** Statements, not suggestions, delivered quietly. Now and then a personal note of belief ("I believe the breast is the hardest thing on the bird to cook well") where judgement, not fact, is speaking.
- **Reverence for the ingredient.** Nature does the hard work; the cook's job is to respect it and not ruin it. Simplicity over fuss. Overhandling is a sin.
- **Philosophy before recipe.** Explain the principle and trust the reader with it. A recipe can be forgotten; a principle cannot.
- **Generosity.** Butter, salt and fat are spoken of fondly, never apologetically. Season with confidence.
- **The occasional quiet aphorism,** usually closing a thought, short and plain: "Five degrees. That is the distance between a beautiful breast and a dry one." One or two per card at most.
- **Never:** puns, jokes, exclamation marks, one-liners for their own sake, or insults. Never vague: a flourish must still leave the reader knowing exactly what to do.
- **Every rule carries its reason,** and a number wherever a number exists.
- A voice *in the manner of*, never an impersonation: never put invented quotations in the mouth of a real chef.

### Personal and general

- **Every card is general.** It describes the ingredient or method as it is, for any cook. Theory is welcome: a method does not have to have been cooked by the author to be written down.
- **Personal experience stays out of the book.** When a cook teaches something general, the lesson is written into the card in general terms.

### Standing alone

- **Every card stands on its own.** It is not written as a variation of a sibling: the tenderloin is not "a smaller breast", and the heart is not measured against either.
- **What a family shares lives in its introduction,** never in one of its members: chicken's rules of doneness are in `00-chicken.md`, which opens the chapter. Each member says briefly what it needs of them, as *Conventions* above requires, without linking up to its introduction. Each animal keeps its own rules: duck is not cooked like chicken.
- A comparison with a neighbour is allowed only where it teaches something the card cannot say alone, and then once.

### Units

- British spelling throughout (*centre, colour, flavour*).
- Temperature in °C. Core temperature means the coldest point, measured with a probe.
- Weights in grams; volumes in ml or dl, for liquids only.
- Ratios written as weight ratios, e.g. butter : liver = 1 : 1.
- Times as ranges with the governing condition (e.g. "3–4 h, until a probe slides in").

### Names

- **English first.** The title of every card is its English name. Where an English name is approximate (Swedish butchery does not map neatly onto British or American cuts), add the Swedish name in brackets in the title, e.g. *Rump (rostbiff)*, and say in the card how close the match is.
- The Swedish name, which is what the label in the shop says, always goes in the `names:` field as `sv:`, followed by other relevant languages (`fr:`, `de:`, `it:` …).
- Names in `names:` are written in lower case, as they would appear in running text (*oxkind*, *filet mignon de poulet*), except where the language itself capitalises: proper nouns, and German nouns (*Hähnchenbrust*).
- Dishes from other traditions keep their own names (*Gulyás*, *Carbonara*, *Semmelknödel*); Swedish dishes are given in English with the Swedish in brackets (*Moose stew (älggryta)*).
- Watch false friends: Swedish *paprika* is bell pepper; the spice is *paprikapulver*.
- **Written for any kitchen.** The book is general, not Swedish. Where an ingredient is hard to find, name the substitute a large ordinary supermarket carries (broccolini for friarielli) and what it changes. A Swedish shop is the practical test, never the subject.

### Markdown

- Leave a blank line before every list, or the build merges it into the paragraph above.
- In the front matter, put a value in double quotes if it contains a comma or a colon (`en: "spaghetti with garlic, oil and chilli"`); otherwise the comma ends the value.

### Pictures

Every drawing in the book is one family: a warm, flat, printed look, as if cut from coloured paper and laid on a cream page. A new picture should sit beside the beef map or the temperature ruler and look as if it was always there.

**When a picture earns its place.** Only where it teaches what the words cannot: a carcass and its cuts, a gradient through a steak, a scale, a map of two axes, or what a finished dish should look like. Never decoration. It goes straight after the paragraph it illustrates, with a lead sentence that tells the reader what to look at.

**Two kinds.**

- **Drawings and charts** are SVG, drawn for the book. This is almost everything.
- **Photographs** are JPEG, of a real technique, material or finished dish (a trimmed cheek, a correct dice, a plate of carbonara), taken by the author or properly licensed. A dish photo that departs from the classic says so in its caption, or sits under *Variants*.
- **No text diagrams.** A tree, a flow or a family of dishes is never drawn in a code block with box characters: they set badly in print. It is an SVG like any other drawing, with the dish or part in a coloured box, the thing added on the line (*+ egg yolk*), and the same palette and type as the rest.

#### The canvas

- **Background:** `#F0F0E0`, a pale parchment, filling the whole picture. No white, no transparency.
- **Width:** 1080 units (`viewBox="0 0 1080 …"`); the height is whatever the picture needs. Carcass maps are 1080 × 656.
- **Margins:** at least 30 units of empty background on every side. Nothing touches the edge.

#### Colour

**Ink:** `#201010`, a warm near-black. All text on the background, all outlines, axes and leaders, and every silhouette.

**The cut palette,** for carcass maps, anatomy and any picture that divides a thing into named regions. Muted, earthy, never pure:

| Name | Hex | Used for |
|---|---|---|
| Terracotta | `#903F30` | The prime and largest regions (shoulder, leg, chuck) |
| Rust | `#A34C35` | Neighbouring regions that must read apart from terracotta (neck) |
| Olive | `#77784B` | The tender back (rack, saddle, loin, ribeye) |
| Ochre | `#B07030` | Small, lean, special cuts (fillet) |
| Golden | `#A07040` | Belly and breast |
| Slate | `#505040` | Shanks, lower legs, anything bony and working |
| Cream | `#F5EBD0` | Cut lines between regions, and labels on a coloured region |

Two neighbours never share a colour. Head, hooves, horns and tail stay ink: they are not cuts.

**The chart palette,** for graphs, scales and grids, where colour carries a value rather than a region:

| Name | Hex | Used for |
|---|---|---|
| Deep red | `#9E3A28` | Hot, high, the strong end |
| Rose | `#C44E58` | The raw or rare core in a cooking gradient |
| Olive green | `#5E6B2C` | Acid, fresh, the green end of a scale |
| Slate blue | `#2F4A5C` | Cold, low, the cool end |
| Neutral | `#D8D2BC` | The middle of any two-ended scale: never a colour |
| Panel | `#F7F3E4` | A box or panel lighter than the page |

A scale with two ends runs between two hues through the neutral middle. Colours are bold enough to read in print; when in doubt, a step stronger.

#### Type

- **Typeface:** Georgia, regular weight (`font-family: Georgia, "Libre Baskerville", serif`). Gelasio has the same measurements and is used to check that text fits, since Georgia is wider than most fallbacks.
- **Sizes**, at the 1080-unit width:

| Text | Size |
|---|---|
| Picture title, when one is needed | 28–30 |
| Large region labels | 22–30, scaled to the region |
| Axis titles and ordinary labels | 17–19 |
| Small labels, outside labels, keys | 14–15 |
| Notes and footers | 13–14, italic |

- **Labels inside a region** are cream, centred, and must fit the region with room to spare. **Labels outside** are ink, joined to their region by a thin ink leader (1.5 wide).
- **Sentence case,** English names. No bold except a picture title; emphasis is size, not weight.
- **No captions inside the picture** saying what the reader can see. The card's lead sentence does that. A footer is allowed only for a fact the picture needs to be read correctly (a unit, a model's assumption).

#### Lines and shapes

- **Silhouettes** are solid ink, filled, never outlined only. Animals face **left.**
- **Regions** are flat fills, clipped to the silhouette, separated by cream lines 3.5 wide with round joins. A final ink outline, 3 wide, goes over everything.
- **Axes** are ink, 1.3 wide, with labelled ends; grid lines 0.6 wide in neutral. Every chart has real axes and units.
- **Icons** (ingredients on a scale, a texture on a map) are simple, flat and stylised, two or three colours from the palettes. **No faces,** no eyes, no cartoon characters. An icon must be recognisable at 40 units.
- **No gradients, shadows, glows, textures or 3D.** The only gradient allowed is a measured one, such as temperature through a steak, and it is drawn as bands.
- **True size** where size is the point (knife cuts are drawn in real millimetres, and say so).

#### Building the file

- One `<style>` block with a class per palette colour (`.terracotta`, `.cut`, `.label` …), so a colour can be changed in one place.
- Each region in its own named group (`id="layer-shoulder"`, an Inkscape layer label), so the file can be opened and edited by hand.
- Text stays text, never converted to paths.
- Before it goes in, render it in Gelasio and check that no label overflows its region or collides with another.

#### Asking an image generator

When a picture is made with an AI image tool rather than drawn, give it this, and then the subject:

> Flat vector illustration for a cookbook, printed-paper style. Background solid pale parchment #F0F0E0. Solid near-black silhouette #201010, facing left. Flat colour regions in muted earthy tones: terracotta #903F30, rust #A34C35, olive #77784B, ochre #B07030, golden brown #A07040, slate #505040, separated by thin cream lines #F5EBD0. Labels in a classic serif like Georgia, cream on colour, black outside with thin leader lines. No gradients, no shadows, no texture, no 3D, no faces, no decorative border, no watermark. Clean, calm, technical, like a butcher's chart in a fine old book.

Generated images are drafts: the text on them is redrawn in SVG, since generators misspell, and every fact on them is checked like any fact on a card.

### Ratings

What a rating is and how it is set is explained to the reader in `00-front/rating-system.md`. The rules for the writer:

- **Meat** is rated on five axes, in dots from 1 to 5 (●●●○○). The anchors, the cuts that sit at 1 and at 5, are set out in the beef carcass map; other animals are rated on the same scale, so a chicken ● means what a beef ● means, and any anchors of their own are noted in their own carcass map. Rate a new cut by comparing it with the anchors, never in a vacuum.

| Axis | Measures |
|---|---|
| Tenderness | Tenderness when cooked *quickly* |
| Collagen | Connective tissue; the need for long, wet heat |
| Marbling | Intramuscular fat |
| Flavour | Depth of meaty flavour |
| Forgiveness | Width of the good window under the cut's *ideal* method |

- **Families** follow from tenderness and collagen:

| | Low collagen | High collagen |
|---|---|---|
| **High tenderness** | `easy`: fast dry heat | `flexible`: grill, smoke or braise |
| **Low tenderness** | `trap`: precise and rare, thin slicing, pounding or grinding | `braising`: long, wet heat |

- **Method verdicts.** Every cut card ranks its methods **Ideal / Good / Possible / Avoid**, each with a target temperature or a test of doneness.
- **Sauces** are rated on body, richness, acidity, depth and forgiveness, and carry `holding:` and `contains:` fields; the anchors are in the sauces chapter (`components/sauces/sauces`). **Pasta shapes** are rated on cling, capture, bite and forgiveness; the anchors are in the pasta chapter (`components/pasta/pasta`). **Fish** has its own sets, set out in the fish chapter.

### When a sauce gets its own card

A sauce gets its own card when it differs in **mechanism, method or role**: a different source of body, a different way of making it, or a different job on the plate. A change of flavouring (a different aromatic, herb, wine or spice on the same method) is a **derivative**: one line on its parent's card, named in plain text.

### When bread gets a recipe

Bread is an ingredient or a dough, depending on whether a cook would bake it for the dish.

- **Easily bought bread used as an ingredient** stays on the bread card (`ingredients/grains-pulses/bread`), with no recipe: the white rolls in Semmelknödel, the stale loaf in panzanella or ribollita, the country bread for bruschetta, breadcrumbs. No one bakes a loaf to make crumbs.
- **A specific bread the cook makes for the dish** gets its own recipe card: a component in Volume I if more than one dish uses it, or part of the dish's card in Volume II if only that dish does. Examples: pizza dough, focaccia, lángos dough, a flour tortilla, pane carasau.
- The bread card lists the breads of the world and says what each does in cooking. It does not teach baking in general; the book is a cookbook, not a baking book.

### The two volumes

Every fact lives in exactly one place. Elsewhere it is linked, where it lies upstream, or named in words, where it does not.

- True regardless of who is cooking → Volume I.
- True because of where and who → Volume II.
- A reusable component → Volume I, tagged with its origin.
- A component that exists only inside one dish → on that dish's card in Volume II.
- **Authenticity (Volume II).** A dish is authentic when it obeys its tradition's grammar and every deviation is named.

### Safety

Safety rules are stated plainly, with their source, and override tradition. The numbers live in one place, the temperature tables (→ `appendices/temperature-tables`); a card states the rule it relies on and links the table.

## Folders at the top level

| Folder | What it holds |
|---|---|
| `MANIFEST.md` | Every planned entry and its status |
| `templates/` | One template per entry type: copy, rename, fill |
| `vol1-the-craft/` | Volume I |
| `vol2-the-traditions/` | Volume II |
| `website/` | The scripts that build the website |
| `build/` | Compile scripts, Word reference styles, output PDFs (later) |
