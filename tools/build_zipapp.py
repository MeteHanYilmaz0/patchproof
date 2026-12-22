"""Build a standalone PatchProof zipapp; no registry, pip or build backend needed."""
import argparse
from pathlib import Path
import shutil
import tempfile
import zipapp

ROOT = Path(__file__).resolve().parents[1]
FILES = ("LICENSE", "patchproof.py", "demo/shipping.py", "demo/test_shipping.py", "demo/before.txt")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?", default=Path("dist/patchproof.pyz"))
    output = parser.parse_args().output
    if output.suffix != ".pyz":
        parser.error("output must end in .pyz")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        stage = Path(tmp) / "app"
        for relative in FILES:
            destination = stage / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / relative, destination)
        (stage / "__main__.py").write_text(
            "import sys\nfrom patchproof import main\nsys.exit(main())\n", encoding="utf-8")
        artifact = Path(tmp) / "patchproof.pyz"
        zipapp.create_archive(stage, artifact, interpreter="/usr/bin/env python3")
        artifact.replace(output)
    print(output)


if __name__ == "__main__":
    main()
