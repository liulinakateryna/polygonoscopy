# Lean map: the annotation review paper

Paper: "A review of image annotation approaches for neural network training" (Liulina, Smelyakov, Chupryna).
Numbers and sections are those of the manuscript of 2026-12-16 (version 10).
Modules: `formal/Polygonoscopy/AnnotatedDataset/`, one per concept. Namespace `Polygonoscopy.AnnotatedDataset`.
Each statement that the paper calls proved names a theorem below.

## Formulas

| Formula | Statement or definition | Module | Lean name |
|---|---|---|---|
| (1) | Segment identifier `R + 256·G + 256²·B` | `PanopticSegmentId` | `segmentId` |
| (1) | The identifier is a bijection `{0,…,255}³ → {0,…,256³−1}` | `PanopticSegmentId` | `segmentIdEquiv` |
| (2) | Raster `G(W, H)`: `0 ≤ i < H`, `0 ≤ j < W` | `Raster` | `Raster` |
| (2) | `G(W, H)` has `H·W` points | `Raster` | `card_raster` |
| (3) | Image `(id, W, H, f)` | `Raster` | `Image` |
| (7) | Characteristic function of a region: a set of points of the raster | `Localization` | `Set (Raster W H)` |
| (7) | The characteristic function stored as it is: the bitmap scheme | `Localization` | `bitmapScheme` |
| (8) | Kinds of localization `T`: a type parameter, open to extension | `Localization` | `LocalizationScheme` |
| (9) | Parameter space `Π_t` and decoding `μ_t` | `Localization` | `LocalizationScheme` |
| (9) | A scheme represents every region; the bitmap scheme does (not stated in the paper) | `Localization` | `LocalizationScheme.IsComplete`, `bitmapScheme_isComplete` |
| (10) | Annotated object `(e, c, B)` and its region; `B` is the kind `t` and the parameter `π` | `Dataset` | `Annotation`, `Annotation.region` |
| (11) | Annotated image and dataset; Lean keeps metadata on each object, as (12) does | `Dataset` | `AnnotatedImage`, `Dataset` |
| (12) | Metadata record `∏_{k∈K} V_k` and objects with metadata | `Dataset` | `MetadataRecord`, `AnnotatedImage.objects` |

## Statements without a formula number

| Section | Statement or definition | Module | Lean name |
|---|---|---|---|
| Annotation types | Column-major order `i + H·j` of the pixels | `RunLengthEncoding` | `columnMajor` |
| Annotation types | Uncompressed RLE of COCO: runs alternate from `false`, lengths add up to `W·H` | `RunLengthEncoding` | `decodeRuns`, `runLengthScheme` |
| Annotation types | The RLE scheme represents every region | `RunLengthEncoding` | `runLengthScheme_isComplete` |
| Formal model | Entity integrity of objects: in an image, and in the dataset as in COCO | `Validation` | `objectIdsUniqueInImage`, `objectIdsUniqueInDataset` |
| Formal model | Entity integrity of images | `Validation` | `imageIdsUnique` |
| Formal model | Unique object identifiers in a dataset are unique in each of its images | `Validation` | `objectIdsUniqueInImage_of_uniqueInDataset` |
| Formal model | Three-level validation | `Validation` | `Rules`, `Rules.valid` |
| Formal model | The objects and images of a subset of a valid dataset pass their rules | `Validation` | `objects_and_images_valid_of_subset` |
| Formal model | A subset of a valid dataset is valid when the dataset rule is inherited by subsets | `Validation` | `valid_of_subset` |
| Formal model | Entity integrity of images and of objects holds for subsets | `Validation` | `imageIdsUnique_isInherited`, `objectIdsUniqueInDataset_isInherited` |
| Formal model | Object count of a class, sufficient representation `n_min`, class balance `β` | `ClassRepresentation` | `objectCount`, `sufficientRepresentation`, `classBalance` |
| Formal model | Sufficient representation holds for every superset | `ClassRepresentation` | `objectCount_mono`, `sufficientRepresentation_of_superset` |
| Formal model | For `n_min > 0` sufficient representation is not inherited by subsets | `ClassRepresentation` | `not_isInherited_sufficientRepresentation` |
| Formal model | Acyclic class hierarchy | `ClassHierarchy` | `IsAcyclic` |
| Formal model | For finite classes: acyclic ⇔ well-founded | `ClassHierarchy` | `isAcyclic_iff_wellFounded` |
| Methods | Metadata preservation rate | `Measures` | `preservationRate` |
| Methods | The rate grows with the set of fields and is at most one | `Measures` | `preservationRate_mono`, `preservationRate_le_one` |
| Methods | Intersection over union, one for two empty regions | `Measures` | `iou`, `regionIou` |
| Methods | `IoU ∈ [0, 1]` | `Measures` | `iou_mem_Icc` |
| Methods | `IoU(A, B) = 1 ⇔ A = B` | `Measures` | `iou_eq_one_iff`, `regionIou_eq_one_iff` |
| Results | Pareto dominance of storage formats by cost and preserved fields | `Pareto` | `Dominates` |
| Results | Dominance agrees with the strict product order of Mathlib | `Pareto` | `dominates_iff_lt` |
| Results | Dominance is irreflexive and transitive | `Pareto` | `not_dominates_self`, `Dominates.trans` |
| Results | Of two formats with the same fields, the cheaper one dominates | `Pareto` | `dominates_of_cost_lt` |
| Results | Pareto front of a finite set of formats | `Pareto` | `paretoFront` |
| Results | Each format is on the front or dominated by a format of the front | `Pareto` | `exists_mem_paretoFront` |
| Results | A non-empty set of formats has a non-empty front | `Pareto` | `paretoFront_nonempty` |

## Not formalized

| Paper | Statement | Why |
|---|---|---|
| (4)–(6) | Normalized space, normalization and restoration | The geometry of the annotations belongs to another paper. The paper says that (4)–(6) is not formalized. |
| Results | YOLO and COCO are on the front, Pascal VOC and Cityscapes off it | It depends on the measured `size_cost` of the run record. No code evaluates `Dominates` on it. |
| Formal model | Class balance is not inherited by subsets | A counterexample needs a dataset with objects of two classes. Not stated yet. |
| Formal model | Taxonomic completeness | The paper does not define it. |
| Results | Pearson and Spearman correlations | Statistics of the data, not of the model. |
| Formal model | The reference to Codd for "entity integrity" | A question of the literature. |

## Open questions

| Paper | Question |
|---|---|
| Methods | `iou` gives one for two empty regions, `mask-iou@1` of the experiment gives zero. Align them before a statement depends on an empty mask. |
| Annotation types | `runLengthScheme_isComplete` uses an encoding with empty runs. The encoder of COCO writes maximal runs. Its round trip is not stated. |
