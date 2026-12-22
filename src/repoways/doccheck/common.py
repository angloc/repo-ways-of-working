"""Shared context of the rule modules: the paths under check and the failure message format."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Context:
    """The repository root, the `dist/` directory and the version that `package` built."""

    root: Path
    dist: Path
    version: str

    @property
    def knowledge(self) -> Path:
        return self.root / "docs" / "knowledge"

    def relative(self, path: Path) -> str:
        try:
            return path.relative_to(self.root).as_posix()
        except ValueError:
            return str(path)

    def fail(self, rule: int, path: Path, text: str) -> str:
        return f"rule {rule}: {self.relative(path)}: {text}"

    def markdown_files(self, base: Path) -> list[Path]:
        return sorted(base.rglob("*.md")) if base.is_dir() else []

    def dist_files(self) -> list[str]:
        """The files under `dist/`, as sorted paths relative to `dist/`."""
        if not self.dist.is_dir():
            return []
        return sorted(
            p.relative_to(self.dist).as_posix() for p in self.dist.rglob("*") if p.is_file()
        )
