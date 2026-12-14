# What the export holds

The export is one JSON file in format `placehead-graph/1`. This page lists every field. `audit.py`
check 1 fails on any key that is not in this list. Check 2 fails on any string that is not a token
or a word of the format.

## Tokens

Every name from the design becomes a token. A token is a two-letter prefix and a number.

| Prefix | Stands for | Example |
|---|---|---|
| `oi` | an instance (a cell or a memory) | `oi1514` |
| `ob` | a port, or a bus of ports. A bus bit keeps its index. | `ob3[7]` |
| `oc` | a cell type (a library cell or a memory macro) | `oc2` |
| `op` | a pin of one cell type. A bus pin keeps its index. | `op41[12]` |
| `on` | a net | `on988` |

The numbers come from a random shuffle. They are not hashes of the names, so a reader cannot test
a guessed name against a token. The key in `work/key.json` is the only map back to the names.
`obfuscate.py` stops if any token equals a real name in the design.

A bus keeps its bit indices because an analysis may move a bus's pins as a group. So a reader can see
that `ob3` has 32 bits. A reader cannot see that it was named `rdata`.

## Fields

Units are um, times the scale if `--scale` was used. With `--units grid`, every x is in site widths
and every y in row heights (see "Grid units" below). The die's lower-left corner is at (0, 0).

| Field | Holds | An analysis uses it to |
|---|---|---|
| `format` | `placehead-graph/1` | read the file |
| `design` | the word `design`, never the design's name | label the page |
| `die` | die corners: `[0, 0, width, height]` | draw the floorplan and bound moves |
| `kinds` | `["comb", "flop", "memory"]` | name the three cell kinds |
| `cells` | one token per cell type | tell cell types apart |
| `inst` | per instance: token, kind, x, y, width, height, cell type | place memories and the cells on paths |
| `ports` | per port: token, direction (`I` or `O`), x, y | place path ends, and move buses |
| `segs` | per wire: x and y of both ends | measure wire lengths |
| `segInCone` | per wire: 1 if it is in a port's logic cone | pick the paths an analysis scores |
| `segBus` | per wire: 1 if it carries a bus bit | let the viewer hide other wires |
| `segInfo` | per wire: driver index and pin, sink index and pin, net token, length (null in grid units) | follow paths from cell to cell |
| `cones` | per port token: direction, member cells, wires, endpoints (cell, pin, kind, depth, path length; null in grid units), depth | score each port's paths |
| `banks` | per memory token: pin counts per pin group, and its input and output wires | score each memory's paths |
| `summary` | counts: flop endpoints, memory endpoints, nets | show totals |
| `roles` | opt-in only: per bus token, a role from the fixed list below | label buses in results |
| `grid` | with `--units grid` only: `{"ratio": r}`, about how many site widths make one row height | add dx and dy into one length |

A "cone" starts at a port and follows logic cells until it reaches a flop or a memory. A wire is a
straight line from the pin that drives a net to a pin the net feeds. The design is placed, not
routed, so no routes are in the file.

## Bus roles (opt-in)

By default, the export gives no hint of what a bus does. With `--roles`, the owner gives each
chosen bus one role from this list:

`clock`, `reset`, `address`, `write_data`, `read_data`, `write_enable`, `chip_enable`, `select`,
`other`

The export then holds, for example, `"roles": {"ob3": "read_data"}`. The bus's real name stays in
the key. The audit fails on any role that is not on the list, and lists the roles it found. The
roles file that the owner fills in holds the real bus names, so it stays in `work/`.

## Grid units (opt-in)

At scale 1, a row height of 1.4 um or an SRAM of 104.5 x 317.8 um can point a reader to a known
library or memory compiler. `--scale` cannot hide this, because one factor keeps every ratio. With
`--units grid`, the obfuscator writes every x in site widths and every y in row heights: positions,
cell and memory sizes, ports, and wire ends (so pin offsets too). A cell is "4 sites by 1 row at
site 14, row 5". The two units cannot be related from the coordinates, so the file does not show
the row height, the site width, or the true aspect of any cell or memory.

An analysis still needs one length, |dx| + |dy|. So the export holds `grid.ratio`: the row height
in site widths, moved at random by up to `--ratio-fuzz` (default 0.1, so within 10%) and rounded
to 0.01. An analysis measures a length as |dx| + ratio * |dy|, in site widths. Wire and path
lengths mix both axes, so a grid export leaves them null rather than give away the exact ratio.
The exact site width, row height, ratio and DBU stay in the key. `reveal.py` uses them to put a
headroom result back in um. Its vertical parts were scored with the shared ratio, so they are
within the fuzz of exact.

`extract.py` reads the site width and row height from the DEF's `ROW` statements and the LEF's
`SITE`. If the design has neither, give `--site` and `--row` in um to `obfuscate.py`.

What grid units do not hide: counts. Memory sizes in sites and rows are exact, and so is every
cell width in sites. Features that are round numbers in um, such as the die size or a port pitch,
can let a reader guess a pitch. The ratio narrows the library to those whose ratio is within the
fuzz.

## Profiles

- `cones` (default): keeps the wires inside the cones, the cells on them, every memory and
  every port. `summary.nets` counts only the nets in the file.
- `full`: keeps every wire and every cell, and the design's total net count.

## What the export still shows

Obfuscation hides names. It does not hide structure. The audit lists these items with your
design's numbers:

- the die size (at scale 1; in sites and rows with `--units grid`)
- the number of instances of each kind, of cell types, of nets and of wires
- the sizes of the memories and cells (at scale 1, a reader can match a row height to a known
  library or process; with `--units grid`, sizes are counts of sites and rows, and only the fuzzed
  ratio relates them)
- the ports: how many, their bus widths, their directions, and their order along each edge
- with `--roles`: the role of each bus the owner chose
- the placement of each exported cell, so the floorplan is visible
- the connectivity: which cell drives which. A reader can rebuild the gate-level structure of the
  cones, but not the names or the logic functions.

## Not in the export

- no name from the design: instances, nets, ports, buses, cell types, pins, the design itself
- no library, macro, process or tool name
- no logic function, timing, power, routing or layer data
- no RTL, and no file paths from the user's machine

## Look at the export

Open `viewer.html` in a browser and pick the export with **Open graph file**. The page draws it as
unsilo sees it: tokens in place of names. It reads the file in the browser and sends it nowhere.

## unsilo's choices

These are unsilo's choices, not rules of any standard. The owner can ask for others.

- the token prefixes, and keeping bus bit indices
- the list of bus roles
- the `cones` profile as the default
- the scale range for `--scale random`, 0.5 to 2
- with `--units grid`: the default fuzz of 10%, and leaving lengths null
- rounding to 0.001 um
