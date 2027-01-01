# Does the layout help common pairs specifically?

**Unresolved.** Placing high-use letters in central positions can shorten many different sequences at once. The roughly 14% advantage over unrestricted reassignment in the pooled readers is only about 1–2% relative to the means of two alternatives that keep similarly ranked letters in similar roles. The drawing looks considerably less exceptional among these alternatives.

## Reanalysis after seeing the original result

Recount each distinct-letter transition within ASCII words, retaining A–X only and counting the two endpoints separately. Rank letters by how often they are an endpoint. Pair ranks 1 and 2, 3 and 4 and so on. Enumerate every way of swapping any subset of those pairs on the fixed diagram. Shift the boundary one position and repeat, fixing the top and bottom ranks. Recalculate ranks separately in the primer and pooled readers. The counts include the drawing itself.

| Text | Drawing in px | Pairing | Mean in px | Layouts as short or shorter |
| --- | ---: | --- | ---: | ---: |
| Primer | 101.6351 | Starting at rank 1 | 102.8525 | 1,500 of 4,096 |
| Primer | 101.6351 | Starting at rank 2 | 101.3449 | 1,186 of 2,048 |
| Pooled readers | 102.6442 | Starting at rank 1 | 104.5613 | 1,306 of 4,096 |
| Pooled readers | 102.6442 | Starting at rank 2 | 103.6766 | 711 of 2,048 |

**Verified conditional enumeration.** Run `python lanes/touch_review/check.py` from the root after the [drawing study](../touch/plan.md). Compare with [results.json](results.json). The script checks hashes, mapped counts, and the original distance means using a separate implementation. The two partitions are sensitivity checks on the same texts, not independent observations. Adjacent frequency ranks can differ considerably, especially at the extremes. This post hoc comparison retains much of the original arrangement, so it may retain deliberate design too. It cannot identify the designer's objective.

**Historical limit.** Walker discusses grouping and warns of confusion from proximity at [lines 2181–2205](https://github.com/GITenberg/Scientific-American-Supplement-No.-531-March-6-1886_11383/blob/2870d43f79bc137fbbfffef815ff7537fbf45389/11383-8.txt#L2181-L2205). The next passage describes separate typewriter-like keys and fixed points on a stationary hand. Shorter jumps on the diagram might hinder discrimination, and the sender's key spacing is unspecified. To test intent, seek a surviving key layout, annotated draft or comparative trials. Neither speed nor reading accuracy can be inferred from these distances.
