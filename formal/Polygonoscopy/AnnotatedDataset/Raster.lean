import Mathlib.Data.Fintype.Prod

/-!
# Raster and images

The raster `G(W, H)` of an image, and the image: an identifier, a size and a colouring
of the raster.
-/

namespace Polygonoscopy.AnnotatedDataset

/-! ## Raster -/

/-- The raster `G(W, H)` of an image `W` pixels wide and `H` pixels high.
A point is a pair `(i, j)` with row `i < H` and column `j < W`. -/
abbrev Raster (W H : ℕ) : Type := Fin H × Fin W

/-- A raster `W` pixels wide and `H` pixels high has `H · W` points. -/
theorem card_raster (W H : ℕ) : Fintype.card (Raster W H) = H * W := by
  simp

/-! ## Images -/

/-- An image: its identifier, its positive width and height, and the colouring of its raster
by colours of `Colour`. -/
structure Image (ImageId Colour : Type*) where
  /-- The identifier of the image. -/
  id : ImageId
  /-- The width `W` of the image, in pixels. -/
  width : ℕ
  /-- The height `H` of the image, in pixels. -/
  height : ℕ
  /-- The width is positive. -/
  width_pos : 0 < width
  /-- The height is positive. -/
  height_pos : 0 < height
  /-- The colouring `f` of the raster: the colour of each pixel. -/
  colouring : Raster width height → Colour

end Polygonoscopy.AnnotatedDataset
