import Polygonoscopy.AnnotatedDataset

/-!
# Polygonoscopy

The root of the Lean formalizations. Each model of a paper gets a folder under
`Polygonoscopy/` with one module per concept, and a module of the same name
that imports them. This file imports every model, so that `lake build` checks
them all.
-/
