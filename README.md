# PocketFluor

**See how an autofocus scan chose its result.** PocketFluor saves each frame the software scores, the position it selects, and a fresh frame captured after returning to that position.

![The first simulated frame and the fresh capture at the best-scoring step](demo/focus-comparison.png)

In the PC demo, Codex called `get_status` and `autofocus` through the Model Context Protocol (MCP). The simulated stage completed a nine-position sweep and returned to **+1**, the highest-scoring step in the run. The browser replay lets you select any step and inspect the corresponding synthetic frame.

[Demo video](demo/autofocus.mp4) · [MCP run log](demo/evidence/mcp-llm.json) · [Full replay screen](demo/replay.png) · [日本語](docs/README.ja.md)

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

The saved [Codex run](demo/evidence/mcp-llm.json) records a maximum score of **9,137.817**. The score measures image detail within the synthetic target.

## Run the tests

```sh
uv run --with "mcp>=1.12,<2" --with "numpy>=1.24,<3" --with "opencv-python-headless>=4.8,<5" python -m unittest discover -s tests -v
```

The [recorded run](demo/evidence/test-log.txt) passed all five tests, including MCP argument rejection and a checkerboard test that places the focus peak at each of the nine positions.

Reproduction environment for the saved run: Windows, Python 3.14.6, OpenCV 4.14.0.94, NumPy 2.5.5 and MCP SDK 1.30.0.

## Hardware references

The replay uses the main-body model of the **OpenFlexure Microscope v7.0.0-beta6** by Richard Bowman, Julian Stirling and the OpenFlexure Community (CERN-OHL-S-2.0). The MCP tools, focus recording and browser replay are PocketFluor's contribution. See [third-party notices](THIRD_PARTY.md).

The [parts and PCBWay ordering guide](docs/SOURCING.md) covers the OpenFlexure low-cost transmitted-light reference build in Japan. The [Fusion enclosure study](cad/README.md) documents PocketFluor Rev B.
