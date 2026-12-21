# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp>=1.12,<2", "opencv-python-headless>=4.8,<5", "numpy>=1.24,<3"]
# ///
"""PocketFluor hackathon demo. Run once, or expose the same operation over local MCP."""

import argparse
import asyncio
import base64
import json
import platform
import re
import subprocess
import sys
import tempfile
import threading
from datetime import datetime
from pathlib import Path
from uuid import uuid4

def record_source():
    if platform.system() == "Windows":
        return "pc"
    for model_path in ("/proc/device-tree/model", "/sys/firmware/devicetree/base/model"):
        try:
            model = Path(model_path).read_text(encoding="utf-8", errors="replace").lower()
        except OSError:
            continue
        if re.search(r"\barduino\b.*\buno[ -]?q\b", model):
            return "uno_q"
    return "unknown"


def scan(camera, output, initiator="unknown"):
    mode = "simulation" if camera is None else "usb_manual_sweep"
    root = output.resolve() / mode
    root.mkdir(parents=True, exist_ok=True)
    destination = root / (datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + uuid4().hex[:8])
    with tempfile.TemporaryDirectory(dir=root) as scratch:
        staging = Path(scratch) / "scan"
        staging.mkdir()
        command = [sys.executable, str(Path(__file__).with_name("focus_scan.py")), str(staging)]
        if camera is not None:
            command.extend(["--camera", str(camera)])
        try:
            worker = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True,
                                    text=True, timeout=30)
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError("TIMEOUT: Focus scan exceeded 30 seconds.") from exc
        if worker.returncode:
            detail = worker.stderr.strip()
            if detail.startswith(("NO_DETAIL:", "Cannot open camera ", "Camera disconnected")):
                raise RuntimeError(detail)
            raise RuntimeError("SCAN_FAILED: Focus worker failed. Check its camera or dependency setup.")
        result = json.loads((staging / "scan.json").read_text(encoding="utf-8"))
        if camera is None:
            def png(filename):
                return base64.b64encode((staging / filename).read_bytes()).decode("ascii")

            bundle = dict(
                result, version=1, run_id=destination.name, source=record_source(),
                initiator=initiator, physical_z_motor=False, fluorescence=False,
                frame_origin="captured_simulation",
                frames_png=[png(f"step{index}.png") for index in range(9)],
                best_png=png("best.png"),
            )
            data = json.dumps(bundle, indent=2, allow_nan=False).encode("utf-8")
            if len(data) > 4 * 1024 * 1024:
                raise RuntimeError("INVALID_RUN: Focus recording exceeds 4 MiB.")
            (staging / "run.json").write_bytes(data)
        staging.rename(destination)
    response = dict(result, image=str(destination / "best.png"),
                    comparison=str(destination / "comparison.png"), log=str(destination / "scan.json"))
    if camera is None:
        response.update(run_id=destination.name, record=str(destination / "run.json"))
    return response


async def serve(camera, output, initiator):
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool

    server = Server("PocketFluor focus demo")
    lock = threading.Lock()
    mode = "simulation" if camera is None else "usb_manual_sweep"
    scan_tool = "autofocus" if camera is None else "capture_manual_sweep"
    description = ("Scan nine simulated positions, then return to the best and save a fresh image."
                   if camera is None else "Save the sharpest frame during a manual USB focus sweep.")
    schema = {"type": "object", "properties": {}, "additionalProperties": False}

    @server.list_tools()
    async def list_tools():
        return [
            Tool(name="get_status", description="Check the operating mode before requesting focus.",
                 inputSchema=schema),
            Tool(name=scan_tool, description=description, inputSchema=schema),
        ]

    # Own the lock in the worker thread so cancellation cannot release it early.
    def single_scan():
        if not lock.acquire(blocking=False):
            raise RuntimeError("BUSY: A scan is already running.")
        try:
            return scan(camera, output, initiator)
        finally:
            lock.release()

    @server.call_tool()
    async def call_tool(name, arguments):
        if name not in ("get_status", scan_tool) or arguments:
            raise ValueError("INVALID_ARGUMENT: Use an available tool with an empty object.")
        if name == "get_status":
            return {"mode": mode, "physical_z_motor": False, "fluorescence": False}
        return await asyncio.to_thread(single_scan)

    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--simulate", action="store_true")
    source.add_argument("--camera", type=int, choices=range(16), metavar="INDEX")
    parser.add_argument("--serve", action="store_true", help="Start a local stdio MCP server")
    parser.add_argument("--output", type=Path, default=Path.home() / "PocketFluor-captures")
    parser.add_argument("--initiator", choices=("unknown", "mcp_test", "llm"), default="unknown")
    args = parser.parse_args()
    if args.serve:
        asyncio.run(serve(args.camera, args.output, args.initiator))
    else:
        try:
            print(json.dumps(scan(args.camera, args.output), indent=2, ensure_ascii=True))
        except (RuntimeError, OSError) as error:
            sys.exit(str(error))
