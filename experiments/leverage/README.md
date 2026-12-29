# Experiment 10 · What does a better representation buy?

A six-site graph has 15 possible links. An ordered pair has 30 bits. The original enumeration would allocate 1 GiB for visited flags alone. A straightforward packed bitmap needs 128 MiB. The symmetry census uses a 624 KiB bitmap and about 2.03 MiB of typed arrays in total, including the bitmap. It fits a 4 MiB working-array budget that excludes both direct versions. This budget is illustrative and chosen after measurement. It excludes the JS runtime, ordinary arrays, result objects and code.

## How to count the labelled states

Write a state as (a,b). Relabelling the same six sites in both graphs commutes with the step because common-neighbor counts and XOR are invariant under consistent renaming. The step is reversible. It therefore permutes both the labelled states and their equivalence classes.

1. For each a, find the least numeric mask in its orbit and list every permutation taking a there. Only 156 distinct first frames remain. The second frame still has 32,768 possible masks. Never rename the two frames independently.
2. Walk a literal labelled cycle. For each new pair class, mark every distinct second mask that occurs with the canonical first frame. Each such cell accounts for exactly the orbit size of the first frame in labelled states. For any other first frame in the orbit, a fixed relabelling gives a bijection of second masks. Duplicate marks contribute zero.
3. At the first repeated class, stop adding mass but keep stepping to the literal starting pair. Let its period be p. Every state counted in this walk is a relabelling of a point on that cycle and thus has the same period. Add mass/p to the histogram. This preserves periods even when a shape returns earlier.
4. Traversing cells in numeric order picks the same first longest witness as direct enumeration. Check divisibility and total mass.

This is conventional symmetry reduction applied to a specific representation. It depends on equivariance. A distinguished site or label-dependent force needs a restricted symmetry group or a different method.

## Recorded checks

All 20 original rows through five sites matched exactly. All six-site longest witnesses replayed through the original engine. Two six-site histograms, state counts, longest periods and witnesses were independently traversed using direct.js, which shares the force function. The other three have no recorded full direct comparison.

| Law | Longest labelled period | Witness shape period | Labelled steps executed | Orbit ms | Packed ms |
|---|---:|---:|---:|---:|---:|
| odd | 8,892 | 2,964 | 2,648,764 | 985 | — |
| one | 2,328 | 388 | 2,842,937 | 548 | 46,604 |
| any | 14,304 | 2,384 | 4,053,867 | 673 | — |
| even | 21,600 | 7,200 | 2,956,260 | 662 | — |
| idle | 2 | 2 | 1,605,420 | 765 | 21,328 |

Single process measurements per method and law, with concurrent workloads on the host. Timers include force tables and index construction but exclude process startup and JSON serialization. Step counts exclude index construction and marking. For one, peak process RSS was 50,224 vs 177,604 KiB. See [results.json](results.json) for exact values. No universal speed claim follows. A specialized formula solves idle immediately.

## Reproduce from repository root

    node cli.js census 6 one
    node experiments/leverage/check.js
    node experiments/leverage/check.js --sample
    node experiments/leverage/check.js --full

The default checks all small rows and six-site witnesses. Sample adds two packed traversals. Full runs the packed traversal for all five laws. Output is JSON on stdout and timings on stderr. The original direct census API keeps its five-site limit.
