"""YOLO, the detection variant with five columns: one TXT file for each image.

A line is `class_id x_center y_center width height`, the box normalized by the
size of the image and written with six decimals. classes.txt gives the name of
each class_id. The writer keeps class_label and bbox_coordinates, and drops an
object whose class is not in the list. The reader pairs line k of an image with
the object k of that image.
"""

from collections.abc import Mapping, Sequence
from pathlib import Path

from implementation.formats.detections import (
    Detections,
    Record,
    Row,
    group_by_image,
    positions_by_image,
)

CLASSES_FILE = "classes.txt"
COLUMNS = 5


def write(detections: Detections, folder: Path, *, classes: Sequence[str]) -> None:
    """Write classes.txt and the objects of each image to folder/<image stem>.txt."""
    folder.mkdir(parents=True, exist_ok=True)
    classes_text = "\n".join(classes) + "\n"
    (folder / CLASSES_FILE).write_text(classes_text, encoding="utf-8", newline="\n")
    class_ids = {name: index for index, name in enumerate(classes)}
    for image_file, rows in group_by_image(detections.rows).items():
        lines = _lines(rows, class_ids, detections.image_sizes[image_file])
        _write_lines(folder / f"{Path(image_file).stem}.txt", lines)


def _write_lines(path: Path, lines: Sequence[str]) -> None:
    text = "\n".join(lines) + ("\n" if lines else "")
    path.write_text(text, encoding="utf-8", newline="\n")


def _lines(
    rows: Sequence[Row], class_ids: Mapping[str, int], image_size: tuple[int, int]
) -> list[str]:
    known = [row for row in rows if row["class_label"] in class_ids]
    return [_line(class_ids[row["class_label"]], row, image_size) for row in known]


def _line(class_id: int, row: Row, image_size: tuple[int, int]) -> str:
    image_width, image_height = image_size
    x, y, width, height = row["bbox_coordinates"]
    x_center = (x + width / 2) / image_width
    y_center = (y + height / 2) / image_height
    return (
        f"{class_id} {x_center:.6f} {y_center:.6f} "
        f"{width / image_width:.6f} {height / image_height:.6f}"
    )


def read(folder: Path, detections: Detections) -> list[Record]:
    """Read the TXT files back: one record for each object."""
    classes_path = folder / CLASSES_FILE
    classes = classes_path.read_text(encoding="utf-8").splitlines() if classes_path.exists() else []
    records: list[Record] = [{} for _ in detections.rows]
    for image_file, positions in positions_by_image(detections.rows).items():
        path = folder / f"{Path(image_file).stem}.txt"
        if not path.exists():
            continue
        lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        for position, line in zip(positions, lines, strict=False):
            records[position] = _record(line.split(), classes, detections.image_sizes[image_file])
    return records


def _record(columns: Sequence[str], classes: Sequence[str], image_size: tuple[int, int]) -> Record:
    if len(columns) < COLUMNS:
        return {}
    class_id = int(columns[0])
    x_center, y_center, width, height = map(float, columns[1:COLUMNS])
    image_width, image_height = image_size
    return {
        "class_label": classes[class_id] if 0 <= class_id < len(classes) else None,
        "bbox_coordinates": [
            (x_center - width / 2) * image_width,
            (y_center - height / 2) * image_height,
            width * image_width,
            height * image_height,
        ],
    }
