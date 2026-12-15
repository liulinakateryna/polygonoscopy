import Mathlib.Data.Fintype.Card
import Mathlib.Order.WellFounded

/-!
# Class hierarchy

A hierarchy of classes is acyclic when no class is its own ancestor. For a finite set of
classes, this is the well-foundedness of the relation "is a direct subclass of".
-/

namespace Polygonoscopy.AnnotatedDataset

variable {Label : Type*}

/-- A class hierarchy is acyclic when no class is its own ancestor. Here `parent c c'` states
that `c` is a direct subclass of `c'`. -/
def IsAcyclic (parent : Label → Label → Prop) : Prop :=
  ∀ c, ¬ Relation.TransGen parent c c

/-- For a finite set of classes, a hierarchy is acyclic exactly when the relation "is a direct
subclass of" is well-founded. -/
theorem isAcyclic_iff_wellFounded [Finite Label] (parent : Label → Label → Prop) :
    IsAcyclic parent ↔ WellFounded parent := by
  constructor
  · intro h
    haveI : IsTrans Label (Relation.TransGen parent) := ⟨fun _ _ _ => Relation.TransGen.trans⟩
    haveI : Std.Irrefl (Relation.TransGen parent) := ⟨h⟩
    exact Subrelation.wf (fun hr => Relation.TransGen.single hr)
      (Finite.wellFounded_of_trans_of_irrefl (Relation.TransGen parent))
  · intro hwf c hc
    exact hwf.transGen.irrefl.irrefl c hc

end Polygonoscopy.AnnotatedDataset
