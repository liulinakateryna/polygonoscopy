# Lean map: the annotation review paper

Paper: "A review of image annotation approaches for neural network training" (Liulina, Smelyakov, Chupryna).
Modules: `formal/Polygonoscopy/AnnotatedDataset/`, one per concept, in the order of the paper.
`formal/Polygonoscopy/AnnotatedDataset.lean` imports them. Namespace `Polygonoscopy.AnnotatedDataset`.
Formula numbers refer to the revised manuscript. The manuscript is not rewritten yet: the numbers are provisional.
The geometry of the annotations (normalized coordinates, cells of pixels, restoration) belongs to another paper and is not in this model.
Each statement that the paper calls proved names a theorem below.

| Paper | Statement or definition | Module | Lean name |
|---|---|---|---|
| (1) | Segment identifier `r + 256·g + 256²·b` | `PanopticSegmentId` | `segmentId` |
| (1) | The identifier is a bijection `{0,…,255}³ → {0,…,256³−1}` | `PanopticSegmentId` | `segmentIdEquiv` |
| (2) | Raster `G(W, H)` | `Raster` | `Raster` |
| (2) | `G(W, H)` has `H·W` points | `Raster` | `card_raster` |
| (3) | Image `(id, W, H, f)` | `Raster` | `Image` |
| (4) | Kinds, parameter sets `Π_t(W, H)`, decodings `μ_t(W, H)` | `Localization` | `LocalizationScheme` |
| (5) | A scheme represents every region | `Localization` | `LocalizationScheme.IsComplete` |
| (6) | Bitmap scheme | `Localization` | `bitmapScheme` |
| (6) | The bitmap scheme represents every region | `Localization` | `bitmapScheme_isComplete` |
| (7) | Column-major order `i + H·j` of the pixels | `RunLengthEncoding` | `columnMajor` |
| (7) | Uncompressed RLE of COCO: runs alternate from `false`, lengths add up to `W·H` | `RunLengthEncoding` | `decodeRuns`, `runLengthScheme` |
| (7) | The RLE scheme represents every region | `RunLengthEncoding` | `runLengthScheme_isComplete` |
| (8) | Annotated object `(e, c, t, π)` and its region | `Dataset` | `Annotation`, `Annotation.region` |
| (9) | Annotated image and dataset | `Dataset` | `AnnotatedImage`, `Dataset` |
| (10) | Metadata record `∏_{k∈K} V_k` | `Dataset` | `MetadataRecord` |
| (11) | Entity integrity of objects: in an image, and in the dataset as in COCO | `Validation` | `objectIdsUniqueInImage`, `objectIdsUniqueInDataset` |
| (11) | Entity integrity of images | `Validation` | `imageIdsUnique` |
| (11) | Unique object identifiers in a dataset are unique in each of its images | `Validation` | `objectIdsUniqueInImage_of_uniqueInDataset` |
| (12) | Three-level validation | `Validation` | `Rules`, `Rules.valid` |
| (12) | The objects and images of a subset of a valid dataset pass their rules | `Validation` | `objects_and_images_valid_of_subset` |
| (12) | A subset of a valid dataset is valid when the dataset rule is inherited by subsets | `Validation` | `valid_of_subset` |
| (12) | Entity integrity of images and of objects holds for subsets | `Validation` | `imageIdsUnique_isInherited`, `objectIdsUniqueInDataset_isInherited` |
| (13) | Object count of a class, sufficient representation `n_min`, class balance `β` | `ClassRepresentation` | `objectCount`, `sufficientRepresentation`, `classBalance` |
| (13) | Sufficient representation holds for every superset | `ClassRepresentation` | `objectCount_mono`, `sufficientRepresentation_of_superset` |
| (13) | For `n_min > 0` sufficient representation is not inherited by subsets | `ClassRepresentation` | `not_isInherited_sufficientRepresentation` |
| (14) | Acyclic class hierarchy | `ClassHierarchy` | `IsAcyclic` |
| (14) | For finite classes: acyclic ⇔ well-founded | `ClassHierarchy` | `isAcyclic_iff_wellFounded` |
| (15) | Metadata preservation rate | `Measures` | `preservationRate` |
| (15) | The rate grows with the set of fields and is at most one | `Measures` | `preservationRate_mono`, `preservationRate_le_one` |
| (16) | Intersection over union, one for two empty regions | `Measures` | `iou`, `regionIou` |
| (16) | `IoU ∈ [0, 1]` | `Measures` | `iou_mem_Icc` |
| (16) | `IoU(A, B) = 1 ⇔ A = B` | `Measures` | `iou_eq_one_iff`, `regionIou_eq_one_iff` |
| (17) | Pareto dominance of storage formats by cost and preserved fields | `Pareto` | `Dominates` |
| (17) | Dominance agrees with the strict product order of Mathlib | `Pareto` | `dominates_iff_lt` |
| (17) | Dominance is irreflexive and transitive | `Pareto` | `not_dominates_self`, `Dominates.trans` |
| (17) | Of two formats with the same fields, the cheaper one dominates | `Pareto` | `dominates_of_cost_lt` |
| (17) | Pareto front of a finite set of formats | `Pareto` | `paretoFront` |
| (17) | Each format is on the front or dominated by a format of the front | `Pareto` | `exists_mem_paretoFront` |
| (17) | A non-empty set of formats has a non-empty front | `Pareto` | `paretoFront_nonempty` |

## Not formalized

| Paper | Statement | Why |
|---|---|---|
| (17) | The measured costs and fields place YOLO and COCO on the front, Pascal VOC and Cityscapes off it | It depends on measured numbers. Code evaluates `Dominates` on a run record once the experiment moves to `runs/`. The figure illustrates the theorems of (21). |
| (13) | Class balance is not inherited by subsets | A counterexample needs a dataset with objects of two classes. Not stated yet. |
| — | Taxonomic completeness | The paper does not define it. |
| — | Pearson and Spearman correlations | Statistics of the data, not of the model. |
| — | The reference to Codd for "entity integrity" | A question of the literature. |

## Open questions

| Paper | Question |
|---|---|
| (16) | The code of the experiment must use the same convention for two empty masks: IoU one. Check it when the experiment moves. |
| (7) | `runLengthScheme_isComplete` uses an encoding with empty runs. The encoder of COCO writes maximal runs. Its round trip is not stated. |
