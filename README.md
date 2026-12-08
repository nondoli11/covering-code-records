# covering-code-records

22 explicit `q`-ary covering-code certificates across five alphabets (`q in {2, 4, 5, 7, 8}`), strictly improving `27` upper bounds on `K_q(n, R)` within Gerzson Keri's published covering-code table ranges (`22` direct constructions, `4` binary normal-extension cascades, and `1` octonary monotonicity corollary), audited against open-access 2011-2026 literature as of 2026-12-08.

Of the `27` improved upper bounds in `IMPROVEMENTS.csv`, all `27` improve on Gerzson Keri's published PDF tables (`2_tables.pdf`, `4-5_tables.pdf`, `6-21_tables.pdf`, dated `2009-10-15`; site index last updated Nov 2011): `16` improve bounds where Keri's table entry remained the best known in 2026, `8` strictly improve September 2026 records from Marosi (`arXiv:2608.19872v3`, `Mapika/coldcase`), and `3` strictly improve October 2026 Lean-certified records from Patzdorf (`thiagopatzdorf/Matematica`). Every certificate in `codes/k<q>/` specifies an exact coset union (with optional explicit residual patch words) over an explicit parity-check matrix `H` in canonical reduced row echelon form. The standalone zero-dependency verifier `verify.py` (Python `>= 3.10`) mathematically proves covering radius `<= R` over the entire ambient Hamming space `Q^n` (for all `q^n` vectors) via exact syndrome-space breadth-first search plus exhaustive verification of every word in every uncovered coset, and additionally proves exact binary normality `N(i) <= 2R + 1` for all `5` binary codes.

## Summary by alphabet

| Alphabet `q` | Keri table range | Direct codes | Derived cells | Total improved | Prior WR = Keri (2009) | Prior WR = 2026 | Largest reduction vs 2026 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `q = 2` | `n <= 33, R <= 10` | `5` | `4` (normal ext.) | `9` | `9` | `0` | `K_2(26, 7): 384 -> 320` (`-16.67%`) |
| `q = 4` | `n <= 11, R <= 8` | `1` | `0` | `1` | `1` | `0` | `K_4(10, 5): 54 -> 52` (`-3.70%`) |
| `q = 5` | `n <= 11, R <= 8` | `6` | `0` | `6` | `2` | `4` (`3` Patzdorf, `1` Marosi) | `K_5(11, 5): 602 -> 500` (`-16.94%`) |
| `q = 7` | `n <= 10, R <= 8` | `3` | `0` | `3` | `0` | `3` (`3` Marosi) | `K_7(8, 4): 316 -> 285` (`-9.81%`) |
| `q = 8` | `n <= 10, R <= 8` | `7` | `1` (monotonicity) | `8` | `4` | `4` (`4` Marosi) | `K_8(7, 4), K_8(9, 4)` (`-30.43%`) |
| **Total** | **5 alphabets** | **`22`** | **`5`** | **`27`** | **`16`** | **`11`** (`8` Marosi, `3` Patzdorf) | `K_8(7, 4), K_8(9, 4)` (`-30.43%`) |

Note on `K_8(8, 5) <= 64`: monotonicity `K_8(n + 1, R + 1) <= K_8(n, R)` applied to `K_8(7, 4) <= 64` already implies `K_8(8, 5) <= 64`; we also include a direct coset-union certificate [`K8_8_5_M64.json`](codes/k8/K8_8_5_M64.json) constructed over a `b = 3` (`8`-element) `F_2`-additive subcode in which all `8` coordinates take all `8` alphabet symbols.

Note on `K_2(24, 8) <= 56`: normal extension from our normal code `K_2(20, 6) <= 60` yields `K_2(22, 7) <= 60` and `K_2(24, 8) <= 60`, and our direct certificate [`K2_24_8_M56.json`](codes/k2/K2_24_8_M56.json) tightens `(24, 8)` further to `56` (matching Keri's existing bounds `K_2(26, 9) <= 56` and `K_2(28, 10) <= 56`).

## Complete table of 27 improved bounds

All `27` cells below satisfy `lb_2026 <= M_new < ub_2026 <= ub_keri`. Full provenance including `lb_keri`, `lb_2026_source`, and exact reductions against both Keri (2011) and 2026 records is listed in [`IMPROVEMENTS.csv`](IMPROVEMENTS.csv).

| Cell `K_q(n, R)` | `M_new` | `lb_2026` | `ub_keri` | `ub_2026` | Delta vs 2026 | Derivation | Structure | Source certificate |
| --- | ---: | ---: | ---: | --- | --- | --- | --- | --- |
| `K_2(18, 4)` | **`176`** | `83` | `192` | `192` | `-16` (`-8.33%`) | `direct` | F_2 linear k=3, T=22 | [`K2_18_4_M176.json`](codes/k2/K2_18_4_M176.json) |
| `K_2(20, 6)` | **`60`** | `24` | `64` | `64` | `-4` (`-6.25%`) | `direct` | F_2 linear k=2, T=15 | [`K2_20_6_M60.json`](codes/k2/K2_20_6_M60.json) |
| `K_2(22, 7)` | **`60`** | `21` | `64` | `64` | `-4` (`-6.25%`) | `normal_extend(1)` | F_2 linear k=2, T=15 | [`K2_20_6_M60.json`](codes/k2/K2_20_6_M60.json) |
| `K_2(24, 8)` | **`56`** | `19` | `64` | `64` | `-8` (`-12.50%`) | `direct` | F_2 linear k=3, T=7 | [`K2_24_8_M56.json`](codes/k2/K2_24_8_M56.json) |
| `K_2(26, 7)` | **`320`** | `88` | `384` | `384` | `-64` (`-16.67%`) | `direct` | F_2 linear k=5, T=10 | [`K2_26_7_M320.json`](codes/k2/K2_26_7_M320.json) |
| `K_2(28, 6)` | **`3072`** | `663` | `3584` | `3584` | `-512` (`-14.29%`) | `direct` | F_2 linear k=9, T=6 | [`K2_28_6_M3072.json`](codes/k2/K2_28_6_M3072.json) |
| `K_2(28, 8)` | **`320`** | `73` | `384` | `384` | `-64` (`-16.67%`) | `normal_extend(1)` | F_2 linear k=5, T=10 | [`K2_26_7_M320.json`](codes/k2/K2_26_7_M320.json) |
| `K_2(30, 9)` | **`320`** | `61` | `384` | `384` | `-64` (`-16.67%`) | `normal_extend(2)` | F_2 linear k=5, T=10 | [`K2_26_7_M320.json`](codes/k2/K2_26_7_M320.json) |
| `K_2(32, 10)` | **`320`** | `53` | `384` | `384` | `-64` (`-16.67%`) | `normal_extend(3)` | F_2 linear k=5, T=10 | [`K2_26_7_M320.json`](codes/k2/K2_26_7_M320.json) |
| `K_4(10, 5)` | **`52`** | `18` | `54` | `54` | `-2` (`-3.70%`) | `direct` | F_2 additive b=2, T=13 | [`K4_10_5_M52.json`](codes/k4/K4_10_5_M52.json) |
| `K_5(9, 4)` | **`248`** | `64` | `255` | `250` (Patzdorf (2026)) | `-2` (`-0.80%`) | `direct` | F_5 linear k=2, T=9, p=23 | [`K5_9_4_M248.json`](codes/k5/K5_9_4_M248.json) |
| `K_5(10, 5)` | **`150`** | `41` | `175` | `162` (Patzdorf (2026)) | `-12` (`-7.41%`) | `direct` | F_5 linear k=2, T=6 | [`K5_10_5_M150.json`](codes/k5/K5_10_5_M150.json) |
| `K_5(10, 6)` | **`42`** | `16` | `45` | `45` | `-3` (`-6.67%`) | `direct` | F_5 linear k=1, T=8, p=2 | [`K5_10_6_M42.json`](codes/k5/K5_10_6_M42.json) |
| `K_5(11, 4)` | **`2500`** | `546` | `3125` | `2875` (Patzdorf (2026)) | `-375` (`-13.04%`) | `direct` | F_5 linear k=4, T=4 | [`K5_11_4_M2500.json`](codes/k5/K5_11_4_M2500.json) |
| `K_5(11, 5)` | **`500`** | `103` | `625` | `602` (Marosi (2026)) | `-102` (`-16.94%`) | `direct` | F_5 linear k=3, T=4 | [`K5_11_5_M500.json`](codes/k5/K5_11_5_M500.json) |
| `K_5(11, 6)` | **`124`** | `29` | `125` | `125` | `-1` (`-0.80%`) | `direct` | F_5 linear k=2, T=4, p=24 | [`K5_11_6_M124.json`](codes/k5/K5_11_6_M124.json) |
| `K_7(8, 4)` | **`285`** | `76` | `343` | `316` (Marosi (2026)) | `-31` (`-9.81%`) | `direct` | F_7 linear k=2, T=5, p=40 | [`K7_8_4_M285.json`](codes/k7/K7_8_4_M285.json) |
| `K_7(9, 5)` | **`233`** | `52` | `323` | `240` (Marosi (2026)) | `-7` (`-2.92%`) | `direct` | F_7 linear k=2, T=4, p=37 | [`K7_9_5_M233.json`](codes/k7/K7_9_5_M233.json) |
| `K_7(10, 5)` | **`901`** | `160` | `1225` | `980` (Marosi (2026)) | `-79` (`-8.06%`) | `direct` | F_7 linear k=3, T=2, p=215 | [`K7_10_5_M901.json`](codes/k7/K7_10_5_M901.json) |
| `K_8(7, 4)` | **`64`** | `37` | `92` | `92` | `-28` (`-30.43%`) | `direct` | F_2 additive b=3, T=8 | [`K8_7_4_M64.json`](codes/k8/K8_7_4_M64.json) |
| `K_8(8, 3)` | **`4094`** | `856` | `4096` | `4096` | `-2` (`-0.05%`) | `direct` | F_2 additive b=9, T=7, p=510 | [`K8_8_3_M4094.json`](codes/k8/K8_8_3_M4094.json) |
| `K_8(8, 4)` | **`448`** | `118` | `512` | `505` (Marosi (2026)) | `-57` (`-11.29%`) | `direct` | F_2 additive b=6, T=7 | [`K8_8_4_M448.json`](codes/k8/K8_8_4_M448.json) |
| `K_8(8, 5)` | **`64`** | `29` | `90` | `79` (Marosi (2026)) | `-15` (`-18.99%`) | `direct` | F_2 additive b=3, T=8 | [`K8_8_5_M64.json`](codes/k8/K8_8_5_M64.json) |
| `K_8(9, 4)` | **`2048`** | `429` | `2944` | `2944` | `-896` (`-30.43%`) | `direct` | F_2 additive b=9, T=4 | [`K8_9_4_M2048.json`](codes/k8/K8_9_4_M2048.json) |
| `K_8(9, 5)` | **`320`** | `80` | `384` | `384` | `-64` (`-16.67%`) | `direct` | F_2 additive b=6, T=5 | [`K8_9_5_M320.json`](codes/k8/K8_9_5_M320.json) |
| `K_8(10, 5)` | **`1536`** | `287` | `2461` | `1883` (Marosi (2026)) | `-347` (`-18.43%`) | `direct` | F_2 additive b=9, T=3 | [`K8_10_5_M1536.json`](codes/k8/K8_10_5_M1536.json) |
| `K_8(10, 6)` | **`320`** | `58` | `342` | `324` (Marosi (2026)) | `-4` (`-1.23%`) | `monotonicity(1)` | F_2 additive b=6, T=5 | [`K8_9_5_M320.json`](codes/k8/K8_9_5_M320.json) |

## Comparison with 2011-2026 literature and public databases

All `27` improved cells were cross-checked as of 2026-12-08 against Keri's tables and all located open-access 2011-2026 preprints, formal ledgers, and public repositories:

- **G. Keri (2009/2011):** *Tables for Bounds on Covering Codes* (`2_tables.pdf`, `4-5_tables.pdf`, `6-21_tables.pdf`, dated `2009-10-15`; site index and ternary/mixed tables last updated Nov 2011), covering `n <= 33, R <= 10` for `q = 2`, `n <= 11, R <= 8` for `q in {4, 5}`, and `n <= 10, R <= 8` for `q in {7, 8}`.
- **D. Gijswijt and S. Polak (*IEEE Trans. Inf. Theory* 72(9), 2026; `arXiv:2504.01932v2`):** semidefinite programming lower bounds for `q in {2, 3, 4, 5}` (raising `lb_2026` on `K_2(22, 7) >= 21`, `K_2(24, 8) >= 19`, and `K_5(11, 4) >= 546`; no upper-bound changes).
- **A. A. Davydov, S. Marcugini, F. Pambianco, and S. Wu (`arXiv:2511.02542v1`, Nov 2025, first three authors; `arXiv:2609.16078v2`, Sep/Oct 2026, all four authors):** binary linear length function `l_2(r, R)` for `R in {2, 3, 4}` with `r = 10` and `r >= 18` (`R = 2`), `r >= 26` (`R = 3`), and `r >= 40` (`R = 4`), disjoint from our binary cells.
- **A. Florath (`arXiv:2606.09600v1`, `arXiv:2606.16688v1`, Jun 2026; `florath/covering-codes-lean` commit `bbed9a690e`):** Lean 4 covering-code formalization, exact proof `K_8(4, 2) = 23`, and post-Keri comparison table (`reference-data/post-keri/non_mixed_covering_codes.csv`); checked across all `27` cells (`0` conflicting upper bounds).
- **M. Marosi (`arXiv:2608.19872v3`, Aug/Sep 2026; `Mapika/coldcase` commit `56a8cce68e`):** `26` upper-bound improvements (Table 1 of `arXiv:2608.19872v3` and commit `56a8cce68e`) for `5 <= q <= 21` and `58` certified SDP lower-bound improvements for `6 <= q <= 21`. Our repository strictly improves `8` of its upper-bound records (`K_5(11, 5)`, `K_7(8, 4)`, `K_7(9, 5)`, `K_7(10, 5)`, `K_8(8, 4)`, `K_8(8, 5)`, `K_8(10, 5)`, and `K_8(10, 6)`) and incorporates its SDP lower bounds (`K_8(8, 3) >= 856`, `K_8(9, 4) >= 429`).
- **T. Maharaj (`arXiv:2610.03760v1`, Sep 2026):** quaternary Preparata codes in the Hamming metric giving `K_4(8, 2) <= 256`, `K_4(6, 2) <= 48`, and radius-2 infinite families for `q = 4` and `q >= 8` (Corollary 11), all at `R = 2` (disjoint from our `K_4(10, 5) <= 52` and our `q = 8, R >= 3` cells).
- **T. Patzdorf (`thiagopatzdorf/Matematica`, commit `080a818c39`, Oct 2026):** Lean 4 machine-checked covering-code ledger (`ledger/cells.json`). Our repository strictly improves `3` of its `K_5` records (`K_5(9, 4): 250 -> 248`, `K_5(10, 5): 162 -> 150`, and `K_5(11, 4): 2875 -> 2500`).
- **K. Ozdemir (Zenodo `10.5281/zenodo.23676952`, 2026) and `Fohn-Labs` (`fohn.app`, 2026):** improved binary `K_2(20, 3)` upper bounds (`<= 1905` and further reductions on diagonal `n - 2R = 14`, disjoint from our binary diagonals `n - 2R in {8, 10, 12, 16}`).

This comparison reflects only the public open-access sources located and checked as of 2026-12-08 and cannot exclude paywalled journal articles without public parameter tables, unpublished submissions, or unindexed constructions.

## Mathematical definitions and certificate format

For an alphabet `Q = {0, 1, ..., q - 1}` of size `q`, the covering number `K_q(n, R)` is the minimum cardinality `|C|` of a code `C subseteq Q^n` such that every ambient vector `x in Q^n` lies within Hamming distance `d_H(x, c) <= R` of at least one codeword `c in C`.

Every certificate file `codes/k<q>/K<q>_<n>_<R>_M<M>.json` uses a single canonical JSON schema (`"schema_version": 1`, `"representation": "coset_union"`):

1. **Prime-field linear subcode (`"subcode_type": "linear"`, `q in {2, 5, 7}`):**
   - `H` is a list of `r = redundancy` strings of length `n` over `'0' .. str(q - 1)` forming an `r x n` parity-check matrix over `F_q` of exact full row rank `r` (stored in canonical reduced row echelon form).
   - The linear subcode `L = ker_{F_q}(H) <= F_q^n` has dimension `k = subcode_dim = n - r` and size `|L| = q^k`.
   - `coset_leaders` lists `T = num_cosets` explicit length-`n` strings `a_1, ..., a_T in F_q^n` whose syndromes `s_t = H * a_t^T in F_q^r` are pairwise distinct, defining `T` pairwise disjoint cosets `a_t + L`.
   - `patches` lists `p = num_patches` explicit distinct length-`n` strings in `F_q^n` whose syndromes do not lie in `S_0 = {s_1, ..., s_T}`.
   - The full covering code is `C = (Union_{t=1}^T (a_t + L)) union patches` of exact cardinality `M = T * q^k + p`.

2. **Binary-additive subcode (`"subcode_type": "additive_f2"`, `q = 2^m in {4, 8}`, `m = bits_per_symbol`):**
   - Each symbol `a in {0, ..., 2^m - 1}` is identified with its `m`-bit vector `(a_0, ..., a_{m-1}) in F_2^m` via `a = sum_{t=0}^{m-1} a_t * 2^t`. A word `w = (w_0, ..., w_{n-1}) in Q^n` maps bijectively to `phi(w) in F_2^{m*n}` with bit `m*j + t = (w_j >> t) & 1`.
   - Componentwise bitwise XOR on `Q^n = (F_2^m)^n` preserves `q`-ary Hamming distance: `d_H(x XOR z, y XOR z) = d_H(x, y)`.
   - `H` is a list of `r_bin = redundancy` binary strings of length `m * n` over `'0', '1'` of exact full row rank `r_bin` over `F_2` (stored in canonical RREF). The `F_2`-additive subcode `L = phi^{-1}(ker_{F_2}(H))` has binary dimension `b = subcode_dim = m * n - r_bin` and size `|L| = 2^b`.
   - `coset_leaders` (`T` length-`n` `q`-ary strings) and `patches` (`p` length-`n` `q`-ary strings) define `C = (Union_{t=1}^T (a_t XOR L)) union patches` of exact cardinality `M = T * 2^b + p`, with pairwise distinct coset syndromes and patch syndromes disjoint from `S_0`.

3. **Exact syndrome-space covering equivalence:**
   For any `x in Q^n` with syndrome `u = H * x` (or `H * phi(x)`), the Hamming distance from `x` to the coset union `Union_{t=1}^T (a_t + L)` equals the exact unweighted shortest-path distance `dist_H(u, S_0)` in the syndrome Cayley graph generated by the `n * (q - 1)` weight-1 single-coordinate syndrome steps. Consequently:
   - If `dist_H(u, S_0) <= R` for every syndrome `u`, then every word in `Q^n` is covered within radius `R` (exact full-space proof over all `q^n` vectors).
   - If a residual set `U = {u : dist_H(u, S_0) > R}` is nonempty, then `C` has covering radius `<= R` if and only if every word `w` in every uncovered coset `y_u + L` (`u in U`) lies within Hamming distance `<= R` of at least one word in `patches`.

4. **Explicit representation (`"representation": "explicit"`):**
   `verify.py` also supports explicit codeword-list certificates (`codewords` list of `M` distinct length-`n` strings over `'0' .. str(q - 1)`), proving covering radius `<= R` by exhaustive multi-source BFS over all `q^n` ambient vectors.

## Propagation theorems

Only two completely rigorous, unconditional propagation theorems are used in `IMPROVEMENTS.csv`:

1. **Binary normal extension (`normal_extend(t)`, `q = 2`, `4` derived cells):**
   Following Graham and Sloane (1985), Cohen, Lobstein, and Sloane (1986), and Cohen, Honkala, Litsyn, and Lobstein (1997, Chapter 4, Section 4.1, amalgamated direct sum), partition a binary code `C subseteq F_2^n` on coordinate `i` into `C_0^{(i)} = {c in C : c_i = 0}` and `C_1^{(i)} = {c in C : c_i = 1}`. The norm of `C` with respect to coordinate `i` is
   `N(i) = max_{x in F_2^n} (d_H(x, C_0^{(i)}) + d_H(x, C_1^{(i)}))`.
   If `C` is normal at `i` (both parts nonempty and `N(i) <= 2R + 1`), replacing coordinate `i` by `000` on `C_0^{(i)}` and `111` on `C_1^{(i)}` produces a binary code `C' subseteq F_2^{n+2}` of identical cardinality `M`, covering radius `<= R + 1`, and norm `<= 2(R + 1) + 1` on any of the three new coordinates. By induction, `K_2(n + 2t, R + t) <= M` for all `t >= 1`.

   For a pure binary coset-union code `C = {c in F_2^n : H c in S_0}` with `rank_{F_2}(H) = r`, let `H'` be `H` with column `h_i` removed. Whenever `rank_{F_2}(H') = r`, `H'` is surjective onto `F_2^r`, both `C_0^{(i)}` and `C_1^{(i)}` have exact size `M / 2 >= 1`, and for every `x = (x', x_i)` with `u = H' x'`:
   `d_H(x, C_0^{(i)}) + d_H(x, C_1^{(i)}) = 1 + dist_{H'}(u, S_0) + dist_{H'}(u XOR h_i, S_0)`.
   Thus `N(i) = 1 + max_{u in F_2^r} (dist_{H'}(u, S_0) + dist_{H'}(u XOR h_i, S_0))`, which `verify.py` evaluates exhaustively over all `2^r` syndromes for every binary certificate.

2. **General `q`-ary monotonicity (`monotonicity(1)`, `1` derived cell):**
   Appending a fixed symbol `0` to every codeword of a `q`-ary `(n, M) R` covering code yields a `q`-ary `(n + 1, M) (R + 1)` covering code, proving `K_q(n + 1, R + 1) <= K_q(n, R)`. Applied to `K_8(9, 5) <= 320`, this proves `K_8(10, 6) <= 320` (improving Marosi's `324`).

## Construction methodology

All `22` direct codes were constructed in syndrome space using algebraic and hill-climbed subcodes (binary simplex, Reed-Muller, and BCH subcodes; `F_5` and `F_7` diverse projective linear subcodes; `F_4` and `F_8` MDS, Reed-Solomon, hyperoval, and `F_2`-additive subcodes). Candidate coset-leader sets `S_0` were optimized via exact syndrome-space distance-count transforms (fast Walsh-Hadamard transform on `F_2^{r_bin}` for `q in {2, 4, 8}` and multidimensional radix-`q` discrete Fourier transform on `F_q^r` for `q in {5, 7}`) combined with dynamically weighted local search and ruin-and-recreate perturbations. For the `7` certificates with `num_patches > 0`, the small uncovered residual coset unions were closed via smooth-gradient midpoint and majority set-cover patching.

## Verification

Run the zero-dependency Python 3 (`>= 3.10`, using `int.bit_count()`) standard-library verifier on all `22` certificates:

```sh
python3 verify.py codes/
```

Run the built-in self-test suite (`7` positive checks across all `5` alphabets and both `coset_union` and `explicit` representations, plus `53` negative checks testing rank-deficient `H`, dropped or duplicated coset leaders, wrong `M`, invalid symbols in `H` or leaders, tight radius `R - 1`, dropped patch words, patch words inside cosets, non-binary normality claims, invalid `norm_coord` or `norm_value`, rank-drop normality traps, empty partitions, non-normal codes with `N(i) > 2R + 1`, explicit-codeword corruption, bound violations, and boolean type confusion):

```sh
python3 verify.py --selftest codes/
```

Expand any certificate to its exact sorted list of `M` codewords (verified before printing):

```sh
python3 verify.py --export-codewords codes/k4/K4_10_5_M52.json
```

Observed single-threaded Python 3 runtime on the full repository:

- `python3 verify.py --selftest codes/`: `7` positive + `53` negative checks pass in ~`3.5s`.
- `python3 verify.py codes/`: `22/22` exact full-space proofs (including all `5/5` binary normality proofs) pass in ~`83s`.

Verify file integrity against `SHA256SUMS`:

```sh
sha256sum -c SHA256SUMS
```

## References

- G. D. Cohen, A. C. Lobstein, and N. J. A. Sloane, "Further results on the covering radius of codes," *IEEE Transactions on Information Theory*, 32(5):680-694, 1986.
- G. D. Cohen, I. Honkala, S. Litsyn, and A. Lobstein, *Covering Codes*, North-Holland Mathematical Library, Vol. 54, Elsevier, 1997.
- A. A. Davydov, S. Marcugini, and F. Pambianco, "New upper bounds for binary linear covering codes," `arXiv:2511.02542v1` (2025).
- A. A. Davydov, S. Marcugini, F. Pambianco, and S. Wu, "Further results on binary linear covering codes and saturating sets in projective spaces," `arXiv:2609.16078v2` (2026).
- A. Florath, "Formal Foundations and Proof-Carrying Certificates for q-ary Covering Codes in Lean 4," `arXiv:2606.09600v1` (2026); "A Lean-Certified Proof of K_8(4, 2) = 23," `arXiv:2606.16688v1` (2026); `https://github.com/florath/covering-codes-lean`.
- Fohn Labs, `https://fohn.app/` / `https://github.com/Fohn-Labs` (binary `K_2(20, 3)` upper-bound improvements, 2026).
- D. Gijswijt and S. Polak, "Semidefinite lower bounds for covering codes," *IEEE Transactions on Information Theory*, 72(9), 2026 (`arXiv:2504.01932v2`).
- R. L. Graham and N. J. A. Sloane, "On the covering radius of codes," *IEEE Transactions on Information Theory*, 31(3):385-401, 1985.
- G. Keri, *Tables for Bounds on Covering Codes*, `http://old.sztaki.hu/~keri/codes/` (`2_tables.pdf`, `4-5_tables.pdf`, `6-21_tables.pdf` dated `2009-10-15`; site index last updated Nov 2011).
- T. Maharaj, "Quaternary Preparata codes are quasi-perfect covering codes in the Hamming metric," `arXiv:2610.03760v1` (2026).
- M. Marosi, "New upper and lower bounds on covering codes K_q(n, R) for alphabets of size 5 <= q <= 21," `arXiv:2608.19872v3` (2026); `https://github.com/Mapika/coldcase`.
- K. Ozdemir, binary `K_2(20, 3)` covering code record, Zenodo `doi:10.5281/zenodo.23676952` (2026).
- T. Patzdorf, `https://github.com/thiagopatzdorf/Matematica` (Lean 4 covering-code ledger, 2026).

## License

MIT License. See [`LICENSE`](LICENSE).
