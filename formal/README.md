# formal/

Lean 4 formalizations of the models that the papers state. A folder per model under `Polygonoscopy/`, a module per concept.
Lean and Mathlib are pinned: `lean-toolchain`, `lakefile.toml` and `lake-manifest.json`. The image pins the Lean release by sha256.
`make lean-image` builds the image with Mathlib and its compiled cache. `make lean-update` re-resolves the manifest.
`make lean` builds this folder without network. Any warning, a `sorry` included, and any finding of the Mathlib linters fail it.
Each paper keeps a map from its statements to the names of their theorems.
`Polygonoscopy/AnnotatedDataset/` holds the model of the annotation review paper.
