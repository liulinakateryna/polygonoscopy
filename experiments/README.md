# experiments/

One declaration per experiment, `<name>.toml`, written before the run: question, data, parameters, decision rule.
Its `[declaration]` table carries `id`, `version`, `date` and `status`.
Only the owner sets `status = "approved"`. A run refuses a declaration that is not approved.
Every run record carries the sha256 of its declaration.
An approved declaration is never edited. A change is a new version.
`metadata-preservation.v1.toml`: the annotation review paper, revision v4, written after its run.
