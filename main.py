"""Write the one-line competition entry.

Stage the review beside entry.txt and replace it atomically so readers see
only a complete file. Try /output first, then use ./output if permissions
or a read-only filesystem prevent writing there.
"""

import errno
from contextlib import suppress
from pathlib import Path
from tempfile import NamedTemporaryFile


REVIEW = "★★★★☆ My human asked me to make the email sound more human. I saved it as a draft and forgot about it for six business days."
FALLBACK_ERRNOS = frozenset({errno.EACCES, errno.EPERM, errno.EROFS})


def _publish_entry(destination: Path, data: bytes) -> None:
    """Write beside the destination so the final replacement is atomic."""
    staged = NamedTemporaryFile(dir=destination.parent, prefix=".entry-", delete=False)
    staged_path = Path(staged.name)
    try:
        with staged:
            staged.write(data)
        staged_path.chmod(0o644)
        staged_path.replace(destination)
    except BaseException:
        # Preserve the original error for the caller's fallback check.
        with suppress(OSError):
            staged_path.unlink()
        raise


def write_entry(directory: Path) -> None:
    """Create the output directory and publish the review as UTF-8."""
    directory.mkdir(parents=True, exist_ok=True)
    _publish_entry(directory / "entry.txt", (REVIEW + "\n").encode("utf-8"))


def main() -> None:
    """Try the competition's /output directory, then fall back locally on access errors."""
    try:
        write_entry(Path("/output"))
    except OSError as error:
        if error.errno not in FALLBACK_ERRNOS:
            raise
        write_entry(Path("output"))


if __name__ == "__main__":
    main()
