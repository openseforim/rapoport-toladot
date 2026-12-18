"""Sentence alignment of a part: the reader can show each paragraph row as sentence pairs, the Hebrew beside the
English that translates it. The code is in the build kit (openseforim/kit, module oskit.seg: its first lines
describe the commands, the file data/seg/part-NN.align.txt and the settings).

  py -3.13 -I scripts/seg_align.py dump NN | check NN | apply NN | refjobs NN | refapply NN

This reader: only a dash after a sentence end (". — And") begins a piece; a dash inside a sentence ("would suffice
him — from another place too") does not (issue 7, 14-Dec-2026). The rows are the paragraphs and the notes under
the text.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).parent))
import build_site as B  # noqa: E402
from oskit import seg  # noqa: E402


class Align(seg.Aligner):
    DASH = "sentence"

    def rows_of(self, num):
        """[(row id, Hebrew unit text, English block)] for the paragraph and note rows of a part."""
        units = B.part_units(num)[0]
        en = B.read_blocks(ROOT / "data" / "en" / f"part-{num:02d}.en.txt")
        if len(en) != len(units):
            sys.exit(f"part {num}: {len(units)} Hebrew units, {len(en)} English blocks")
        return [(f"u{i}", he, x) for i, ((kind, he, _), x) in enumerate(zip(units, en), 1) if kind in ("p", "n")]


A = Align(ROOT, B)

if __name__ == "__main__":
    A.cli()
