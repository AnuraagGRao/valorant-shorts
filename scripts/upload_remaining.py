import json
import sys
from pathlib import Path
from googleapiclient.errors import HttpError

sys.path.insert(0, r"z:\Coding\Weekend Stuff\valorant-shorts\scripts")
import youtube_upload as yu

OUT = Path(r"z:\Coding\Weekend Stuff\output\shorts")

REZERO_IDS = [
    "J_nKVKg87n8",
    "tHPY1pC9VvI",
    "hKjdwIasbxU",
    "8W0zl_hscF0",
    "ucoWe6xDQoI",
    "e4JOo_s4mJo",
]

VAL_REMAINING = [
    # Dec 15 Eggwick Trio
    {
        "file": OUT / "eggwick_3_aces_youtube_16x9.mp4",
        "title": "3 ACES IN ONE VIDEO (Haven, Bind & Lotus) // Valorant Highlights",
        "description": (
            "\"I'm so bad at this...\" into 3 Aces back-to-back across Haven, Bind, and Lotus.\n\n"
            "0:00 Cold Open\n"
            "0:07 Act 1 — Haven Clove 5K Ace\n"
            "0:26 Act 2 — Bind Elbow Menace 5K Ace\n"
            "0:54 Act 3 — Lotus Reyna 5K Ace\n\n"
            "#valorant #valorantace #valoranthighlights #radicalzmad"
        ),
        "tags": ["valorant", "valorant ace", "valorant highlights", "haven ace", "bind ace", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUT / "eggwick_haven_ace_short_9x16.mp4",
        "title": "\"I'M SO BAD AT THIS\" into HAVEN CLOVE ACE 💀 #shorts #valorant",
        "description": "Famous last words before locking a Haven Clove Ace. #valorant #shorts #clove #ace",
        "tags": ["valorant", "shorts", "valorant shorts", "clove ace", "haven ace", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUT / "eggwick_bind_ace_short_9x16.mp4",
        "title": "BIND ELBOW MENACE 5K ACE 🎯 #shorts #valorant",
        "description": "\"Where are the elbows?! Mark them!\" — Bind Clove 5K Ace. #valorant #shorts #bind #ace",
        "tags": ["valorant", "shorts", "valorant shorts", "bind ace", "clove ace", "radicalzmad"],
        "is_short": True,
    },
    # Nov 2-3 Polished Masters
    {
        "file": OUT / "radi_1v5_ace_velocity_master.mp4",
        "title": "1v5 ACE CLUTCH VELOCITY EDIT 🏆 (Ascent) #shorts #valorant",
        "description": "Velocity-ramped 1v5 Vandal Ace clutch on Ascent B Site. #valorant #shorts #1v5 #ace",
        "tags": ["valorant", "shorts", "valorant shorts", "1v5 clutch", "valorant ace", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUT / "i_fail_everyday_extended.mp4",
        "title": "I FAIL EVERY DAY 💀 Valorant Death Reel #shorts #valorant",
        "description": "When Valorant decides today is not your day. #valorant #shorts #valorantfunny #fail",
        "tags": ["valorant", "shorts", "valorant shorts", "valorant funny", "valorant fail", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUT / "corrode_all_kills_montage.mp4",
        "title": "CORRODE ALL KILLS MONTAGE 🔥 #shorts #valorant",
        "description": "Every frag stitched together from a Corrode match. #valorant #shorts #valorantmontage",
        "tags": ["valorant", "shorts", "valorant shorts", "valorant montage", "corrode", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUT / "ascent_multikill_montage.mp4",
        "title": "ASCENT MULTI-KILL MONTAGE ⚡ #shorts #valorant",
        "description": "Multi-kill highlight reel on Ascent. #valorant #shorts #valoranthighlights",
        "tags": ["valorant", "shorts", "valorant shorts", "ascent", "multikill", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUT / "abyss_multikill_montage.mp4",
        "title": "ABYSS MULTI-KILL MONTAGE 🎯 #shorts #valorant",
        "description": "Multi-kill highlight reel on Abyss. #valorant #shorts #abyss",
        "tags": ["valorant", "shorts", "valorant shorts", "abyss", "multikill", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUT / "corrode_rounds_montage.mp4",
        "title": "CORRODE MULTI-KILL ROUNDS 💀 #shorts #valorant",
        "description": "Back-to-back multi-kill rounds on Corrode. #valorant #shorts #corrode",
        "tags": ["valorant", "shorts", "valorant shorts", "corrode", "valorantclips", "radicalzmad"],
        "is_short": True,
    },
]


def main():
    yt = yu.get_youtube_service(yu.locate_client_secret(None))
    yu.verify_channel(yt, "RadiCalzMad")

    print("\n=== 1. PUBLISHING 6 PRIVATE REZERO VIDEOS ===")
    rz_results = []
    rz_error = None
    for vid in REZERO_IDS:
        try:
            resp = yt.videos().list(part="snippet,status", id=vid).execute()
            items = resp.get("items", [])
            if not items:
                print(f"[MISS] {vid}", flush=True)
                continue
            cur = items[0]
            title = cur["snippet"]["title"]
            st = cur["status"]
            st["privacyStatus"] = "public"
            st["selfDeclaredMadeForKids"] = False
            upd = yt.videos().update(part="status", body={"id": vid, "status": st}).execute()
            priv = upd["status"]["privacyStatus"]
            print(f"[PUBLIC] {vid} | priv={priv} | {title}", flush=True)
            rz_results.append({"id": vid, "privacy": priv, "title": title})
        except HttpError as e:
            rz_error = str(e)[:300]
            print(f"[RZ_SKIP] Cannot flip {vid} (needs youtube / force-ssl scope): {rz_error}", flush=True)
            break

    print("\n=== 2. UPLOADING REMAINING 9 VALORANT VIDEOS ===")
    val_results = []
    quota_hit = None
    for item in VAL_REMAINING:
        try:
            res = yu.upload_video(
                yt,
                video_path=item["file"],
                title=item["title"],
                description=item["description"],
                tags=item["tags"],
                privacy="public",
                is_short=item["is_short"],
            )
            val_results.append(res)
        except HttpError as e:
            msg = str(e)
            print(f"[STOP_HTTP] {item['file'].name}: {msg[:400]}", flush=True)
            quota_hit = {"file": item["file"].name, "error": msg[:400]}
            break

    summary = {"rezero_published": rz_results, "rezero_error": rz_error, "valorant_uploaded": val_results, "stopped_on": quota_hit}
    out_p = Path(r"z:\Coding\Weekend Stuff\valorant-shorts\secrets\remaining_upload_results.json")
    out_p.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"\nDONE_REMAINING: rz={len(rz_results)}/6, val={len(val_results)}/{len(VAL_REMAINING)}, stopped={quota_hit is not None}", flush=True)


if __name__ == "__main__":
    main()
