"""Export the editable 48 fps side-view example. Other cast members need their own rig."""

import argparse
import json
from pathlib import Path

from videoart.hybrid import SEGMENTS, JOINTS, export


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("track", type=Path)
    cli.add_argument("action", choices=list(SEGMENTS))
    cli.add_argument("--frames", type=int, required=True)
    cli.add_argument("--offset", type=int, default=0)
    args = cli.parse_args()
    export(args.track, args.action, args.frames, args.offset)
    walking = args.action in ("walk", "run")
    print(
        json.dumps(
            dict(
                driver="pencil",
                walking=walking,
                joint_groups=JOINTS,
                sources=[args.track.name],
                intervals=[args.track.with_suffix(".npy").name] if walking else [],
            ),
            indent=2,
        )
    )
