import Mathlib.Data.Nat.Notation
import Mathlib.Logic.Equiv.Defs

/-!
# The segment identifier of the COCO panoptic format

The COCO panoptic PNG stores the identifier of a segment as the colour of its pixels.
The identifier is a bijection between the colours and the identifiers.
-/

namespace Polygonoscopy.AnnotatedDataset

/-- The segment identifier of the COCO panoptic PNG: `r + 256 · g + 256² · b`. -/
def segmentId (r g b : Fin 256) : ℕ := r + 256 * g + 256 ^ 2 * b

/-- The identifier is a bijection from the colours `{0, …, 255}³` onto `{0, …, 256³ - 1}`. -/
def segmentIdEquiv : Fin 256 × Fin 256 × Fin 256 ≃ Fin (256 ^ 3) where
  toFun c := ⟨segmentId c.1 c.2.1 c.2.2, by
    have := c.1.isLt; have := c.2.1.isLt; have := c.2.2.isLt
    simp only [segmentId]; omega⟩
  invFun n := (⟨n % 256, by omega⟩, ⟨n / 256 % 256, by omega⟩, ⟨n / 256 ^ 2, by
    have := n.isLt; simp only [Nat.reducePow] at this ⊢; omega⟩)
  left_inv c := by
    obtain ⟨r, g, b⟩ := c
    have := r.isLt; have := g.isLt; have := b.isLt
    simp only [segmentId, Prod.mk.injEq, Fin.ext_iff]
    omega
  right_inv n := by
    have := n.isLt
    apply Fin.ext
    simp only [segmentId]
    omega

end Polygonoscopy.AnnotatedDataset
