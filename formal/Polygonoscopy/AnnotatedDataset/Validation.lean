import Polygonoscopy.AnnotatedDataset.Dataset
import Mathlib.Data.Set.Function

/-!
# Entity integrity and validation

Objects and images have unique identifiers: objects in the whole dataset, as in COCO, and so in
each image. A dataset passes a validation at three levels: objects, images and the dataset. The
theorems state what a subset of a valid dataset keeps.
-/

universe u

namespace Polygonoscopy.AnnotatedDataset

variable {Kind : Type*} {S : LocalizationScheme.{u} Kind}
variable {ImageId Colour ObjectId Label Metadata : Type*}

/-- Entity integrity inside an image: no two objects of the image share an identifier. -/
def objectIdsUniqueInImage : Set (AnnotatedImage S ImageId Colour ObjectId Label Metadata) :=
  {x : AnnotatedImage S ImageId Colour ObjectId Label Metadata |
    Set.InjOn (fun o => o.1.id)
      (x.objects : Set (Annotation S ObjectId Label x.image.width x.image.height × Metadata))}

/-- Entity integrity of a dataset: no two images share an identifier. -/
def imageIdsUnique : Set (Dataset S ImageId Colour ObjectId Label Metadata) :=
  {D : Dataset S ImageId Colour ObjectId Label Metadata |
    Set.InjOn (fun x => x.image.id)
      (D.images : Set (AnnotatedImage S ImageId Colour ObjectId Label Metadata))}

/-- An object placed in its image: a pair of an annotated image and one of its objects, with its
metadata. -/
abbrev PlacedObject (S : LocalizationScheme.{u} Kind)
    (ImageId Colour ObjectId Label Metadata : Type*) : Type _ :=
  Σ x : AnnotatedImage S ImageId Colour ObjectId Label Metadata,
    Annotation S ObjectId Label x.image.width x.image.height × Metadata

/-- The objects of a dataset, each placed in its image. -/
def Dataset.objects (D : Dataset S ImageId Colour ObjectId Label Metadata) :
    Set (PlacedObject S ImageId Colour ObjectId Label Metadata) :=
  {s | s.1 ∈ D.images ∧ s.2 ∈ s.1.objects}

/-- Entity integrity of the objects of a dataset, as in COCO: no two objects of the dataset share
an identifier, also when they belong to different images. -/
def objectIdsUniqueInDataset : Set (Dataset S ImageId Colour ObjectId Label Metadata) :=
  {D | Set.InjOn (fun s => s.2.1.id) D.objects}

/-- Unique object identifiers in a dataset are unique inside each of its images. -/
theorem objectIdsUniqueInImage_of_uniqueInDataset
    {D : Dataset S ImageId Colour ObjectId Label Metadata} (hD : D ∈ objectIdsUniqueInDataset) :
    ∀ x ∈ D.images, x ∈ objectIdsUniqueInImage := by
  intro x hx o ho o' ho' h
  have hpair := hD
    (show (⟨x, o⟩ : PlacedObject S ImageId Colour ObjectId Label Metadata) ∈ D.objects from
      And.intro hx ho)
    (show (⟨x, o'⟩ : PlacedObject S ImageId Colour ObjectId Label Metadata) ∈ D.objects from
      And.intro hx ho') h
  exact eq_of_heq (Sigma.mk.inj_iff.mp hpair).2

/-- The rules of a three-level validation: a rule for each object of a raster size,
a rule for each annotated image and a rule for the dataset. -/
structure Rules (S : LocalizationScheme.{u} Kind)
    (ImageId Colour ObjectId Label Metadata : Type*) where
  /-- The rule for an annotated object of a raster `W × H`, with its metadata. -/
  object : ∀ W H, Set (Annotation S ObjectId Label W H × Metadata)
  /-- The rule for an annotated image. -/
  image : Set (AnnotatedImage S ImageId Colour ObjectId Label Metadata)
  /-- The rule for the dataset. -/
  dataset : Set (Dataset S ImageId Colour ObjectId Label Metadata)

/-- The datasets that pass the validation at all three levels. -/
def Rules.valid (R : Rules S ImageId Colour ObjectId Label Metadata) :
    Set (Dataset S ImageId Colour ObjectId Label Metadata) :=
  {D | (∀ x ∈ D.images, ∀ o ∈ x.objects, o ∈ R.object _ _) ∧
    (∀ x ∈ D.images, x ∈ R.image) ∧ D ∈ R.dataset}

/-- A dataset rule is inherited by subsets when every dataset whose images are a subset of the
images of a dataset in the rule is in the rule too. -/
def IsInheritedBySubsets (rule : Set (Dataset S ImageId Colour ObjectId Label Metadata)) :
    Prop :=
  ∀ D D', D.images ⊆ D'.images → D' ∈ rule → D ∈ rule

/-- The objects and the images of a subset of a valid dataset pass their rules. -/
theorem objects_and_images_valid_of_subset (R : Rules S ImageId Colour ObjectId Label Metadata)
    {D D' : Dataset S ImageId Colour ObjectId Label Metadata}
    (hsub : D.images ⊆ D'.images) (hD' : D' ∈ R.valid) :
    (∀ x ∈ D.images, ∀ o ∈ x.objects, o ∈ R.object _ _) ∧ (∀ x ∈ D.images, x ∈ R.image) :=
  ⟨fun x hx => hD'.1 x (hsub hx), fun x hx => hD'.2.1 x (hsub hx)⟩

/-- A subset of a valid dataset is valid when the dataset rule is inherited by subsets. -/
theorem valid_of_subset (R : Rules S ImageId Colour ObjectId Label Metadata)
    (hR : IsInheritedBySubsets R.dataset)
    {D D' : Dataset S ImageId Colour ObjectId Label Metadata}
    (hsub : D.images ⊆ D'.images) (hD' : D' ∈ R.valid) : D ∈ R.valid := by
  obtain ⟨hobjects, himages⟩ := objects_and_images_valid_of_subset R hsub hD'
  exact ⟨hobjects, himages, hR D D' hsub hD'.2.2⟩

/-- Entity integrity of a dataset is inherited by subsets. -/
theorem imageIdsUnique_isInherited :
    IsInheritedBySubsets (imageIdsUnique (S := S) (ImageId := ImageId) (Colour := Colour)
      (ObjectId := ObjectId) (Label := Label) (Metadata := Metadata)) :=
  fun _ _ hsub hD' => hD'.mono (Finset.coe_subset.mpr hsub)

/-- Entity integrity of the objects of a dataset is inherited by subsets. -/
theorem objectIdsUniqueInDataset_isInherited :
    IsInheritedBySubsets (objectIdsUniqueInDataset (S := S) (ImageId := ImageId) (Colour := Colour)
      (ObjectId := ObjectId) (Label := Label) (Metadata := Metadata)) :=
  fun _ _ hsub hD' => hD'.mono fun _ hs => And.intro (hsub hs.1) hs.2

end Polygonoscopy.AnnotatedDataset
