#!/usr/bin/env python3
"""
Standalone zero-dependency verifier for q-ary covering code certificates.

Supports two self-contained JSON certificate representations:
  1. "coset_union":
     - Prime fields q in {2, 3, 5, 7} ("subcode_type": "linear"):
       Linear subcode L = ker_{F_q}(H) <= F_q^n where H is an r x n matrix of
       full row rank r over F_q, combined with T distinct cosets a_t + L and
       p explicit disjoint patch words, with exact cardinality M = T * q^k + p.
     - Binary-power alphabets q = 2^m in {4, 8} ("subcode_type": "additive_f2"):
       F_2-additive subcode L = ker_{F_2}(H) <= (F_2^m)^n where each q-ary
       symbol a in {0, ..., 2^m - 1} is identified with its m-bit vector
       (a_0, ..., a_{m-1}) (a = sum_t a_t * 2^t), H is an r_bin x (m*n) binary
       matrix of full row rank r_bin over F_2, combined with T distinct cosets
       a_t XOR L and p explicit disjoint patch words, with exact cardinality
       M = T * 2^(m*n - r_bin) + p.
     Proves exact covering radius <= R over all q^n words in Q^n by exact
     multi-source syndrome-space BFS over all q^r (or 2^r_bin) syndromes plus
     exhaustive verification of every word in every uncovered coset against
     the patch set. For binary codes claiming normality, proves exact
     syndrome-space norm N(i) <= 2*R + 1 over all 2^r syndromes.
  2. "explicit":
     Explicit list of M distinct q-ary codewords of length n; proves exact
     covering radius <= R by exhaustive multi-source BFS over all q^n words.

Usage:
  python3 verify.py codes/
  python3 verify.py --selftest codes/
  python3 verify.py --export-codewords codes/k4/K4_10_5_M52.json
"""

import argparse
import copy
import json
import sys
import time
from pathlib import Path


ALLOWED_LINEAR_Q = {2, 3, 5, 7}
ALLOWED_ADDITIVE_Q = {4: 2, 8: 3}


class VerificationError(Exception):
    """Raised when any certificate constraint or mathematical proof fails."""


def _req_int(d, key):
    if key not in d:
        raise VerificationError(f"Missing required integer field: {key}")
    val = d[key]
    if isinstance(val, bool) or not isinstance(val, int):
        raise VerificationError(f"Field {key} must be an integer, got {type(val).__name__}")
    return val


def _req_bool(d, key):
    if key not in d:
        raise VerificationError(f"Missing required boolean field: {key}")
    val = d[key]
    if not isinstance(val, bool):
        raise VerificationError(f"Field {key} must be a boolean, got {type(val).__name__}")
    return val


def _req_list(d, key):
    if key not in d:
        raise VerificationError(f"Missing required list field: {key}")
    val = d[key]
    if not isinstance(val, list):
        raise VerificationError(f"Field {key} must be a list, got {type(val).__name__}")
    return val


def _parse_word(s, length, q, label):
    if not isinstance(s, str):
        raise VerificationError(f"{label} must be a string")
    if len(s) != length:
        raise VerificationError(f"{label} length {len(s)} != expected {length}")
    digits = []
    hi = ord("0") + q - 1
    for ch in s:
        oc = ord(ch)
        if oc < 48 or oc > hi:
            raise VerificationError(f"{label} contains invalid symbol {ch!r} for alphabet q={q}")
        digits.append(oc - 48)
    return digits


def _mod_inv(a, q):
    a %= q
    if a == 0:
        raise VerificationError(f"Zero has no inverse mod {q}")
    return pow(a, q - 2, q)


def _rref_prime(H_rows, q):
    """Compute exact RREF of H_rows over prime field F_q. Returns (A, piv_cols)."""
    r = len(H_rows)
    if r == 0:
        return [], []
    n = len(H_rows[0])
    A = [list(row) for row in H_rows]
    pivs = []
    row = 0
    for col in range(n):
        if row >= r:
            break
        piv = -1
        for i in range(row, r):
            if A[i][col] != 0:
                piv = i
                break
        if piv < 0:
            continue
        if piv != row:
            A[row], A[piv] = A[piv], A[row]
        inv = _mod_inv(A[row][col], q)
        if inv != 1:
            A[row] = [(x * inv) % q for x in A[row]]
        ar = A[row]
        for i in range(r):
            if i != row and A[i][col] != 0:
                f = A[i][col]
                ai = A[i]
                A[i] = [(ai[j] - f * ar[j]) % q for j in range(n)]
        pivs.append(col)
        row += 1
    return A, pivs


def _rref_gf2_with_transform(H_rows, n_cols):
    """Exact RREF over F_2 with transform U (H_rref = U * H). Returns (A, pivs, U)."""
    r = len(H_rows)
    A = [list(row) for row in H_rows]
    U = [[1 if i == j else 0 for j in range(r)] for i in range(r)]
    pivs = []
    row = 0
    for col in range(n_cols):
        if row >= r:
            break
        piv = -1
        for i in range(row, r):
            if A[i][col]:
                piv = i
                break
        if piv < 0:
            continue
        if piv != row:
            A[row], A[piv] = A[piv], A[row]
            U[row], U[piv] = U[piv], U[row]
        ar = A[row]
        ur = U[row]
        for i in range(r):
            if i != row and A[i][col]:
                ai = A[i]
                ui = U[i]
                A[i] = [ai[j] ^ ar[j] for j in range(n_cols)]
                U[i] = [ui[j] ^ ur[j] for j in range(r)]
        pivs.append(col)
        row += 1
    return A, pivs, U


def _rref_prime_with_transform(H_rows, q):
    """Exact RREF over F_q with transform U (H_rref = U * H). Returns (A, pivs, U)."""
    r = len(H_rows)
    n = len(H_rows[0])
    A = [list(row) for row in H_rows]
    U = [[1 if i == j else 0 for j in range(r)] for i in range(r)]
    pivs = []
    row = 0
    for col in range(n):
        if row >= r:
            break
        piv = -1
        for i in range(row, r):
            if A[i][col] != 0:
                piv = i
                break
        if piv < 0:
            continue
        if piv != row:
            A[row], A[piv] = A[piv], A[row]
            U[row], U[piv] = U[piv], U[row]
        inv = _mod_inv(A[row][col], q)
        if inv != 1:
            A[row] = [(x * inv) % q for x in A[row]]
            U[row] = [(x * inv) % q for x in U[row]]
        ar = A[row]
        ur = U[row]
        for i in range(r):
            if i != row and A[i][col] != 0:
                f = A[i][col]
                ai = A[i]
                ui = U[i]
                A[i] = [(ai[j] - f * ar[j]) % q for j in range(n)]
                U[i] = [(ui[j] - f * ur[j]) % q for j in range(r)]
        pivs.append(col)
        row += 1
    return A, pivs, U


def _gf2_col_rank(cols, skip=-1):
    """Exact F_2 rank of a matrix represented by integer bitmask columns."""
    basis = {}
    for j, c in enumerate(cols):
        if j == skip:
            continue
        x = c
        while x:
            lsb = x & -x
            b = basis.get(lsb)
            if b is not None:
                x ^= b
            else:
                basis[lsb] = x
                break
    return len(basis)


def _bfs_xor_dist(N, steps, sources, max_depth=None):
    """
    Exact unweighted multi-source BFS on (F_2^r, XOR) with generator set `steps`.
    If max_depth is None, explores all reachable vertices.
    Returns dist bytearray (255 = unvisited).
    """
    dist = bytearray([255]) * N
    frontier = []
    for s in sources:
        if dist[s] == 255:
            dist[s] = 0
            frontier.append(s)
    depth = 0
    while frontier:
        if max_depth is not None and depth >= max_depth:
            break
        nd = depth + 1
        nxt = []
        nxt_append = nxt.append
        for u in frontier:
            for st in steps:
                v = u ^ st
                if dist[v] == 255:
                    dist[v] = nd
                    nxt_append(v)
        frontier = nxt
        depth = nd
    return dist


def _pack_fq_vec(vec, r):
    """Pack length-r vector over F_q (q <= 7) into 5 bits per lane."""
    val = 0
    for i in range(r):
        val |= vec[i] << (5 * i)
    return val


def _bfs_prime_syndrome(q, r, col_steps_vecs, source_vecs, R):
    """
    Exact multi-source BFS in F_q^r (q in {3, 5, 7}) up to depth R using
    branchless 5-bit-per-lane modular vector addition.

    Since 0 <= a_i, b_i < q <= 7, lane sums satisfy 0 <= s_i <= 12 < 16,
    so bit 4 of every 5-bit lane is guaranteed 0 before adding bias (16 - q).
    After adding (16 - q) per lane:
      - s_i < q  => s_i + 16 - q <= 15 (bit 4 == 0)
      - s_i >= q => 16 <= s_i + 16 - q <= 21 < 32 (bit 4 == 1, zero carry to bit 5)
    Thus ((s + bias) & bit4_mask) >> 4 equals 1 in overflowing lanes and 0 elsewhere,
    and s - ov * q yields the exact coordinatewise (a + b) mod q.
    """
    bias = 0
    bit4_mask = 0
    for i in range(r):
        bias |= (16 - q) << (5 * i)
        bit4_mask |= 16 << (5 * i)

    steps = [_pack_fq_vec(v, r) for v in col_steps_vecs]
    visited = set()
    frontier = []
    for sv in source_vecs:
        p = _pack_fq_vec(sv, r)
        if p not in visited:
            visited.add(p)
            frontier.append(p)

    for _ in range(R):
        if not frontier:
            break
        nxt = []
        nxt_append = nxt.append
        vis_add = visited.add
        for u in frontier:
            for st in steps:
                s = u + st
                ov = ((s + bias) & bit4_mask) >> 4
                v = s - ov * q
                if v not in visited:
                    vis_add(v)
                    nxt_append(v)
        frontier = nxt

    N = q ** r
    if len(visited) == N:
        return []

    # Enumerate all q^r packed vectors to collect exact uncovered syndromes
    uncov = []
    # Recursive/iterative odometer over 5-bit packed digits
    digits = [0] * r
    packed = 0
    shifts = [5 * i for i in range(r)]
    while True:
        if packed not in visited:
            uncov.append(list(digits))
        # Increment odometer
        pos = 0
        while pos < r:
            d = digits[pos] + 1
            if d < q:
                digits[pos] = d
                packed += 1 << shifts[pos]
                break
            else:
                digits[pos] = 0
                packed -= (q - 1) << shifts[pos]
                pos += 1
        else:
            break
    return uncov


def _hamming_dist_qary(a, b):
    d = 0
    for x, y in zip(a, b):
        if x != y:
            d += 1
    return d


def _hamming_dist_packed_2m(a, b, n, m, sym_mask):
    x = a ^ b
    d = 0
    for _ in range(n):
        if x & sym_mask:
            d += 1
        x >>= m
    return d


def verify_coset_union(d):
    q = _req_int(d, "q")
    n = _req_int(d, "n")
    R = _req_int(d, "R")
    M = _req_int(d, "M")
    subcode_type = d.get("subcode_type")
    subcode_dim = _req_int(d, "subcode_dim")
    redundancy = _req_int(d, "redundancy")
    num_cosets = _req_int(d, "num_cosets")
    num_patches = _req_int(d, "num_patches")
    H_raw_strs = _req_list(d, "H")
    leader_strs = _req_list(d, "coset_leaders")
    patch_strs = _req_list(d, "patches")

    if n < 1 or R < 0 or R > n or M < 1:
        raise VerificationError(f"Invalid parameters n={n}, R={R}, M={M}")
    if len(leader_strs) != num_cosets or num_cosets < 1:
        raise VerificationError(f"num_cosets mismatch: len={len(leader_strs)} vs {num_cosets}")
    if len(patch_strs) != num_patches or num_patches < 0:
        raise VerificationError(f"num_patches mismatch: len={len(patch_strs)} vs {num_patches}")

    leaders_q = [_parse_word(s, n, q, f"coset_leaders[{idx}]") for idx, s in enumerate(leader_strs)]
    patches_q = [_parse_word(s, n, q, f"patches[{idx}]") for idx, s in enumerate(patch_strs)]
    if len(set(patch_strs)) != num_patches:
        raise VerificationError("Duplicate word in patches")

    if subcode_type == "linear":
        if q not in ALLOWED_LINEAR_Q:
            raise VerificationError(f"Unsupported prime alphabet q={q} for linear subcode")
        r = redundancy
        k = subcode_dim
        if r < 0 or k < 0 or r + k != n:
            raise VerificationError(f"Dimension mismatch: redundancy={r}, subcode_dim={k}, n={n}")
        if len(H_raw_strs) != r:
            raise VerificationError(f"len(H)={len(H_raw_strs)} != redundancy={r}")
        H = [_parse_word(row, n, q, f"H[{i}]") for i, row in enumerate(H_raw_strs)]
        if M != num_cosets * (q ** k) + num_patches:
            raise VerificationError(
                f"Cardinality mismatch: M={M} != {num_cosets}*{q}^{k} + {num_patches}"
            )

        # Independent RREF, rank check, and kernel basis G
        H_rref, pivs, U = _rref_prime_with_transform(H, q)
        if len(pivs) != r:
            raise VerificationError(f"H is rank-deficient over F_{q}: rank={len(pivs)} != r={r}")
        piv_set = set(pivs)
        free_cols = [j for j in range(n) if j not in piv_set]
        if len(free_cols) != k:
            raise VerificationError("Internal kernel dimension mismatch")
        G = []
        for fc in free_cols:
            g = [0] * n
            g[fc] = 1
            for i, pc in enumerate(pivs):
                g[pc] = (-H_rref[i][fc]) % q
            for i in range(r):
                if sum(H[i][j] * g[j] for j in range(n)) % q != 0:
                    raise VerificationError("Kernel orthogonality check H * g = 0 failed")
            G.append(g)

        # Compute exact syndromes of coset leaders and verify pairwise distinctness
        if q == 2:
            if r >= 254:
                raise VerificationError(f"Redundancy r={r} exceeds verifier BFS depth table limit")
            H_cols = [0] * n
            for j in range(n):
                col = 0
                for i in range(r):
                    if H[i][j]:
                        col |= 1 << i
                H_cols[j] = col
            if _gf2_col_rank(H_cols) != r:
                raise VerificationError("Column rank check over F_2 failed")

            ldr_syns = []
            for w in leaders_q:
                syn = 0
                for j, bit in enumerate(w):
                    if bit:
                        syn ^= H_cols[j]
                ldr_syns.append(syn)
            ldr_syn_set = set(ldr_syns)
            if len(ldr_syn_set) != num_cosets:
                raise VerificationError("Duplicate coset syndromes among coset_leaders")

            patch_ints = []
            for w in patches_q:
                syn = 0
                wint = 0
                for j, bit in enumerate(w):
                    if bit:
                        syn ^= H_cols[j]
                        wint |= 1 << j
                if syn in ldr_syn_set:
                    raise VerificationError("Patch word lies inside coset union (inflated M)")
                patch_ints.append(wint)

            N = 1 << r
            dist = _bfs_xor_dist(N, H_cols, ldr_syns, max_depth=R)
            uncov = [s for s in range(N) if dist[s] > R]
            if uncov:
                if not patch_ints:
                    raise VerificationError(
                        f"Covering failed: {len(uncov)} / {N} syndromes uncovered with no patches"
                    )
                # Build exact kernel C0 as bitmasks and check every uncovered coset word
                G_ints = []
                for g in G:
                    gi = 0
                    for j, bit in enumerate(g):
                        if bit:
                            gi |= 1 << j
                    G_ints.append(gi)
                C0 = [0]
                for gi in G_ints:
                    C0.extend([x ^ gi for x in C0])
                if len(C0) != (1 << k):
                    raise VerificationError("Kernel size mismatch")
                U_masks = []
                for i in range(r):
                    um = 0
                    for t in range(r):
                        if U[i][t]:
                            um |= 1 << t
                    U_masks.append(um)
                for s in uncov:
                    rep = 0
                    for i, pc in enumerate(pivs):
                        if (U_masks[i] & s).bit_count() & 1:
                            rep |= 1 << pc
                    # Cross-check H * rep == s
                    chk = 0
                    for j in range(n):
                        if (rep >> j) & 1:
                            chk ^= H_cols[j]
                    if chk != s:
                        raise VerificationError("Coset representative check failed")
                    for cw in C0:
                        x = rep ^ cw
                        if not any((x ^ pw).bit_count() <= R for pw in patch_ints):
                            raise VerificationError(
                                f"Uncovered word in syndrome {s} not covered by patches"
                            )

            # Exact binary normality verification if claimed
            norm_info = None
            if "normal" in d:
                claim_norm = _req_bool(d, "normal")
                if claim_norm:
                    if patch_ints:
                        raise VerificationError(
                            "Syndrome-space normality proof requires pure coset union (patches=[])"
                        )
                    nc = _req_int(d, "norm_coord")
                    if nc < 0 or nc >= n:
                        raise VerificationError(f"norm_coord={nc} out of range 0..{n-1}")
                    if _gf2_col_rank(H_cols, skip=nc) != r:
                        raise VerificationError(
                            f"Deleting column {nc} reduces rank below {r}; syndrome normality proof invalid"
                        )
                    h_no_i = [H_cols[j] for j in range(n) if j != nc]
                    di = _bfs_xor_dist(N, h_no_i, ldr_syns, max_depth=None)
                    if 255 in di:
                        raise VerificationError("Unreachable syndrome in punctured Cayley graph")
                    hi = H_cols[nc]
                    max_sum = 0
                    for u in range(N):
                        v = di[u] + di[u ^ hi]
                        if v > max_sum:
                            max_sum = v
                    norm_val = 1 + max_sum
                    if norm_val > 2 * R + 1:
                        raise VerificationError(
                            f"Normality failed at coord {nc}: N({nc})={norm_val} > {2*R+1}"
                        )
                    if "norm_value" in d:
                        claim_nv = _req_int(d, "norm_value")
                        if claim_nv != norm_val:
                            raise VerificationError(
                                f"norm_value mismatch: claimed {claim_nv} != exact {norm_val}"
                            )
                    norm_info = f"normal(i={nc},N={norm_val}<={2*R+1})"

            return {
                "q": q, "n": n, "R": R, "M": M,
                "mode": f"F2_lin(k={k},r={r},T={num_cosets},p={num_patches},U={len(uncov)})",
                "norm": norm_info,
            }

        else:
            # Odd prime q in {3, 5, 7}
            if d.get("normal") is True:
                raise VerificationError(f"Binary normality proof is only defined for q=2, got q={q}")
            ldr_syns = []
            for w in leaders_q:
                syn = tuple(sum(H[i][j] * w[j] for j in range(n)) % q for i in range(r))
                ldr_syns.append(syn)
            ldr_syn_set = set(ldr_syns)
            if len(ldr_syn_set) != num_cosets:
                raise VerificationError("Duplicate coset syndromes among coset_leaders")

            for w in patches_q:
                syn = tuple(sum(H[i][j] * w[j] for j in range(n)) % q for i in range(r))
                if syn in ldr_syn_set:
                    raise VerificationError("Patch word lies inside coset union (inflated M)")

            col_steps = []
            for j in range(n):
                for a in range(1, q):
                    col_steps.append([(a * H[i][j]) % q for i in range(r)])

            uncov = _bfs_prime_syndrome(q, r, col_steps, ldr_syns, R)
            if uncov:
                if not patches_q:
                    raise VerificationError(
                        f"Covering failed: {len(uncov)} / {q**r} syndromes uncovered with no patches"
                    )
                # Expand kernel C0 over F_q
                C0 = [[0] * n]
                for g in G:
                    C0 = [
                        [(cw[j] + a * g[j]) % q for j in range(n)]
                        for cw in C0
                        for a in range(q)
                    ]
                if len(C0) != q ** k:
                    raise VerificationError("Kernel size mismatch")
                for s_vec in uncov:
                    # Solve H * rep = s_vec via U: rep[pivs[i]] = (U * s_vec)[i]
                    rep = [0] * n
                    for i, pc in enumerate(pivs):
                        rep[pc] = sum(U[i][t] * s_vec[t] for t in range(r)) % q
                    for i in range(r):
                        if sum(H[i][j] * rep[j] for j in range(n)) % q != s_vec[i]:
                            raise VerificationError("Coset representative check failed")
                    for z in C0:
                        w = [(rep[j] + z[j]) % q for j in range(n)]
                        if not any(_hamming_dist_qary(w, pw) <= R for pw in patches_q):
                            raise VerificationError(
                                f"Uncovered word {w} in syndrome {s_vec} not covered by patches"
                            )

            return {
                "q": q, "n": n, "R": R, "M": M,
                "mode": f"F{q}_lin(k={k},r={r},T={num_cosets},p={num_patches},U={len(uncov)})",
                "norm": None,
            }

    elif subcode_type == "additive_f2":
        if d.get("normal") is True:
            raise VerificationError(f"Binary normality proof is only defined for q=2, got q={q}")
        if q not in ALLOWED_ADDITIVE_Q:
            raise VerificationError(f"Unsupported alphabet q={q} for additive_f2 subcode")
        m = ALLOWED_ADDITIVE_Q[q]
        if "bits_per_symbol" in d:
            bps = _req_int(d, "bits_per_symbol")
            if bps != m:
                raise VerificationError(f"bits_per_symbol={bps} != expected {m} for q={q}")
        m_bits = m * n
        r_bin = redundancy
        k_bin = subcode_dim
        if r_bin < 0 or k_bin < 0 or r_bin + k_bin != m_bits:
            raise VerificationError(
                f"Binary dimension mismatch: redundancy={r_bin}, subcode_dim={k_bin}, m*n={m_bits}"
            )
        if r_bin >= 254:
            raise VerificationError(f"Binary redundancy r_bin={r_bin} exceeds BFS depth table limit")
        if len(H_raw_strs) != r_bin:
            raise VerificationError(f"len(H)={len(H_raw_strs)} != redundancy={r_bin}")
        H = [_parse_word(row, m_bits, 2, f"H[{i}]") for i, row in enumerate(H_raw_strs)]
        if M != num_cosets * (1 << k_bin) + num_patches:
            raise VerificationError(
                f"Cardinality mismatch: M={M} != {num_cosets}*2^{k_bin} + {num_patches}"
            )

        H_rref, pivs, U = _rref_gf2_with_transform(H, m_bits)
        if len(pivs) != r_bin:
            raise VerificationError(
                f"H is rank-deficient over F_2: rank={len(pivs)} != r_bin={r_bin}"
            )

        H_cols = [0] * m_bits
        for c in range(m_bits):
            col = 0
            for i in range(r_bin):
                if H[i][c]:
                    col |= 1 << i
            H_cols[c] = col
        if _gf2_col_rank(H_cols) != r_bin:
            raise VerificationError("Column rank check over F_2 failed")

        piv_set = set(pivs)
        free_cols = [c for c in range(m_bits) if c not in piv_set]
        if len(free_cols) != k_bin:
            raise VerificationError("Internal kernel dimension mismatch")
        G_ints = []
        for fc in free_cols:
            g = 1 << fc
            for i, pc in enumerate(pivs):
                if H_rref[i][fc]:
                    g |= 1 << pc
            # Check H * g == 0
            syn = 0
            for c in range(m_bits):
                if (g >> c) & 1:
                    syn ^= H_cols[c]
            if syn != 0:
                raise VerificationError("Kernel orthogonality check H * g = 0 failed")
            G_ints.append(g)

        def qword_to_bin(w_digits):
            val = 0
            for j, sym in enumerate(w_digits):
                val |= sym << (m * j)
            return val

        def bin_syndrome(x_int):
            syn = 0
            for c in range(m_bits):
                if (x_int >> c) & 1:
                    syn ^= H_cols[c]
            return syn

        ldr_syns = [bin_syndrome(qword_to_bin(w)) for w in leaders_q]
        ldr_syn_set = set(ldr_syns)
        if len(ldr_syn_set) != num_cosets:
            raise VerificationError("Duplicate coset syndromes among coset_leaders")

        patch_bins = []
        for w in patches_q:
            wb = qword_to_bin(w)
            if bin_syndrome(wb) in ldr_syn_set:
                raise VerificationError("Patch word lies inside coset union (inflated M)")
            patch_bins.append(wb)

        # Single-coordinate weight-1 steps in (F_2^m)^n -> q-1 nonzero combinations per coord
        steps = []
        for j in range(n):
            base = m * j
            for sym in range(1, q):
                st = 0
                for t in range(m):
                    if (sym >> t) & 1:
                        st ^= H_cols[base + t]
                steps.append(st)

        N = 1 << r_bin
        dist = _bfs_xor_dist(N, steps, ldr_syns, max_depth=R)
        uncov = [s for s in range(N) if dist[s] > R]
        if uncov:
            if not patch_bins:
                raise VerificationError(
                    f"Covering failed: {len(uncov)} / {N} syndromes uncovered with no patches"
                )
            C0 = [0]
            for gi in G_ints:
                C0.extend([x ^ gi for x in C0])
            if len(C0) != (1 << k_bin):
                raise VerificationError("Kernel size mismatch")
            patch_bin_set = set(patch_bins)
            U_masks = []
            for i in range(r_bin):
                um = 0
                for t in range(r_bin):
                    if U[i][t]:
                        um |= 1 << t
                U_masks.append(um)
            sym_mask = q - 1
            for s in uncov:
                rep = 0
                for i, pc in enumerate(pivs):
                    if (U_masks[i] & s).bit_count() & 1:
                        rep |= 1 << pc
                if bin_syndrome(rep) != s:
                    raise VerificationError("Coset representative check failed")
                for cw in C0:
                    w = rep ^ cw
                    if w in patch_bin_set:
                        continue
                    if not any(_hamming_dist_packed_2m(w, pb, n, m, sym_mask) <= R for pb in patch_bins):
                        raise VerificationError(
                            f"Uncovered word {w} in syndrome {s} not covered by patches"
                        )

        return {
            "q": q, "n": n, "R": R, "M": M,
            "mode": f"F2_add_q{q}(b={k_bin},r2={r_bin},T={num_cosets},p={num_patches},U={len(uncov)})",
            "norm": None,
        }

    else:
        raise VerificationError(f"Unknown subcode_type: {subcode_type!r}")


def verify_explicit(d):
    q = _req_int(d, "q")
    n = _req_int(d, "n")
    R = _req_int(d, "R")
    M = _req_int(d, "M")
    cw_strs = _req_list(d, "codewords")
    if q < 2 or q > 10 or n < 1 or R < 0 or R > n or M < 1:
        raise VerificationError(f"Invalid explicit parameters q={q}, n={n}, R={R}, M={M}")
    if len(cw_strs) != M:
        raise VerificationError(f"len(codewords)={len(cw_strs)} != M={M}")
    if len(set(cw_strs)) != M:
        raise VerificationError("Duplicate codeword in explicit codewords")
    words = [_parse_word(s, n, q, f"codewords[{idx}]") for idx, s in enumerate(cw_strs)]

    N = q ** n
    if q == 2:
        word_ints = []
        for w in words:
            x = 0
            for j, b in enumerate(w):
                if b:
                    x |= 1 << j
            word_ints.append(x)
        steps = [1 << j for j in range(n)]
        dist = _bfs_xor_dist(N, steps, word_ints, max_depth=R)
        uncov = dist.count(255)
        if uncov != 0:
            raise VerificationError(f"Explicit binary covering failed: {uncov} / {N} uncovered")

        norm_info = None
        if "normal" in d and _req_bool(d, "normal"):
            nc = _req_int(d, "norm_coord")
            if nc < 0 or nc >= n:
                raise VerificationError(f"norm_coord={nc} out of range")
            c0 = [x for x in word_ints if not ((x >> nc) & 1)]
            c1 = [x for x in word_ints if (x >> nc) & 1]
            if not c0 or not c1:
                raise VerificationError(f"Empty partition at norm_coord={nc}")
            d0 = _bfs_xor_dist(N, steps, c0, max_depth=None)
            d1 = _bfs_xor_dist(N, steps, c1, max_depth=None)
            norm_val = max(d0[u] + d1[u] for u in range(N))
            if norm_val > 2 * R + 1:
                raise VerificationError(
                    f"Explicit normality failed at coord {nc}: N({nc})={norm_val} > {2*R+1}"
                )
            if "norm_value" in d:
                claim_nv = _req_int(d, "norm_value")
                if claim_nv != norm_val:
                    raise VerificationError(
                        f"norm_value mismatch: claimed {claim_nv} != exact {norm_val}"
                    )
            norm_info = f"normal(i={nc},N={norm_val}<={2*R+1})"
        return {"q": q, "n": n, "R": R, "M": M, "mode": f"explicit_full(N=2^{n})", "norm": norm_info}

    # General q-ary explicit full-space BFS
    if d.get("normal") is True:
        raise VerificationError(f"Binary normality proof is only defined for q=2, got q={q}")
    powq = [q ** j for j in range(n)]
    dist = bytearray([255]) * N
    frontier = []
    for w in words:
        idx = sum(w[j] * powq[j] for j in range(n))
        dist[idx] = 0
        frontier.append(idx)
    for depth in range(R):
        if not frontier:
            break
        nd = depth + 1
        nxt = []
        for idx in frontier:
            tmp = idx
            for j in range(n):
                cur = tmp % q
                tmp //= q
                base = idx - cur * powq[j]
                for sym in range(q):
                    if sym != cur:
                        v = base + sym * powq[j]
                        if dist[v] == 255:
                            dist[v] = nd
                            nxt.append(v)
        frontier = nxt
    uncov = dist.count(255)
    if uncov != 0:
        raise VerificationError(f"Explicit q={q} covering failed: {uncov} / {N} uncovered")
    return {"q": q, "n": n, "R": R, "M": M, "mode": f"explicit_full(N={q}^{n})", "norm": None}


def verify_dict(d):
    if not isinstance(d, dict):
        raise VerificationError("Top-level JSON must be an object")
    sv = _req_int(d, "schema_version")
    if sv != 1:
        raise VerificationError(f"Unsupported schema_version: {sv}")
    rep = d.get("representation")
    if rep == "coset_union":
        res = verify_coset_union(d)
    elif rep == "explicit":
        res = verify_explicit(d)
    else:
        raise VerificationError(f"Unsupported representation: {rep!r}")

    # Optional metadata sanity checks if present
    if "ub_2026" in d:
        ub26 = _req_int(d, "ub_2026")
        if res["M"] >= ub26:
            raise VerificationError(f"M={res['M']} does not strictly beat ub_2026={ub26}")
    if "lb_2026" in d:
        lb26 = _req_int(d, "lb_2026")
        if res["M"] < lb26:
            raise VerificationError(f"M={res['M']} violates lb_2026={lb26}")
    if "ub_keri" in d and "ub_2026" in d:
        ubk = _req_int(d, "ub_keri")
        if _req_int(d, "ub_2026") > ubk:
            raise VerificationError(f"ub_2026 exceeds ub_keri={ubk}")
    if "lb_keri" in d and "lb_2026" in d:
        lbk = _req_int(d, "lb_keri")
        if _req_int(d, "lb_2026") < lbk:
            raise VerificationError(f"lb_2026 is below lb_keri={lbk}")
    return res


def verify_file(path):
    raw = Path(path).read_bytes()
    if b"\x00" in raw:
        raise VerificationError("NUL byte detected in certificate")
    d = json.loads(raw.decode("ascii"))
    return verify_dict(d)


def expand_codewords(d):
    """Expand a verified certificate into its exact sorted list of M q-ary codeword strings."""
    rep = d["representation"]
    if rep == "explicit":
        return sorted(d["codewords"])
    q, n = d["q"], d["n"]
    stype = d["subcode_type"]
    leaders = d["coset_leaders"]
    patches = d["patches"]
    if stype == "linear":
        H = [[int(ch) for ch in row] for row in d["H"]]
        H_rref, pivs = _rref_prime(H, q)
        piv_set = set(pivs)
        free_cols = [j for j in range(n) if j not in piv_set]
        G = []
        for fc in free_cols:
            g = [0] * n
            g[fc] = 1
            for i, pc in enumerate(pivs):
                g[pc] = (-H_rref[i][fc]) % q
            G.append(g)
        C0 = [[0] * n]
        for g in G:
            C0 = [[(c[j] + a * g[j]) % q for j in range(n)] for c in C0 for a in range(q)]
        words = set(patches)
        for ldr in leaders:
            lv = [int(ch) for ch in ldr]
            for z in C0:
                words.add("".join(str((lv[j] + z[j]) % q) for j in range(n)))
        return sorted(words)
    else:
        m = ALLOWED_ADDITIVE_Q[q]
        m_bits = m * n
        H = [[int(ch) for ch in row] for row in d["H"]]
        H_rref, pivs, _ = _rref_gf2_with_transform(H, m_bits)
        piv_set = set(pivs)
        free_cols = [c for c in range(m_bits) if c not in piv_set]
        G = []
        for fc in free_cols:
            g = [0] * m_bits
            g[fc] = 1
            for i, pc in enumerate(pivs):
                g[pc] = H_rref[i][fc]
            G.append(g)
        C0 = [[0] * m_bits]
        for g in G:
            C0 = C0 + [[c[b] ^ g[b] for b in range(m_bits)] for c in C0]
        words = set(patches)
        for ldr in leaders:
            lb = [(int(ldr[j]) >> t) & 1 for j in range(n) for t in range(m)]
            for z in C0:
                bits = [lb[b] ^ z[b] for b in range(m_bits)]
                w = "".join(
                    str(sum(bits[m * j + t] << t for t in range(m))) for j in range(n)
                )
                words.add(w)
        return sorted(words)


def _expect_fail(name, cert):
    try:
        verify_dict(cert)
    except VerificationError:
        return True
    raise AssertionError(f"Negative self-test FAILED to reject: {name}")


def run_selftest(codes_root):
    """Run comprehensive positive and negative self-tests across all 5 alphabets."""
    t0 = time.monotonic()
    root = Path(codes_root)
    pos_count = 0
    neg_count = 0

    # Pick one fast representative real certificate per alphabet (including patched codes)
    reps = {
        2: root / "k2" / "K2_18_4_M176.json",
        4: root / "k4" / "K4_10_5_M52.json",
        5: root / "k5" / "K5_9_4_M248.json",
        7: root / "k7" / "K7_8_4_M285.json",
        8: root / "k8" / "K8_8_3_M4094.json",
    }
    loaded = {}
    for q, p in reps.items():
        if not p.exists():
            raise FileNotFoundError(f"Self-test fixture missing: {p}")
        cert = json.loads(p.read_text(encoding="ascii"))
        verify_dict(cert)
        loaded[q] = cert
        pos_count += 1

    # Also test explicit representation (positive): binary Hamming [7, 4] R=1 (normal) & q=4 [2, 1] R=1
    ham7 = {
        "schema_version": 1,
        "representation": "explicit",
        "q": 2,
        "n": 7,
        "R": 1,
        "M": 16,
        "normal": True,
        "norm_coord": 0,
        "norm_value": 3,
        "codewords": [
            "0000000", "1101000", "0110100", "1011100",
            "1110010", "0011010", "1000110", "0101110",
            "1010001", "0111001", "1100101", "0001101",
            "0100011", "1001011", "0010111", "1111111",
        ],
    }
    verify_dict(ham7)
    pos_count += 1

    q4_exp = {
        "schema_version": 1,
        "representation": "explicit",
        "q": 4,
        "n": 2,
        "R": 1,
        "M": 4,
        "codewords": ["00", "11", "22", "33"],
    }
    verify_dict(q4_exp)
    pos_count += 1

    # Negative tests across all 5 alphabets
    for q, base in loaded.items():
        # 1. Rank-deficient H (copy row 0 onto row 1)
        c = copy.deepcopy(base)
        c["H"][1] = c["H"][0]
        _expect_fail(f"q={q}:rank_deficient_H", c)
        neg_count += 1

        # 2. Dropped coset leader (with M adjusted to match)
        c = copy.deepcopy(base)
        c["coset_leaders"].pop()
        c["num_cosets"] -= 1
        step_sz = (q ** c["subcode_dim"]) if c["subcode_type"] == "linear" else (1 << c["subcode_dim"])
        c["M"] -= step_sz
        _expect_fail(f"q={q}:dropped_coset_leader", c)
        neg_count += 1

        # 3. Duplicate coset leader
        c = copy.deepcopy(base)
        c["coset_leaders"][-1] = c["coset_leaders"][0]
        _expect_fail(f"q={q}:duplicate_coset_leader", c)
        neg_count += 1

        # 4. Wrong M (off by +1)
        c = copy.deepcopy(base)
        c["M"] += 1
        _expect_fail(f"q={q}:wrong_M", c)
        neg_count += 1

        # 5. Invalid symbol in coset_leaders
        c = copy.deepcopy(base)
        bad_sym = chr(ord("0") + q)
        c["coset_leaders"][0] = bad_sym + c["coset_leaders"][0][1:]
        _expect_fail(f"q={q}:invalid_leader_symbol", c)
        neg_count += 1

        # 6. Invalid symbol in H
        c = copy.deepcopy(base)
        bad_h = "2" if c["subcode_type"] == "additive_f2" else chr(ord("0") + q)
        c["H"][0] = bad_h + c["H"][0][1:]
        _expect_fail(f"q={q}:invalid_H_symbol", c)
        neg_count += 1

        # 7. Tight covering radius: claiming R - 1 fails
        c = copy.deepcopy(base)
        c["R"] -= 1
        _expect_fail(f"q={q}:tight_radius_R_minus_1", c)
        neg_count += 1

    # 8. Patched-code negative tests (q=5, 7, 8): dropped patch word & patch word inside coset
    for q in (5, 7, 8):
        base = loaded[q]
        c = copy.deepcopy(base)
        c["patches"].pop()
        c["num_patches"] -= 1
        c["M"] -= 1
        _expect_fail(f"q={q}:dropped_patch_word", c)
        neg_count += 1

        c = copy.deepcopy(base)
        c["patches"][0] = c["coset_leaders"][0]
        _expect_fail(f"q={q}:patch_inside_coset", c)
        neg_count += 1

    # 9. Binary normality negative tests
    b2 = loaded[2]
    c = copy.deepcopy(b2)
    c["norm_value"] -= 1
    _expect_fail("q=2:wrong_norm_value", c)
    neg_count += 1

    c = copy.deepcopy(b2)
    c["norm_coord"] = c["n"]
    _expect_fail("q=2:norm_coord_oob", c)
    neg_count += 1

    # Binary explicit code with empty partition on coordinate 0 is rejected.
    c_empty_part = {
        "schema_version": 1,
        "representation": "explicit",
        "q": 2, "n": 3, "R": 2, "M": 2,
        "normal": True, "norm_coord": 0, "norm_value": 3,
        "codewords": ["000", "001"],
    }
    _expect_fail("q=2:empty_norm_partition", c_empty_part)
    neg_count += 1

    # Binary explicit code with both partitions nonempty but N(0) = 5 > 2*1 + 1 = 3.
    c_non_normal = {
        "schema_version": 1,
        "representation": "explicit",
        "q": 2, "n": 5, "R": 1, "M": 17,
        "normal": True, "norm_coord": 0, "norm_value": 3,
        "codewords": ["0" + format(x, "04b") for x in range(16)] + ["10000"],
    }
    _expect_fail("q=2:non_normal_norm_exceeds_2R_plus_1", c_non_normal)
    neg_count += 1

    # Rank-drop on norm_coord in coset_union: H = I_2 on n=2, deleting col 0 drops rank!
    c_rank_drop = {
        "schema_version": 1,
        "representation": "coset_union",
        "q": 2, "n": 2, "R": 1, "M": 2,
        "subcode_type": "linear", "subcode_dim": 0, "redundancy": 2,
        "num_cosets": 2, "num_patches": 0,
        "normal": True, "norm_coord": 0, "norm_value": 3,
        "H": ["10", "01"],
        "coset_leaders": ["00", "11"],
        "patches": [],
    }
    _expect_fail("q=2:norm_coord_rank_drop", c_rank_drop)
    neg_count += 1

    # Explicit negative tests: dropped word, duplicate word, invalid symbol, bool type confusion
    c = copy.deepcopy(ham7)
    c["codewords"].pop()
    c["M"] -= 1
    _expect_fail("explicit:dropped_word_ham7", c)
    neg_count += 1

    c = copy.deepcopy(ham7)
    c["codewords"][-1] = c["codewords"][0]
    _expect_fail("explicit:duplicate_word_ham7", c)
    neg_count += 1

    c = copy.deepcopy(q4_exp)
    c["codewords"].pop()
    c["M"] -= 1
    _expect_fail("explicit:dropped_word_q4", c)
    neg_count += 1

    c = copy.deepcopy(q4_exp)
    c["M"] = True
    _expect_fail("type:bool_as_int_M", c)
    neg_count += 1

    # Non-binary normality claim rejected
    c = copy.deepcopy(loaded[5])
    c["normal"] = True
    _expect_fail("q=5:non_binary_normal_claim", c)
    neg_count += 1

    c = copy.deepcopy(loaded[8])
    c["normal"] = True
    _expect_fail("q=8:non_binary_normal_claim", c)
    neg_count += 1

    # Bound sanity check: M >= ub_2026 rejected
    c = copy.deepcopy(loaded[4])
    c["ub_2026"] = c["M"]
    _expect_fail("q=4:M_not_below_ub_2026", c)
    neg_count += 1

    dt = time.monotonic() - t0
    print(f"SELFTEST PASS: {pos_count} positive + {neg_count} negative checks passed in {dt:.2f}s")


def collect_json_files(targets):
    files = []
    for t in targets:
        p = Path(t)
        if p.is_dir():
            files.extend(sorted(p.rglob("*.json")))
        elif p.is_file():
            files.append(p)
        else:
            raise FileNotFoundError(f"Path not found: {t}")
    return files


def main():
    parser = argparse.ArgumentParser(
        description="Zero-dependency exact verifier for covering-code certificates."
    )
    parser.add_argument(
        "targets",
        nargs="*",
        help="Certificate JSON files or directories to verify.",
    )
    parser.add_argument(
        "--selftest",
        action="store_true",
        help="Run built-in positive and negative self-tests.",
    )
    parser.add_argument(
        "--export-codewords",
        metavar="CERT_JSON",
        help="Verify a single certificate and print all M codewords (sorted, one per line).",
    )
    args = parser.parse_args()

    if args.export_codewords:
        p = Path(args.export_codewords)
        d = json.loads(p.read_text(encoding="ascii"))
        verify_dict(d)
        words = expand_codewords(d)
        if len(words) != d["M"]:
            raise VerificationError(f"Expanded count {len(words)} != M={d['M']}")
        for w in words:
            print(w)
        return

    if args.selftest:
        codes_root = args.targets[0] if args.targets else "codes"
        run_selftest(codes_root)
        return

    if not args.targets:
        parser.print_help()
        sys.exit(2)

    files = collect_json_files(args.targets)
    if not files:
        print("No JSON certificate files found.", file=sys.stderr)
        sys.exit(1)

    t_all = time.monotonic()
    passed = 0
    failed = 0
    for f in files:
        t0 = time.monotonic()
        try:
            res = verify_file(f)
            dt = time.monotonic() - t0
            norm_s = f" | {res['norm']}" if res["norm"] else ""
            print(
                f"[PASS] {str(f):36s} | K_{res['q']}({res['n']:2d},{res['R']:2d}) <= {res['M']:<4d} "
                f"| {res['mode']}{norm_s} | {dt:.2f}s",
                flush=True,
            )
            passed += 1
        except Exception as exc:
            dt = time.monotonic() - t0
            print(f"[FAIL] {str(f)}: {exc} ({dt:.2f}s)", file=sys.stderr, flush=True)
            failed += 1

    total_dt = time.monotonic() - t_all
    print(f"SUMMARY: {passed}/{len(files)} PASS, {failed} FAIL in {total_dt:.2f}s")
    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()
