"""The metrics of the study, registered by id and version with their full definitions.

A change to a definition is a new version (`@2`), never an edit of `@1`.
"""

METRICS: dict[str, str] = {
    "mpr-declarative@1": (
        "For a format: the number of fields for which its specification defines a named slot "
        "with the same meaning, divided by the number of fields. The [declarative] table of "
        "the declaration lists the slots. A difference of type or range does not count."
    ),
    "mpr-roundtrip@1": (
        "For a format: the number of preserved fields divided by the number of fields. A field "
        "is preserved when the fraction of objects whose value survives a write and a read "
        "reaches per_field_threshold less 1e-9. A value survives when the reader returns it "
        "and: strings are equal; numbers differ by at most float_tolerance (math.isclose, "
        "abs_tol); each of the four box coordinates differs by at most bbox_pixel_tolerance; a "
        "COCO RLE has the same counts and size; a Cityscapes polygon has the vertices of the "
        "polygon that the writer derives from the mask, each within polygon_tolerance."
    ),
    "bbox-iou@1": (
        "The area of the intersection of two [x, y, w, h] boxes divided by the area of their "
        "union; 0 when the union is not positive."
    ),
    "bbox-l1-px@1": (
        "The mean of the absolute differences of the four [x, y, w, h] coordinates of two "
        "boxes, in pixels (numpy 2.3.3, numpy.mean)."
    ),
    "conf-abs-err@1": (
        "The absolute difference between the detection confidence written and the one read "
        "back; measured for COCO only."
    ),
    "mask-iou@1": (
        "The number of pixels in both binary masks divided by the number in either; 0 when no "
        "pixel is in either. COCO: the RLE read back, decoded with pycocotools 2.0.11 "
        "mask.decode. Cityscapes: the polygon read back, its vertices truncated to int32 and "
        "filled with OpenCV 4.13.0.92 fillPoly; not measured below three vertices."
    ),
    "fidelity-summary@1": (
        "For each format and metric with at least one value: n, mean, std (population), min, "
        "p50 (median), p95 (numpy.percentile, linear) and max, all with numpy 2.3.3."
    ),
    "bytes-per-object@1": (
        "The bytes of all files that a writer wrote for a run, divided by the number of "
        "objects, rounded to two decimals."
    ),
    "mask-area-px@1": (
        "The number of pixels of the original mask of an object: its COCO RLE decoded with "
        "pycocotools 2.0.11 mask.decode."
    ),
    "mask-log-area@1": "numpy.log10 (numpy 2.3.3) of the mask area in pixels plus 1.",
    "mask-box-area-px@1": (
        "The number of pixels of the smallest axis-aligned box around the original mask, its "
        "first and last rows and columns included (numpy.where)."
    ),
    "mask-solidity@1": "The mask area divided by the mask box area, both in pixels.",
    "area-quartile@1": (
        "The quartile of the mask area among the objects of the analysis: pandas.qcut "
        "(pandas 2.3.3) with 4 bins, labelled Q1 (smallest), Q2, Q3 and Q4 (largest)."
    ),
    "correlation@1": (
        "Between a predictor and the mask IoU, over the objects of the analysis: the Pearson r "
        "and the Spearman rho, each with its two-sided p-value, from scipy.stats.pearsonr and "
        "scipy.stats.spearmanr (scipy 1.16.2)."
    ),
}
