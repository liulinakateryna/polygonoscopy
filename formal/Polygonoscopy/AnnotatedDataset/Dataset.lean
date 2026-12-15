import Polygonoscopy.AnnotatedDataset.Localization

/-!
# Annotated objects, images and datasets

An annotated object localizes a region of its image. An annotated image holds its objects
with their metadata, and a dataset is a finite set of annotated images.
-/

universe u

namespace Polygonoscopy.AnnotatedDataset

variable {Kind : Type*} {S : LocalizationScheme.{u} Kind}
variable {ImageId Colour ObjectId Label Metadata : Type*}

/-- An annotated object of an image `W × H`: its identifier, its class, its kind of
localization and the parameter of that kind. -/
structure Annotation (S : LocalizationScheme.{u} Kind) (ObjectId Label : Type*) (W H : ℕ) where
  /-- The identifier `e` of the object. -/
  id : ObjectId
  /-- The class `c` of the object. -/
  label : Label
  /-- The kind `t` of its localization. -/
  kind : Kind
  /-- The parameter `π ∈ Π_t(W, H)` of its localization. -/
  param : S.Param kind W H

/-- The region of the raster that an annotated object localizes. -/
def Annotation.region {W H : ℕ} (a : Annotation S ObjectId Label W H) : Set (Raster W H) :=
  S.decode a.kind W H a.param

/-- A record of metadata: a value `m k ∈ V_k` for each key `k`. -/
abbrev MetadataRecord (Key : Type*) (Value : Key → Type*) : Type _ := ∀ k, Value k

/-- An annotated image: an image and a finite set of annotated objects with metadata. -/
structure AnnotatedImage (S : LocalizationScheme.{u} Kind)
    (ImageId Colour ObjectId Label Metadata : Type*) where
  /-- The image. -/
  image : Image ImageId Colour
  /-- The annotated objects of the image, each with its metadata. -/
  objects : Finset (Annotation S ObjectId Label image.width image.height × Metadata)

/-- An annotated dataset: a finite set of annotated images. The classes are the type `Label`. -/
structure Dataset (S : LocalizationScheme.{u} Kind)
    (ImageId Colour ObjectId Label Metadata : Type*) where
  /-- The annotated images of the dataset. -/
  images : Finset (AnnotatedImage S ImageId Colour ObjectId Label Metadata)

end Polygonoscopy.AnnotatedDataset
