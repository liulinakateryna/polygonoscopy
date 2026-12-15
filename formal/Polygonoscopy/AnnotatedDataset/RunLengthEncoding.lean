import Polygonoscopy.AnnotatedDataset.Localization
import Mathlib.Logic.Equiv.Fin.Basic
import Mathlib.Algebra.BigOperators.Group.List.Basic

/-!
# Run-length encoding of a mask

The uncompressed RLE of COCO lists the pixels of a mask column by column, from the top of a
column to its bottom, and stores the lengths of the runs of equal values. The first run holds
the value `false` and can be empty, and the runs alternate between `false` and `true`.
The lengths add up to `W · H`. Every region of the raster has such an encoding.
-/

namespace Polygonoscopy.AnnotatedDataset

/-- The column-major order of the pixels: the pixel in the row `i` and the column `j` gets the
index `i + H · j`. -/
def columnMajor (W H : ℕ) : Raster W H ≃ Fin (W * H) :=
  (Equiv.prodComm (Fin H) (Fin W)).trans finProdFinEquiv

/-- The values of the pixels that the run lengths `counts` encode, when the first run holds `b`. -/
def decodeRuns : List ℕ → Bool → List Bool
  | [], _ => []
  | n :: counts, b => List.replicate n b ++ decodeRuns counts (!b)

/-- The run-length scheme: the parameter of a mask is a list of run lengths that add up to
`W · H`, and the region is the set of the pixels with the value `true`. -/
def runLengthScheme : LocalizationScheme.{0} Unit where
  Param _ W H := {counts : List ℕ // counts.sum = W * H}
  decode _ W H counts := {p | (decodeRuns counts.1 false).getD (columnMajor W H p) false = true}

/-- Run lengths that encode a list of values pixel by pixel: `[0, 1]` for `true` and `[1, 0]`
for `false`. Each pair keeps the alternation of the runs. -/
def runsOfValues (values : List Bool) : List ℕ :=
  values.flatMap fun b => if b then [0, 1] else [1, 0]

private theorem decodeRuns_runsOfValues (values : List Bool) :
    decodeRuns (runsOfValues values) false = values := by
  induction values with
  | nil => rfl
  | cons b values ih =>
    cases b <;> simpa [runsOfValues, decodeRuns] using ih

private theorem sum_runsOfValues (values : List Bool) :
    (runsOfValues values).sum = values.length := by
  induction values with
  | nil => rfl
  | cons b values ih =>
    cases b <;> simp [runsOfValues] at ih ⊢ <;> omega

/-- The run-length scheme represents every region of the raster. -/
theorem runLengthScheme_isComplete : runLengthScheme.IsComplete () := by
  classical
  intro W H region
  let values := List.ofFn fun k : Fin (W * H) => decide ((columnMajor W H).symm k ∈ region)
  have hsum : (runsOfValues values).sum = W * H := by
    rw [sum_runsOfValues, List.length_ofFn]
  refine ⟨⟨runsOfValues values, hsum⟩, ?_⟩
  ext p
  simp [runLengthScheme, decodeRuns_runsOfValues, values, List.getD_eq_getElem?_getD]

end Polygonoscopy.AnnotatedDataset
