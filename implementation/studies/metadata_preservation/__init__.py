"""The metadata preservation study of the annotation review paper.

It writes the objects of the detection pipeline in each annotation format,
reads them back and measures which metadata fields survive (round-trip), what
a format loses in value (fidelity) and how many bytes it writes (storage).
docs/experiments.md describes the study.
"""
