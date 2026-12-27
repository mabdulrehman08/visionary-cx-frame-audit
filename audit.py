from argparse import ArgumentParser
from configparser import ConfigParser, Error
import json
from pathlib import Path

from PIL import Image


def load_map(path, expected_size):
    with Image.open(path) as image:
        if image.format != "PNG" or image.mode not in {"I;16", "I;16B"}:
            raise ValueError(f"{path.name}: expected a 16-bit grayscale PNG")
        if image.size != expected_size:
            raise ValueError(f"{path.name}: dimensions {image.size} != {expected_size}")
        return image.get_flattened_data()


def audit(metadata):
    config = ConfigParser(interpolation=None)
    with metadata.open(encoding="utf-8") as stream:
        config.read_file(stream)
    frame = config["frame"]
    size = frame.getint("width"), frame.getint("height")
    if min(size) < 1:
        raise ValueError("frame dimensions must be positive")

    depth = load_map(metadata.with_name(metadata.stem + "-z.png"), size)
    state = load_map(metadata.with_name(metadata.stem + "-state.png"), size)
    flagged = sum(value != 0 for value in state)
    zero_unflagged = sum(z == 0 and flag == 0 for z, flag in zip(depth, state))
    usable = len(depth) - flagged - zero_unflagged
    return {
        "frame": frame.getint("framenumber"),
        "pixels": len(depth),
        "state_flagged": flagged,
        "zero_depth_unflagged": zero_unflagged,
        "usable_fraction": usable / len(depth),
    }


def main():
    parser = ArgumentParser(description="Audit a Visionary-S CX frame export")
    parser.add_argument("metadata", type=Path)
    parser.add_argument("--min-usable", type=float, default=0.95)
    args = parser.parse_args()
    if not 0 <= args.min_usable <= 1:
        parser.error("--min-usable must be between 0 and 1")
    try:
        report = audit(args.metadata)
    except (OSError, Error, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(report, indent=2))
    return int(report["usable_fraction"] < args.min_usable)


if __name__ == "__main__":
    raise SystemExit(main())
