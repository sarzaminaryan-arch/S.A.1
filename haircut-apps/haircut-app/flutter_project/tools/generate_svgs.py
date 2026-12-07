#!/usr/bin/env python3
# © 2026 mohamadrezalak · laxpartem. All rights reserved.
# WomenHaircut — see LICENSE for terms.
"""Generates the original static SVG illustrations referenced by assets/content/*.json.
Colour code: red = cutting line, blue = hand movement, green = guide lines.
Usage: python3 tools/generate_svgs.py   (run from the project root)"""
import glob, json, os

RED, BLUE, GREEN, HAIR, SKIN = "#e53935", "#1e88e5", "#43a047", "#6d4c41", "#f3d9c8"

def head_side():
    return (f'<circle cx="120" cy="125" r="68" fill="{HAIR}"/>'
            f'<ellipse cx="108" cy="135" rx="50" ry="56" fill="{SKIN}" stroke="#5d4037" stroke-width="2"/>')

def profile(cut_pts):
    pts = " ".join(f"{x},{y}" for x, y in cut_pts)
    return (f'<path d="M66 120 C66 40 186 38 198 118 L{cut_pts[0][0]} {cut_pts[0][1]} L98 {cut_pts[-1][1]-10} Z" fill="{HAIR}"/>'
            f'<ellipse cx="116" cy="130" rx="50" ry="58" fill="{SKIN}" stroke="#5d4037" stroke-width="2"/>'
            f'<polyline points="{pts}" fill="none" stroke="{RED}" stroke-width="4" stroke-dasharray="8 5"/>'
            f'<path d="M232 100 V160" stroke="{BLUE}" stroke-width="4" fill="none"/>')

SCENES = {
 "tools": f'<rect x="60" y="100" width="110" height="10" rx="5" fill="#cfd8dc" stroke="#546e7a"/><circle cx="52" cy="112" r="14" fill="none" stroke="#546e7a" stroke-width="4"/><rect x="240" y="190" width="120" height="22" rx="6" fill="#ffcc80" stroke="#8d6e63" stroke-width="2"/><rect x="70" y="196" width="86" height="16" rx="8" fill="#b39ddb" stroke="#5e35b1" stroke-width="2"/><line x1="190" y1="108" x2="230" y2="104" stroke="{RED}" stroke-width="3" stroke-dasharray="6 5"/><path d="M110 80 q-26 8 -4 34" fill="none" stroke="{BLUE}" stroke-width="3"/>',
 "sectioning": f'<circle cx="200" cy="150" r="96" fill="#8d6e63" stroke="#5d4037" stroke-width="3"/><line x1="200" y1="54" x2="200" y2="246" stroke="{GREEN}" stroke-width="4" stroke-dasharray="10 6"/><line x1="104" y1="150" x2="296" y2="150" stroke="{GREEN}" stroke-width="4" stroke-dasharray="10 6"/><path d="M200 88 A62 62 0 0 1 262 150" fill="none" stroke="{BLUE}" stroke-width="4"/>',
 "angle": f'<rect x="186" y="40" width="28" height="230" rx="14" fill="{HAIR}" opacity=".85"/><line x1="40" y1="165" x2="360" y2="165" stroke="{GREEN}" stroke-width="3" stroke-dasharray="8 6"/><line x1="90" y1="235" x2="310" y2="95" stroke="{RED}" stroke-width="4" stroke-dasharray="9 6"/><path d="M252 165 A52 52 0 0 0 245 140" fill="none" stroke="#546e7a" stroke-width="3"/>',
 "elevation": head_side() + f'<line x1="188" y1="120" x2="188" y2="240" stroke="{GREEN}" stroke-width="3" stroke-dasharray="6 5"/><line x1="188" y1="120" x2="290" y2="150" stroke="{HAIR}" stroke-width="9" stroke-linecap="round"/><path d="M188 182 A62 62 0 0 0 248 140" fill="none" stroke="{BLUE}" stroke-width="4"/><line x1="280" y1="124" x2="300" y2="176" stroke="{RED}" stroke-width="4" stroke-dasharray="7 5"/>',
 "overdirection": head_side() + "".join(f'<line x1="178" y1="{y}" x2="300" y2="{140+(i-2)*6}" stroke="{HAIR}" stroke-width="7" stroke-linecap="round"/>' for i, y in enumerate([80,105,130,155,180])) + f'<line x1="312" y1="95" x2="312" y2="190" stroke="{RED}" stroke-width="4" stroke-dasharray="7 5"/><path d="M200 215 H300" stroke="{BLUE}" stroke-width="4"/>',
 "profile_onelength": profile([(196,220),(150,220),(112,220)]),
 "profile_layered": profile([(196,228),(172,196),(150,214),(128,186),(108,200)]),
 "profile_graduated": profile([(196,214),(160,198),(124,172)]),
 "profile_bob": profile([(196,168),(150,182),(104,196)]),
 "growth": f'<circle cx="200" cy="150" r="84" fill="none" stroke="#90a4ae" stroke-width="24"/><path d="M200 66 A84 84 0 1 1 116 150" fill="none" stroke="{GREEN}" stroke-width="28"/><path d="M116 150 A84 84 0 0 1 125 100" fill="none" stroke="#fb8c00" stroke-width="22"/>',
 "structure": '<circle cx="200" cy="150" r="88" fill="#a1887f" stroke="#5d4037" stroke-width="3"/><circle cx="200" cy="150" r="66" fill="#c8a58f" stroke="#5d4037" stroke-width="2"/><circle cx="200" cy="150" r="24" fill="#efd9c8" stroke="#5d4037" stroke-width="2"/>',
 "wash": f'<path d="M90 190 A110 110 0 0 1 310 190 Z" fill="{SKIN}" stroke="#5d4037" stroke-width="3"/>' + "".join(f'<path d="M{x} 40 q-5 8 0 12 q5 -4 0 -12z" fill="{BLUE}"/>' for x in range(110, 300, 40)) + f'<path d="M170 74 q30 -26 60 0" fill="none" stroke="{BLUE}" stroke-width="3"/>',
 "dryer": f'<rect x="34" y="110" width="70" height="42" rx="14" fill="#f48fb1" stroke="#ad1457" stroke-width="2"/><rect x="104" y="120" width="34" height="22" rx="4" fill="#ce93d8" stroke="#6a1b9a" stroke-width="2"/>' + "".join(f'<line x1="160" y1="{128+i*14}" x2="262" y2="{118+i*22}" stroke="{BLUE}" stroke-width="4" stroke-dasharray="14 10"/>' for i in range(3)) + f'<path d="M300 40 C300 110 300 180 300 260" stroke="{HAIR}" stroke-width="14" fill="none" stroke-linecap="round"/>',
 "heat": f'<rect x="28" y="112" width="60" height="36" rx="12" fill="#f48fb1" stroke="#ad1457" stroke-width="2"/><line x1="116" y1="190" x2="234" y2="190" stroke="{GREEN}" stroke-width="3"/><path d="M250 50 C262 110 238 180 250 250" stroke="{HAIR}" stroke-width="14" fill="none" stroke-linecap="round"/><rect x="320" y="50" width="26" height="190" rx="13" fill="#ffca28"/>',
 "plate": '<circle cx="200" cy="150" r="108" fill="#fafafa" stroke="#b0bec5" stroke-width="3"/><path d="M200 150 L200 58 A92 92 0 0 1 292 150 Z" fill="#ef9a9a"/><path d="M200 150 L292 150 A92 92 0 0 1 200 242 Z" fill="#ce93d8"/><path d="M200 150 L200 242 A92 92 0 0 1 108 150 Z" fill="#90caf9"/><path d="M200 150 L108 150 A92 92 0 0 1 200 58 Z" fill="#a5d6a7"/>',
}

LEGEND = (f'<g font-family="Vazirmatn, sans-serif" font-size="11" fill="#455a64">'
          f'<rect x="12" y="276" width="18" height="4" rx="2" fill="{RED}"/><text x="34" y="282">cut</text>'
          f'<rect x="70" y="276" width="18" height="4" rx="2" fill="{BLUE}"/><text x="92" y="282">hand</text>'
          f'<rect x="130" y="276" width="18" height="4" rx="2" fill="{GREEN}"/><text x="152" y="282">guide</text></g>')

def svg(scene):
    body = SCENES.get(scene, SCENES["tools"])
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300" width="400" height="300">'
            '<rect width="400" height="300" fill="#ffffff"/>' + body + LEGEND + '</svg>\n')

def main():
    count = 0
    for f in glob.glob("assets/content/hair_*.json"):
        d = json.load(open(f, encoding="utf-8"))
        for sub in d["subcategories"]:
            for st in sub["steps"]:
                path = st["media"]["svg"]
                os.makedirs(os.path.dirname(path), exist_ok=True)
                open(path, "w", encoding="utf-8").write(svg(st["media"]["scene"]))
                count += 1
    print(f"generated {count} SVG files")

if __name__ == "__main__":
    main()
