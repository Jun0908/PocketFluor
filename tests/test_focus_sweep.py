"""Challenge the selector with shifted peaks and a different synthetic target."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mcp"))
import focus_scan


class ShiftedPeakTests(unittest.TestCase):
    def test_return_and_recapture_at_each_possible_peak(self):
        # The scan gets pixels only. The injected peak is known to the fixture.
        y, x = np.indices((240, 360))
        pattern = (40 + 180 * ((x // 7 + y // 9) % 2)).astype(np.uint8)
        target = cv2.cvtColor(pattern, cv2.COLOR_GRAY2BGR)
        for peak in focus_scan.SimulatedStage.positions:
            with self.subTest(peak=peak), tempfile.TemporaryDirectory() as folder:
                stage = focus_scan.SimulatedStage()
                captures = []

                def sample():
                    captures.append(stage.position)
                    distance = abs(stage.position - peak)
                    if distance == 0:
                        return target.copy()
                    return cv2.GaussianBlur(target, (0, 0), distance * 0.8)

                with patch.object(stage, "capture", sample), patch.object(
                    focus_scan, "SimulatedStage", return_value=stage
                ):
                    focus_scan.run_scan(Path(folder))
                result = json.loads((Path(folder) / "scan.json").read_text())
                self.assertEqual(result["selected_coordinate"], peak)
                self.assertEqual(result["returned_to_position"], peak)
                self.assertEqual(captures, [*stage.positions, peak])
                pixels = np.frombuffer((Path(folder) / "best.png").read_bytes(), np.uint8)
                np.testing.assert_array_equal(cv2.imdecode(pixels, cv2.IMREAD_COLOR), target)


if __name__ == "__main__":
    unittest.main()
