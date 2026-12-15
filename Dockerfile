# The images of the Makefile, from one pinned base:
#   tools           the development tools (make image): ruff, mypy, pytest
#   lean-toolchain  Lean and git, to resolve formal/lake-manifest.json (make lean-update)
#   lean            the same with the dependencies of formal/ and their compiled
#                   cache, so that make lean needs no network (make lean-image)
#
# The base is pinned by digest, not by tag, because a tag moves. Resolve a new
# digest with "docker buildx imagetools inspect python:3.12-slim-bookworm".
# The Makefile names the same digest for `make lock`.
FROM python:3.12-slim-bookworm@sha256:782412e85d0f0984994c290652577d4018aff08145c85b262bb63dc0c7522254 AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/work \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_ROOT_USER_ACTION=ignore

WORKDIR /work


FROM base AS tools

# Every package is pinned with its hash in the lock file, and pip stops on a
# package or a hash that the lock does not name.
COPY requirements/dev.lock /tmp/dev.lock
RUN pip install --require-hashes --no-deps -r /tmp/dev.lock \
    && rm /tmp/dev.lock


FROM base AS lean-download

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl zstd \
    && rm -rf /var/lib/apt/lists/*

# The publisher's release archive, pinned by the sha256 that the GitHub release
# lists for this asset. sha256sum -c stops the build on a mismatch, before
# anything is unpacked. formal/lean-toolchain names the same version.
ARG LEAN_VERSION=4.29.0
ARG LEAN_SHA256=089f7e513ed3e9436d191f4986330c0b53809c86b5997f5eb7f25550c374fa48
RUN curl -fsSL --retry 3 -o /tmp/lean.tar.zst \
        "https://github.com/leanprover/lean4/releases/download/v${LEAN_VERSION}/lean-${LEAN_VERSION}-linux.tar.zst" \
    && echo "${LEAN_SHA256}  /tmp/lean.tar.zst" | sha256sum -c - \
    && mkdir /opt/lean \
    && tar --zstd -xf /tmp/lean.tar.zst -C /opt/lean --strip-components=1 \
    && rm /tmp/lean.tar.zst


FROM base AS lean-toolchain

# Lake fetches dependencies with git, and the cache of Mathlib with curl.
RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl git \
    && rm -rf /var/lib/apt/lists/*

COPY --from=lean-download /opt/lean /opt/lean
ENV PATH=/opt/lean/bin:$PATH


FROM lean-toolchain AS lean

# Mathlib and its dependencies at the commits of formal/lake-manifest.json, and
# the compiled files that Mathlib publishes for those commits. make lean copies
# the sources of formal/ over this project and builds them without network.
COPY formal/lean-toolchain formal/lakefile.toml formal/lake-manifest.json /opt/formal/
RUN cd /opt/formal && lake exe cache get
