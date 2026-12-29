# Experiment 13 · Can a build recover an untaught shortcut?

Before timing, freeze the five-site one law and a new workload. Advance batches of independent labelled worlds for 1, 8 and 64 ticks. Both input and output are ordinary pairs of 10-bit masks. Include conversion costs. This tests the force kernel used by Experiment 12, not its cycle enumeration.

Give the synthesizer ten anonymous inputs and ten output truth tables only. It may delete irrelevant inputs, search for disjoint groups compressible into a single Boolean feature and enumerate small expressions with AND, OR, XOR, AND-NOT and NOT. No adjacency, common-neighbor groups, site swaps or population counts in the search. Use each recovered expression on 64 worlds in parallel. This layout and the search primitives are supplied.

Compare optimized scalar adjacency and popcount, a 1,024-entry full force table, and a hand-written 64-lane implementation. Validate all frames and ordered pairs. Reject erroneous candidates before timing. A practical win requires beating the fastest baseline with conversions charged. A recovered circuit alone demonstrates a weaker representational result. Never infer historical novelty from discovery in this grammar.
