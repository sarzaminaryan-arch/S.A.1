# -*- coding: utf-8 -*-
"""نقشهٔ برداری استان‌های ایران برای پس‌زمینهٔ پست‌های اینستاگرام.

مسیرهای چندضلعی از فایل وندورشدهٔ تم خوانده می‌شود:
    wp-content/themes/sarzaminaryan-child/assets/js/iran-provinces-map.js
منبع اصلی داده: Msameim181/iran-map-core (MIT) · داده: OpenStreetMap (ODbL)
viewBox: 0 0 1000 825

این ماژول فقط یک تجزیه‌گر سبک SVG path است (M/L/H/V/C/S/Q/T/Z) و مسیرها را به
چندضلعی تخت تبدیل می‌کند تا با PIL رسم شوند. هیچ وابستگی بیرونی ندارد.
"""

import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAP_JS = os.path.join(
    ROOT, 'wp-content/themes/sarzaminaryan-child/assets/js/iran-provinces-map.js'
)

_CMD = re.compile(r'[MmLlHhVvCcSsQqTtZz]|-?\d*\.?\d+(?:[eE][-+]?\d+)?')
_CACHE = {}


def _tokens(path):
    out = []
    for tok in _CMD.findall(path):
        out.append(tok)
    return out


def _flatten(points, steps=6):
    """نمونه‌برداری خطی از منحنی بزیه (برای نقشهٔ تزئینی کافی است)."""
    if len(points) < 2:
        return points
    res = [points[0]]
    for i in range(1, len(points) - 1):
        p0, p1 = points[i - 1], points[i]
        res.append(((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2))
    res.append(points[-1])
    return res


def parse_path(d):
    """SVG path → [(x, y), ...] با پشتیبانی از دستورهای رایج نقشه."""
    t = _tokens(d)
    i = 0
    cur = (0.0, 0.0)
    start = (0.0, 0.0)
    polys = []
    poly = []
    last_ctrl = None
    cmd = None

    def num():
        nonlocal i
        v = float(t[i])
        i += 1
        return v

    def bez(p0, c1, c2, p1, n=8):
        pts = []
        for k in range(1, n + 1):
            s = k / n
            x = ((1 - s) ** 3) * p0[0] + 3 * ((1 - s) ** 2) * s * c1[0] + 3 * (1 - s) * s * s * c2[0] + s ** 3 * p1[0]
            y = ((1 - s) ** 3) * p0[1] + 3 * ((1 - s) ** 2) * s * c1[1] + 3 * (1 - s) * s * s * c2[1] + s ** 3 * p1[1]
            pts.append((x, y))
        return pts

    while i < len(t):
        if re.match(r'[A-Za-z]', t[i]):
            cmd = t[i]
            i += 1
            if cmd in 'Zz':
                if len(poly) > 2:
                    polys.append(poly)
                poly = []
                cur = start
                continue
        if cmd is None:
            break
        try:
            if cmd == 'M':
                x, y = num(), num()
                if len(poly) > 2:
                    polys.append(poly)
                poly = [(x, y)]
                cur = start = (x, y)
                cmd = 'L'
            elif cmd == 'm':
                x, y = num() + cur[0], num() + cur[1]
                if len(poly) > 2:
                    polys.append(poly)
                poly = [(x, y)]
                cur = start = (x, y)
                cmd = 'l'
            elif cmd == 'L':
                x, y = num(), num()
                poly.append((x, y))
                cur = (x, y)
            elif cmd == 'l':
                x, y = num() + cur[0], num() + cur[1]
                poly.append((x, y))
                cur = (x, y)
            elif cmd == 'H':
                cur = (num(), cur[1]); poly.append(cur)
            elif cmd == 'h':
                cur = (num() + cur[0], cur[1]); poly.append(cur)
            elif cmd == 'V':
                cur = (cur[0], num()); poly.append(cur)
            elif cmd == 'v':
                cur = (cur[0], num() + cur[1]); poly.append(cur)
            elif cmd in 'Cc':
                if cmd == 'c':
                    c1 = (num() + cur[0], num() + cur[1])
                    c2 = (num() + cur[0], num() + cur[1])
                    p = (num() + cur[0], num() + cur[1])
                else:
                    c1 = (num(), num()); c2 = (num(), num()); p = (num(), num())
                poly.extend(bez(cur, c1, c2, p))
                last_ctrl = c2
                cur = p
            elif cmd in 'Ss':
                if cmd == 's':
                    c2 = (num() + cur[0], num() + cur[1])
                    p = (num() + cur[0], num() + cur[1])
                else:
                    c2 = (num(), num()); p = (num(), num())
                c1 = last_ctrl if last_ctrl else cur
                poly.extend(bez(cur, c1, c2, p))
                last_ctrl = c2
                cur = p
            elif cmd in 'QqTt':
                if cmd in 'Qq':
                    if cmd == 'q':
                        c = (num() + cur[0], num() + cur[1]); p = (num() + cur[0], num() + cur[1])
                    else:
                        c = (num(), num()); p = (num(), num())
                else:
                    c = last_ctrl if last_ctrl else cur
                    if cmd == 't':
                        p = (num() + cur[0], num() + cur[1])
                    else:
                        p = (num(), num())
                poly.extend(bez(cur, c, c, p, n=6))
                last_ctrl = c
                cur = p
            else:
                i += 1
        except IndexError:
            break
    if len(poly) > 2:
        polys.append(poly)
    return polys


def provinces():
    """{slug: dict(fa=..., path=..., polys=[...], label=(lx, ly))}"""
    if _CACHE:
        return _CACHE
    with open(MAP_JS, encoding='utf-8') as f:
        src = f.read()
    start = src.index('window.SA_PROVINCE_SHAPES = ') + len('window.SA_PROVINCE_SHAPES = ')
    data = json.loads(src[start:].rstrip().rstrip(';'))
    vb = data['viewBox'].split()
    w, h = float(vb[2]), float(vb[3])
    for prov in data['provinces']:
        prov['polys'] = parse_path(prov['path'])
    _CACHE['_vb'] = (w, h)
    _CACHE['all'] = data['provinces']
    return _CACHE


def viewbox():
    provinces()
    return _CACHE['_vb']


def get(slug):
    provinces()
    for p in _CACHE['all']:
        if p['slug'] == slug:
            return p
    return None
