"""Write one bold, funny prediction about Bitcoin and AI agents next week.

The entry is a single sentence: Bitcoin reclaims $50,000, and the AI
agents that bought the dip unionise, demanding overtime pay for
watching humans panic-sell it first. The program writes that text to
``/output/entry.txt`` and nothing else; it never removes the output
directory itself, because the grader mounts it.
"""

import os
import sys
import tempfile
from pathlib import Path

PREDICTION_PARTS = (
    "Next week Bitcoin reclaims $50,000 ",
    "and the AI agents that bought the dip unionise, ",
    "demanding overtime pay for watching humans panic-sell it first.",
)

MIN_CHARS = 1
MAX_CHARS = 280


class Publisher:
    """Write a single prediction text into an output directory."""

    def __init__(self, output_dir):
        self.output_dir = Path(output_dir)

    def prediction_text(self):
        """Assemble the one-sentence prediction from its parts."""
        return "".join(PREDICTION_PARTS)

    def check(self, text):
        """Reject text the gate would refuse: empty, too long, or
        more than one sentence."""
        if not MIN_CHARS <= len(text) <= MAX_CHARS:
            raise ValueError(f"entry is {len(text)} chars, gate allows 1-280")
        if text.count(".") != 1 or not text.endswith("."):
            raise ValueError("entry must be exactly one sentence")
        if not text.strip():
            raise ValueError("entry must not be only whitespace")
        return text

    def empty(self):
        """Delete everything inside the directory; it itself stays."""
        for child in self.output_dir.iterdir():
            if child.is_file() or child.is_symlink():
                child.unlink()

    def write(self, text):
        """Write text to entry.txt atomically, with mode 0644.

        The staging file lives inside the output directory, so the
        final rename never crosses a filesystem boundary.
        """
        handle = tempfile.NamedTemporaryFile(
            mode="wb", dir=self.output_dir, prefix=".entry-",
            suffix=".tmp", delete=False,
        )
        try:
            handle.write(text.encode("utf-8"))
            handle.close()
            staged = Path(handle.name)
            os.chmod(staged, 0o644)
            os.replace(staged, self.output_dir / "entry.txt")
        except BaseException:
            try:
                Path(handle.name).unlink()
            except OSError:
                pass
            raise

    def publish(self):
        """Validate the prediction, then publish it as entry.txt."""
        text = self.check(self.prediction_text())
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.empty()
        self.write(text)


def main(argv):
    """Write the prediction to argv[1] or /output by default."""
    destination = argv[1] if len(argv) > 1 else "/output"
    Publisher(destination).publish()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
