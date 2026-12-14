# Partner checklist: from setup to S1 results

A step-by-step walkthrough for a partner's first block. The partner runs the export on their own
machine. unsilo runs the analysis (stage S1, `analysis/headroom.py`) on the export, and the partner
puts the real names back into the results.

## 1. Security sign-off

- [ ] Whoever owns data protection on the partner's side reads `SECURITY.md`.

## 2. Set up Claude Code and the skill

On a machine that can read the placed design, with Python 3.9 or later:

- [ ] Install the Python packages: `python3 -m pip install pandas pyarrow`
- [ ] Clone this repository, or unzip the package that `scripts/package.sh` builds.
- [ ] Install the skill: `cp -R skills/placehead-export ~/.claude/skills/`
- [ ] Start Claude Code in a directory beside the design, and ask it to confirm that the
      `placehead-export` skill is loaded.

## 3. Dry run on the synthetic design

- [ ] Run `examples/sparse_mem_core/run_demo.sh`. It downloads the open Nangate45 and fakeram45
      files from GitHub, runs extract, obfuscate, verify and audit, and should end with
      `RESULT: PASS`.
- [ ] Run it again in grid units: `examples/sparse_mem_core/run_demo.sh --units grid`. The audit
      should show sizes in sites and rows, and a shared ratio near 7.4 (Nangate45: 1.4 / 0.19).

## 4. Gather the inputs for the real block

- [ ] A placed DEF: its `COMPONENTS` are `PLACED` or `FIXED`.
- [ ] Every LEF the design uses: the technology LEF, the standard-cell LEFs, and each macro's LEF,
      such as the SRAMs.
- [ ] Liberty files for the same cells. One corner is enough.
- [ ] Agree which ports and memories are free to move.

## 5. Run the T1 export

- [ ] Ask Claude Code: "Prepare this design for unsilo's placement analysis, and show me what
      leaves our site." It runs extract, obfuscate, verify and audit (`SKILL.md`, Workflow).
- [ ] Choose the options with it (`SKILL.md`, Options):
  - `--profile cones`, the default. Use `full` only if unsilo asks for it.
  - Units: `--units grid --ratio-fuzz 0.1` to keep your site width and row height out of the
    export (recommended for MatX). Otherwise `--scale 1`, or `--scale random`, and with `random`
    tell unsilo the factor, or the results will be inexact.
  - `--roles` for buses: opt-in, from a fixed list.

## 6. Audit: what to ask Claude Code to verify

- [ ] "Show `unknown_cells` in `work/graph/summary.json`." It must be 0. Anything else means a LEF
      or Liberty file is missing.
- [ ] "Run `verify.py` and explain each check." The export must be the same graph: cells,
      geometry, ports, wires, cones and memory pins, with only names, order and scale (or units)
      changed. In grid units it also checks that the shared ratio is within the fuzz of the exact one.
- [ ] "Run `audit.py` with our DEF, LEF and Liberty files, and show each check." All four pass:
  - 1 schema: only the keys of the format.
  - 2 strings: every string is a token or a word of the format.
  - 3 names: no name that the design files define appears anywhere in the export. This check
    reads the design's own files, so it does not depend on the obfuscator.
  - 4 files: nothing else sits beside the export.
- [ ] "Search the export for these names." Give a few names you know: the top module, an SRAM
      macro, a bus. This is a spot check of your own.
- [ ] "Walk me through 'What the export still shows', with our numbers and `DATA.md`." This list is
      what you approve: floorplan shape, counts, cell sizes and connectivity. At scale 1, a row
      height can hint at the library. In grid units, ask about what counts still show: memory
      sizes in sites and rows, and round-um features such as the die size.
- [ ] "Confirm that `work/` and the key are not in `export/`, and not in any repository shared with
      unsilo."
- [ ] Open `skills/placehead-export/viewer.html`, pick the export with **Open graph file**, and check
      that the floorplan and cones look like your block.

## 7. Send

- [ ] Send `export/design.export.json` and the sha256 from the audit report, through your own
      channel. Nothing else leaves the site.

## 8. Read the S1 results

- [ ] unsilo returns results that name tokens. Put the real names back:
      `python3 skills/placehead-export/tools/reveal.py results.json --key work/key.json -o work/results.revealed.json`
      With grid units, this also converts the results to um with your exact pitches. Vertical
      lengths were scored with the shared ratio, so they are within the fuzz of exact.
- [ ] Review the headroom, the buses that drive it, and the recommended moves with unsilo.
- [ ] Decide whether the next stage, and its extraction tier, is worth it.
