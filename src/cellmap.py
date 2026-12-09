"""The lttt.dev seal as data: a 16 x 16 cell bitmap.

Origin: round 7b, variant d1b of the lttt.dev logo exploration (r7 d1 with the acute fixed, see below).
'.' = ink cell (the field and ring), '#' = paper cell (the letters L, e, T, U and the acute).
Row 0 is the top, column 0 the left. One cell = 60 units in a 960 x 960 viewBox; 16 cells divide 16 / 32 / 48 px
exactly (1 / 2 / 3 px per cell).

d1 acute: right segment (14,1)(14,2)(14,3) is 3 cells long, left segment was (13,3)(13,4) = 2 cells.
d1b moves the left segment up one cell, (13,2)(13,3)(13,4), so both halves are 3 long. Cells are (col, row).
"""

D1 = """
................
.##.########..#.
.##.########..#.
.##.......##.##.
.##..###..##.#..
.##.......##....
.##.#####.##.##.
.##.#...#.##.##.
.##.#####.##.##.
.##.#.....##.##.
.##.#...#.##.##.
.##.#####.##.##.
.##.......##.##.
.########.#####.
.########.#####.
................
""".strip().split("\n")


def put(rows, cells, ch="#"):
    out = [list(r) for r in rows]
    for x, y in cells:
        out[y][x] = ch
    return ["".join(r) for r in out]


D1B = put(D1, [(13, 2)])
