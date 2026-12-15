# Experiments: design notes

## Metadata preservation (annotation review paper)

- Declaration: `experiments/metadata-preservation.v1.toml`.
- Code: `implementation/studies/metadata_preservation/`.
- Targets: `make metadata-preservation-check` and `make metadata-preservation`.

### What the study does

1. It reads the 397 objects that the detection pipeline of the paper wrote on 2026-04-26
   (`hait-v4/pipeline-output`), and the size of each of their 50 images (`coco/val2017`).
2. It checks each of these files against its list in `manifests/`. A mismatch stops it.
3. It writes the objects in COCO, VOC, YOLO and Cityscapes, and reads them back.
4. It writes five tables to `DERIVED/metadata-preservation.v1/results/`: `mpr_per_field`,
   `mpr_table`, `fidelity_per_object`, `fidelity_summary` and `size_cost`.
5. It reads the mask IoU of Cityscapes from `fidelity_per_object.csv`, and correlates it with
   the area and the solidity of each mask: `solidity_per_object`, `solidity_correlation` and
   `solidity_worst`.

`metrics.py` defines each metric. The study runs no model.

### Slices

- `implementation/masks/`: decoding of a COCO RLE, and conversion between a mask and a polygon.
- `implementation/formats/`: one module per format, each with a writer and a reader.
- The study: `parameters` reads the declaration, `inputs` reads and checks the files,
  `exchange` writes and reads the formats, `roundtrip` and `tables` give the preservation,
  `fidelity` and `storage` give the losses and the bytes, `solidity` gives the exploratory
  correlation, and `study` holds the two commands.

### Migration from Kate_PHD (2026-12-15)

1. The sha256 of the earlier outputs and code were frozen outside the tree, in
   `Kate_PHD/lab/golden/hait-v4/`: `original.sha256` and `code.sha256`.
2. The earlier code ran unchanged in `polygonoscopy:dev` (Linux) and gave `linux.sha256`.
   Against the originals, 101 files are equal and 55 differ only by CRLF.
   `size_cost.csv` differs only in the YOLO bytes: 16380 against 15903, the 477 CR of Windows.
3. The exploratory correlation ran the same way and gave `linux-with-solidity.sha256`, which
   adds `_explore_cityscapes.csv` under its new name `solidity_per_object.csv`. Against the
   original, 12 `log_area` values differ in the last bit: the platforms compute log10 apart.
4. The new code reproduces `linux-with-solidity.sha256` bit for bit: all 158 files.

### Known deviations of the earlier run

- The paper says that the 50 images were randomly selected. The code took the first 50 file
  names of val2017 in sorted order.
- The paper gives 41.26 bytes per object for YOLO. That number includes the CRLF of Windows.
  With LF, it is 40.06.
- numpy 2.3.3, opencv-python 4.13.0.92 and pycocotools 2.0.11 were installed on the day of the
  run, as their dist-info dates show. pandas, lxml and Pillow were upgraded after the run, and
  their earlier versions are not known. The earlier run used Python 3.13 and opencv-python; the
  image uses Python 3.12 and opencv-python-headless. The outputs agree bit for bit.
- The pipeline ran on a GPU that no longer works. This study does not repeat it.
- The correlation reads the mask IoU back from the CSV file with the default float parser of
  pandas. In 171 of the 397 Cityscapes objects, the value read is one bit off the value written.
  The migration keeps this; a fix (`float_precision="round_trip"`) is a later commit of its own.
- The earlier script printed the correlations and wrote no file for them. `solidity_correlation`
  and `solidity_worst` are new files; they agree with that print, which is kept beside the golden.

### Not migrated

- The pipeline (scripts 01 and 02, `src/pipeline.py`): it needs the models.
- The figures (scripts 05, 06 and 07, `mpr_figure.py`). The figures of the paper do not come
  from these scripts: no script in Kate_PHD draws them.
- LAIF as a fifth format (script 10): it belongs to another paper.
