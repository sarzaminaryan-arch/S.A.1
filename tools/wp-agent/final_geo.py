"""Metadata snapshot 2026-12-13, center coordinates and approximate measurements.
District/city/rural counts by county_id in dist/csv/{districts,cities,rurals}.csv;
center coordinates from county-centers.csv except Varzaneh, Towhid and Qadamgah
(namesake mismatch; see city pages), capitals from province-capitals.csv:
https://github.com/sajaddp/list-of-cities-in-Iran/tree/0c3b77bb294b7a9c45ce6cd815a107b8065b6192/dist/csv
Distance: WGS84 geodesic from town to provincial capital, rounded km (not road).
Area: WGS84 geodesic polygon area minus holes, rounded km², © OpenStreetMap
contributors (ODbL), relation IDs last; .all.min.geojson files in
https://github.com/hosseinhabibi2004/iran-geojson/tree/890ff6c107c54d852328bbf7f9472d146c151ebf/data/counties
Bam & Safiabad not yet separate there: local published area (Rokna 1187257).
Altitude: nearest NOAA ETOPO2v2g grid node, NOT a surveyed spot height.
https://github.com/hperantunes/ETOPO2v2gParser/blob/master/Data/ETOPO2v2g_f4_LSB.zip
.flt float32 LE offset 4*(10801*round((90-lat)*30)+round((180+lng)*30)).
"""

GEO = {
    "varzaneh": ("ورزنه", (32.418, 52.648), (2, 1, 4, 2154, 95, 1475), 14474257),
    "halilan": ("توحید", (33.72611, 47.06694), (2, 1, 4, 692, 61, 969), 11155682),
    "zebarkhan": ("قدمگاه", (36.10639, 59.06083), (2, 4, 4, 999, 53, 1338), 11093556),
    "sheshtamad": ("ششتمد", (35.95969, 57.76673), (2, 2, 4, 3063, 170, 1294), 11093557),
    "kuhsorkh": ("ریوش", (35.47521, 58.45733), (2, 1, 4, 2221, 138, 1695), 11096697),
    "bam-and-safiabad": (
        "صفی\u200cآباد",
        (36.6954, 57.92838),
        (2, 1, 4, 1700, 102, 1239),
        None,
    ),
    "dezpart": ("دهدز", (31.7096, 50.28827), (2, 1, 4, 1380, 158, 1648), 14485001),
    "bampur": ("بمپور", (27.19439, 60.45594), (2, 3, 4, 2706, 258, 501), 11147665),
    "taftan": (
        "نوک\u200cآباد",
        (28.5397, 60.7595),
        (3, 1, 6, 5279, 107, 1628),
        6556259,
    ),
    "dashtiari": ("نگور", (25.38882, 61.13834), (2, 2, 4, 6683, 456, 43), 12225357),
    "zarabad": ("زرآباد", (25.58263, 59.36161), (2, 1, 4, 4170, 458, 9), 6555550),
    "lashar": ("اسپکه", (26.84004, 60.1731), (2, 1, 4, 2529, 302, 760), 6555762),
    "golshan": ("جالق", (27.60287, 62.71023), (2, 1, 4, 4212, 277, 850), 6555429),
    "evaz": ("اوز", (27.7622, 54.00417), (2, 3, 4, 1523, 250, 1008), 6555350),
    "beyza": ("بیضا", (29.9717, 52.40059), (2, 1, 4, 914, 42, 1611), 6555409),
    "zarghan": ("زرقان", (29.77237, 52.71891), (2, 3, 4, 832, 26, 1539), 6555551),
    "falard": (
        "مال\u200cخلیفه",
        (31.2908, 51.26026),
        (2, 1, 4, 537, 121, 1825),
        16545694,
    ),
    "marvast": ("مروست", (30.47833, 54.21167), (2, 1, 4, 5361, 158, 1541), 14474227),
}
