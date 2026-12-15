import Mathlib.Data.Fintype.Card
import Mathlib.Data.Finset.Card
import Mathlib.Algebra.Order.Field.Basic
import Mathlib.Algebra.Order.Field.Rat
import Mathlib.Tactic.Positivity.Basic

/-!
# Measures of the experiment

The metadata preservation rate and the intersection over union of two regions.
-/

namespace Polygonoscopy.AnnotatedDataset

/-- The share of the fields of a schema that a set of fields covers: the metadata preservation
rate, declarative or round-trip, depending on the set. -/
noncomputable def preservationRate {Field : Type*} [Fintype Field] (fields : Finset Field) : ℚ :=
  (fields.card : ℚ) / Fintype.card Field

/-- The preservation rate grows with the set of fields. -/
theorem preservationRate_mono {Field : Type*} [Fintype Field] {A B : Finset Field}
    (h : A ⊆ B) : preservationRate A ≤ preservationRate B := by
  unfold preservationRate
  gcongr

/-- The preservation rate is at most one. -/
theorem preservationRate_le_one {Field : Type*} [Fintype Field] (A : Finset Field) :
    preservationRate A ≤ 1 := by
  unfold preservationRate
  rcases Nat.eq_zero_or_pos (Fintype.card Field) with h | h
  · simp [h]
  · rw [div_le_one (by exact_mod_cast h)]
    exact_mod_cast Finset.card_le_univ A

/-- The intersection over union of two finite regions. Two empty regions are equal, so their
intersection over union is one by convention. -/
noncomputable def iou {α : Type*} [DecidableEq α] (A B : Finset α) : ℚ :=
  if A ∪ B = ∅ then 1 else ((A ∩ B).card : ℚ) / (A ∪ B).card

/-- The intersection over union lies in `[0, 1]`. -/
theorem iou_mem_Icc {α : Type*} [DecidableEq α] (A B : Finset α) : iou A B ∈ Set.Icc (0 : ℚ) 1 := by
  unfold iou
  split_ifs with h
  · simp
  · have hpos : (0 : ℚ) < (A ∪ B).card := by
      exact_mod_cast (Finset.nonempty_iff_ne_empty.mpr h).card_pos
    refine ⟨by positivity, ?_⟩
    rw [div_le_one hpos]
    exact_mod_cast Finset.card_le_card (Finset.inter_subset_left.trans Finset.subset_union_left)

/-- Two finite regions have intersection over union one exactly when they are equal. So an
intersection over union of one means that the round trip restored the region. -/
theorem iou_eq_one_iff {α : Type*} [DecidableEq α] {A B : Finset α} : iou A B = 1 ↔ A = B := by
  unfold iou
  split_ifs with hempty
  · rw [Finset.union_eq_empty] at hempty
    simp [hempty.1, hempty.2]
  have hpos : (0 : ℚ) < (A ∪ B).card := by
    exact_mod_cast (Finset.nonempty_iff_ne_empty.mpr hempty).card_pos
  rw [div_eq_one_iff_eq hpos.ne']
  constructor
  · intro hc
    have hcard : (A ∪ B).card ≤ (A ∩ B).card := by exact_mod_cast hc.ge
    have heq := Finset.eq_of_subset_of_card_le
      (Finset.inter_subset_left.trans Finset.subset_union_left) hcard
    apply Finset.Subset.antisymm
    · intro x hx
      have : x ∈ A ∩ B := heq ▸ Finset.mem_union_left B hx
      exact (Finset.mem_inter.mp this).2
    · intro x hx
      have : x ∈ A ∩ B := heq ▸ Finset.mem_union_right A hx
      exact (Finset.mem_inter.mp this).1
  · rintro rfl
    simp

open Classical in
/-- The intersection over union of two regions of a finite raster, such as the regions of the
raster `G(W, H)`. -/
noncomputable def regionIou {α : Type*} [Fintype α] (A B : Set α) : ℚ :=
  iou A.toFinset B.toFinset

/-- Two regions of a finite raster have intersection over union one exactly when they are
equal. -/
theorem regionIou_eq_one_iff {α : Type*} [Fintype α] {A B : Set α} :
    regionIou A B = 1 ↔ A = B := by
  classical
  unfold regionIou
  rw [iou_eq_one_iff]
  convert Set.toFinset_inj (s := A) (t := B)

end Polygonoscopy.AnnotatedDataset
