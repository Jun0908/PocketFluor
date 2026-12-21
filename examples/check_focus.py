# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp>=1.12,<2", "opencv-python-headless>=4.8,<5", "numpy>=1.24,<3"]
# ///
"""Run a local MCP client against the simulator, then save portable evidence."""
import asyncio
import argparse
import hashlib
import json
import platform
import sys
import tempfile
from pathlib import Path
from importlib.metadata import version

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main(output):
    server = Path(__file__).resolve().parents[1] / "mcp" / "focus_demo.py"
    output.mkdir(parents=True, exist_ok=True)
    destination = Path(tempfile.mkdtemp(prefix="focus-", dir=output))
    params = StdioServerParameters(command=sys.executable, args=[
        str(server), "--simulate", "--serve", "--initiator", "mcp_test", "--output", str(destination)])
    async with stdio_client(params) as streams, ClientSession(*streams) as client:
        await client.initialize()
        tools = sorted(t.name for t in (await client.list_tools()).tools)
        if tools != ["autofocus", "get_status"]:
            raise RuntimeError(f"Unexpected tools: {tools}")
        trace = {"tools": tools}
        for name in ("get_status", "autofocus"):
            reply = await client.call_tool(name, {})
            if reply.isError:
                raise RuntimeError(str(reply.content))
            result = json.loads(reply.content[0].text)
            if result["mode"] != "simulation":
                raise RuntimeError("Expected simulator")
            if name == "get_status" and (result.get("physical_z_motor") is not False
                                         or result.get("fluorescence") is not False):
                raise RuntimeError("Expected a simulation-only server")
            trace[name] = result
        scan = trace["autofocus"]
        if len(scan["samples"]) != 9 or scan["returned_to_position"] != scan["selected_coordinate"]:
            raise RuntimeError("Scan incomplete or return position mismatch")
        for key in ("image", "comparison", "log", "record"):
            source = Path(scan[key])
            # Keep machine-specific paths out of the public trace.
            (destination / source.name).write_bytes(source.read_bytes())
            scan[key] = source.name
        recording = (destination / "run.json").read_bytes()
        bundle = json.loads(recording)
        if bundle["run_id"] != scan["run_id"] or bundle["samples"] != scan["samples"]:
            raise RuntimeError("The recording differs from the MCP response")
        trace["record_sha256"] = hashlib.sha256(recording).hexdigest()
        trace["runtime"] = {
            "os": platform.system(), "architecture": platform.machine(),
            "python": platform.python_version(),
            **{package: version(package) for package in ("mcp", "opencv-python-headless", "numpy")},
        }
        report = json.dumps(trace, indent=2)
        (destination / "mcp.json").write_text(report, encoding="utf-8")
        print(report)
        print(f"Files in {destination}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path.cwd())
    asyncio.run(main(parser.parse_args().output.resolve()))
