import Mathlib.Data.Fintype.Card
import Mathlib.Data.Fintype.Sets
import Mathlib.Data.Fintype.EquivFin
import Mathlib.Algebra.Order.Field.Rat
import Mathlib.Order.WellFounded

/-!
# Pareto dominance of storage formats

A storage format has a cost, the bytes it spends on an object, and a number of fields that it
preserves. A format dominates another when it costs no more, preserves no fewer fields and is
better in one of the two. The Pareto front of a finite set of formats is the set of its formats
that no format of the set dominates. Every format of the set is on the front or is dominated by
a format of the front. A measured cost and a measured count only place the formats on this
picture: the experiment illustrates the theorems below.
-/

namespace Polygonoscopy.AnnotatedDataset

variable {Format : Type*} (cost : Format → ℚ) (fields : Format → ℕ)

/-- The format `f` dominates the format `g`. -/
def Dominates (f g : Format) : Prop :=
  cost f ≤ cost g ∧ fields g ≤ fields f ∧ (cost f < cost g ∨ fields g < fields f)

/-- The point of a format in the product order of Mathlib: the cost in reverse order, since less
is better, and the number of fields. -/
def paretoPoint (f : Format) : ℚᵒᵈ × ℕ :=
  (OrderDual.toDual (cost f), fields f)

/-- Dominance agrees with the strict product order of Mathlib. -/
theorem dominates_iff_lt {f g : Format} :
    Dominates cost fields f g ↔ paretoPoint cost fields g < paretoPoint cost fields f := by
  simp only [Dominates, paretoPoint, Prod.lt_iff, OrderDual.toDual_lt_toDual,
    OrderDual.toDual_le_toDual]
  constructor
  · rintro ⟨hc, hn, hc' | hn'⟩
    · exact Or.inl ⟨hc', hn⟩
    · exact Or.inr ⟨hc, hn'⟩
  · rintro (⟨hc, hn⟩ | ⟨hc, hn⟩)
    · exact ⟨hc.le, hn, Or.inl hc⟩
    · exact ⟨hc, hn.le, Or.inr hn⟩

/-- No format dominates itself. -/
theorem not_dominates_self (f : Format) : ¬ Dominates cost fields f f := by
  rw [dominates_iff_lt]
  exact lt_irrefl _

/-- Dominance is transitive. -/
theorem Dominates.trans {f g h : Format} (hfg : Dominates cost fields f g)
    (hgh : Dominates cost fields g h) : Dominates cost fields f h := by
  rw [dominates_iff_lt] at *
  exact hgh.trans hfg

/-- Of two formats that preserve the same fields, the cheaper one dominates. -/
theorem dominates_of_cost_lt {f g : Format} (hfields : fields f = fields g)
    (hcost : cost f < cost g) : Dominates cost fields f g :=
  ⟨hcost.le, hfields.ge, Or.inl hcost⟩

/-- The Pareto front of a finite set of formats: its formats that no format of the set
dominates. -/
def paretoFront (s : Finset Format) : Set Format :=
  {f | f ∈ s ∧ ∀ g ∈ s, ¬ Dominates cost fields g f}

/-- Every format of a finite set is on the Pareto front of the set, or a format of the front
dominates it. -/
theorem exists_mem_paretoFront {s : Finset Format} {f : Format} (hf : f ∈ s) :
    ∃ m ∈ paretoFront cost fields s, m = f ∨ Dominates cost fields m f := by
  let r : s → s → Prop := fun a b => Dominates cost fields a b
  haveI : IsTrans s r := ⟨fun _ _ _ hab hbc => hab.trans cost fields hbc⟩
  haveI : Std.Irrefl r := ⟨fun a => not_dominates_self cost fields a⟩
  obtain ⟨m, hm, hmin⟩ := (Finite.wellFounded_of_trans_of_irrefl r).has_min
    {a | (a : Format) = f ∨ Dominates cost fields a f} ⟨⟨f, hf⟩, Or.inl rfl⟩
  refine ⟨m, ⟨m.2, fun g hg hgm => hmin ⟨g, hg⟩ ?_ hgm⟩, hm⟩
  rcases hm with hm | hm
  · exact Or.inr (hm ▸ hgm)
  · exact Or.inr (hgm.trans cost fields hm)

/-- A non-empty finite set of formats has a non-empty Pareto front. -/
theorem paretoFront_nonempty {s : Finset Format} (hs : s.Nonempty) :
    (paretoFront cost fields s).Nonempty := by
  obtain ⟨f, hf⟩ := hs
  obtain ⟨m, hm, _⟩ := exists_mem_paretoFront cost fields hf
  exact ⟨m, hm⟩

end Polygonoscopy.AnnotatedDataset
