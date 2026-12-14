"""Put the real names back into a file that unsilo sends you, such as analysis results.

Usage:
    python reveal.py results.json --key work/key.json -o results.revealed.json

Each token (oi12, ob3[7], op5, ...) in the file becomes the real name it stands for. A pin token
becomes cell/pin. Run it on your side only. The output holds real names, so do not send it back.

Units: if the export used --scale, numbers stay as they are: divide lengths by the key's scale for
um. If the export used --units grid, a headroom results file (placehead-headroom/*) is put back in
um: x times the site width, y times the row height, and lengths times the site width. Those
lengths were scored with the shared ratio, so their vertical part is within --ratio-fuzz of exact.
For any other file, reveal prints the site width and row height to convert by.
"""
import argparse
import json
import re
from pathlib import Path

from common import load_json

TOK = re.compile(r"\bo([ibcnp])(\d+)\b")


def headroom_to_um(d, site, row):
    """A placehead-headroom file from a grid export, in um. Positions per axis, lengths by site."""
    P = lambda p: [round(p[0] * site, 3), round(p[1] * row, 3)]
    L = lambda v: round(v * site, 3)
    g = d["geometry"]
    g["die"] = P(g["die"][:2]) + P(g["die"][2:])
    g["bank_size"] = P(g["bank_size"])
    g["start_pos"] = [P(p) for p in g["start_pos"]]
    g["pin_x0"], g["pin_pitch"], g["pin_y"] = L(g["pin_x0"]), L(g["pin_pitch"]), round(g["pin_y"] * row, 3)
    st = d["settings"]
    for k in ("GAP", "MARGIN", "PIN_KEEPOUT", "STEP"):
        st[k] = L(st[k])
    st["KEEPOUTS"] = [P(k[:2]) + P(k[2:]) for k in st.get("KEEPOUTS", [])]
    for v in d["base"].values():
        v["worst"], v["total"] = L(v["worst"]), L(v["total"])
    at = re.compile(r"to \(([-\d.]+), ([-\d.]+)\)")
    for v in d["variants"]:
        v["worst"], v["total"] = L(v["worst"]), L(v["total"])
        v["pos"] = [P(p) for p in v["pos"]]
        v["bank_worst"] = [L(x) for x in v["bank_worst"]]
        v["bank_total"] = [L(x) for x in v["bank_total"]]
        wp = v["worst_path"]
        wp["length"], wp["from"], wp["to"] = L(wp["length"]), P(wp["from"]), P(wp["to"])
        v["move"] = at.sub(lambda m: f"to ({float(m.group(1)) * site:.0f}, {float(m.group(2)) * row:.0f})", v["move"])
    d["units"] = {"x": "um", "y": "um", "length": "um", "from_grid": d.get("units")}
    return d


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("file", help="any text file: JSON, CSV, a report")
    ap.add_argument("--key", required=True)
    ap.add_argument("-o", "--out", required=True)
    args = ap.parse_args(argv)
    key = load_json(args.key)
    table = {"i": key["inst"], "b": key["bus"], "c": key["cell"], "n": key["net"],
             "p": {t: f"{c}/{p}" for t, (c, p) in key["pin"].items()}}
    unknown = set()

    def sub(m):
        t = m.group(0)
        real = table[m.group(1)].get(t)
        if real is None:
            unknown.add(t)
            return t
        return real

    text = TOK.sub(sub, Path(args.file).read_text())
    grid = key.get("grid")
    if grid:
        try:
            d = json.loads(text)
        except ValueError:
            d = None
        if isinstance(d, dict) and str(d.get("format", "")).startswith("placehead-headroom/"):
            text = json.dumps(headroom_to_um(d, grid["site"], grid["row"]), separators=(",", ":"))
            print("converted grid units to um: x by the site width, y by the row height, lengths by "
                  f"the site width (vertical parts were scored with ratio {grid['ratio_shared']:g}, "
                  f"exact {grid['ratio']:.4g})")
        else:
            print(f"grid units: multiply x and lengths by {grid['site']:g} and y by {grid['row']:g} for um")
    Path(args.out).write_text(text)
    print(f"wrote {args.out}")
    if key["scale"] != 1:
        print(f"lengths are in export units: divide by {key['scale']} for um")
    if unknown:
        print(f"{len(unknown)} tokens are not in this key (another export's key?)")


if __name__ == "__main__":
    main()
