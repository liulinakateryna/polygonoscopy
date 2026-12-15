import Polygonoscopy.AnnotatedDataset.PanopticSegmentId
import Polygonoscopy.AnnotatedDataset.Raster
import Polygonoscopy.AnnotatedDataset.Localization
import Polygonoscopy.AnnotatedDataset.RunLengthEncoding
import Polygonoscopy.AnnotatedDataset.Dataset
import Polygonoscopy.AnnotatedDataset.Validation
import Polygonoscopy.AnnotatedDataset.ClassRepresentation
import Polygonoscopy.AnnotatedDataset.ClassHierarchy
import Polygonoscopy.AnnotatedDataset.Measures
import Polygonoscopy.AnnotatedDataset.Pareto

/-!
# The formal model of an annotated image dataset

The model of the paper "A review of image annotation approaches for neural network training"
(Liulina, Smelyakov, Chupryna). Each module under `Polygonoscopy/AnnotatedDataset/` holds one
concept of the paper, and the modules follow the order of the paper.
`docs/lean-map-annotation-review.md` maps each statement of the paper to its theorem.

The model uses the definitions of Mathlib wherever Mathlib has them: `Fin n` for the integers
`0, …, n - 1`, `Set` for a subset, `Relation.TransGen` for the transitive closure and
`WellFounded` for the absence of infinite descending chains. The geometry of the annotations,
normalized coordinates included, is not part of this model.
-/
