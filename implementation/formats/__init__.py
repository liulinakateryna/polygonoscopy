"""Annotation formats: a writer and a reader for each, one module per format.

A writer receives the objects as the detection pipeline recorded them. A reader
returns one record for each object, in the same order, with the fields that
the format kept; an object that it lost gives an empty record.
"""
