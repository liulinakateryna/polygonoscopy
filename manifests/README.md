# manifests/

The checksum lists of the input data and the model weights.
A run checks its inputs against these lists before it starts. It refuses to run on a mismatch.
A list that a run names is never edited. A change is a new file.
Not here: input data, model weights, derived artifacts or results.
A list is named after its dataset id: `coco/val2017` is `coco-val2017.sha256`, paths under DATA.
