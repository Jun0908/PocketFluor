"""Build a standalone replay page from a PocketFluor run record."""

import argparse
import base64
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    template = Path(__file__).resolve().parents[1] / "docs" / "demo"
    models = []
    for view in ("view0.png", "view1.png"):
        encoded = base64.b64encode((template / "assets" / view).read_bytes()).decode("ascii")
        models.append("data:image/png;base64," + encoded)
    run = json.loads(args.record.read_text(encoding="utf-8"))
    # Prevent script termination even if a textual metadata value contains markup.
    serialized = json.dumps(run, allow_nan=False).replace("<", "\\u003c")
    html = (template / "interface.in.html").read_text(encoding="utf-8")
    args.output.write_text(html.replace("__CAD__", json.dumps(models)).replace("__RUN__", serialized),
                           encoding="utf-8")


if __name__ == "__main__":
    main()
