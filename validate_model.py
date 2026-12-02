"""Check a trained image model against known fixture images.

Loads a pickled model (model.pkl), predicts every image listed in
expected.csv and exits non-zero if any prediction differs from the expected
label (0 = clean, 1 = defective).

Usage: python validate_model.py --model model.pkl [--expected expected.csv]
"""

import argparse
import base64
import csv
import sys
from pathlib import Path

FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"
CLASS_NAMES = {0: "clean", 1: "defective"}


def load_expected(expected_csv: Path) -> list[tuple[Path, int]]:
    with open(expected_csv, newline="") as f:
        rows = [(FIXTURES_DIR / r["filename"], int(r["label"])) for r in csv.DictReader(f)]
    missing = [str(image) for image, _ in rows if not image.exists()]
    if not rows or missing:
        sys.exit(f"ERROR: bad fixtures in {expected_csv} (empty or missing images: {missing})")
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--model", required=True, help="Pickled model file (model.pkl)")
    parser.add_argument("--expected", default="", help="Override the bundled expected.csv")
    args = parser.parse_args()

    model_path = Path(args.model)
    if not model_path.is_file():
        sys.exit(f"ERROR: model file {model_path} not found.")
    fixtures = load_expected(Path(args.expected or FIXTURES_DIR / "expected.csv"))

    import cloudpickle  # imported late so argument errors do not wait for it

    try:
        with open(model_path, "rb") as f:
            model = cloudpickle.load(f)
    except ModuleNotFoundError as e:
        sys.exit(
            f"ERROR: could not load {model_path.name}: {e}. The model refers to code "
            "that is not in the file; save it with its code included "
            "(cloudpickle.register_pickle_by_value) before uploading."
        )

    # Same input contract as POST /invocations: base64-encoded image bytes.
    images = [base64.b64encode(image.read_bytes()).decode() for image, _ in fixtures]
    predictions = model.predict(None, {"instances": images})["predictions"]

    failures = 0
    for (image, expected), predicted in zip(fixtures, predictions):
        ok = predicted == expected
        failures += not ok
        print(
            f"{'PASS' if ok else 'FAIL'}  {image.name}: "
            f"expected {CLASS_NAMES[expected]}, "
            f"predicted {CLASS_NAMES.get(predicted, predicted)}"
        )

    if failures or len(predictions) != len(fixtures):
        sys.exit(f"Model validation FAILED: {failures}/{len(fixtures)} fixtures misclassified.")
    print("Model validation PASSED: all fixtures classified correctly.")


if __name__ == "__main__":
    main()
