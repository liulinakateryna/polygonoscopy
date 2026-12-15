import Polygonoscopy.AnnotatedDataset.Validation
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.Order.Field.Rat

/-!
# Representation and balance of the classes

Two rules of the dataset level count the objects of each class. Sufficient representation asks
for at least `n_min` objects of each class. Class balance bounds the ratio of the counts of two
classes by `β`. A subset of a dataset can lose the sufficient representation, so the theorem
`valid_of_subset` needs its hypothesis.
-/

universe u

namespace Polygonoscopy.AnnotatedDataset

variable {Kind : Type*} {S : LocalizationScheme.{u} Kind}
variable {ImageId Colour ObjectId Label Metadata : Type*} [DecidableEq Label]

/-- The number of the objects of the class `c` in a dataset. -/
def objectCount (D : Dataset S ImageId Colour ObjectId Label Metadata) (c : Label) : ℕ :=
  ∑ x ∈ D.images, (x.objects.filter fun o => o.1.label = c).card

/-- Sufficient representation: each class has at least `n_min` objects. -/
def sufficientRepresentation (nMin : ℕ) : Set (Dataset S ImageId Colour ObjectId Label Metadata) :=
  {D | ∀ c, nMin ≤ objectCount D c}

/-- Class balance: the count of each class is at most `β` times the count of each other class. -/
def classBalance (β : ℚ) : Set (Dataset S ImageId Colour ObjectId Label Metadata) :=
  {D | ∀ c c', (objectCount D c : ℚ) ≤ β * objectCount D c'}

/-- The count of a class does not decrease when images are added. -/
theorem objectCount_mono {D D' : Dataset S ImageId Colour ObjectId Label Metadata}
    (h : D.images ⊆ D'.images) (c : Label) : objectCount D c ≤ objectCount D' c :=
  Finset.sum_le_sum_of_subset h

/-- Sufficient representation holds for every dataset that contains the images of a dataset
with sufficient representation. -/
theorem sufficientRepresentation_of_superset {nMin : ℕ}
    {D D' : Dataset S ImageId Colour ObjectId Label Metadata} (h : D.images ⊆ D'.images)
    (hD : D ∈ sufficientRepresentation nMin) : D' ∈ sufficientRepresentation nMin :=
  fun c => (hD c).trans (objectCount_mono h c)

/-- For `n_min > 0` sufficient representation is not inherited by subsets as soon as one dataset
has it: its subset with no images has no objects. -/
theorem not_isInherited_sufficientRepresentation [Nonempty Label] {nMin : ℕ} (hn : 0 < nMin)
    (hex : (sufficientRepresentation (S := S) (ImageId := ImageId) (Colour := Colour)
      (ObjectId := ObjectId) (Label := Label) (Metadata := Metadata) nMin).Nonempty) :
    ¬ IsInheritedBySubsets (sufficientRepresentation (S := S) (ImageId := ImageId)
      (Colour := Colour) (ObjectId := ObjectId) (Label := Label) (Metadata := Metadata) nMin) := by
  intro hinh
  obtain ⟨D', hD'⟩ := hex
  have hempty := hinh ⟨∅⟩ D' (Finset.empty_subset _) hD' (Classical.arbitrary Label)
  simp [objectCount] at hempty
  omega

end Polygonoscopy.AnnotatedDataset
