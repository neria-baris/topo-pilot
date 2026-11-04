"""Read-only content-address check of the parent worlds (job 0280, ruling 0278 (2)).

The reused process builders (`hwsb_data.build_process`) re-run WorldStage/ProcessStage, whose
`ArtifactStore.save` is idempotent for identical content but writes when the artifact is absent or
incomplete. On real stages the parent store is wrapped in `ReadOnlyBackend`: the save recomputes the
content address and compares the stored payload checksum (an identical spec returns its id without
a write); a missing, incomplete or different spec is FAIL_TECHNICAL/IDENTITY, and no write ever
reaches a parent store."""

from __future__ import annotations  # noqa: I001

from pathlib import Path

import hwbm_config as cfg  # noqa: F401  first: the sys.path convention

# isort: split
from c1_records import C1GateFailure

from topo_pilot.contracts import ArtifactBackend, ArtifactStore, LocalFSBackend, StageFailure

IDENTITY = "FAIL_TECHNICAL/IDENTITY"


class ReadOnlyBackend(ArtifactBackend):
    """Delegates get/exists/list; put is refused."""

    def __init__(self, inner: ArtifactBackend):
        self.inner = inner

    def put(self, key: str, data: bytes) -> None:
        raise C1GateFailure(IDENTITY, f"parent store is read-only: refused write of {key}")

    def get(self, key: str) -> bytes:
        return self.inner.get(key)

    def exists(self, key: str) -> bool:
        return self.inner.exists(key)

    def list(self, prefix: str) -> list[str]:
        return self.inner.list(prefix)


def readonly_store(wdir) -> ArtifactStore:
    """The parent world's artifact store, opened read-only (no directory is created)."""
    return ArtifactStore(ReadOnlyBackend(LocalFSBackend(Path(wdir) / "artifacts")))


def check_process(builder, store, *args, **kw):
    """Run a process builder on a read-only store: every spec must already exist with the content
    the builder recomputes (same id, same payload checksum); anything else is
    FAIL_TECHNICAL/IDENTITY."""
    try:
        return builder(store, *args, **kw)
    except StageFailure as exc:
        raise C1GateFailure(IDENTITY, f"content address mismatch: {exc}") from exc
