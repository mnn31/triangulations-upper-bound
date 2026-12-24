# Checks for Theorem 3 (any degree weights)

Theorem 3 of `NOTE_V3.md` (proof in Section 7.1) says that weights depending only on the degree of a point cannot take the charging scheme below 300/11. The split can be any split as in Theorem 2, and no weight is moved between different points of one triangulation.

The proof needs two facts that a computer checks.

1. **The two all-rigid cores.** A fixed mix of their charges is a weighted average of the degree weights. The mix is 3/11 of `R(R,R)|R|R` and 8/11 of `R(R,R)|R(R,-)|R`. The distribution mu that it weights them by is given below.
2. **A triangulation of the torus with degree distribution mu.** Its large blocks are triangulations of point sets.

300 mu on the degrees 3 to 9:

| degree | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|
| count | 11 | 33 | 63 | 82 | 68 | 35 | 8 |

## Run

```bash
sh weights/run.sh
```

It takes a few seconds and needs only Python 3. It ends with the line `VERIFIED: mu* is the degree distribution of a periodic plane triangulation with disk blocks`. The output is written to `weights/logs/`.

## Files

- `cores_mu.py`: counts the windows of each size in the two cores, prints their charges at b = 1 and b = 10/11, and computes mu. Exact rationals.
- `torus_mu300.json`: a triangulation of the torus with 300 vertices whose degree counts are exactly 300 mu. It holds the following.
  - Every directed edge, with its lattice offset and the third vertex of the triangle on its left.
  - The two cut cycles.
  - Integer positions for a periodic straight-line embedding. The period cell is 15 x 20, scaled by 10^6.
- `verify_torus.py`: exact checks of the torus file.
  - It is a closed surface: every vertex link is one cycle, and the Euler characteristic is 0.
  - It has the stated degree counts.
  - Every triangle is positively oriented in the embedding, and the areas add up to the period cell.
  - The cut cycles are edges.
- `block_disk.py` does three things.
  - It cuts the torus open along the two cycles and checks that the result, and the blocks of k x k translates for k = 1, 2, 3, are triangulated disks.
  - It places the boundary of the 3 x 3 block on a circle and every other vertex at the average of its neighbours, rounds to integers, and checks exactly that this is a triangulation of a strictly convex polygon.
  - It puts the polygon inside a large triangle and checks the triangulation between them exactly.
- `torus_search.py`, `embed.py` (needs numpy): how the torus file was made. It is a reproducible search by edge flips from the 15 x 20 grid, with seed 2 (`python3 torus_search.py 15 20 "3:11,4:33,5:63,6:82,7:68,8:35,9:8" 2 out.json`), followed by a periodic barycentric embedding (`python3 embed.py out.json out_e.json 1000000`). Neither is needed for the check.
