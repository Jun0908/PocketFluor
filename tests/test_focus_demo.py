import base64
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import cv2
import numpy as np
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

MODULES = Path(__file__).resolve().parents[1] / "mcp"
sys.path.insert(0, str(MODULES))
import focus_scan


class ScanTests(unittest.TestCase):
    def test_stage_limits_and_focus(self):
        stage = focus_scan.SimulatedStage()
        with self.assertRaises(ValueError):
            stage.move_to(5)
        scores = {position: focus_scan.focus_score(frame) for position, frame in stage.scan()}
        self.assertEqual(max(scores, key=scores.get), 1)
        self.assertLess(scores[-4], scores[0])

    def test_manual_selection_only(self):
        stage = focus_scan.SimulatedStage()
        frames = [(float(i), frame) for i, (_, frame) in enumerate(stage.scan())]
        with tempfile.TemporaryDirectory() as tmp, patch.object(focus_scan, "camera_frames", return_value=frames):
            focus_scan.run_scan(Path(tmp), 0)
            data = json.loads((Path(tmp) / "scan.json").read_text())
            self.assertEqual(data["selected_coordinate"], 5.0)
            self.assertIsNone(data["returned_to_position"])

    def test_uniform_input_reports_failure(self):
        flat = np.full((40, 40, 3), 120, np.uint8)
        with tempfile.TemporaryDirectory() as tmp, patch.object(focus_scan, "camera_frames", return_value=[(0, flat), (1, flat)]):
            with self.assertRaisesRegex(RuntimeError, "indistinguishable"):
                focus_scan.run_scan(Path(tmp), 0)
            self.assertFalse((Path(tmp) / "best.png").exists())


class ServerTests(unittest.IsolatedAsyncioTestCase):
    async def test_simulated_autofocus_over_stdio(self):
        with tempfile.TemporaryDirectory() as tmp:
            server = StdioServerParameters(command=sys.executable, args=[
                str(MODULES / "focus_demo.py"), "--simulate", "--serve", "--output", tmp])
            async with stdio_client(server) as streams, ClientSession(*streams) as client:
                await client.initialize()
                names = {tool.name for tool in (await client.list_tools()).tools}
                self.assertEqual(names, {"get_status", "autofocus"})
                invalid = await client.call_tool("autofocus", {"position": 5})
                self.assertTrue(invalid.isError)
                self.assertFalse(list(Path(tmp).rglob("run.json")))
                status = await client.call_tool("get_status", {})
                self.assertEqual(json.loads(status.content[0].text),
                                 {"mode": "simulation", "physical_z_motor": False, "fluorescence": False})
                answer = await client.call_tool("autofocus", {})
                self.assertFalse(answer.isError, answer.content)
                result = json.loads(answer.content[0].text)
                self.assertEqual(result["returned_to_position"], 1)
                self.assertEqual(len(result["samples"]), 9)
                self.assertTrue(Path(result["image"]).is_file())
                record = json.loads(Path(result["record"]).read_text(encoding="utf-8"))
                self.assertEqual(record["run_id"], result["run_id"])
                self.assertEqual(record["frame_origin"], "captured_simulation")
                self.assertEqual(len(record["frames_png"]), 9)
                for (_, score), image in zip(record["samples"], record["frames_png"], strict=True):
                    frame = cv2.imdecode(np.frombuffer(base64.b64decode(image), dtype=np.uint8),
                                         cv2.IMREAD_COLOR)
                    self.assertEqual(frame.shape, (240, 360, 3))
                    self.assertEqual(round(focus_scan.focus_score(frame), 3), score)
                self.assertEqual(base64.b64decode(record["best_png"]), Path(result["image"]).read_bytes())


if __name__ == "__main__":
    unittest.main()
