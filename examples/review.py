"""Demonstrate an anonymous panel. This example makes no model calls."""

import json

from meshbrief import blind, tally


def main() -> None:
    panel = blind(
        "An outdoor reading bench with a rain hood.",
        {
            "fold": "Create a 3D bench whose folded metal canopy returns into the rear legs.",
            "tile": "Create a 3D bench beneath a shallow tiled roof on two end frames.",
        },
    )

    # In a live comparison, send only this payload to a fresh reviewer for each position.
    requests = [{"instructions": panel["instructions"], "packet": p} for p in panel["packets"]]
    # These identical fixture rows exercise the tie path. Replace them with independent ballots.
    ballots = []
    for task in requests:
        packet = task["packet"]
        rows = {
            letter: {
                "fidelity": 8,
                "invention": 8,
                "composition": 8,
                "buildability": 8,
                "ready": True,
                "note": "Example row for an outdoor bench.",
            }
            for letter in packet["drafts"]
        }
        ballots.append(
            {
                "packet_id": packet["packet_id"],
                "rows": rows,
                "pick": "tie",
                "shape": "tie",
                "space": "tie",
                "color": "tie",
                "idea": "tie",
            }
        )
    report = tally(panel["key"], ballots)
    print(json.dumps({"decision": report["decision"], "readings": report["readings"]}))


if __name__ == "__main__":
    main()
