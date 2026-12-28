"""
Outplayed Whole-Match Ingestion Pipeline (Kei OS // RadiCalzMad)
Reads Outplayed's latest backup matches_0.json, trims every kill/death highlight
tightly while keeping chronological flow, normalizes to 1080p60 BT.709 H.264 on Y:,
and emits exact timeline JSON manifests for Remotion's MatchRecap16x9 composition.
"""

import argparse
import json
import os
import subprocess
import time
from datetime import datetime
from pathlib import Path

from video_encode import h264_encode_args

BACKUP_ROOT = Path(r"Y:\Videos\Outplayed\Outplayed\outplayed-backup")
LIVE_LOG_DIR = Path(os.environ.get("LOCALAPPDATA", "")) / "Overwolf" / "Log" / "Apps" / "Outplayed"
OUT_CLIPS_DIR = Path(r"Y:\valorant-work\clips")
TEMP_DIR = Path(r"Y:\valorant-work\tmp_op")

# Only map verified codenames; unknown ones stay uppercase raw until visually verified.
AGENT_NAMES = {
    "Paprika_PC_C": "HUSH",   # Agent 31 — visually verified in M03 broadcast chat (Outplayed shows UNKNOWN)
    "Vampire_PC_C": "REYNA",  # Verified in M11
    "Deadeye_PC_C": "CHAMBER", # Verified in M01
    "Wushu_PC_C": "JETT",
    "Pandemic_PC_C": "VIPER",
    "Sprinter_PC_C": "NEON",
    "Stealth_PC_C": "YORU",
    "Sarge_PC_C": "BRIMSTONE",
    "Hunter_PC_C": "SOVA",
    "Thorne_PC_C": "SAGE",
    "Phoenix_PC_C": "PHOENIX",
    "Guide_PC_C": "SKYE",
    "Killjoy_PC_C": "KILLJOY",
    "Gumshoe_PC_C": "CYPHER",
    "Grenadier_PC_C": "KAY/O",
    "Mage_PC_C": "HARBOR",
    "AggroBot_PC_C": "GEKKO",
    "Cable_PC_C": "DEADLOCK",
    "Sequoia_PC_C": "ISO",
    "BountyHunter_PC_C": "FADE",
    "Clay_PC_C": "RAZE",
    "Breach_PC_C": "BREACH",
    "Wraith_PC_C": "OMEN",
    "Smonk_PC_C": "CLOVE",
    "Veto_PC_C": "VYSE",
    "Terra_PC_C": "TEJO",
    "Nox_PC_C": "WAYLAY",
}

MAP_NAMES = {
    "Infinity": "ABYSS",      # Verified from M03/M09 frames
    "Juliett": "SUNSET",      # Verified from M11 frame
    "Triad": "HAVEN",         # Verified from M01 frame
    "Jam": "LOTUS",           # Verified from M02 frame
    "Duality": "BIND",        # Verified from M07 frame
    "Ascent": "ASCENT",
    "Foxtrot": "BREEZE",
    "Port": "ICEBOX",
    "Bonsai": "SPLIT",
    "Canyon": "FRACTURE",
    "Pitt": "PEARL",
    "Rook": "CORRODE",        # Verified from M10 frame + Riot codename
    "Plummet": "SUMMIT",      # Verified from M08 frame + Riot codename
}

# Maps with lethal fall ledges where deaths need extra pre-roll to show the slip/jump.
FALL_HAZARD_MAPS = {"ABYSS"}

NON_COMP_MODES = {"deathmatch", "hurm", "spikerush", "ggteam", "onefa", "snowball", "swiftplay", "range", "custom"}
NON_COMP_QUEUES = {"deathmatch", "hurm", "spikerush", "ggteam", "onefa", "snowball", "swiftplay", "unrated", "custom"}


def is_comp_eligible_match(match: dict, min_duration_min: float = 18.0) -> tuple[bool, str]:
    """Reject Deathmatch/TDM/Swiftplay/Spike Rush/non-bomb matches using Outplayed metadata."""
    if match.get("isDummy"):
        return False, "dummy entry"
    info = match.get("info") or {}
    mc = info.get("matchContext") or {}
    gm = str(mc.get("gameMode") or info.get("gameMode") or "").strip().lower()
    qid = str(mc.get("queueId") or "").strip().lower()
    if gm != "bomb":
        return False, f"gameMode={gm or 'none'} (only 'bomb' 5v5 allowed)"
    if qid and qid in NON_COMP_QUEUES:
        return False, f"queueId={qid} (non-competitive queue)"
    dur_min = ((match.get("endTime") or 0) - (match.get("startTime") or 0)) / 60000.0
    if dur_min > 0 and dur_min < min_duration_min:
        return False, f"duration={dur_min:.1f}m < {min_duration_min:.0f}m (likely Swiftplay/DM/short mode)"
    return True, f"bomb/{qid or 'queue-unknown'} ({dur_min:.1f}m)"


def find_latest_matches_json() -> Path:
    backups = sorted(BACKUP_ROOT.glob("library-*/matches_0.json"), reverse=True)
    if not backups:
        raise FileNotFoundError(f"No matches_0.json found under {BACKUP_ROOT}")
    return backups[0]


def load_live_log_matches() -> list[dict]:
    """Parse completed matches directly from Overwolf's live Outplayed background*.log."""
    if not LIVE_LOG_DIR.exists():
        return []
    found: dict[str, dict] = {}
    for lf in sorted(LIVE_LOG_DIR.glob("background*.log")):
        try:
            text = lf.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for line in text.splitlines():
            marker = "Match was added to session "
            if marker not in line:
                continue
            try:
                obj = json.loads(line.split(marker, 1)[1])
            except Exception:
                continue
            key = str(obj.get("id") or "")
            if key:
                found[key] = obj
    return sorted(found.values(), key=lambda m: m.get("startTime") or 0)


def load_all_matches() -> tuple[list[dict], str]:
    """Merge latest outplayed-backup matches_0.json + any newer live-log-only matches."""
    jpath = find_latest_matches_json()
    backup_matches = json.loads(jpath.read_text(encoding="utf-8"))
    seen_ids = {str(m.get("id")) for m in backup_matches if m.get("id")}
    seen_mids = {
        str(((m.get("info") or {}).get("matchContext") or {}).get("matchId"))
        for m in backup_matches
        if ((m.get("info") or {}).get("matchContext") or {}).get("matchId")
    }
    added = 0
    merged = list(backup_matches)
    for lm in load_live_log_matches():
        lid = str(lm.get("id") or "")
        lmid = str(((lm.get("info") or {}).get("matchContext") or {}).get("matchId") or "")
        if (lid and lid in seen_ids) or (lmid and lmid in seen_mids):
            continue
        merged.append(lm)
        if lid:
            seen_ids.add(lid)
        if lmid:
            seen_mids.add(lmid)
        added += 1
    summary = f"backup={jpath.parent.name} ({len(backup_matches)}) + live_logs={added}"
    return merged, summary


def probe_duration(path: str) -> float:
    r = subprocess.run(
        ["ffprobe", "-v", "quiet", "-show_entries", "format=duration", "-of", "default=nk=1:nw=1", path],
        capture_output=True, text=True
    )
    try:
        return float(r.stdout.strip())
    except Exception:
        return 0.0


def build_windows(events: list[dict], clip_dur: float, pre_kill: float, post_kill: float, pre_death: float, post_death: float) -> list[tuple[float, float]]:
    raw = []
    for ev in events:
        etype = ev.get("type")
        if etype not in ("kill", "death"):
            continue
        t = float(ev.get("time", 0.0)) / 1000.0
        if etype == "kill":
            s, e = max(0.0, t - pre_kill), min(clip_dur, t + post_kill)
        else:
            s, e = max(0.0, t - pre_death), min(clip_dur, t + post_death)
        if e - s >= 0.6:
            raw.append((s, e))
    if not raw:
        return []
    raw.sort()
    merged = [raw[0]]
    for s, e in raw[1:]:
        ps, pe = merged[-1]
        if s <= pe + 1.8:  # Merge close events inside same fight
            merged[-1] = (ps, max(pe, e))
        else:
            merged.append((s, e))
    return merged


def process_match(
    m_idx: int,
    match: dict,
    pre_kill: float,
    post_kill: float,
    pre_death: float,
    post_death: float,
    keep_deaths: bool,
    fall_map_extra_pre_death: float = 1.5,
    tag_override: str | None = None,
) -> dict:
    t0 = time.time()
    tag = tag_override or f"M{m_idx:02d}"
    info = match.get("info") or {}
    mc = info.get("matchContext") or {}
    agent_raw = info.get("agentKey", "")
    map_raw = mc.get("map", "")
    agent = AGENT_NAMES.get(agent_raw, agent_raw.replace("_PC_C", "").upper())
    map_name = MAP_NAMES.get(map_raw, map_raw.upper())
    effective_pre_death = pre_death + (fall_map_extra_pre_death if map_name in FALL_HAZARD_MAPS else 0.0)
    is_victory = bool(info.get("isVictory"))
    ts_ms = match.get("startTime", 0)
    date_str = datetime.fromtimestamp(ts_ms / 1000.0).strftime("%Y-%m-%d") if ts_ms else "2026-12-22"

    OUT_CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    seg_dir = TEMP_DIR / tag
    seg_dir.mkdir(parents=True, exist_ok=True)
    # Clean old segments for this match
    for old in seg_dir.glob("seg_*.mp4"):
        old.unlink()

    medias = match.get("medias") or []
    seg_paths = []
    timeline_events = []
    cursor_sec = 0.0
    k_total = 0
    d_total = 0
    fight_bursts = []

    print(
        f"\n=== INGEST {tag}: {agent} @ {map_name} ({'WIN' if is_victory else 'LOSS'}) | "
        f"{len(medias)} clips | death window -{effective_pre_death:.1f}s/+{post_death:.1f}s ===",
        flush=True,
    )

    for c_idx, md in enumerate(medias):
        src = md.get("path", "")
        if not src or not Path(src).exists():
            print(f"  [SKIP missing] {Path(src).name}", flush=True)
            continue
        dur = probe_duration(src)
        if dur < 1.0:
            continue
        evs = sorted(
            [e for e in (md.get("events") or []) if e.get("type") in ("kill", "death")],
            key=lambda x: float(x.get("time", 0.0)),
        )
        # Filter out solo-death clips only if requested
        has_kill = any(e["type"] == "kill" for e in evs)
        if not has_kill and not keep_deaths:
            continue

        windows = build_windows(evs, dur, pre_kill, post_kill, effective_pre_death, post_death)
        for w_idx, (ws, we) in enumerate(windows):
            wdur = we - ws
            seg_out = seg_dir / f"seg_{c_idx:03d}_{w_idx:02d}.mp4"
            # Use 0:a:0 (Desktop = full-system mix with game + discord + mic), limited cleanly
            cmd = [
                "ffmpeg", "-y", "-v", "quiet",
                "-ss", f"{ws:.3f}", "-t", f"{wdur:.3f}",
                "-i", src,
                "-map", "0:v:0", "-map", "0:a:0",
                "-vf", "fps=60,scale=1920:1080,eq=contrast=1.06:saturation=1.14:brightness=0.01,format=yuv420p",
                "-af", "acompressor=threshold=-20dB:ratio=2.8:attack=5:release=120:makeup=1.5,alimiter=limit=0.92",
                *h264_encode_args(cq=19, preset="p4"),
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                str(seg_out),
            ]
            res = subprocess.run(cmd)
            if res.returncode != 0:
                print(f"  [ERR] ffmpeg failed on {seg_out.name}", flush=True)
                continue
            actual_dur = probe_duration(str(seg_out))
            seg_paths.append(seg_out)

            # Collect events falling in this window
            burst_kills = 0
            for e in evs:
                et = float(e["time"]) / 1000.0
                if ws - 0.05 <= et <= we + 0.05:
                    rel_t = max(0.0, min(actual_dur - 0.05, et - ws))
                    global_t = round(cursor_sec + rel_t, 2)
                    if e["type"] == "kill":
                        k_total += 1
                        burst_kills += 1
                        timeline_events.append({"t": global_t, "type": "kill", "k": k_total, "d": d_total})
                    else:
                        d_total += 1
                        timeline_events.append({"t": global_t, "type": "death", "k": k_total, "d": d_total})
            if burst_kills >= 2:
                fight_bursts.append({
                    "t": round(cursor_sec + 0.4, 2),
                    "endT": round(cursor_sec + actual_dur, 2),
                    "label": "5K ACE!" if burst_kills >= 5 else f"{burst_kills}K BURST",
                    "kills": burst_kills,
                })
            cursor_sec += actual_dur

    if not seg_paths:
        raise RuntimeError(f"No segments encoded for {tag}")

    concat_list = seg_dir / "concat.txt"
    concat_list.write_text("\n".join(f"file '{p.as_posix()}'" for p in seg_paths), encoding="utf-8")
    out_mp4 = OUT_CLIPS_DIR / f"op_{tag}.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "quiet", "-f", "concat", "-safe", "0", "-i", str(concat_list), "-c", "copy", "-movflags", "+faststart", str(out_mp4)],
        check=True,
    )
    final_dur = probe_duration(str(out_mp4))
    mb = out_mp4.stat().st_size / (1024 * 1024)

    kills_stat = int(info.get("killCount", k_total))
    deaths_stat = int(info.get("deathCount", d_total))
    assists_stat = int(info.get("assistCount", 0))
    hs_stat = int(info.get("headshotCount", 0))
    clutches_stat = int(info.get("clutchCount", 0))
    hs_pct = round((hs_stat / max(1, kills_stat)) * 100)

    manifest = {
        "matchId": tag,
        "date": date_str,
        "agent": agent,
        "map": map_name,
        "isVictory": is_victory,
        "videoFile": f"y_clips/op_{tag}.mp4",
        "videoDurSec": round(final_dur, 2),
        "outroSec": 6.4,
        "totalDurSec": round(final_dur + 6.4, 2),
        "stats": {
            "kills": kills_stat,
            "deaths": deaths_stat,
            "assists": assists_stat,
            "headshots": hs_stat,
            "hsPct": hs_pct,
            "clutches": clutches_stat,
        },
        "events": timeline_events,
        "bursts": fight_bursts,
    }
    out_json = OUT_CLIPS_DIR / f"op_{tag}.json"
    out_json.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # Cleanup temp segments to keep Y: neat
    for p in seg_paths:
        p.unlink(missing_ok=True)
    concat_list.unlink(missing_ok=True)

    print(
        f"[OK] {tag} -> {out_mp4.name} | {final_dur:.1f}s ({mb:.1f} MB) | "
        f"events K={k_total}/{kills_stat} D={d_total}/{deaths_stat} | bursts={len(fight_bursts)} | {time.time()-t0:.1f}s",
        flush=True,
    )
    return manifest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--matches", nargs="*", help="Match indices like M03 M11")
    parser.add_argument("--pre-kill", type=float, default=2.2)
    parser.add_argument("--post-kill", type=float, default=1.5)
    parser.add_argument("--pre-death", type=float, default=4.5, help="Lead-in seconds before deaths (shows how you died)")
    parser.add_argument("--post-death", type=float, default=1.8, help="Tail seconds after deaths (reaction/killfeed)")
    parser.add_argument("--fall-map-extra-pre-death", type=float, default=1.5, help="Extra pre-death seconds on fall-hazard maps (e.g. Abyss)")
    parser.add_argument("--skip-solo-deaths", action="store_true")
    parser.add_argument("--tag-override", type=str, default=None, help="Custom output tag (single match only, prevents index collisions)")
    parser.add_argument("--allow-non-comp", action="store_true", help="Bypass bomb/comp-only filter (blocks Deathmatch by default)")
    parser.add_argument("--cpu", action="store_true", help="Force CPU libx264 encoding instead of NVENC")
    args = parser.parse_args()
    if args.cpu:
        os.environ["FORCE_CPU_ENCODE"] = "1"

    data, source_summary = load_all_matches()
    print(f"Using sources: {source_summary}", flush=True)

    if args.list or not args.matches:
        for i, m in enumerate(data):
            if m.get("isDummy"):
                continue
            inf = m.get("info") or {}
            mc = inf.get("matchContext") or {}
            meds = m.get("medias") or []
            present = sum(1 for md in meds if Path(md.get("path", "")).exists())
            ok_comp, comp_why = is_comp_eligible_match(m)
            tag_mode = "COMP?" if ok_comp else f"SKIP:{comp_why}"
            print(
                f"M{i:02d} | {tag_mode:18s} | {'WIN' if inf.get('isVictory') else 'LOSS':4s} | {present:2d}/{len(meds):2d} | "
                f"{AGENT_NAMES.get(inf.get('agentKey',''), inf.get('agentKey','')):8s} @ {MAP_NAMES.get(mc.get('map',''), mc.get('map','')):8s} | "
                f"K/D/A={inf.get('killCount')}/{inf.get('deathCount')}/{inf.get('assistCount')} HS={inf.get('headshotCount')} C={inf.get('clutchCount')}"
            )
        return

    for mstr in args.matches:
        idx = int(mstr.upper().lstrip("M"))
        ok_comp, comp_why = is_comp_eligible_match(data[idx])
        if not ok_comp and not args.allow_non_comp:
            print(f"[SKIP_NON_COMP] M{idx:02d}: {comp_why} (pass --allow-non-comp to override)", flush=True)
            continue
        process_match(
            idx, data[idx],
            args.pre_kill, args.post_kill,
            args.pre_death, args.post_death,
            keep_deaths=not args.skip_solo_deaths,
            fall_map_extra_pre_death=args.fall_map_extra_pre_death,
            tag_override=args.tag_override if len(args.matches) == 1 else None,
        )


if __name__ == "__main__":
    main()
