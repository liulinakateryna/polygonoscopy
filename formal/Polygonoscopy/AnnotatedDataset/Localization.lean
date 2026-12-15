import Polygonoscopy.AnnotatedDataset.Raster

/-!
# Localization schemes

Each kind of localization (box, polygon, keypoints, mask, …) has a parameter set and a
decoding of a parameter into a region of the raster. A bitmap represents every region.
-/

universe u

namespace Polygonoscopy.AnnotatedDataset

/-- A localization scheme. Each kind `t` of localization (box, polygon, keypoints, mask, …)
has a parameter set `Π_t(W, H)` and a decoding `μ_t(W, H)` that maps a parameter to the
region of the raster that it localizes. A region is a subset of the raster. -/
structure LocalizationScheme (Kind : Type*) where
  /-- The parameter set `Π_t(W, H)` of the kind `t` on a raster `W` wide and `H` high. -/
  Param : Kind → ℕ → ℕ → Type u
  /-- The decoding `μ_t(W, H)`: the region of the raster that a parameter localizes. -/
  decode : ∀ (t : Kind) (W H : ℕ), Param t W H → Set (Raster W H)

/-- A scheme represents every region of a raster when each decoding is surjective. -/
def LocalizationScheme.IsComplete {Kind : Type*} (S : LocalizationScheme.{u} Kind) (t : Kind) :
    Prop :=
  ∀ W H, Function.Surjective (S.decode t W H)

/-- The bitmap scheme: the parameter of a mask is a bitmap, a value `true` or `false` for each
pixel, and the region is the set of the pixels with `true`. -/
def bitmapScheme : LocalizationScheme.{0} Unit where
  Param _ W H := Raster W H → Bool
  decode _ _ _ bitmap := {p | bitmap p = true}

/-- The bitmap scheme represents every region: the indicator of a region decodes to it. -/
theorem bitmapScheme_isComplete : bitmapScheme.IsComplete () := by
  classical
  intro _ _ region
  refine ⟨fun p => decide (p ∈ region), ?_⟩
  ext p
  simp [bitmapScheme]

end Polygonoscopy.AnnotatedDataset
