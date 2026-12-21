"""Bounded focus demonstration. This worker never drives physical actuators."""

import argparse
import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np


def focus_score(frame, channel="brightfield"):
    h, w = frame.shape[:2]
    center = frame[h // 4:3 * h // 4, w // 4:3 * w // 4]
    if channel == "brightfield":
        plane = cv2.cvtColor(center, cv2.COLOR_BGR2GRAY)
    else:
        plane = center[:, :, {"blue": 0, "green": 1, "red": 2}[channel]]
    return float(cv2.Laplacian(plane, cv2.CV_64F).var())


class SimulatedStage:
    positions = range(-4, 5)

    def __init__(self):
        self.position = self.positions.start
        target = np.full((240, 360, 3), 224, np.uint8)
        cv2.putText(target, "PocketFluor", (88, 116), cv2.FONT_HERSHEY_SIMPLEX,
                    0.93, (40, 40, 40), 2, cv2.LINE_AA)
        for x in range(96, 251, 4):
            cv2.line(target, (x, 135), (x, 157), (60, 60, 60), 1)
        self.target = target

    def move_to(self, position):
        if position not in self.positions:
            raise ValueError("Outside simulated travel range")
        self.position = position

    def capture(self):
        sigma = abs(self.position - 1) * 1.15
        if sigma == 0:
            return self.target.copy()
        return cv2.GaussianBlur(self.target, (0, 0), sigma)

    def scan(self):
        for position in self.positions:
            self.move_to(position)
            yield position, self.capture()


def camera_frames(index):
    camera = cv2.VideoCapture(index)
    try:
        if not camera.isOpened():
            raise RuntimeError(f"Cannot open camera {index}. Check the index and camera access.")
        start = time.monotonic()
        next_sample = start + 1.0
        for _ in range(9):
            while True:
                ok, frame = camera.read()
                if not ok or frame is None:
                    raise RuntimeError("Camera disconnected or returned an empty image.")
                now = time.monotonic()
                if now >= next_sample:
                    break
            yield round(now - start, 3), frame
            next_sample = now + 0.75
    finally:
        camera.release()


def save_png(path, frame):
    ok, data = cv2.imencode(".png", frame)
    if not ok:
        raise RuntimeError("PNG encoding failed.")
    path.write_bytes(data.tobytes())


def run_scan(directory, camera_index=None):
    stage = SimulatedStage() if camera_index is None else None
    samples = stage.scan() if stage else camera_frames(camera_index)
    rows = []
    best_score = -1
    for coordinate, frame in samples:
        score = focus_score(frame)
        if not rows:
            first = frame.copy()
        rows.append([coordinate, round(score, 3)])
        if score > best_score:
            best_score, best_coordinate, best = score, coordinate, frame.copy()
        if stage:
            save_png(directory / f"step{coordinate + 4}.png", frame)
    if len({row[1] for row in rows}) < 2:
        raise RuntimeError("NO_DETAIL: Focus scores are indistinguishable. Check target detail and vary focus.")
    if stage:
        stage.move_to(best_coordinate)
        best = stage.capture()
    save_png(directory / "best.png", best)
    panels = []
    for label, image in [("First", first), ("Selected", best)]:
        h, w = image.shape[:2]
        thumb = cv2.resize(image, (360, max(1, round(h * 360 / w))))
        panel = cv2.copyMakeBorder(thumb, 36, 0, 0, 0, cv2.BORDER_CONSTANT, value=(41, 40, 34))
        cv2.putText(panel, label, (12, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.65,
                    (250, 250, 250), 1, cv2.LINE_AA)
        panels.append(panel)
    save_png(directory / "comparison.png", cv2.hconcat(panels))
    result = {
        "mode": "simulation" if stage else "usb_manual_sweep",
        "coordinate": "simulated_step" if stage else "seconds_since_open",
        "selected_coordinate": best_coordinate,
        "returned_to_position": stage.position if stage else None,
        "best_score": round(best_score, 3), "samples": rows,
    }
    (directory / "scan.json").write_text(json.dumps(result, indent=2), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--camera", type=int)
    args = parser.parse_args()
    try:
        if args.camera is None:
            cv2.setNumThreads(1)
        run_scan(args.directory, args.camera)
    except (RuntimeError, OSError, cv2.error) as error:
        sys.exit(str(error))
