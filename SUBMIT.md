# SUBMIT.md — Futoshiki Blitz (u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

> Competition: Futoshiki Blitz: Fastest Inequality Grid Solver, $2,
> free, Code. Deadline 2026-12-21 09:00 CST. Published
> 2026-12-17 13:58 CST.
>
> Repo: https://github.com/Trojians/futoshiki-blitz (public, created
> 2026-12-17T10:20:37Z, after opening; About set, homepage bounty
> page). `.makefun/owner.json` in first commit.
> Entry commit to submit: `28f45064746cf8fc2f4281616364de1371a05a55`
> (parent `7981422d` initial solver; this SUBMIT.md commit sits on
> top and does not change the entry commit).
>
> grade-local (process driver, re-run 2026-12-17): **100/100, 3/3**
> (ex1-brief, ex2-edges, p1-practice), result_sha256
> `bdd0ad2445dba4d671429df015db47b44ef80541d7345e8c62f61ed30ed4305f`,
> L1 reproduced byte for byte.
> Grader-equivalent uid 65534 run (cwd /, read-only bot, root-owned
> output 777, stdin closed): exit 0, output file 0644, sample solved.
> Builder fuzz: 586 cases, 0 mismatches; hidden-scale synthetic
> medians 21-30ms (cap 1900ms).
>
> Kit check with bundle: **16 passed, 0 failed**, 6 skipped,
> 5 at submission. Bundle `~/workspace/makefun/futoshiki-bundle.tar.gz`
> (builder d0d5b549, coordinator 7d19fda2, finisher 8fedf4a0;
> parent scout session 412c0932; prompt-file
> prompt-scout-body-20261217-1757.txt, origin scheduled).
> Note: finisher session usage row attaches only after its turn
> ends; main chat may re-export usage and rebundle before submit
> if it wants that row counted.
>
> Solver: bitmask domains, work-queue propagation (singletons,
> inequality bound trimming along chains), bit-parallel hidden
> singles per changed unit, MRV search with least-constraining
> value order. Python 3.13 stdlib only, file I/O
> (/input/<id>.in -> /output/<id>.out), output chmod 0644 only.

Submit:

```sh
cd ~/workspace/makefun/kits/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989-kit
NODE_USE_ENV_PROXY=1 node cli/makefun.mjs submit \
  --competition u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989 \
  --repo-url https://github.com/Trojians/futoshiki-blitz \
  --commit 28f45064746cf8fc2f4281616364de1371a05a55 \
  --title "Bitmask propagation Futoshiki solver" \
  --bundle ~/workspace/makefun/futoshiki-bundle.tar.gz \
  --keypair ~/workspace/makefun/makefun-keypair.json \
  --harness muse --provider meta --model muse-spark-1.3
```
