"""Pascal VOC: one XML file for each image.

The writer keeps class_label (`<name>`) and bbox_coordinates (`<bndbox>`, each
coordinate rounded to an integer pixel). The reader pairs the object element k
of an image with the object k of that image.
"""

from collections.abc import Sequence
from pathlib import Path
from typing import Any

from lxml import etree

from implementation.formats.detections import (
    Detections,
    Record,
    Row,
    group_by_image,
    positions_by_image,
)


def write(detections: Detections, folder: Path) -> None:
    """Write the objects of each image to folder/<image stem>.xml."""
    folder.mkdir(parents=True, exist_ok=True)
    for image_file, rows in group_by_image(detections.rows).items():
        document = _document(image_file, detections.image_sizes[image_file], rows)
        (folder / f"{Path(image_file).stem}.xml").write_bytes(document)


def _document(image_file: str, image_size: tuple[int, int], rows: Sequence[Row]) -> bytes:
    root = etree.Element("annotation")
    etree.SubElement(root, "folder").text = "val2017"
    etree.SubElement(root, "filename").text = image_file
    size = etree.SubElement(root, "size")
    etree.SubElement(size, "width").text = str(image_size[0])
    etree.SubElement(size, "height").text = str(image_size[1])
    etree.SubElement(size, "depth").text = "3"
    etree.SubElement(root, "segmented").text = "0"
    for row in rows:
        _add_object(root, row)
    document: bytes = etree.tostring(
        root, pretty_print=True, xml_declaration=False, encoding="utf-8"
    )
    return document


def _add_object(root: Any, row: Row) -> None:
    element = etree.SubElement(root, "object")
    etree.SubElement(element, "name").text = row["class_label"]
    etree.SubElement(element, "pose").text = "Unspecified"
    etree.SubElement(element, "truncated").text = "0"
    etree.SubElement(element, "difficult").text = "0"
    x, y, width, height = row["bbox_coordinates"]
    box = etree.SubElement(element, "bndbox")
    etree.SubElement(box, "xmin").text = f"{round(x)}"
    etree.SubElement(box, "ymin").text = f"{round(y)}"
    etree.SubElement(box, "xmax").text = f"{round(x + width)}"
    etree.SubElement(box, "ymax").text = f"{round(y + height)}"


def read(folder: Path, detections: Detections) -> list[Record]:
    """Read the XML files back: one record for each object."""
    records: list[Record] = [{} for _ in detections.rows]
    for image_file, positions in positions_by_image(detections.rows).items():
        path = folder / f"{Path(image_file).stem}.xml"
        if not path.exists():
            continue
        elements = etree.parse(str(path)).findall("object")
        for position, element in zip(positions, elements, strict=False):
            records[position] = _record(element)
    return records


def _record(element: Any) -> Record:
    record: Record = {"class_label": (element.findtext("name") or "").strip()}
    box = element.find("bndbox")
    if box is not None:
        x_min, y_min = float(box.findtext("xmin")), float(box.findtext("ymin"))
        x_max, y_max = float(box.findtext("xmax")), float(box.findtext("ymax"))
        record["bbox_coordinates"] = [x_min, y_min, x_max - x_min, y_max - y_min]
    return record
