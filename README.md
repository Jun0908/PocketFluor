# PocketFluor

PocketFluor is a microscope autofocus demo controlled through the Model Context Protocol (MCP). It scores nine synthetic frames, returns the simulated Z stage to the sharpest position, captures a fresh frame and saves a record that can be replayed offline.

![Replay of the autofocus run, showing the simulated OpenFlexure stage, the selected frame and the sharpness curve](demo/replay.png)

[Demo video](demo/autofocus.mp4) · [Saved MCP tool calls](demo/evidence/mcp-llm.json) · [Hardware sourcing in Japan](docs/SOURCING.md) · [日本語](docs/README.ja.md)

## Reproduce the PC demo

Use a PC, a web browser, and [uv](https://docs.astral.sh/uv/getting-started/installation/). The scripts use Python 3.11 or later. The first run downloads Python packages. The simulator generates its own camera frames and runs without a microscope, an Arduino or an LLM account.

Download or clone the repository and open a terminal in its root directory.

```sh
uv run --script examples/check_focus.py --output runs
```

The MCP test client calls `get_status` and `autofocus`. It prints the selected and returned positions and the path to the output directory. Open the local copy of [demo/replay.html](demo/replay.html) in a web browser. Choose **Load run** and select `run.json` inside the new `runs/focus-…` directory. Choose **Replay scan** to watch the nine steps or select a point in the curve to inspect its frame.

The run directory contains `run.json` with the nine scan frames and the new capture after returning, `mcp.json` with the tool responses and record hash, and `comparison.png` with the first and selected frames.

## Run autofocus from an LLM

On Windows with an authenticated [Codex CLI](https://developers.openai.com/codex/cli/) and PowerShell 7, run:

```powershell
./examples/run_llm_demo.ps1
```

The script launches Codex with a PocketFluor MCP server for that invocation. The model checks the simulation state and requests autofocus. Load the resulting `run.json` from the printed path. For another stdio-capable MCP client, use `uv` as the command, with `run --script /absolute/path/to/mcp/focus_demo.py --simulate --serve` as its arguments. Set the script path to the copy on your machine.

Try asking: “Check that PocketFluor is in simulation mode, find the sharpest view, and report where it returned.”

## How it works

1. The local MCP server exposes `get_status()` and `autofocus()` in simulation mode.
2. The autofocus worker sweeps steps −4 through +4. For each frame, it converts the central half of the image in each dimension to grayscale and scores it with the variance of the Laplacian.
3. The worker returns to the step with the highest score and captures another frame. A JSON record stores both the focus curve and the images. A local HTML page replays this record.

In the saved [Codex run](demo/evidence/mcp-llm.json), the sharpest view was at **+1**, with a score of **9,137.817**. The simulator finished the nine-position sweep and then returned to **+1**. The positions are simulation steps. The score measures image detail in this synthetic target.

## Run the tests

```sh
uv run --with "mcp>=1.12,<2" --with "numpy>=1.24,<3" --with "opencv-python-headless>=4.8,<5" python -m unittest discover -s tests -v
```

The [recorded run](demo/evidence/test-log.txt) passed all five tests, including MCP argument rejection and a checkerboard test that places the focus peak at each of the nine positions.

Reproduction environment for the saved run: Windows, Python 3.14.6, OpenCV 4.14.0.94, NumPy 2.5.5 and MCP SDK 1.30.0.

## Hardware resources

The [Japan sourcing guide](docs/SOURCING.md) lists parts and print ordering for the independent OpenFlexure v7.0.0-beta6 low-cost transmitted-light reference build. The [Fusion enclosure study](cad/README.md) documents an earlier PocketFluor mechanical design.

The microscope body in the replay is rendered from the OpenFlexure Microscope design by Richard Bowman, Julian Stirling and the OpenFlexure Community. See [third-party notices](THIRD_PARTY.md).
