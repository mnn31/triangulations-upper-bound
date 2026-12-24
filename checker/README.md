# Separately written checker for the triangulation certificate

This program was written separately from the main programs (bb.cpp, bbcheck.py, certify.py and blocks/). It reads only
the input files in `../data/`: the support tables `tab4_canon.tsv`, `supp5_canon.tsv` and `supp6_canon.tsv`, and the
block files `blocks_b1.tsv` and `blocks_b1011.tsv`.

Run `sh checker/run.sh` from the release folder (about 2 minutes). `sh checker/run.sh --blocks` also recomputes every
block maximum (about 90 CPU-minutes, needs python-sat). It needs a C++17 compiler and python3. Expected output:
- b = 1, c = 801/28: 168,430 trees with Phi > c - 1e-4; max bound 28.607142857144; 4 trees
  within 0.05; exact worst bound 801/28; bound > c: 0.
- b = 10/11, c = 283/10: 1,159,546 trees with Phi > c - 1e-4; max bound 28.298808180909; 16
  trees within 0.05; exact worst bound 121480499834347160211277/4292777952263829128100 =
  28.298808180908; bound > c: 0.
- `--blocks`: 71 and 662 blocks, mismatches 0.

Files:
- **mineblk.cpp:** exhaustive pass over all depth-3 flip trees (one per cyclic class).
  - It uses its own branch codes, brute-force matchings, canonical keys and depth-4 chain
    bonus, in long double.
  - In block mode, each block key becomes its 6 ordered images, with Phi_K recomputed without
    the chain bonus.
  - For every tree with Phi > c - 1e-4 it takes
    bound = Phi - max over embedded blocks of (Phi_K - M(K) - 1e-12), and writes the trees with
    bound > c - 0.05 to OUT.
  - Non-canonical block keys are skipped.
  - Usage: `./mineblk P Q 5 CP CQ BLOCKS.tsv OUT.tsv` for b = P/Q, c = CP/CQ.
- **recheck.py and exact.py:** exact Fraction recheck of OUT. Embeddings are enumerated from
  scratch, Phi(T) includes the chain bonus, and Phi_K excludes it.
- **checkblocks.py, j3mine.py and check_q1_maxsupp.py:** recompute M(K) for every block.
  - The CNF is 3-term Grassmann-Pluecker plus acyclicity, with the window tests.
  - Every distinct joint diagonal pattern of all windows is enumerated, with no monotonicity
    assumed, and compared with column 4 of the block file.
- **out_b1.tsv and out_b1011.tsv** (written by run.sh): the trees within 0.05 of c.
