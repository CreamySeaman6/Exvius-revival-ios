#!/usr/bin/env python3
"""Container entry point.

serve                           run the game server (the default)
fetch-data                      download / update the game data
rotation [N]                    show this week's summon rotation (and the next N-1 weeks)
status                          show the save's status (asks the running server)
new-game                       reset the save and start over (asks the running server; keeps a backup)
convert-test                   add one duplicate of each kind the Convert screens treat differently (keeps
                                a backup); convert-test --undo puts that backup back
grant-items T:I:C [T:I:C ...]   add C of item (type T, id I) to the bag/important-items, once per entry
grant-tickets GROUP [COUNT]     add COUNT (default 1) of every F_TICKET_MST ticket in ticket group GROUP
grant-gil AMOUNT                credit AMOUNT Gil directly (not multiplied by EXVIUS_GIL_MULTIPLIER)
grant-units MASTER_ID [COUNT]    add COUNT (default 1) copies of a unit to the roster (same grant a
                                summon/reward uses; e.g. King Metal Minituar is 900020401)
grant-vision-card VC_ID [COUNT] [LEVEL]
                                add COUNT (default 1) copies of a Vision Card at LEVEL (default 1)
grant-series-points DOOR_ID [COUNT]
                                add COUNT (default 1) copies of a unit power-up "Door" reward (EX
                                points into that unit's own bank; ids in
                                source/server/content/series_point_rewards.json)
grant-trust INSTANCE_ID AMOUNT [CHANNEL]
                                add AMOUNT trust points (1000 = 100%) to one roster unit (INSTANCE_ID,
                                not a master_id -- use `status` or the Unit list to find it); CHANNEL
                                0 (default) = normal trust, 1 = NV/super trust on a 7-star unit.
                                Capped at the unit's own requirement; grants its Trust Master reward
                                once 100% is reached.
flush-mail                      deliver every content/replay_mails.json entry right now, ignoring the
                                replay's date gate. Repeatable: run it again for a fresh, receivable
                                copy of every mail -- it doesn't affect the normal schedule
"""

import json
import os
import shutil
import sys
import time
import urllib.request
from pathlib import Path

APP = Path(__file__).resolve().parent


def _local(path: str, body: bytes | None = None) -> dict:
    port = os.environ.get("FFBE_HTTP_PORT", "80")
    request = urllib.request.Request(
        f"http://127.0.0.1:{port}{path}",
        data=body,
        headers={"Content-Type": "application/json"} if body else {},
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except OSError as exc:
        raise SystemExit(
            f"the server is not answering ({exc}); is the container running?"
        )


def main(argv: list[str]) -> int:
    command, rest = (argv[0], argv[1:]) if argv else ("serve", [])
    if command == "serve":
        sys.path.insert(0, str(APP))
        import serve

        return serve.main()
    if command == "fetch-data":
        sys.path.insert(0, str(APP))
        import fetch_data

        return fetch_data.main(rest)
    if command == "rotation":
        sys.path.insert(0, str(APP))
        import serve

        serve.configure_engine()
        import replay

        if replay.enabled():
            return replay.main(["--weeks", rest[0] if rest else "1"])
        import gacha_rotation

        return gacha_rotation.main(["--weeks", rest[0] if rest else "1"])
    if command == "status":
        print(json.dumps(_local("/__exvius/status"), indent=1))
        return 0
    if command == "new-game":
        if "--yes" not in rest:
            print(
                "This erases the current save and starts the game over. "
                "A copy of the save is kept in server/state/backups/. Run again with --yes to continue."
            )
            return 1
        state = (
            Path(os.environ.get("FFBE_SERVER_ROOT", "/srv/ffbe/server-root")) / "state"
        )
        if state.is_dir():
            backup = state / "backups" / time.strftime("%Y%m%d-%H%M%S")
            backup.mkdir(parents=True, exist_ok=True)
            for item in state.iterdir():
                if item.is_file():
                    shutil.copy2(item, backup / item.name)
            print(f"saved a copy of the current save in {backup}")
        print(json.dumps(_local("/__exvius/new-game", b'{"confirm": true}'), indent=1))
        return 0
    if command == "convert-test":
        path = (
            "/__exvius/convert-test-undo"
            if "--undo" in rest
            else "/__exvius/convert-test"
        )
        print(
            json.dumps(_local(path, b'{"confirm": true}'), indent=1, ensure_ascii=False)
        )
        return 0
    if command == "grant-items":
        if not rest:
            print("Usage: grant-items TYPE:ID:COUNT [TYPE:ID:COUNT ...]")
            return 1
        rows = []
        for entry in rest:
            bits = entry.split(":")
            if len(bits) != 3 or not all(b.lstrip("-").isdigit() for b in bits):
                print(f"Bad entry {entry!r}; expected TYPE:ID:COUNT, all integers.")
                return 1
            rows.append([int(bits[0]), int(bits[1]), int(bits[2])])
        body = json.dumps({"confirm": True, "items": rows}).encode("utf-8")
        print(
            json.dumps(
                _local("/__exvius/grant-items", body), indent=1, ensure_ascii=False
            )
        )
        return 0
    if command == "grant-tickets":
        if not rest:
            print("Usage: grant-tickets GROUP_ID [COUNT]")
            return 1
        group_id, count = rest[0], int(rest[1]) if len(rest) > 1 else 1
        body = json.dumps(
            {"confirm": True, "group_id": group_id, "count": count}
        ).encode("utf-8")
        print(
            json.dumps(
                _local("/__exvius/grant-tickets", body), indent=1, ensure_ascii=False
            )
        )
        return 0
    if command == "grant-gil":
        if not rest or not rest[0].lstrip("-").isdigit():
            print("Usage: grant-gil AMOUNT")
            return 1
        body = json.dumps({"confirm": True, "amount": int(rest[0])}).encode("utf-8")
        print(
            json.dumps(
                _local("/__exvius/grant-gil", body), indent=1, ensure_ascii=False
            )
        )
        return 0
    if command == "grant-units":
        if not rest or not rest[0].lstrip("-").isdigit():
            print("Usage: grant-units MASTER_ID [COUNT]")
            return 1
        master_id, count = rest[0], int(rest[1]) if len(rest) > 1 else 1
        body = json.dumps(
            {"confirm": True, "master_id": master_id, "count": count}
        ).encode("utf-8")
        print(
            json.dumps(
                _local("/__exvius/grant-units", body), indent=1, ensure_ascii=False
            )
        )
        return 0
    if command == "grant-vision-card":
        if not rest or not rest[0].lstrip("-").isdigit():
            print("Usage: grant-vision-card VC_ID [COUNT] [LEVEL]")
            return 1
        vc_id = rest[0]
        count = int(rest[1]) if len(rest) > 1 else 1
        level = int(rest[2]) if len(rest) > 2 else 1
        body = json.dumps(
            {"confirm": True, "vc_id": vc_id, "count": count, "level": level}
        ).encode("utf-8")
        print(
            json.dumps(
                _local("/__exvius/grant-vision-card", body),
                indent=1,
                ensure_ascii=False,
            )
        )
        return 0
    if command == "grant-series-points":
        if not rest or not rest[0].lstrip("-").isdigit():
            print("Usage: grant-series-points DOOR_ID [COUNT]")
            return 1
        door_id, count = rest[0], int(rest[1]) if len(rest) > 1 else 1
        body = json.dumps({"confirm": True, "door_id": door_id, "count": count}).encode(
            "utf-8"
        )
        print(
            json.dumps(
                _local("/__exvius/grant-series-points", body),
                indent=1,
                ensure_ascii=False,
            )
        )
        return 0
    if command == "grant-trust":
        if len(rest) < 2 or not rest[1].lstrip("-").isdigit():
            print("Usage: grant-trust INSTANCE_ID AMOUNT [CHANNEL]")
            return 1
        instance_id, amount = rest[0], int(rest[1])
        channel = int(rest[2]) if len(rest) > 2 else 0
        body = json.dumps(
            {
                "confirm": True,
                "instance_id": instance_id,
                "amount": amount,
                "channel": channel,
            }
        ).encode("utf-8")
        print(
            json.dumps(
                _local("/__exvius/grant-trust", body), indent=1, ensure_ascii=False
            )
        )
        return 0
    if command == "flush-mail":
        body = json.dumps({"confirm": True}).encode("utf-8")
        print(
            json.dumps(
                _local("/__exvius/flush-mail", body), indent=1, ensure_ascii=False
            )
        )
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
