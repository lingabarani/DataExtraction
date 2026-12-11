"""Path-safe, atomic local staging for development and controlled workers."""

import os
import tempfile
from pathlib import Path


class StoragePathError(ValueError):
    """Raised when an artifact path escapes the configured root."""


class LocalArtifactStore:
    def __init__(self, root: Path) -> None:
        self.root = root.resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def _safe_path(self, key: str) -> Path:
        if not key or Path(key).is_absolute() or "\\" in key:
            raise StoragePathError("Artifact key must be a relative POSIX path")
        candidate = (self.root / key).resolve()
        if candidate != self.root and self.root not in candidate.parents:
            raise StoragePathError("Artifact path escapes the configured root")
        return candidate

    def put(self, key: str, content: bytes) -> Path:
        destination = self._safe_path(key)
        destination.parent.mkdir(parents=True, exist_ok=True)
        fd, temporary = tempfile.mkstemp(prefix=".artifact-", dir=destination.parent)
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(content)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, destination)
        except Exception:
            try:
                os.unlink(temporary)
            except FileNotFoundError:
                pass
            raise
        return destination

    def get(self, key: str) -> bytes:
        return self._safe_path(key).read_bytes()
