r"""
Outplayed Non-Bomb Clip Pruner (Kei OS // RadiCalzMad)
Reads BOTH outplayed-backup/library-*/matches_0.json AND Overwolf's live
Outplayed background*.log so brand-new Deathmatch / TDM / Spike Rush /
Swiftplay / Escalation clips are caught immediately without waiting for backup.

Dry-run by default. Pass --delete to actually remove flagged MP4s (and their
matching Thumbnails/*.jpg). NEVER deletes 'bomb' matches or unlogged live clips.
"""

import argparse
from datetime import datetime
from pathlib import Path

from ingest_outplayed import AGENT_NAMES, MAP_NAMES, load_all_matches


NON_BOMB_MODES = {
    "deathmatch",
    "hurm",        # Team Deathmatch
    "spikerush",
    "ggteam",      # Escalation
    "onefa",       # Replication
    "snowball",
    "swiftplay",
    "range",
    "custom",
}

NON_BOMB_QUEUES = NON_BOMB_MODES | {"unrated"}


def classify_for_prune(match: dict, prune_unrated: bool = False) -> tuple[bool, str]:
    """Return (should_prune, reason) ONLY for positively identified non-comp/non-bomb matches."""
    if match.get("isDummy"):
        return False, "dummy"
    info = match.get("info") or {}
    mc = info.get("matchContext") or {}
    gm = str(mc.get("gameMode") or info.get("gameMode") or "").strip().lower()
    qid = str(mc.get("queueId") or "").strip().lower()
    if gm in NON_BOMB_MODES:
        return True, f"gameMode={gm}"
    if qid and (qid in NON_BOMB_MODES or (prune_unrated and qid == "unrated")):
        return True, f"queueId={qid}"
    if gm == "bomb":
        return False, "bomb"
    return False, f"unknown({gm or 'none'})"


def main():
    parser = argparse.ArgumentParser(description="Prune non-bomb/non-comp Outplayed clips (dry-run by default)")
    parser.add_argument("--delete", action="store_true", help="Actually delete flagged MP4s + thumbnails")
    parser.add_argument("--strict-comp-only", action="store_true", help="Also prune explicitly tagged queueId=unrated")
    args = parser.parse_args()

    matches, source_summary = load_all_matches()
    print(f"Loaded {len(matches)} matches ({source_summary})")

    targets: list[tuple[Path, str, str]] = []
    seen_paths: set[str] = set()

    for i, m in enumerate(matches):
        prune, reason = classify_for_prune(m, prune_unrated=args.strict_comp_only)
        if not prune:
            continue
        info = m.get("info") or {}
        mc = info.get("matchContext") or {}
        agent = AGENT_NAMES.get(info.get("agentKey", ""), info.get("agentKey", "?"))
        map_name = MAP_NAMES.get(mc.get("map", ""), mc.get("map", "?"))
        st = m.get("startTime") or 0
        dt = datetime.fromtimestamp(st / 1000.0).strftime("%Y-%m-%d %H:%M") if st else "?"
        label = f"M{i:02d} {dt} {agent}@{map_name} ({reason})"
        for md in m.get("medias") or []:
            mp = md.get("path")
            if not mp:
                continue
            p = Path(mp)
            key = str(p).lower()
            if p.exists() and key not in seen_paths:
                seen_paths.add(key)
                targets.append((p, label, reason))

    if not targets:
        print("[CLEAN] No non-bomb / Deathmatch clips found on disk.")
        return

    total_bytes = sum(p.stat().st_size for p, _, _ in targets)
    print(f"\nFound {len(targets)} non-bomb clip(s) totaling {total_bytes / 1048576:.1f} MB:")
    for p, label, _ in targets:
        print(f"  [{'DEL' if args.delete else 'DRY'}] {label} | {p.name} ({p.stat().st_size / 1048576:.1f} MB)")

    if not args.delete:
        print("\nDry-run only. Re-run with --delete to remove these files.")
        return

    removed = 0
    freed = 0
    for p, _, _ in targets:
        size = p.stat().st_size
        p.unlink()
        removed += 1
        freed += size
        thumb = p.parent / "Thumbnails" / f"{p.stem}.jpg"
        if thumb.exists():
            freed += thumb.stat().st_size
            thumb.unlink()
    print(f"\n[DELETED] {removed} clip(s) | Freed {freed / 1048576:.1f} MB")


if __name__ == "__main__":
    main()
