# The only place that calls docker. Every target that runs code runs it in the
# image, with no network, a memory cap and no swap beyond it, and against a
# read-only copy of the repository. `make lock` and `make lean-update`
# are the exceptions: they need the network to resolve their lock files.

-include .env

IMAGE ?= polygonoscopy:dev
LEAN_IMAGE ?= polygonoscopy-lean:dev
LEAN_TOOLCHAIN_IMAGE ?= polygonoscopy-lean-toolchain:dev
# The base is pinned by digest, not by tag, because a tag moves. The Dockerfile
# names the same digest; a change to one is a change to the other.
BASE_IMAGE := python:3.12-slim-bookworm@sha256:782412e85d0f0984994c290652577d4018aff08145c85b262bb63dc0c7522254
UV_VERSION := 0.13.15

DOCKER := MSYS_NO_PATHCONV=1 docker
REPO := $(shell pwd -W 2>/dev/null || pwd)
# The memory cap keeps the containers inside the Docker VM and leaves room for
# Windows. Raise it for one job that needs more: make MEMORY=12g <target>.
MEMORY ?= 6g
MEMORY_LIMITS := --memory $(MEMORY) --memory-swap $(MEMORY)
LIMITS := --network none $(MEMORY_LIMITS)

# Inputs outside the repository (see .env.example), mounted read-only when set.
# DERIVED, the folder of the files that a study writes, is mounted writable.
host_path = $(shell cygpath -m "$(1)" 2>/dev/null || echo "$(1)")
DATA_MOUNTS := $(if $(DATA),-v "$(call host_path,$(DATA)):/data:ro") \
               $(if $(MODELS),-v "$(call host_path,$(MODELS)):/models:ro")
DERIVED_MOUNT := $(if $(DERIVED),-v "$(call host_path,$(DERIVED)):/derived")
require = $(foreach variable,$(1),$(if $($(variable)),,$(error $(variable) is required: set it in .env)))

# Provenance that every container receives. A run copies it into its record.
RUN_CODE_REVISION := $(shell git rev-parse HEAD 2>/dev/null)
RUN_TREE_DIRTY := $(shell git status --porcelain 2>/dev/null | wc -l | tr -d ' ')
image_id = $(shell $(DOCKER) image inspect --format '{{.Id}}' "$(1)" 2>/dev/null)
provenance = -e RUN_CODE_REVISION="$(RUN_CODE_REVISION)" \
             -e RUN_TREE_DIRTY="$(RUN_TREE_DIRTY)" \
             -e RUN_IMAGE_ID="$(call image_id,$(1))"

IN_IMAGE = $(DOCKER) run --rm $(LIMITS) -v "$(REPO):/work:ro" -w /work $(call provenance,$(IMAGE)) "$(IMAGE)"
IN_LEAN_IMAGE = $(DOCKER) run --rm $(LIMITS) -v "$(REPO):/work:ro" -w /work $(call provenance,$(LEAN_IMAGE)) "$(LEAN_IMAGE)"

.DEFAULT_GOAL := help
.PHONY: help image shell lint typecheck test check lean-image lean lean-update lock \
	metadata-preservation-check metadata-preservation

help: ## List the targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  %-12s %s\n", $$1, $$2}'

image: ## Build the image of the development tools and print its id
	$(DOCKER) build --target tools -t "$(IMAGE)" .
	@$(DOCKER) image inspect --format '{{.Id}}' "$(IMAGE)"

shell: ## Interactive session in the container, repository writable, inputs read-only
	$(DOCKER) run --rm -it $(LIMITS) -v "$(REPO):/work" -w /work $(DATA_MOUNTS) $(call provenance,$(IMAGE)) "$(IMAGE)" bash

lint: ## ruff: lint and formatting
	$(IN_IMAGE) sh -c 'ruff check . && ruff format --check .'

typecheck: ## mypy in strict mode
	$(IN_IMAGE) mypy

test: ## pytest; needs no data
	$(IN_IMAGE) pytest

check: lint typecheck test ## All three, in that order

lean-image: ## Build the image of Lean with Mathlib and its cache, and print its id
	$(DOCKER) build --target lean -t "$(LEAN_IMAGE)" .
	@$(DOCKER) image inspect --format '{{.Id}}' "$(LEAN_IMAGE)"

# The image holds the dependencies of formal/ in /opt/formal. The build copies
# the sources over it, without a local .lake of an editor, and refuses when the
# image was built from another manifest. The style linters of Mathlib run in the
# build. runLinter then checks the declarations: docstrings, unused arguments,
# the form of simp lemmas and more.
lean: ## Build and lint formal/ with Lean; any warning, a sorry included, fails
	$(IN_LEAN_IMAGE) sh -c 'cmp -s formal/lake-manifest.json /opt/formal/lake-manifest.json \
		|| { echo "formal/lake-manifest.json differs from the image: run make lean-image" >&2; exit 1; }; \
		tar -C formal --exclude=.lake -cf - . | tar -C /opt/formal -xf - \
		&& cd /opt/formal && lean --version && lake build --wfail \
		&& lake exe runLinter Polygonoscopy'

lean-update: ## Resolve formal/lake-manifest.json from formal/lakefile.toml (uses the network)
	$(DOCKER) build --target lean-toolchain -t "$(LEAN_TOOLCHAIN_IMAGE)" .
	$(DOCKER) run --rm $(MEMORY_LIMITS) -v "$(REPO):/work" -w /work \
		-e MATHLIB_NO_CACHE_ON_UPDATE=1 "$(LEAN_TOOLCHAIN_IMAGE)" \
		sh -c 'mkdir /tmp/formal && tar -C formal --exclude=.lake -cf - . | tar -C /tmp/formal -xf - \
		&& cd /tmp/formal && rm -f lake-manifest.json \
		&& lake update --keep-toolchain && cp lake-manifest.json /work/formal/lake-manifest.json'

# The metadata preservation study of the annotation review paper writes its
# files to DERIVED/<declaration name>/. The check accepts any declaration and
# writes no record. With GOLDEN, a checksum list of files of an earlier run, it
# then compares the files with that list. The run needs an approved declaration
# and a clean tree, and writes runs/<run id>/results.json.
METADATA_PRESERVATION := experiments/metadata-preservation.v1.toml
STUDY_ENVIRONMENT = $(DATA_MOUNTS) $(DERIVED_MOUNT) -e DATA=/data -e DERIVED=/derived

metadata-preservation-check: ## The metadata preservation study with no record; GOLDEN compares its files
	$(call require,DATA DERIVED)
	$(DOCKER) run --rm $(LIMITS) -v "$(REPO):/work:ro" -w /work $(STUDY_ENVIRONMENT) \
		$(call provenance,$(IMAGE)) "$(IMAGE)" \
		python -m implementation.studies.metadata_preservation check $(METADATA_PRESERVATION)
	$(if $(GOLDEN),$(DOCKER) run --rm $(LIMITS) $(DERIVED_MOUNT) \
		-v "$(call host_path,$(GOLDEN)):/golden.sha256:ro" "$(IMAGE)" \
		sh -c 'cd /derived/$(basename $(notdir $(METADATA_PRESERVATION))) \
		&& sha256sum --check --quiet /golden.sha256 && echo "every file equals $(notdir $(GOLDEN))"')

metadata-preservation: ## The metadata preservation study of an approved declaration, recorded under runs/
	$(call require,DATA DERIVED)
	$(DOCKER) run --rm $(LIMITS) -v "$(REPO):/work" -w /work $(STUDY_ENVIRONMENT) \
		$(call provenance,$(IMAGE)) "$(IMAGE)" \
		python -m implementation.studies.metadata_preservation run $(METADATA_PRESERVATION)

lock: ## Resolve requirements/dev.lock from requirements/dev.in (uses the network)
	$(DOCKER) run --rm $(MEMORY_LIMITS) -v "$(REPO):/work" -w /work "$(BASE_IMAGE)" \
		sh -c 'pip install --quiet --root-user-action=ignore --no-cache-dir uv==$(UV_VERSION) \
		&& uv pip compile requirements/dev.in --generate-hashes --python-version 3.12 \
		   --python-platform x86_64-manylinux_2_28 --output-file requirements/dev.lock'
