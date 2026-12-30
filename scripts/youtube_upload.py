"""
YouTube Data API v3 CLI Uploader (Kei OS // RadiCalzMad)
Supports single-video uploads and batch uploads with OAuth2 Desktop Flow
(opens default browser — including Firefox — once and caches refresh token).
"""

import argparse
import glob
import json
import os
import sys
import time
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

SCOPES = [
    "https://www.googleapis.com/auth/youtube",
]

PROJECT_DIR = Path(__file__).resolve().parent.parent
SECRETS_DIR = PROJECT_DIR / "secrets"
SECRETS_DIR.mkdir(parents=True, exist_ok=True)
DEFAULT_CLIENT_SECRET = SECRETS_DIR / "client_secret.json"
DEFAULT_TOKEN = SECRETS_DIR / "youtube_token.json"

OUTPUT_SHORTS_DIR = Path(r"Z:\Coding\Weekend Stuff\output\shorts")

NOV_BATCH = [
    {
        "file": OUTPUT_SHORTS_DIR / "november_aces_and_chaos_16x9.mp4",
        "title": "0.80s LEFT 5K ACE & CHAOS // Valorant November Highlights",
        "description": (
            "Two 5K Aces, two 22HP/15HP pistol clutches, a 0.80s clock-beating Lotus Ace, "
            "and a 360 finish — all from November ShadowPlay 240fps clips.\n\n"
            "0:00 0.05s Defuse Pain\n"
            "0:07 22 HP Ghost 4K (Corrode)\n"
            "0:29 \"You Coward!\" Sunset Pistol 4K\n"
            "0:54 Ghost-Only 5K Ace\n"
            "1:18 0.80s Left Lotus 5K Ace\n"
            "1:48 360 Stinger\n\n"
            "#valorant #valoranthighlights #valorantclips #ace #radiant"
        ),
        "tags": ["valorant", "valorant highlights", "valorant ace", "valorant clutch", "valorant montage", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "nov_goty_5k_ace_short_9x16.mp4",
        "title": "0.80 SECONDS LEFT 5K ACE CLUTCH 🏆 #shorts #valorant",
        "description": "11-8 Lotus 5K Ace with 0.80s left on the clock. \"Game of the year edition bro!\" #valorant #shorts #valorantclips #ace",
        "tags": ["valorant", "shorts", "valorant shorts", "valorant ace", "valorant clutch", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "nov_ghost_5k_ace_short_9x16.mp4",
        "title": "GHOST ONLY 5K ACE 💀 No Rifle Needed #shorts #valorant",
        "description": "Clean Ghost-only 5K Ace (\"Reverse Ace!\"). #valorant #shorts #valorantclips #ace #ghost",
        "tags": ["valorant", "shorts", "valorant shorts", "valorant ace", "ghost ace", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "nov_pistol_coward_4k_short_9x16.mp4",
        "title": "15 HP PISTOL 4K + \"YOU COWARD!\" 😂 #shorts #valorant",
        "description": "Sunset pistol round 4K clutch at 15 HP inside the bubble. #valorant #shorts #valorantclips #valorantfunny",
        "tags": ["valorant", "shorts", "valorant shorts", "valorant funny", "pistol clutch", "radicalzmad"],
        "is_short": True,
    },
]

ACE_BATCH_1 = [
    {
        "file": OUTPUT_SHORTS_DIR / "beat_six_aces_each_kill_16x9.mp4",
        "title": "6 VALORANT ACES — EVERY SINGLE KILL (30 KILLS) // Beat-Synced Montage",
        "description": (
            "Zero skipped frags — every single kill (1/5 through 5/5) across 6 Valorant 5K Aces, beat-synced.\n\n"
            "0:00 Ace 1/6 — Split Sheriff-Only 5K\n"
            "0:25 Ace 2/6 — Corrode Elderflame Dragon Vandal 5K\n"
            "0:42 Ace 3/6 — Split Reyna Empress Phantom 5K\n"
            "1:07 Ace 4/6 — Ascent Neon Overdrive 5K\n"
            "1:29 Ace 5/6 — Lotus Reyna Empress 5K\n"
            "1:49 Ace 6/6 — Abyss Ghost to Vandal 5K\n\n"
            "#valorant #valorantace #valorantmontage #valorantclips #radiant"
        ),
        "tags": ["valorant", "valorant ace", "valorant montage", "valorant highlights", "ace compilation", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_split_sheriff_ace_9x16.mp4",
        "title": "SHERIFF ONLY 5K ACE IN 22 SECONDS 🎯 (All 5 Kills) #shorts #valorant",
        "description": "Every single kill 1/5 to 5/5 — Sheriff-only Reyna Empress 5K Ace on Split. #valorant #shorts #sheriff #ace",
        "tags": ["valorant", "shorts", "valorant shorts", "sheriff ace", "valorant ace", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_corrode_dragon_ace_9x16.mp4",
        "title": "ELDERFLAME DRAGON 5K ACE 🔥 4 Kills in 6 Seconds #shorts #valorant",
        "description": "Every kill 1/5 through 5/5 with the Elderflame Dragon Vandal finisher on Corrode. #valorant #shorts #ace #vandal",
        "tags": ["valorant", "shorts", "valorant shorts", "elderflame", "valorant ace", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_split_phantom_ace_9x16.mp4",
        "title": "REYNA EMPRESS PHANTOM 5K ACE 👑 (Every Kill 1/5 to 5/5) #shorts #valorant",
        "description": "Every kill 1/5 to 5/5 on Split — Mid pick, B Heaven carrier kill, Empress chain Ace. #valorant #shorts #reyna #ace",
        "tags": ["valorant", "shorts", "valorant shorts", "reyna ace", "valorant ace", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_ascent_neon_ace_9x16.mp4",
        "title": "NEON SPEED 5K ACE ON ASCENT ⚡ (All 5 Kills) #shorts #valorant",
        "description": "Every kill 1/5 through 5/5 — Top Mid opener, B Logs, slide double, full team wipe on Ascent. #valorant #shorts #neon #ace",
        "tags": ["valorant", "shorts", "valorant shorts", "neon ace", "valorant ace", "radicalzmad"],
        "is_short": True,
    },
]

ACE_BATCH_2 = [
    {
        "file": OUTPUT_SHORTS_DIR / "beat_batch2_aces_clutches_16x9.mp4",
        "title": "3 MORE ACES + 2 CLUTCHES — EVERY KILL SHOWN // Valorant Montage",
        "description": (
            "Lotus Empress 5K Ace, Abyss Ghost-to-Vandal 5K Ace, Bind Viper Pit 5K Ace, plus 1v4 Empress & 22 HP Ghost Clutches.\n\n"
            "0:00 Act 1 — Lotus Reyna Empress 5K Ace\n"
            "0:20 Act 2 — Abyss Ghost to Vandal 5K Ace\n"
            "0:40 Act 3 — Bind Viper's Pit 5K Ace\n"
            "1:04 Bonus 1 — Bind Empress 1v4 Clutch Defuse\n"
            "1:29 Bonus 2 — Corrode 22 HP Ghost 4K\n\n"
            "#valorant #valorantace #valorantclutch #valorantmontage #radiant"
        ),
        "tags": ["valorant", "valorant ace", "valorant clutch", "valorant montage", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_lotus_empress_ace_9x16.mp4",
        "title": "LOTUS REYNA EMPRESS 5K ACE 👑 (All 5 Kills) #shorts #valorant",
        "description": "Every single kill 1/5 to 5/5 — A Rubble double, carrier kill, Empress popped, Lotus 5K Ace. #valorant #shorts #reyna #ace",
        "tags": ["valorant", "shorts", "valorant shorts", "reyna ace", "lotus ace", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_abyss_empress_ace_9x16.mp4",
        "title": "GHOST TO VANDAL 5K ACE ON ABYSS 💀 (All 5 Kills) #shorts #valorant",
        "description": "Every kill 1/5 to 5/5 — Ghost double into Vandal pickup and defuse-bait 5K Ace on Abyss. #valorant #shorts #abyss #ace",
        "tags": ["valorant", "shorts", "valorant shorts", "abyss ace", "valorant ace", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_bind_viper_pit_ace_9x16.mp4",
        "title": "5K ACE INSIDE VIPER'S PIT ON BIND ☠️ (All 5 Kills) #shorts #valorant",
        "description": "Every kill 1/5 to 5/5 pushing straight through Viper's Pit on Bind A Site. #valorant #shorts #bind #ace",
        "tags": ["valorant", "shorts", "valorant shorts", "bind ace", "valorant ace", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_bind_empress_clutch_9x16.mp4",
        "title": "REYNA EMPRESS 1v4 CLUTCH DEFUSE 👑 (All 4 Kills) #shorts #valorant",
        "description": "Every kill 1/4 to 4/4 in a Bind A-Site Empress 1v4 clutch defuse. #valorant #shorts #clutch #reyna",
        "tags": ["valorant", "shorts", "valorant shorts", "1v4 clutch", "reyna clutch", "radicalzmad"],
        "is_short": True,
    },
]

ACE_BATCH_3 = [
    {
        "file": OUTPUT_SHORTS_DIR / "beat_dec_four_aces_16x9.mp4",
        "title": "4 DECEMBER ACES IN 98 SECONDS — EVERY KILL SHOWN // Valorant Montage",
        "description": (
            "All 4 December 2026 ShadowPlay 5K Aces back-to-back with every single kill 1/5 to 5/5 shown, plus the 22 HP Ghost 4K bonus.\n\n"
            "0:00 Ace 1/4 — 9-Second Split 5K (Phantom 4K + Classic Swap)\n"
            "0:14 Ace 2/4 — Dec 18 Sunset Clove 5K Ace\n"
            "0:34 Ace 3/4 — Dec 15 Lotus Clove 5K Ace\n"
            "0:57 Ace 4/4 — Dec 8 Pearl Clove 5K Ace\n"
            "1:16 Bonus — Corrode 22 HP Ghost 4K\n\n"
            "#valorant #valorantace #valorantmontage #valorantclips #radiant"
        ),
        "tags": ["valorant", "valorant ace", "valorant montage", "valorant highlights", "clove ace", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_dec08_9sec_ace_9x16.mp4",
        "title": "9-SECOND 5K ACE (0 Ammo Classic Swap) ⚡ #shorts #valorant",
        "description": "4 kills with the Phantom until 0/30, instant Classic swap for the 5K Ace in 9 seconds. #valorant #shorts #ace #classic",
        "tags": ["valorant", "shorts", "valorant shorts", "fast ace", "valorant ace", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_dec18_sunset_clove_ace_9x16.mp4",
        "title": "CLOVE SMOKE SPRAY 5K ACE ON SUNSET 🔥 (All 5 Kills) #shorts #valorant",
        "description": "Every single kill 1/5 to 5/5 — Sunset Clove Phantom 5K Ace. #valorant #shorts #clove #ace",
        "tags": ["valorant", "shorts", "valorant shorts", "clove ace", "sunset ace", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_dec15_lotus_clove_ace_9x16.mp4",
        "title": "LOTUS CLOVE 5K ACE 👑 (Every Kill 1/5 to 5/5) #shorts #valorant",
        "description": "Every single kill 1/5 to 5/5 — B Main to Pillars, Meddle swing, Lotus 5K Ace. #valorant #shorts #lotus #ace",
        "tags": ["valorant", "shorts", "valorant shorts", "lotus ace", "clove ace", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_dec08_pearl_clove_ace_9x16.mp4",
        "title": "PEARL CLOVE 5K ACE 🎯 (All 5 Kills) #shorts #valorant",
        "description": "Every single kill 1/5 to 5/5 on Pearl with Clove. #valorant #shorts #pearl #ace",
        "tags": ["valorant", "shorts", "valorant shorts", "pearl ace", "clove ace", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_corrode_22hp_ghost_4k_9x16.mp4",
        "title": "SURVIVED ON 22 HP FOR THE GHOST 4K 😱 #shorts #valorant",
        "description": "\"Help me!\" — survived on 22 HP and clutched the Ghost 4K on Corrode. #valorant #shorts #ghost #clutch",
        "tags": ["valorant", "shorts", "valorant shorts", "ghost 4k", "valorant clutch", "radicalzmad"],
        "is_short": True,
    },
]

ACE_BATCH_4 = [
    {
        "file": OUTPUT_SHORTS_DIR / "beat_26_vault_aces_16x9.mp4",
        "title": "APR–AUG 2026 VAULT HIGHLIGHTS — 3 ACES + 3 4K CLUTCHES // Valorant",
        "description": (
            "Untouched ShadowPlay highlights from April to August 2026 with minimal HUD and every kill synced.\n\n"
            "0:00 [2026-04-24] Reyna Empress 5K Ace Round Win\n"
            "0:32 [2026-04-28] 4K Pistol Clutch\n"
            "0:53 [2026-05-08] Reyna Empress 5K Ace (Spike Lost)\n"
            "1:21 [2026-05-08] 4K Sheriff Clutch Defuse\n"
            "1:46 [2026-05-25] Spectrum Phantom 5K Ace\n"
            "2:14 [2026-08-22] Sheriff 4K Clutch\n\n"
            "#valorant #valorantace #valorantclutch #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "valorant ace", "valorant clutch", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_26_apr24_ace_9x16.mp4",
        "title": "REYNA EMPRESS 5K ACE 👑 #shorts #valorant",
        "description": "Recorded: April 24, 2026 (2026-04-24). Every kill 1/5 to 5/5 in a Reyna Empress 5K Ace round win. #valorant #shorts #ace #reyna",
        "tags": ["valorant", "shorts", "valorant shorts", "valorant ace", "reyna ace", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_26_may08_ace_9x16.mp4",
        "title": "5K ACE BUT THE SPIKE EXPLODED 💀 #shorts #valorant",
        "description": "Recorded: May 8, 2026 (2026-05-08). Wiped all 5 enemies for the 5K Ace but ran out of time on the spike. #valorant #shorts #ace #valorantclips",
        "tags": ["valorant", "shorts", "valorant shorts", "valorant ace", "valorant funny", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_26_may25_ace_9x16.mp4",
        "title": "SPECTRUM PHANTOM 5K ACE 🎯 #shorts #valorant",
        "description": "Recorded: May 25, 2026 (2026-05-25). Picked up a Spectrum Phantom mid-round and closed out the 5K Ace. #valorant #shorts #ace #phantom",
        "tags": ["valorant", "shorts", "valorant shorts", "valorant ace", "spectrum phantom", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_26_may08_clutch_9x16.mp4",
        "title": "SHERIFF 4K CLUTCH DEFUSE 🏆 #shorts #valorant",
        "description": "Recorded: May 8, 2026 (2026-05-08). 4K Sheriff clutch and spike defuse. #valorant #shorts #clutch #sheriff",
        "tags": ["valorant", "shorts", "valorant shorts", "valorant clutch", "sheriff 4k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_26_aug22_clutch_9x16.mp4",
        "title": "CLEAN SHERIFF 4K CLUTCH ⚡ #shorts #valorant",
        "description": "Recorded: August 22, 2026 (2026-08-22). Crisp 4K Sheriff clutch round. #valorant #shorts #clutch #sheriff",
        "tags": ["valorant", "shorts", "valorant shorts", "sheriff clutch", "valorant 4k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_26_apr28_pistol_9x16.mp4",
        "title": "PISTOL ROUND 4K CLUTCH 🔥 #shorts #valorant",
        "description": "Recorded: April 28, 2026 (2026-04-28). Classic into Sheriff pickup 4K pistol round clutch. #valorant #shorts #pistol #clutch",
        "tags": ["valorant", "shorts", "valorant shorts", "pistol clutch", "valorant 4k", "radicalzmad"],
        "is_short": True,
    },
]

ACE_BATCH_5 = [
    {
        "file": OUTPUT_SHORTS_DIR / "beat_23_throwback_aces_16x9.mp4",
        "title": "2023 THROWBACK VAULT — 5 ACES + 2 HP 4K CLUTCH // Valorant",
        "description": (
            "Old 2023 ShadowPlay clips recovered from the archive — 5 full 5K Aces plus a 2 HP 4K clutch, dated per clip.\n\n"
            "0:00 [2023-10-20] 13-Second Neon 5K Ace\n"
            "0:18 [2023-10-21] Skye Chronovoid Vandal 5K Ace\n"
            "0:44 [2023-10-23] Yoru Chronovoid Vandal 5K Ace\n"
            "1:18 [2023-11-13] Yoru Vandal 5K Ace\n"
            "1:44 [2023-12-20] Neon Vandal + Overdrive 5K Ace\n"
            "2:10 [2023-10-09] 2 HP Yoru 4K Clutch\n\n"
            "#valorant #valorantthrowback #valorantace #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "valorant throwback", "valorant 2023", "valorant ace", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_23_oct20_ace_9x16.mp4",
        "title": "13-SECOND NEON 5K ACE (2023 Throwback) ⚡ #shorts #valorant",
        "description": "Recorded: October 20, 2023 (2023-10-20). Throwback 13-second Neon 5K Ace from the 2023 archive. #valorant #shorts #neon #ace",
        "tags": ["valorant", "shorts", "valorant shorts", "neon ace", "valorant 2023", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_23_oct21_ace_9x16.mp4",
        "title": "2023 SKYE VANDAL 5K ACE 🎯 #shorts #valorant",
        "description": "Recorded: October 21, 2023 (2023-10-21). Throwback Skye Chronovoid Vandal 5K Ace from the 2023 archive. #valorant #shorts #ace #valorant2023",
        "tags": ["valorant", "shorts", "valorant shorts", "valorant ace", "valorant 2023", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_23_oct23_ace_9x16.mp4",
        "title": "2023 YORU 5K ACE 👑 #shorts #valorant",
        "description": "Recorded: October 23, 2023 (2023-10-23). Throwback Yoru Dimensional Drift + Vandal 5K Ace from the 2023 archive. #valorant #shorts #yoru #ace",
        "tags": ["valorant", "shorts", "valorant shorts", "yoru ace", "valorant 2023", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_23_nov13_ace_9x16.mp4",
        "title": "2023 YORU RETAKE 5K ACE 🔥 #shorts #valorant",
        "description": "Recorded: November 13, 2023 (2023-11-13). Throwback Yoru 5K Ace from the 2023 archive. #valorant #shorts #yoru #ace",
        "tags": ["valorant", "shorts", "valorant shorts", "yoru ace", "valorant 2023", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_23_dec20_ace_9x16.mp4",
        "title": "2023 NEON OVERDRIVE 5K ACE ⚡ #shorts #valorant",
        "description": "Recorded: December 20, 2023 (2023-12-20). Throwback Vandal into Neon Overdrive 5K Ace from the 2023 archive. #valorant #shorts #neon #ace",
        "tags": ["valorant", "shorts", "valorant shorts", "neon ace", "valorant 2023", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_23_oct09_2hp_9x16.mp4",
        "title": "2 HP YORU 4K CLUTCH (2023 Throwback) 😱 #shorts #valorant",
        "description": "Recorded: October 9, 2023 (2023-10-09). Survived on 2 HP and closed out the 4K round win. #valorant #shorts #clutch #yoru",
        "tags": ["valorant", "shorts", "valorant shorts", "2hp clutch", "valorant 2023", "radicalzmad"],
        "is_short": True,
    },
]

ACE_BATCH_6 = [
    {
        "file": OUTPUT_SHORTS_DIR / "beat_cross_era_vault_16x9.mp4",
        "title": "2023 to 2026 VALORANT VAULT — 2 ACES + 4 CLUTCH ROUNDS // Minimal HUD",
        "description": (
            "Cross-era ShadowPlay vault highlights from 2023 through 2026 with minimal HUD and verified kill counters.\n\n"
            "0:00 [2025-06-08] Classic to Sheriff 5K Ace\n"
            "0:19 [2024-09-18] Icebox Yoru 5K Ace + Defuse\n"
            "0:47 [2026-04-28] Reyna Empress 4K Clutch Win\n"
            "1:16 [2026-11-03] Haven Reyna 4K Round Defuse Win\n"
            "1:42 [2023-10-15] Ascent 3K Flawless Round\n"
            "2:00 [2023-09-18] Bind Yoru 3K Win\n\n"
            "#valorant #valorantace #valorantclutch #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "valorant ace", "valorant highlights", "valorant clutch", "valorant throwback", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_25_jun08_ace_9x16.mp4",
        "title": "CLASSIC TO SHERIFF 5K ACE 🎯 (2025 Pistol Round) #shorts #valorant",
        "description": "Recorded: June 8, 2025 (2025-06-08). Classic triple into Sheriff double for the full 5K pistol round Ace. #valorant #shorts #ace #sheriff",
        "tags": ["valorant", "shorts", "valorant shorts", "valorant ace", "sheriff ace", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_24_sep18_ace_9x16.mp4",
        "title": "ICEBOX YORU 5K ACE + DEFUSE 👑 (2024 Throwback) #shorts #valorant",
        "description": "Recorded: September 18, 2024 (2024-09-18). Every single kill 1/5 to 5/5 plus the spike defuse win on Icebox. #valorant #shorts #yoru #ace",
        "tags": ["valorant", "shorts", "valorant shorts", "yoru ace", "icebox ace", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_26_apr28_clutch_win_9x16.mp4",
        "title": "EMPRESS 4K CLUTCH WIN THROUGH BLIND 🔥 #shorts #valorant",
        "description": "Recorded: April 28, 2026 (2026-04-28). Reyna Empress 4K finishing out a blind push for the round win (5K round). #valorant #shorts #reyna #clutch",
        "tags": ["valorant", "shorts", "valorant shorts", "reyna clutch", "valorant 4k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_26_nov03_defuse_9x16.mp4",
        "title": "HAVEN REYNA 4K ROUND + DEFUSE WIN 🏆 #shorts #valorant",
        "description": "Recorded: November 3, 2026 (2026-11-03). Closing 3 kills of a 4K round plus the spike defuse win on Haven. #valorant #shorts #haven #reyna",
        "tags": ["valorant", "shorts", "valorant shorts", "valorant defuse", "reyna 4k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_23_oct15_flawless_9x16.mp4",
        "title": "2023 ASCENT 3K FLAWLESS ROUND ⚡ #shorts #valorant",
        "description": "Recorded: October 15, 2023 (2023-10-15). Crisp 3K opener in a team Flawless round on Ascent. #valorant #shorts #valorant2023 #flawless",
        "tags": ["valorant", "shorts", "valorant shorts", "valorant 2023", "flawless", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "beat_23_sep18_yoru3k_9x16.mp4",
        "title": "2023 BIND YORU 3K WIN 💀 #shorts #valorant",
        "description": "Recorded: September 18, 2023 (2023-09-18). Throwback Bind Yoru Vandal 3K round win. #valorant #shorts #yoru #valorant2023",
        "tags": ["valorant", "shorts", "valorant shorts", "yoru", "valorant 2023", "radicalzmad"],
        "is_short": True,
    },
]

OUTPLAYED_BATCH_1 = [
    {
        "file": OUTPUT_SHORTS_DIR / "op_m03_hush_abyss_36k_16x9.mp4",
        "title": "I DROPPED 36 KILLS ON ABYSS — WIN OR LOSE? // Hush Full Match Recap",
        "description": (
            "Full match highlight recap (every kill + death, spoiler-free until the final reveal).\n"
            "Recorded: December 23, 2026 | Map: Abyss | Agent: Hush\n\n"
            "Jump straight in and see if 36 kills, 50% HS, and a clutch were enough to bring it home.\n\n"
            "#valorant #valoranthush #valorantabyss #valoranthighlights #radicalzmad"
        ),
        "tags": ["valorant", "hush", "abyss", "valorant full match", "36 kills", "valorant recap", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m11_reyna_sunset_22k_16x9.mp4",
        "title": "64% HEADSHOTS & 22 KILLS ON SUNSET — WIN OR LOSE? // Reyna Full Match Recap",
        "description": (
            "Full match highlight recap (every kill + death, spoiler-free until the final reveal).\n"
            "Recorded: December 23, 2026 | Map: Sunset | Agent: Reyna\n\n"
            "14 headshots out of 22 kills (64% HS) — watch to the end to see if it ended in Victory or Defeat.\n\n"
            "#valorant #valorantreyna #valorantsunset #valoranthighlights #radicalzmad"
        ),
        "tags": ["valorant", "reyna", "sunset", "valorant full match", "headshot", "valorant recap", "radicalzmad"],
        "is_short": False,
    },
]


OUTPLAYED_BATCH_2 = [
    {
        "file": OUTPUT_SHORTS_DIR / "op_m03_hush_abyss_36k_16x9.mp4",
        "title": "I DROPPED 36 KILLS ON ABYSS — WIN OR LOSE? // Hush Full Match Recap",
        "description": (
            "Full match highlight recap (every kill + death, spoiler-free until the final reveal).\n"
            "Recorded: December 23, 2026 | Map: Abyss | Agent: Hush\n\n"
            "Jump straight in and see if 36 kills, 50% HS, and a clutch were enough to bring it home.\n\n"
            "#valorant #valoranthush #valorantabyss #valoranthighlights #radicalzmad"
        ),
        "tags": ["valorant", "hush", "abyss", "valorant full match", "36 kills", "valorant recap", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m01_chamber_haven_30k_16x9.mp4",
        "title": "30 KILLS WITH CHAMBER ON HAVEN — WIN OR LOSE? // Full Match Recap",
        "description": (
            "Full match highlight recap (every kill + death, spoiler-free until the final reveal).\n"
            "Recorded: December 22, 2026 | Map: Haven | Agent: Chamber\n\n"
            "30 kills and 15 headshots — watch to the end to see if it ended in Victory or Defeat.\n\n"
            "#valorant #chamber #haven #valorantfullmatch #radicalzmad"
        ),
        "tags": ["valorant", "chamber", "haven", "30 kills", "valorant full match", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m02_hush_lotus_26k_16x9.mp4",
        "title": "26 KILLS WITH HUSH ON LOTUS — WIN OR LOSE? // Full Match Recap",
        "description": (
            "Full match highlight recap (every kill + death, spoiler-free until the final reveal).\n"
            "Recorded: December 22, 2026 | Map: Lotus | Agent: Hush\n\n"
            "#valorant #hush #lotus #valorantfullmatch #radicalzmad"
        ),
        "tags": ["valorant", "hush", "lotus", "valorant full match", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m07_hush_bind_16k_16x9.mp4",
        "title": "16 KILLS WITH HUSH ON BIND — WIN OR LOSE? // Full Match Recap",
        "description": (
            "Full match highlight recap (every kill + death, spoiler-free until the final reveal).\n"
            "Recorded: December 23, 2026 | Map: Bind | Agent: Hush\n\n"
            "#valorant #hush #bind #valorantfullmatch #radicalzmad"
        ),
        "tags": ["valorant", "hush", "bind", "valorant full match", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m08_hush_summit_22k_16x9.mp4",
        "title": "64% HS & 22 KILLS ON SUMMIT — WIN OR LOSE? // Hush Full Match Recap",
        "description": (
            "Full match highlight recap (every kill + death, spoiler-free until the final reveal).\n"
            "Recorded: December 23, 2026 | Map: Summit | Agent: Hush\n\n"
            "#valorant #hush #summit #valorantfullmatch #radicalzmad"
        ),
        "tags": ["valorant", "hush", "summit", "valorant full match", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m09_hush_abyss_21k_16x9.mp4",
        "title": "21 KILLS WITH HUSH ON ABYSS — WIN OR LOSE? // Full Match Recap",
        "description": (
            "Full match highlight recap (every kill + death, spoiler-free until the final reveal).\n"
            "Recorded: December 23, 2026 | Map: Abyss | Agent: Hush\n\n"
            "#valorant #hush #abyss #valorantfullmatch #radicalzmad"
        ),
        "tags": ["valorant", "hush", "abyss", "valorant full match", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m10_hush_corrode_25k_16x9.mp4",
        "title": "25 KILLS, 10 DEATHS ON CORRODE — WIN OR LOSE? // Hush Full Match Recap",
        "description": (
            "Full match highlight recap (every kill + death, spoiler-free until the final reveal).\n"
            "Recorded: December 23, 2026 | Map: Corrode | Agent: Hush\n\n"
            "#valorant #hush #corrode #valorantfullmatch #radicalzmad"
        ),
        "tags": ["valorant", "hush", "corrode", "valorant full match", "radicalzmad"],
        "is_short": False,
    },
]


EWV2_M03_BATCH = [
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_m03_c00_9x16.mp4",
        "title": "3K IN 4 SECONDS... THEN THIS HAPPENED 💀 #shorts #valorant",
        "description": "Hush 3K on Abyss followed by instant karma. Live karaoke comms + magnified killfeed. #valorant #shorts #hush #abyss #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "abyss", "valorant funny", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_m03_c01_9x16.mp4",
        "title": "HUSH 3K ON ABYSS 🎯 (Part of 36-Kill Game) #shorts #valorant",
        "description": "Hush 3K burst on Abyss during the 36-kill match. #valorant #shorts #hush #abyss #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "abyss", "3k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_m03_c07_9x16.mp4",
        "title": "CLEAN 3K HOLD ON ABYSS 🔥 #shorts #valorant",
        "description": "Hush 3K hold on Abyss during the 36-kill match. #valorant #shorts #hush #abyss #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "abyss", "valorant clips", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_m03_c09_9x16.mp4",
        "title": "FAST 3K SWEEP ON ABYSS ⚡ #shorts #valorant",
        "description": "Hush fast 3K sweep on Abyss during the 36-kill match. #valorant #shorts #hush #abyss #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "abyss", "valorant highlights", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_m03_c24_9x16.mp4",
        "title": "3K TO CLOSE OUT A 36-KILL GAME 👑 #shorts #valorant",
        "description": "Final 3K closing out a 36/11/9 Hush match on Abyss. #valorant #shorts #hush #abyss #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "abyss", "36 kills", "radicalzmad"],
        "is_short": True,
    },
]

EWV2_BATCH_2 = [
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_m10_c13_9x16.mp4",
        "title": "HUSH 4K ON CORRODE (Op to 4K Finish) 🎯 #shorts #valorant",
        "description": "Hush 4K round on Corrode (DEC 22, 2026) — Op double into close-range 4K finish. #valorant #shorts #hush #corrode #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "corrode", "4k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_m01_c21_9x16.mp4",
        "title": "CHAMBER 3K... THEN INSTANT KARMA 💀 #shorts #valorant",
        "description": "Chamber 3K on Haven followed by instant karma (DEC 23, 2026). #valorant #shorts #chamber #haven #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "chamber", "haven", "valorant funny", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_m10_c06_9x16.mp4",
        "title": "3K HOLD ON CORRODE... ALMOST GOT AWAY 😅 #shorts #valorant",
        "description": "Hush 3K hold on Corrode ending in a trade (DEC 22, 2026). Auto-censored comms. #valorant #shorts #hush #corrode #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "corrode", "3k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_m02_c04_9x16.mp4",
        "title": "HUSH 3K THRIFTY ON LOTUS 🔥 #shorts #valorant",
        "description": "Hush 3K Thrifty round win on Lotus (DEC 23, 2026). #valorant #shorts #hush #lotus #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "lotus", "thrifty", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_m09_c07_9x16.mp4",
        "title": "FAST 3K ON ABYSS ⚡ #shorts #valorant",
        "description": "Fast Hush 3K burst on Abyss (DEC 22, 2026). #valorant #shorts #hush #abyss #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "abyss", "3k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_m11_c22_9x16.mp4",
        "title": "REYNA EMPRESS 3K ON SUNSET 👑 #shorts #valorant",
        "description": "Reyna Empress 3K on Sunset (DEC 23, 2026). #valorant #shorts #reyna #sunset #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "reyna", "sunset", "empress", "radicalzmad"],
        "is_short": True,
    },
]

EWV2_BATCH_3 = [
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_m01_c13_9x16.mp4",
        "title": "CHAMBER 3K ON HAVEN 🎯 #shorts #valorant",
        "description": "Clean Chamber 3K on Haven (DEC 23, 2026). #valorant #shorts #chamber #haven #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "chamber", "haven", "3k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_m02_c02_9x16.mp4",
        "title": "HUSH 3K ON LOTUS 🔥 #shorts #valorant",
        "description": "Hush 3K + ally defuse on Lotus (DEC 23, 2026). #valorant #shorts #hush #lotus #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "lotus", "3k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_m02_c13_9x16.mp4",
        "title": "HUSH 3K HOLD ON LOTUS ⚡ #shorts #valorant",
        "description": "Hush 3K hold on Lotus (DEC 23, 2026). #valorant #shorts #hush #lotus #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "lotus", "3k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_m09_c17_9x16.mp4",
        "title": "HUSH 3K ON ABYSS (Auto-Censored Comms 😅) #shorts #valorant",
        "description": "Hush 3K on Abyss with soft-mute censored Hinglish comms (DEC 22, 2026). #valorant #shorts #hush #abyss #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "abyss", "valorant funny", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_m07_c01_9x16.mp4",
        "title": "HUSH 3K AT 10 HP ON BIND 😱 #shorts #valorant",
        "description": "Survived on 10 HP for the 3K round win on Bind (DEC 22, 2026). #valorant #shorts #hush #bind #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "bind", "10hp", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_m01_c06_9x16.mp4",
        "title": "CHAMBER 3K... THEN DEATH 💀 #shorts #valorant",
        "description": "Chamber 3K on Haven ending with an instant B&W ragdoll death freeze (DEC 23, 2026). #valorant #shorts #chamber #haven #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "chamber", "haven", "valorant funny", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_m08_c03_9x16.mp4",
        "title": "0.2s DOUBLE TO WIN THE ROUND ⚡ #shorts #valorant",
        "description": "Instant 0.2s Phantom double kill to win the round on Summit (DEC 22, 2026). #valorant #shorts #hush #summit #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "summit", "double kill", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_m02_c24_9x16.mp4",
        "title": "0.4s DOUBLE ON LOTUS 🎯 #shorts #valorant",
        "description": "Instant 0.4s Vandal double kill on Lotus (DEC 23, 2026). #valorant #shorts #hush #lotus #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "lotus", "double kill", "radicalzmad"],
        "is_short": True,
    },
]

EWV2_BATCH_4 = [
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b4_m00_c23_9x16.mp4",
        "title": "HUSH 4K ON SUMMIT 🔥 #shorts #valorant",
        "description": "Hush 4K round on Summit (DEC 23, 2026). Live karaoke comms + magnified killfeed. #valorant #shorts #hush #summit #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "summit", "4k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b4_m04_c00_9x16.mp4",
        "title": "HUSH 4K + KNIFE FINISH ON CORRODE 🔪 #shorts #valorant",
        "description": "Hush 4K round win capped off with a knife finish on Corrode (DEC 23, 2026). #valorant #shorts #hush #corrode #knifekill #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "corrode", "knife kill", "4k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b4_m05_c04_9x16.mp4",
        "title": "4K SWEEP TO WIN THE ROUND ON SUMMIT ⚡ #shorts #valorant",
        "description": "Hush 4K round win sweep on Summit (DEC 23, 2026). #valorant #shorts #hush #summit #4k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "summit", "4k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b4_m03_c18_9x16.mp4",
        "title": "39-KILL BIND: HUSH 4K CLUTCH 👑 #shorts #valorant",
        "description": "4K round from the 39/13/7 Hush game on Bind (DEC 23, 2026). #valorant #shorts #hush #bind #4k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "bind", "4k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b4_m03_c09_9x16.mp4",
        "title": "5K ACE ON BIND... THEN MOLLY KARMA 💀 #shorts #valorant",
        "description": "Full 5K Hush Ace during the 39/13/7 Bind match — killed by Phoenix molly right after the Ace banner! (DEC 23, 2026). #valorant #shorts #hush #bind #ace #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "bind", "valorant ace", "funny", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b4_m03_c16_9x16.mp4",
        "title": "3K IN 4.0 SECONDS ON BIND ⚡ #shorts #valorant",
        "description": "Blistering 4.0s Hush 3K round win during the 39-kill Bind match (DEC 23, 2026). #valorant #shorts #hush #bind #3k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "bind", "3k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b4_m07_c14_9x16.mp4",
        "title": "ALL-HEADSHOT 3K IN 4.9s... THEN DEATH 🎯 #shorts #valorant",
        "description": "200+160+160 triple headshot burst in 4.9s on Bind ending in a trade (DEC 24, 2026). #valorant #shorts #hush #bind #3k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "bind", "headshot", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b4_m01_c23_9x16.mp4",
        "title": "0.1s DOUBLE TO WIN THE MATCH 13-7 🏆 #shorts #valorant",
        "description": "Instant 0.1s Vandal double kill on Bind match point (13-7 WIN, DEC 23, 2026). #valorant #shorts #hush #bind #doublekill #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "bind", "match point", "radicalzmad"],
        "is_short": True,
    },
]

EWV2_BATCH_5 = [
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b5_m09_c19_9x16.mp4",
        "title": "6K ACE IN 13.8 SECONDS AT 19 HP 👑 #shorts #valorant",
        "description": "Legit 6-kill (VI) Hush Ace in 13.8s surviving on 19 HP on Sunset (DEC 26, 2026). #valorant #shorts #hush #sunset #6k #ace #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "sunset", "6k ace", "valorant ace", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b5_m08_c25_9x16.mp4",
        "title": "4K IN 9.8s AT 15 HP ON CORRODE 🔥 #shorts #valorant",
        "description": "15 HP Hush 4K round win in 9.8s on Corrode (DEC 25, 2026). #valorant #shorts #hush #corrode #4k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "corrode", "4k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b5_m11_c15_9x16.mp4",
        "title": "HUSH 4K ROUND WIN ON CORRODE 🎯 #shorts #valorant",
        "description": "Clean Hush 4K round win on Corrode (DEC 26, 2026). #valorant #shorts #hush #corrode #4k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "corrode", "4k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b5_m08_c06_9x16.mp4",
        "title": "HUSH 4K HOLD ON CORRODE ⚡ #shorts #valorant",
        "description": "Hush 4K hold on Corrode with Hinglish auto-censored comms (DEC 25, 2026). #valorant #shorts #hush #corrode #4k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "corrode", "4k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b5_m11_c03_9x16.mp4",
        "title": "4K SWEEP ON CORRODE 🏆 #shorts #valorant",
        "description": "Hush 4K sweep round win on Corrode (DEC 26, 2026). #valorant #shorts #hush #corrode #4k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "corrode", "4k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b5_m10_c11_9x16.mp4",
        "title": "4K ON LOTUS... THEN CHAMBER OP KARMA 💀 #shorts #valorant",
        "description": "280+200+160+200 Hush 4K on Lotus ending in instant Chamber Operator karma (DEC 26, 2026). #valorant #shorts #hush #lotus #4k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "lotus", "4k", "valorant funny", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b5_m15_c04_9x16.mp4",
        "title": "3K IN 4.5s ON SUNSET ⚡ #shorts #valorant",
        "description": "Fast 4.5s Hush 3K round win during the 34-kill Sunset game (DEC 26, 2026). #valorant #shorts #hush #sunset #3k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "sunset", "3k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b5_m32_c08_9x16.mp4",
        "title": "3K IN 5.6s ON SUNSET (21/5 Game) 🎯 #shorts #valorant",
        "description": "Clean 5.6s Hush 3K from the 21/5/1 (57% HS) Sunset win (DEC 25, 2026). #valorant #shorts #hush #sunset #3k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "sunset", "3k", "radicalzmad"],
        "is_short": True,
    },
]

EWV2_BATCH_6 = [
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b6_m11_c08_9x16.mp4",
        "title": "3K IN 7.8s ON CORRODE 🔥 #shorts #valorant",
        "description": "Fast 7.8s Hush 3K burst on Corrode (DEC 26, 2026). #valorant #shorts #hush #corrode #3k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "corrode", "3k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b6_m41_c21_9x16.mp4",
        "title": "3K IN 7.8s ON HAVEN 🎯 #shorts #valorant",
        "description": "Hush 3K burst on Haven during the 29-kill game (DEC 25, 2026). #valorant #shorts #hush #haven #3k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "haven", "3k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b6_m33_c15_9x16.mp4",
        "title": "543 DAMAGE 3K... THEN INSTANT KARMA 💀 #shorts #valorant",
        "description": "Hush 3K (240+103+200 damage) on Haven before getting traded (DEC 25, 2026). #valorant #shorts #hush #haven #3k #valorantfunny #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "haven", "3k", "valorant funny", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b6_m38_c19_9x16.mp4",
        "title": "SKYE 3K ON HAVEN 🌿 #shorts #valorant",
        "description": "Clean Skye 3K on Haven (DEC 24, 2026). #valorant #shorts #skye #haven #3k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "skye", "haven", "3k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b6_m39_c16_9x16.mp4",
        "title": "OMEN 3K ON ABYSS 👻 #shorts #valorant",
        "description": "Omen 3K on Abyss from the 3-clutch 58% HS match (DEC 25, 2026). #valorant #shorts #omen #abyss #3k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "omen", "abyss", "3k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b6_m09_c22_9x16.mp4",
        "title": "0.3s DOUBLE HEADSHOT ON SUNSET ⚡ #shorts #valorant",
        "description": "Back-to-back 0.3s double headshot burst on Sunset (DEC 26, 2026). #valorant #shorts #hush #sunset #doublekill #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "sunset", "headshot", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b6_m15_c14_9x16.mp4",
        "title": "0.8s DOUBLE ON SUNSET 🎯 #shorts #valorant",
        "description": "Quick 0.8s double kill during the 34-kill Sunset win (DEC 26, 2026). #valorant #shorts #hush #sunset #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "sunset", "valorant clips", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b6_m15_c29_9x16.mp4",
        "title": "1.0s DOUBLE ON SUNSET (34K Game) 🔥 #shorts #valorant",
        "description": "Clean 1.0s double kill on Sunset from the 34/20/11 Hush victory (DEC 26, 2026). #valorant #shorts #hush #sunset #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "sunset", "valorant highlights", "radicalzmad"],
        "is_short": True,
    },
]

EWV2_BATCH_7 = [
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b7_m10_c17_9x16.mp4",
        "title": "606 DAMAGE 3K ON LOTUS... THEN KARMA 💀 #shorts #valorant",
        "description": "Hush 3K (119+156+156+175 damage) on Lotus before getting traded mid-defuse (DEC 26, 2026). #valorant #shorts #hush #lotus #3k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "lotus", "3k", "valorant funny", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b7_m31_c03_9x16.mp4",
        "title": "42K GAME: 3K THEN INSTANT DEATH (Censored) 💀 #shorts #valorant",
        "description": "Hush 3K into karma during the 42-kill Lotus match with auto-censored reaction (DEC 25, 2026). #valorant #shorts #hush #lotus #3k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "lotus", "3k", "valorant funny", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b7_m31_c26_9x16.mp4",
        "title": "42-KILL LOTUS: HUSH 3K 🎯 #shorts #valorant",
        "description": "Hush 3K burst through utility during the 42-kill Lotus game (DEC 25, 2026). #valorant #shorts #hush #lotus #3k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "lotus", "3k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b7_m15_c12_9x16.mp4",
        "title": "554 DAMAGE 3K ON SUNSET... THEN KARMA 😅 #shorts #valorant",
        "description": "Hush 3K (80+160+160+154 damage) during the 34-kill Sunset win (DEC 26, 2026). #valorant #shorts #hush #sunset #3k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "sunset", "3k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b7_m35_c18_9x16.mp4",
        "title": "HUSH 3K ON SUNSET 🔥 #shorts #valorant",
        "description": "Clean Hush 3K hold on Sunset (DEC 24, 2026). #valorant #shorts #hush #sunset #3k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "sunset", "3k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b7_m11_c17_9x16.mp4",
        "title": "HUSH 3K ON CORRODE (Spike Carrier Down) 🎯 #shorts #valorant",
        "description": "Hush 3K stopping the spike carrier on Corrode (DEC 26, 2026). #valorant #shorts #hush #corrode #3k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "corrode", "3k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b7_m41_c15_9x16.mp4",
        "title": "29-KILL HAVEN: HUSH 3K ⚡ #shorts #valorant",
        "description": "Hush 3K burst on Haven during the 29/17/7 match (DEC 25, 2026). #valorant #shorts #hush #haven #3k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "haven", "3k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b7_m12_c07_9x16.mp4",
        "title": "THRIFTY 561 DMG 3K... THEN LAUGHED IT OFF 😂 #shorts #valorant",
        "description": "Thrifty 3K (195+156+210 damage) on Bind during the 28-kill victory (DEC 26, 2026). #valorant #shorts #hush #bind #thrifty #3k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "bind", "thrifty", "3k", "radicalzmad"],
        "is_short": True,
    },
]

EWV2_BATCH_8 = [
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b8_m34_c06_9x16.mp4",
        "title": "4K IN 13.0s ON HAVEN 🔥 #shorts #valorant",
        "description": "Hush 4K burst in 13.0s on Haven (DEC 27, 2026). Watch till the end! #valorant #shorts #hush #haven #4k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "haven", "4k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b8_m30_c31_9x16.mp4",
        "title": "38-KILL LOTUS: HUSH 4K 👑 #shorts #valorant",
        "description": "Hush 4K during a massive 38/12/9 Lotus victory (DEC 27, 2026). Full 38K match linked below! #valorant #shorts #hush #lotus #4k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "lotus", "4k", "38 kills", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b8_m33_c04_9x16.mp4",
        "title": "4K ON SUMMIT... THEN INSTANT KARMA 💀 #shorts #valorant",
        "description": "Hush 4K on Summit followed by instant karma (DEC 27, 2026). #valorant #shorts #hush #summit #4k #valorantfunny #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "summit", "4k", "valorant funny", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b8_m36_c17_9x16.mp4",
        "title": "3K IN 4.8s ON SUNSET... THEN DEATH 😂 #shorts #valorant",
        "description": "Fast 4.8s Hush 3K on Sunset ending in a trade (DEC 27, 2026). #valorant #shorts #hush #sunset #3k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "sunset", "3k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b8_m30_c15_9x16.mp4",
        "title": "38K LOTUS: 3K IN 11.5s 🎯 #shorts #valorant",
        "description": "Clean 11.5s Hush 3K from the 38/12/9 Lotus win (DEC 27, 2026). #valorant #shorts #hush #lotus #3k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "lotus", "3k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b8_m30_c16_9x16.mp4",
        "title": "38K LOTUS: HUSH 3K HOLD ⚡ #shorts #valorant",
        "description": "Hush 3K hold during the 38-kill Lotus victory (DEC 27, 2026). #valorant #shorts #hush #lotus #3k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "lotus", "3k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b8_m36_c09_9x16.mp4",
        "title": "HUSH 3K ON SUNSET 🎯 #shorts #valorant",
        "description": "Hush 3K round on Sunset (DEC 27, 2026). #valorant #shorts #hush #sunset #3k #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "sunset", "3k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b8_m30_c26_9x16.mp4",
        "title": "0.9s DOUBLE ON LOTUS (38K Game) ⚡ #shorts #valorant",
        "description": "Instant 0.9s double kill during the 38/12/9 Hush Lotus victory (DEC 27, 2026). #valorant #shorts #hush #lotus #radicalzmad",
        "tags": ["valorant", "shorts", "valorant shorts", "hush", "lotus", "valorant clips", "radicalzmad"],
        "is_short": True,
    },
]

OUTPLAYED_BATCH_3 = [
    {
        "file": OUTPUT_SHORTS_DIR / "op_m03b_hush_bind_39k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m03b_bind_39k.jpg",
        "title": "39 KILLS & 56% HS ON BIND — WIN OR LOSE? // Hush Full Match Recap",
        "description": (
            "Full-match recap of a wild 39/13/7 Hush game on Bind (2026-12-23, 56% HS, 10 multi-kill bursts) "
            "with live reactive Kei mascot overlay and extended death context. Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #bind #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "bind", "39 kills", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m24_hush_corrode_33k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m24_corrode_33k.jpg",
        "title": "33 KILLS & 57 FRAGS ON CORRODE — WIN OR LOSE? // Hush Full Match Recap",
        "description": (
            "Full-match recap of a chaotic 33/24/11 Hush game on Corrode (2026-12-24, 52% HS, 41 clips) "
            "with live reactive Kei mascot overlay and extended death context. Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #corrode #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "corrode", "33 kills", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
]

OUTPLAYED_BATCH_4 = [
    {
        "file": OUTPUT_SHORTS_DIR / "op_m31_hush_lotus_42k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m31_lotus_42k.jpg",
        "title": "42 KILLS & 2 CLUTCHES ON LOTUS — WIN OR LOSE? // Hush Full Match Recap",
        "description": (
            "Full-match recap of an insane 42/21/7 Hush game on Lotus (2026-12-25, 20 HS, 2 clutches, 7 multi-kill bursts) "
            "with live reactive Kei mascot overlay and extended death context. Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #lotus #42kills #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "lotus", "42 kills", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m15_hush_sunset_34k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m15_sunset_34k.jpg",
        "title": "34 KILLS & 8 MULTI-KILLS ON SUNSET — WIN OR LOSE? // Hush Full Match Recap",
        "description": (
            "Full-match recap of a massive 34/20/11 Hush game on Sunset (2026-12-26, 53% HS, 8 multi-kill bursts) "
            "with live reactive Kei mascot overlay and extended death context. Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #sunset #34kills #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "sunset", "34 kills", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m32_hush_sunset_21k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m32_sunset_21k.jpg",
        "title": "21/5 (4.2 KD) & 57% HS ON SUNSET — WIN OR LOSE? // Hush Full Match Recap",
        "description": (
            "Full-match recap of a surgical 21/5/1 Hush game on Sunset (2026-12-25, 57% HS, 1 clutch) "
            "with live reactive Kei mascot overlay. Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #sunset #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "sunset", "valorant highlights", "full match recap", "radicalzmad"],
        "is_short": False,
    },
]

OUTPLAYED_BATCH_5 = [
    {
        "file": OUTPUT_SHORTS_DIR / "op_m41_hush_haven_29k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m41_haven_29k.jpg",
        "title": "29 KILLS & 52% HS ON HAVEN — WIN OR LOSE? // Hush Full Match Recap",
        "description": (
            "Full-match recap of a 29/17/7 Hush game on Haven (2026-12-25, 52% HS, 4 multi-kill bursts) "
            "with live reactive Kei mascot overlay and extended death context. Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #haven #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "haven", "29 kills", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m12_hush_bind_28k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m12_bind_28k.jpg",
        "title": "28 KILLS & 54% HS ON BIND — WIN OR LOSE? // Hush Full Match Recap",
        "description": (
            "Full-match recap of a wild 28/19/7 Hush game on Bind (2026-12-26, 54% HS, 4 multi-kill bursts) "
            "with live reactive Kei mascot overlay and extended death context. Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #bind #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "bind", "28 kills", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m08b_hush_corrode_27k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m08b_corrode_27k.jpg",
        "title": "59% HS & 27 KILLS ON CORRODE — WIN OR LOSE? // Hush Full Match Recap",
        "description": (
            "Full-match recap of a crisp 27/13/7 Hush game on Corrode (2026-12-25, 59% HS, 3 multi-kill bursts) "
            "with live reactive Kei mascot overlay. Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #corrode #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "corrode", "59 hs", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m39_omen_abyss_24k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m39_omen_abyss_24k.jpg",
        "title": "3 CLUTCHES & 58% HS ON ABYSS — WIN OR LOSE? // Omen Full Match Recap",
        "description": (
            "Full-match recap of a clutch-heavy 24/16/5 Omen game on Abyss (2026-12-25, 58% HS, 3 clutches, extended ledge-fall death context) "
            "with live reactive Kei mascot overlay. Watch till the end to see Win or Lose!\n\n"
            "#valorant #omen #abyss #valorantclutch #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "omen", "abyss", "clutch", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
]

OUTPLAYED_BATCH_6 = [
    {
        "file": OUTPUT_SHORTS_DIR / "op_m09b_hush_sunset_24k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m09b_sunset_24k.jpg",
        "title": "6K ACE & 24 KILLS ON SUNSET — WIN OR LOSE? // Hush Full Match Recap",
        "description": (
            "Full-match recap of a 24/16/8 Hush game on Sunset (2026-12-26, 46% HS, 3 multi-kill bursts — featuring the 6K Ace in 13.8s!) "
            "with live reactive Kei mascot overlay. Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #sunset #6kace #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "sunset", "6k ace", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m11b_hush_corrode_25k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m11b_corrode_25k.jpg",
        "title": "25 KILLS & 2 CLUTCHES ON CORRODE — WIN OR LOSE? // Hush Full Match Recap",
        "description": (
            "Full-match recap of a scrappy 25/18/4 Hush game on Corrode (2026-12-26, 2 clutches, 2 multi-kill bursts) "
            "with live reactive Kei mascot overlay. Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #corrode #valorantclutch #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "corrode", "clutch", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m14_hush_bind_26k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m14_bind_26k.jpg",
        "title": "26 KILLS & 4 MULTI-KILLS ON BIND — WIN OR LOSE? // Hush Full Match Recap",
        "description": (
            "Full-match recap of a 26/18/3 Hush game on Bind (2026-12-26, 4 multi-kill bursts) "
            "with live reactive Kei mascot overlay. Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #bind #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "bind", "26 kills", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m40_raze_abyss_20k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m40_raze_abyss_20k.jpg",
        "title": "65% HS RAZE ON ABYSS — WIN OR LOSE? // Full Match Recap",
        "description": (
            "Full-match recap of a 20/13/4 Raze game on Abyss (2026-12-25, insane 65% HS, extended ledge-fall death context) "
            "with live reactive Kei mascot overlay. Watch till the end to see Win or Lose!\n\n"
            "#valorant #raze #abyss #65hs #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "raze", "abyss", "headshot", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
]

OUTPLAYED_BATCH_7 = [
    {
        "file": OUTPUT_SHORTS_DIR / "op_m30_hush_lotus_38k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m30_lotus_38k_w2.jpg",
        "title": "38 KILLS & 58% HS ON LOTUS — WIN OR LOSE? // Hush Full Match Recap",
        "description": (
            "Full-match recap of a monster 38/12/9 Hush game on Lotus (2026-12-27, 22 HS / 58% HS) "
            "debuting Week 2 Cyber-Neon Kei mascot overlay + dual EN/HI censor pass. Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #lotus #38kills #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "lotus", "38 kills", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
]

OUTPLAYED_BATCH_8 = [
    {
        "file": OUTPUT_SHORTS_DIR / "op_m33_hush_summit_20k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m33_summit_20k_w2.jpg",
        "title": "20/19/15 PURE CHAOS ON SUMMIT — WIN OR LOSE? // Hush Full Match Recap",
        "description": (
            "Full-match recap of a chaotic 20/19/15 Hush game on Summit (2026-12-27) "
            "featuring Week 2 Ramen Hoodie Kei mascot overlay + dual EN/HI censor pass. Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #summit #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "summit", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m36_hush_sunset_19k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m36_sunset_19k_w2.jpg",
        "title": "19 KILLS ON SUNSET — WIN OR LOSE? // Hush Full Match Recap",
        "description": (
            "Full-match recap of a 19/14/4 Hush game on Sunset (2026-12-27) "
            "featuring Week 2 Pro Esports Jersey Kei mascot overlay + dual EN/HI censor pass. Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #sunset #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "sunset", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m38_hush_summit_15k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m38_summit_15k_w2.jpg",
        "title": "15 KILLS & 1 CLUTCH ON SUMMIT — WIN OR LOSE? // Hush Full Match Recap",
        "description": (
            "Full-match recap of a 15/13/6 Hush game on Summit (2026-12-27, 47% HS, 1 clutch) "
            "featuring Week 2 Cozy Winter Café Kei mascot overlay + dual EN/HI censor pass. Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #summit #valorantclutch #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "summit", "clutch", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
]


OUTPLAYED_BATCH_9 = [
    {
        "file": OUTPUT_SHORTS_DIR / "op_m49_hush_bind_26k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m49_bind_26k_w3.jpg",
        "title": "26/11 & Clutch on Bind (Hush Full Match) — Win or Lose? | Valorant",
        "description": (
            "Full-match recap of a 26/11/5 Hush game on Bind (2026-12-28, 35% HS, 1 clutch) "
            "featuring Week 3 Tactical Jacket Kei, animated Like/Share/Subscribe outro, + dual EN/HI censor pass. "
            "Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #bind #valorantclutch #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "bind", "clutch", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m50_hush_summit_30k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m50_summit_30k_w3.jpg",
        "title": "30 Kills & 50% HS on Summit (Hush Full Match) — Win or Lose? | Valorant",
        "description": (
            "Full-match recap of a 30/16/8 Hush game on Summit (2026-12-28, 50% HS, 1 clutch) "
            "featuring Week 3 Awards Gala Kei, animated Like/Share/Subscribe outro, + dual EN/HI censor pass. "
            "Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #summit #valorantclutch #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "summit", "clutch", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
]


EWV2_BATCH_9 = [
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b9_m49_c15_9x16.mp4",
        "title": "26K Bind: Hush 4K | Valorant #shorts",
        "description": "4K round during a 26/11 Hush match on Bind (2026-12-28).\n\n#valorant #shorts #hush #bind #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "bind", "4k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b9_m49_c04_9x16.mp4",
        "title": "3K on Bind... Then Instant Karma | Valorant #shorts",
        "description": "3K round followed by instant karma on Bind (2026-12-28).\n\n#valorant #shorts #hush #bind #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "bind", "3k", "karma", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b9_m49_c13_9x16.mp4",
        "title": "26K Bind: Clean Hush 3K | Valorant #shorts",
        "description": "Clean 3K from a 26/11 Hush match on Bind (2026-12-28).\n\n#valorant #shorts #hush #bind #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "bind", "3k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b9_m50_c11_9x16.mp4",
        "title": "30-Kill Summit: Hush 4K | Valorant #shorts",
        "description": "4K round during a 30-kill (50% HS) Hush match on Summit (2026-12-28).\n\n#valorant #shorts #hush #summit #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "summit", "4k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b9_m50_c06_9x16.mp4",
        "title": "30K Summit: Fast 2K | Valorant #shorts",
        "description": "Quick 2K from a 30-kill Hush game on Summit (2026-12-28).\n\n#valorant #shorts #hush #summit #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "summit", "2k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b9_m50_c02_9x16.mp4",
        "title": "Clean 2K on Summit (Hush) | Valorant #shorts",
        "description": "Clean 2K opener from a 30-kill Hush match on Summit (2026-12-28).\n\n#valorant #shorts #hush #summit #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "summit", "2k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b9_m50_c29_9x16.mp4",
        "title": "30K Summit: Late-Game 2K Hold | Valorant #shorts",
        "description": "Late-game 2K hold from a 30-kill Hush match on Summit (2026-12-28).\n\n#valorant #shorts #hush #summit #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "summit", "2k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b9_m50_c17_9x16.mp4",
        "title": "Hush 2K on Summit | Valorant #shorts",
        "description": "Mid-match 2K from a 30-kill Hush game on Summit (2026-12-28).\n\n#valorant #shorts #hush #summit #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "summit", "2k", "radicalzmad"],
        "is_short": True,
    },
]


OUTPLAYED_BATCH_10 = [
    {
        "file": OUTPUT_SHORTS_DIR / "op_m07b_hush_bind_27k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m07b_bind_27k_w3.jpg",
        "title": "27 Kills & 59% HS on Bind (Hush Full Match) — Win or Lose? | Valorant",
        "description": (
            "Full-match recap of a 27/14/8 Hush game on Bind (2026-12-24, 59% HS) "
            "featuring Week 3 Summer Café Kei, animated Like/Share/Subscribe outro, + dual EN/HI censor pass. "
            "Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #bind #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "bind", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m05_hush_summit_26k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m05_summit_26k_w3.jpg",
        "title": "26/12/14 on Summit (Hush Full Match) — Win or Lose? | Valorant",
        "description": (
            "Full-match recap of a 26/12/14 Hush game on Summit (2026-12-23, 46% HS) "
            "featuring Week 3 Tactical Jacket Kei, animated Like/Share/Subscribe outro, + dual EN/HI censor pass. "
            "Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #summit #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "summit", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m13_hush_lotus_24k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m13_lotus_24k_w3.jpg",
        "title": "24/20 Chaos on Lotus (Hush Full Match) — Win or Lose? | Valorant",
        "description": (
            "Full-match recap of a 24/20/5 Hush game on Lotus (2026-12-26, 38% HS) "
            "featuring Week 3 Rainy Street Trench Kei, animated Like/Share/Subscribe outro, + dual EN/HI censor pass. "
            "Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #lotus #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "lotus", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
]


EWV2_BATCH_10 = [
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b10_m13_c26_9x16.mp4",
        "title": "24K Lotus: Hush 3K | Valorant #shorts",
        "description": "3K highlight in zoomed vertical framing from a 24/20 Hush game on Lotus (2026-12-26).\n\n#valorant #shorts #hush #lotus #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "lotus", "3k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b10_m07_c19_9x16.mp4",
        "title": "59% HS Bind: Fast Hush 2K | Valorant #shorts",
        "description": "Fast 2K from a 27/14 (59% HS) Hush game on Bind (2026-12-24).\n\n#valorant #shorts #hush #bind #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "bind", "2k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b10_m07_c08_9x16.mp4",
        "title": "27K Bind: Clean 2K Hold | Valorant #shorts",
        "description": "Clean 2K hold from a 27/14 Hush match on Bind (2026-12-24).\n\n#valorant #shorts #hush #bind #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "bind", "2k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b10_m07_c06_9x16.mp4",
        "title": "2K on Bind... Then Karma | Valorant #shorts",
        "description": "2K followed by karma from a 27/14 Hush match on Bind (2026-12-24).\n\n#valorant #shorts #hush #bind #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "bind", "2k", "karma", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b10_m05_c09_9x16.mp4",
        "title": "26K Summit: Fast 2K | Valorant #shorts",
        "description": "Fast 2K from a 26/12/14 Hush match on Summit (2026-12-23).\n\n#valorant #shorts #hush #summit #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "summit", "2k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b10_m05_c20_9x16.mp4",
        "title": "26K Summit: Clean 2K | Valorant #shorts",
        "description": "Clean 2K round from a 26/12/14 Hush match on Summit (2026-12-23).\n\n#valorant #shorts #hush #summit #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "summit", "2k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b10_m13_c22_9x16.mp4",
        "title": "24K Lotus: Clean 2K | Valorant #shorts",
        "description": "Clean 2K from a 24/20 Hush game on Lotus (2026-12-26).\n\n#valorant #shorts #hush #lotus #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "lotus", "2k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b10_m13_c10_9x16.mp4",
        "title": "2K on Lotus... Then Death | Valorant #shorts",
        "description": "2K followed by death in a 24/20 chaos match on Lotus (2026-12-26).\n\n#valorant #shorts #hush #lotus #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "lotus", "2k", "radicalzmad"],
        "is_short": True,
    },
]


OUTPLAYED_BATCH_11 = [
    {
        "file": OUTPUT_SHORTS_DIR / "op_m60_reyna_sunset_42k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m60_sunset_42k_w3.jpg",
        "title": "42 Kills Reyna + 5K Ace on Sunset (Full Match) — Win or Lose? | Valorant",
        "description": (
            "Full-match recap of a 42/17/4 Reyna game on Sunset (2026-12-29, 43% HS, 5K ace in 5.3s) "
            "featuring Week 3 Tactical Jacket Kei, animated Like/Share/Subscribe outro, + dual EN/HI censor pass. "
            "Watch till the end to see Win or Lose!\n\n"
            "#valorant #reyna #sunset #valorantace #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "reyna", "sunset", "5k ace", "full match recap", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m40_hush_haven_35k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m40_haven_35k_w3.jpg",
        "title": "35 Kills & 2 Clutches on Haven (Hush Full Match) — Win or Lose? | Valorant",
        "description": (
            "Full-match recap of a 35/16/6 Hush game on Haven (2026-12-29, 49% HS, 2 clutches) "
            "featuring Week 3 Rainy Street Trench Kei, animated Like/Share/Subscribe outro, + dual EN/HI censor pass. "
            "Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #haven #valorantclips #clutch #radicalzmad"
        ),
        "tags": ["valorant", "hush", "haven", "full match recap", "clutch", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m41_hush_bind_30k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m41_bind_30k_w3.jpg",
        "title": "30 Kills & Clutch on Bind (Hush Full Match) — Win or Lose? | Valorant",
        "description": (
            "Full-match recap of a 30/13/7 Hush game on Bind (2026-12-29, 33% HS, 1 clutch) "
            "featuring Week 3 Summer Café Kei, animated Like/Share/Subscribe outro, + dual EN/HI censor pass. "
            "Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #bind #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "bind", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
]


EWV2_BATCH_11 = [
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b11_m60_c03_9x16.mp4",
        "title": "5K Ace in 5.3s on Sunset (Reyna) | Valorant #shorts",
        "description": "5K Ace in 5.3 seconds in zoomed vertical framing from a 42/17 Reyna game on Sunset (2026-12-29).\n\n#valorant #shorts #reyna #sunset #ace #radicalzmad",
        "tags": ["valorant", "shorts", "reyna", "sunset", "5k ace", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b11_m60_c14_9x16.mp4",
        "title": "42K Reyna: 3K in 3.0s on Sunset | Valorant #shorts",
        "description": "Rapid 3K in 3.0 seconds from a 42/17 Reyna game on Sunset (2026-12-29).\n\n#valorant #shorts #reyna #sunset #3k #radicalzmad",
        "tags": ["valorant", "shorts", "reyna", "sunset", "3k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b11_m60_c09_9x16.mp4",
        "title": "3K on Sunset... Then Karma | Valorant #shorts",
        "description": "3K followed by instant karma from a 42/17 Reyna match on Sunset (2026-12-29).\n\n#valorant #shorts #reyna #sunset #karma #radicalzmad",
        "tags": ["valorant", "shorts", "reyna", "sunset", "3k", "karma", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b11_m40_c22_9x16.mp4",
        "title": "35K Haven: Hush 4K | Valorant #shorts",
        "description": "4K highlight from a 35/16 (49% HS) Hush game on Haven (2026-12-29).\n\n#valorant #shorts #hush #haven #4k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "haven", "4k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b11_m40_c02_9x16.mp4",
        "title": "35K Haven: 3K in 5.7s | Valorant #shorts",
        "description": "Fast 3K in 5.7 seconds from a 35/16 Hush game on Haven (2026-12-29).\n\n#valorant #shorts #hush #haven #3k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "haven", "3k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b11_m40_c06_9x16.mp4",
        "title": "35K Haven: Fast Hush 2K | Valorant #shorts",
        "description": "Fast 2K from a 35/16 Hush match on Haven (2026-12-29).\n\n#valorant #shorts #hush #haven #2k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "haven", "2k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b11_m41_c02_9x16.mp4",
        "title": "30K Bind: Hush 4K | Valorant #shorts",
        "description": "4K highlight from a 30/13 Hush game on Bind (2026-12-29).\n\n#valorant #shorts #hush #bind #4k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "bind", "4k", "radicalzmad"],
        "is_short": True,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b11_m41_c22_9x16.mp4",
        "title": "30K Bind: Hush 3K | Valorant #shorts",
        "description": "Clean 3K from a 30/13 Hush match on Bind (2026-12-29).\n\n#valorant #shorts #hush #bind #3k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "bind", "3k", "radicalzmad"],
        "is_short": True,
    },
]


OUTPLAYED_BATCH_12 = [
    {
        "file": OUTPUT_SHORTS_DIR / "op_m44_hush_abyss_27k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m44_abyss_27k_w3.jpg",
        "title": "74% HS & Clutch on Abyss (Hush Full Match) — Win or Lose? | Valorant",
        "description": (
            "Full-match recap of a 27/15/3 Hush game on Abyss (2026-12-29, 74% HS, 1 clutch) "
            "featuring Week 3 Tactical Jacket Kei, animated Like/Share/Subscribe outro, + dual EN/HI censor pass. "
            "Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #abyss #valorantclips #headshot #radicalzmad"
        ),
        "tags": ["valorant", "hush", "abyss", "74% hs", "full match recap", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m43_hush_corrode_27k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m43_corrode_27k_w3.jpg",
        "title": "27 Kills on Corrode (Hush Full Match) — Win or Lose? | Valorant",
        "description": (
            "Full-match recap of a 27/18/7 Hush game on Corrode (2026-12-29, 48% HS) "
            "featuring Week 3 Rainy Street Trench Kei, animated Like/Share/Subscribe outro, + dual EN/HI censor pass. "
            "Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #corrode #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "corrode", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m61_hush_bind_23k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m61_bind_23k_w3.jpg",
        "title": "61% HS on Bind (Hush Full Match) — Win or Lose? | Valorant",
        "description": (
            "Full-match recap of a 23/15/7 Hush game on Bind (2026-12-29, 61% HS) "
            "featuring Week 3 Awards Gala Kei, animated Like/Share/Subscribe outro, + dual EN/HI censor pass. "
            "Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #bind #valorantclips #headshot #radicalzmad"
        ),
        "tags": ["valorant", "hush", "bind", "61% hs", "full match recap", "radicalzmad"],
        "is_short": False,
    },
]


OUTPLAYED_BATCH_13 = [
    {
        "file": OUTPUT_SHORTS_DIR / "op_m57_hush_summit_26k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m57_summit_26k_w3.jpg",
        "title": "65% HS & 26 Kills on Summit (Hush Full Match) — Win or Lose? | Valorant",
        "description": (
            "Full-match recap of a 26/13/6 Hush game on Summit (2026-12-28, 65% HS) "
            "featuring Week 3 Summer Café Kei, animated Like/Share/Subscribe outro, + dual EN/HI censor pass. "
            "Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #summit #valorantclips #headshot #radicalzmad"
        ),
        "tags": ["valorant", "hush", "summit", "65% hs", "full match recap", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m00_hush_summit_23k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m00_summit_23k_w3.jpg",
        "title": "23/13 & 52% HS on Summit (Hush Full Match) — Win or Lose? | Valorant",
        "description": (
            "Full-match recap of a 23/13/3 Hush game on Summit (2026-12-23, 52% HS) "
            "featuring Week 3 Tactical Jacket Kei, animated Like/Share/Subscribe outro, + dual EN/HI censor pass. "
            "Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #summit #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "summit", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m01b_hush_bind_23k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m01b_bind_23k_w3.jpg",
        "title": "23/13 Hush on Bind (Full Match) — Win or Lose? | Valorant",
        "description": (
            "Full-match recap of a 23/13/5 Hush game on Bind (2026-12-23, 43% HS) "
            "featuring Week 3 Awards Gala Kei, animated Like/Share/Subscribe outro, + dual EN/HI censor pass. "
            "Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #bind #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "bind", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
]


EWV2_BATCH_12 = [
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b12_m61_c19_9x16.mp4",
        "title": "61% HS Bind: Hush 4K | Valorant #shorts",
        "description": "4K highlight from a 23/15 (61% HS) Hush game on Bind (2026-12-29).\n\n#valorant #shorts #hush #bind #4k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "bind", "4k", "radicalzmad"],
        "is_short": True,
        "related_video_id": "PeShEO_tV-4",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b12_m44_c12_9x16.mp4",
        "title": "3K on Abyss... Then Karma | Valorant #shorts",
        "description": "3K followed by instant karma from a 27/15 (74% HS) Hush game on Abyss (2026-12-29).\n\n#valorant #shorts #hush #abyss #3k #karma #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "abyss", "3k", "karma", "radicalzmad"],
        "is_short": True,
        "related_video_id": "PTqvAB3n4AY",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b12_m44_c24_9x16.mp4",
        "title": "74% HS Abyss: Hush 3K | Valorant #shorts",
        "description": "Crisp 3K from a 27/15 (74% HS) Hush match on Abyss (2026-12-29).\n\n#valorant #shorts #hush #abyss #3k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "abyss", "3k", "radicalzmad"],
        "is_short": True,
        "related_video_id": "PTqvAB3n4AY",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b12_m44_c11_9x16.mp4",
        "title": "0.8s Double on Abyss (74% HS Game) | Valorant #shorts",
        "description": "Lightning 0.8s double kill from a 27/15 (74% HS) Hush game on Abyss (2026-12-29).\n\n#valorant #shorts #hush #abyss #2k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "abyss", "2k", "radicalzmad"],
        "is_short": True,
        "related_video_id": "PTqvAB3n4AY",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b12_m43_c07_9x16.mp4",
        "title": "27K Corrode: Hush 3K | Valorant #shorts",
        "description": "Clean 3K from a 27/18 Hush match on Corrode (2026-12-29).\n\n#valorant #shorts #hush #corrode #3k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "corrode", "3k", "radicalzmad"],
        "is_short": True,
        "related_video_id": "SryD2nNwajw",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b12_m57_c03_9x16.mp4",
        "title": "65% HS Summit: Hush 3K | Valorant #shorts",
        "description": "Clean 3K from a 26/13 (65% HS) Hush game on Summit (2026-12-28).\n\n#valorant #shorts #hush #summit #3k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "summit", "3k", "radicalzmad"],
        "is_short": True,
        "related_video_id": "UkNWyND7Awk",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b12_m00_c18_9x16.mp4",
        "title": "23K Summit: Hush 3K | Valorant #shorts",
        "description": "Clean 3K from a 23/13 (52% HS) Hush game on Summit (2026-12-23).\n\n#valorant #shorts #hush #summit #3k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "summit", "3k", "radicalzmad"],
        "is_short": True,
        "related_video_id": "781qmgyGb78",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b12_m01_c19_9x16.mp4",
        "title": "23K Bind: Hush 3K | Valorant #shorts",
        "description": "Clean 3K from a 23/13 Hush game on Bind (2026-12-23).\n\n#valorant #shorts #hush #bind #3k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "bind", "3k", "radicalzmad"],
        "is_short": True,
        "related_video_id": "_XGUstv4tFQ",
    },
]


OUTPLAYED_BATCH_14 = [
    {
        "file": OUTPUT_SHORTS_DIR / "op_m66_chamber_corrode_30k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m66_corrode_30k_w3.jpg",
        "title": "30 Kills Chamber on Corrode (Full Match) — Win or Lose? | Valorant",
        "description": (
            "Full-match recap of a 30/20/9 Chamber game on Corrode (2026-12-29, 50% HS) "
            "featuring Week 3 Tactical Jacket Kei, animated Like/Share/Subscribe outro, + dual EN/HI censor pass. "
            "Watch till the end to see Win or Lose!\n\n"
            "#valorant #chamber #corrode #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "chamber", "corrode", "30 kills", "full match recap", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m65_hush_lotus_25k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m65_lotus_25k_w3.jpg",
        "title": "25 Kills on Lotus (Hush Full Match) — Win or Lose? | Valorant",
        "description": (
            "Full-match recap of a 25/15/7 Hush game on Lotus (2026-12-29, 36% HS) "
            "featuring Week 3 Rainy Street Trench Kei, animated Like/Share/Subscribe outro, + dual EN/HI censor pass. "
            "Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #lotus #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "lotus", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m51_skye_haven_17k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m51_skye_haven_17k_w3.jpg",
        "title": "Skye Clutch & 12 Assists on Haven (Full Match) — Win or Lose? | Valorant",
        "description": (
            "Full-match recap of a 17/13/12 Skye game on Haven (2026-12-24, 1 clutch) "
            "featuring Week 3 Summer Café Kei, animated Like/Share/Subscribe outro, + dual EN/HI censor pass. "
            "Watch till the end to see Win or Lose!\n\n"
            "#valorant #skye #haven #valorantclips #clutch #radicalzmad"
        ),
        "tags": ["valorant", "skye", "haven", "clutch", "full match recap", "radicalzmad"],
        "is_short": False,
    },
]


EWV2_BATCH_13 = [
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b13_m66_c18_9x16.mp4",
        "title": "30K Corrode: Chamber 4K | Valorant #shorts",
        "description": "4K highlight from a 30/20/9 Chamber game on Corrode (2026-12-29).\n\n#valorant #shorts #chamber #corrode #4k #radicalzmad",
        "tags": ["valorant", "shorts", "chamber", "corrode", "4k", "radicalzmad"],
        "is_short": True,
        "related_video_id": "4nKVNwCkXCM",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b13_m66_c02_9x16.mp4",
        "title": "30K Corrode: Chamber 3K | Valorant #shorts",
        "description": "Clean 3K from a 30/20/9 Chamber game on Corrode (2026-12-29).\n\n#valorant #shorts #chamber #corrode #3k #radicalzmad",
        "tags": ["valorant", "shorts", "chamber", "corrode", "3k", "radicalzmad"],
        "is_short": True,
        "related_video_id": "4nKVNwCkXCM",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b13_m66_c28_9x16.mp4",
        "title": "Chamber 2K on Corrode | Valorant #shorts",
        "description": "Clean 2K from a 30/20/9 Chamber game on Corrode (2026-12-29).\n\n#valorant #shorts #chamber #corrode #2k #radicalzmad",
        "tags": ["valorant", "shorts", "chamber", "corrode", "2k", "radicalzmad"],
        "is_short": True,
        "related_video_id": "4nKVNwCkXCM",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b13_m65_c02_9x16.mp4",
        "title": "25K Lotus: 3K in 5.6s | Valorant #shorts",
        "description": "Fast 3K in 5.6 seconds from a 25/15/7 Hush game on Lotus (2026-12-29).\n\n#valorant #shorts #hush #lotus #3k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "lotus", "3k", "radicalzmad"],
        "is_short": True,
        "related_video_id": "MNmW3HiyVuo",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b13_m65_c05_9x16.mp4",
        "title": "25K Lotus: Hush 3K | Valorant #shorts",
        "description": "Clean 3K from a 25/15/7 Hush match on Lotus (2026-12-29).\n\n#valorant #shorts #hush #lotus #3k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "lotus", "3k", "radicalzmad"],
        "is_short": True,
        "related_video_id": "MNmW3HiyVuo",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b13_m65_c19_9x16.mp4",
        "title": "1.2s Double... Then Karma | Valorant #shorts",
        "description": "Instant 1.2s double kill followed by karma on Lotus (2026-12-29).\n\n#valorant #shorts #hush #lotus #2k #karma #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "lotus", "2k", "karma", "radicalzmad"],
        "is_short": True,
        "related_video_id": "MNmW3HiyVuo",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b13_m51_c14_9x16.mp4",
        "title": "1.5s Skye Double on Haven | Valorant #shorts",
        "description": "Fast 1.5s double kill from a 17/13/12 Skye clutch game on Haven (2026-12-24).\n\n#valorant #shorts #skye #haven #2k #radicalzmad",
        "tags": ["valorant", "shorts", "skye", "haven", "2k", "radicalzmad"],
        "is_short": True,
        "related_video_id": "ayZgGXW2Cn4",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b13_m51_c16_9x16.mp4",
        "title": "Skye 2K... Then Karma | Valorant #shorts",
        "description": "2K followed by karma from a 17/13/12 Skye clutch game on Haven (2026-12-24).\n\n#valorant #shorts #skye #haven #2k #karma #radicalzmad",
        "tags": ["valorant", "shorts", "skye", "haven", "2k", "karma", "radicalzmad"],
        "is_short": True,
        "related_video_id": "ayZgGXW2Cn4",
    },
]


OUTPLAYED_BATCH_15 = [
    {
        "file": OUTPUT_SHORTS_DIR / "op_m67_hush_sunset_16k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m67_sunset_16k_w4.jpg",
        "title": "56% HS on Sunset (Hush Full Match) — Win or Lose? | Valorant",
        "description": (
            "Full-match recap of a 16/11/5 Hush game on Sunset (2026-12-30, 56% HS) "
            "debuting Week 4 Snowfield Techwear Kei, animated Like/Share/Subscribe outro, + dual EN/HI censor pass. "
            "Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #sunset #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "sunset", "56% hs", "full match recap", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m10b_hush_lotus_20k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m10b_lotus_20k_w4.jpg",
        "title": "60% HS & 20 Kills on Lotus (Hush Full Match) — Win or Lose? | Valorant",
        "description": (
            "Full-match recap of a 20/16/7 Hush game on Lotus (2026-12-26, 60% HS) "
            "debuting Week 4 Arcade Rebel Hoodie Kei, animated Like/Share/Subscribe outro, + dual EN/HI censor pass. "
            "Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #lotus #60% hs #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "lotus", "60% hs", "full match recap", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m42_hush_lotus_14k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m42_lotus_14k_w4.jpg",
        "title": "14/9 Clean Lotus (Hush Full Match) — Win or Lose? | Valorant",
        "description": (
            "Full-match recap of a 14/9/3 Hush game on Lotus (2026-12-29, 43% HS) "
            "debuting Week 4 Cozy Kyoto Knit Kei, animated Like/Share/Subscribe outro, + dual EN/HI censor pass. "
            "Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #lotus #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "lotus", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
]


OUTPLAYED_BATCH_16 = [
    {
        "file": OUTPUT_SHORTS_DIR / "op_m34_hush_haven_14k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m34_haven_14k_w4.jpg",
        "title": "57% HS & 4K on Haven (Hush Full Match) — Win or Lose? | Valorant",
        "description": (
            "Full-match recap of a 14/15/4 Hush game on Haven (2026-12-27, 57% HS, 1 clutch, 4K highlight) "
            "featuring Week 4 Snowfield Techwear Kei, animated Like/Share/Subscribe outro, + dual EN/HI censor pass. "
            "Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #haven #57% hs #4k #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "haven", "57% hs", "4k", "full match recap", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m02b_hush_lotus_17k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m02b_lotus_17k_w4.jpg",
        "title": "3K & 17 Kills on Lotus (Hush Full Match) — Win or Lose? | Valorant",
        "description": (
            "Full-match recap of a 17/14/7 Hush game on Lotus (2026-12-23, 47% HS, 3K + two 2Ks) "
            "featuring Week 4 Arcade Rebel Hoodie Kei, animated Like/Share/Subscribe outro, + dual EN/HI censor pass. "
            "Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #lotus #3k #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "lotus", "3k", "full match recap", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m06_hush_lotus_17k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m06_lotus_17k_w4.jpg",
        "title": "17/15 on Lotus (Hush Full Match) — Win or Lose? | Valorant",
        "description": (
            "Full-match recap of a 17/15/9 Hush game on Lotus (2026-12-24, 47% HS, three 2Ks) "
            "featuring Week 4 Cozy Kyoto Knit Kei, animated Like/Share/Subscribe outro, + dual EN/HI censor pass. "
            "Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #lotus #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "lotus", "full match recap", "valorant highlights", "radicalzmad"],
        "is_short": False,
    },
    {
        "file": OUTPUT_SHORTS_DIR / "op_m52_hush_haven_16k_16x9.mp4",
        "thumbnail": PROJECT_DIR / "thumbnails" / "finals" / "local_m52_haven_16k_w4.jpg",
        "title": "3K & Multi-Kills on Haven (Hush Full Match) — Win or Lose? | Valorant",
        "description": (
            "Full-match recap of a 16/17/4 Hush game on Haven (2026-12-25, 38% HS, 3K + three 2Ks) "
            "featuring Week 4 Vintage Vinyl Bomber Kei, animated Like/Share/Subscribe outro, + dual EN/HI censor pass. "
            "Watch till the end to see Win or Lose!\n\n"
            "#valorant #hush #haven #3k #valorantclips #radicalzmad"
        ),
        "tags": ["valorant", "hush", "haven", "3k", "full match recap", "radicalzmad"],
        "is_short": False,
    },
]


EWV2_BATCH_14 = [
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b14_m67_c07_9x16.mp4",
        "title": "3K on Sunset... Then Karma | Valorant #shorts",
        "description": "3K followed by instant karma from a 16/11 (56% HS) Hush game on Sunset (2026-12-30), featuring Week 4 Kei.\n\n#valorant #shorts #hush #sunset #3k #karma #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "sunset", "3k", "karma", "radicalzmad"],
        "is_short": True,
        "related_video_id": "x2Behuf7aXc",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b14_m67_c04_9x16.mp4",
        "title": "56% HS Sunset: Clean Hush 2K | Valorant #shorts",
        "description": "Clean 2K from a 16/11 (56% HS) Hush match on Sunset (2026-12-30), featuring Week 4 Kei.\n\n#valorant #shorts #hush #sunset #2k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "sunset", "2k", "radicalzmad"],
        "is_short": True,
        "related_video_id": "x2Behuf7aXc",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b14_m67_c09_9x16.mp4",
        "title": "Hush 2K Hold on Sunset | Valorant #shorts",
        "description": "Clean 2K hold from a 16/11 (56% HS) Hush match on Sunset (2026-12-30), featuring Week 4 Kei.\n\n#valorant #shorts #hush #sunset #2k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "sunset", "2k", "radicalzmad"],
        "is_short": True,
        "related_video_id": "x2Behuf7aXc",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b14_m10_c10_9x16.mp4",
        "title": "60% HS Lotus: 2.0s Double | Valorant #shorts",
        "description": "Rapid 2.0s double kill from a 20/16 (60% HS) Hush game on Lotus (2026-12-26), featuring Week 4 Kei.\n\n#valorant #shorts #hush #lotus #2k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "lotus", "2k", "radicalzmad"],
        "is_short": True,
        "related_video_id": "0TOxPu9D7Pk",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b14_m42_c12_9x16.mp4",
        "title": "1.6s Double on Lotus... Then Karma | Valorant #shorts",
        "description": "Fast 1.6s double followed by karma from a 14/9 Hush game on Lotus (2026-12-29), featuring Week 4 Kei.\n\n#valorant #shorts #hush #lotus #2k #karma #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "lotus", "2k", "karma", "radicalzmad"],
        "is_short": True,
        "related_video_id": "ZNstZVXb148",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b14_m42_c15_9x16.mp4",
        "title": "Fast 2K on Lotus (14/9 Game) | Valorant #shorts",
        "description": "Fast 2K highlight from a 14/9 Hush game on Lotus (2026-12-29), featuring Week 4 Kei.\n\n#valorant #shorts #hush #lotus #2k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "lotus", "2k", "radicalzmad"],
        "is_short": True,
        "related_video_id": "ZNstZVXb148",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b14_m42_c00_9x16.mp4",
        "title": "30K Bind: Clean 2K | Valorant #shorts",
        "description": "Clean 2K highlight from a 30/13 Hush game on Bind (2026-12-29), featuring Week 4 Kei.\n\n#valorant #shorts #hush #bind #2k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "bind", "2k", "radicalzmad"],
        "is_short": True,
        "related_video_id": "dmqozAxV7VM",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b14_m42_c10_9x16.mp4",
        "title": "2K on Bind... Then Death | Valorant #shorts",
        "description": "2K followed by death from a 30/13 Hush game on Bind (2026-12-29), featuring Week 4 Kei.\n\n#valorant #shorts #hush #bind #2k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "bind", "2k", "radicalzmad"],
        "is_short": True,
        "related_video_id": "dmqozAxV7VM",
    },
]


EWV2_BATCH_15 = [
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b15_m34_c06_9x16.mp4",
        "title": "57% HS Haven: Insane Hush 4K | Valorant #shorts",
        "description": "4K in 13.0s from a 14/15 (57% HS, 1 clutch) Hush match on Haven (2026-12-27), Week 4 Kei + Censor v2.\n\n#valorant #shorts #hush #haven #4k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "haven", "4k", "radicalzmad"],
        "is_short": True,
        "related_video_id": "BfVvtkkh2HQ",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b15_m34_c05_9x16.mp4",
        "title": "2K on Haven... Then Karma | Valorant #shorts",
        "description": "2K followed by karma from a 14/15 (57% HS, 1 clutch) Hush match on Haven (2026-12-27), Week 4 Kei + Censor v2.\n\n#valorant #shorts #hush #haven #2k #karma #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "haven", "2k", "karma", "radicalzmad"],
        "is_short": True,
        "related_video_id": "BfVvtkkh2HQ",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b15_m02_c16_9x16.mp4",
        "title": "17K Lotus: Clean Hush 3K | Valorant #shorts",
        "description": "Clean 3K from a 17/14 (47% HS) Hush match on Lotus (2026-12-23), Week 4 Kei + Censor v2.\n\n#valorant #shorts #hush #lotus #3k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "lotus", "3k", "radicalzmad"],
        "is_short": True,
        "related_video_id": "lbEediUS4ao",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b15_m02_c09_9x16.mp4",
        "title": "2K on Lotus... Then Death | Valorant #shorts",
        "description": "2K followed by death from a 17/14 (47% HS) Hush match on Lotus (2026-12-23), Week 4 Kei + Censor v2.\n\n#valorant #shorts #hush #lotus #2k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "lotus", "2k", "radicalzmad"],
        "is_short": True,
        "related_video_id": "lbEediUS4ao",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b15_m06_c15_9x16.mp4",
        "title": "2.3s Double on Lotus (Hush) | Valorant #shorts",
        "description": "Fast 2.3s 2K from a 17/15 (47% HS) Hush match on Lotus (2026-12-24), Week 4 Kei + Censor v2.\n\n#valorant #shorts #hush #lotus #2k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "lotus", "2k", "radicalzmad"],
        "is_short": True,
        "related_video_id": "sE8HZsjBKK4",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b15_m06_c09_9x16.mp4",
        "title": "Clean 2K Hold on Lotus (Hush) | Valorant #shorts",
        "description": "Clean 4.6s 2K hold from a 17/15 (47% HS) Hush match on Lotus (2026-12-24), Week 4 Kei + Censor v2.\n\n#valorant #shorts #hush #lotus #2k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "lotus", "2k", "radicalzmad"],
        "is_short": True,
        "related_video_id": "sE8HZsjBKK4",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b15_m52_c15_9x16.mp4",
        "title": "3K on Haven... Then Karma | Valorant #shorts",
        "description": "3K followed by karma from a 16/17 (38% HS) Hush match on Haven (2026-12-25), Week 4 Kei + Censor v2.\n\n#valorant #shorts #hush #haven #3k #karma #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "haven", "3k", "karma", "radicalzmad"],
        "is_short": True,
        "related_video_id": "BXj8_XccRLc",
    },
    {
        "file": OUTPUT_SHORTS_DIR / "ewv2_b15_m52_c08_9x16.mp4",
        "title": "5.0s Double on Haven (Hush) | Valorant #shorts",
        "description": "Fast 5.0s 2K from a 16/17 (38% HS) Hush match on Haven (2026-12-25), Week 4 Kei + Censor v2.\n\n#valorant #shorts #hush #haven #2k #radicalzmad",
        "tags": ["valorant", "shorts", "hush", "haven", "2k", "radicalzmad"],
        "is_short": True,
        "related_video_id": "BXj8_XccRLc",
    },
]


def locate_client_secret(explicit_path: str | None) -> Path:
    if explicit_path:
        p = Path(explicit_path)
        if p.exists():
            return p
        raise FileNotFoundError(f"Client secret file not found: {p}")

    if DEFAULT_CLIENT_SECRET.exists():
        return DEFAULT_CLIENT_SECRET

    # Auto-check Downloads or secrets/ for Google Cloud client_secret_*.json
    candidates = list(SECRETS_DIR.glob("client_secret*.json"))
    downloads = Path.home() / "Downloads"
    if downloads.exists():
        candidates.extend(sorted(downloads.glob("client_secret*.json"), key=lambda x: x.stat().st_mtime, reverse=True))

    if candidates:
        chosen = candidates[0]
        if chosen.parent != SECRETS_DIR:
            import shutil
            shutil.copy2(chosen, DEFAULT_CLIENT_SECRET)
            print(f"[*] Copied {chosen.name} -> {DEFAULT_CLIENT_SECRET}")
            return DEFAULT_CLIENT_SECRET
        return chosen

    raise FileNotFoundError(
        f"Missing OAuth client_secret.json.\n"
        f"Place your Google Cloud Desktop OAuth JSON at:\n  {DEFAULT_CLIENT_SECRET}\n"
        f"or pass --client-secret <path>."
    )


def get_youtube_service(client_secret_path: Path, reauth: bool = False):
    creds = None
    if DEFAULT_TOKEN.exists() and not reauth:
        stored_scopes = json.loads(DEFAULT_TOKEN.read_text(encoding="utf-8")).get("scopes") or SCOPES
        creds = Credentials.from_authorized_user_file(str(DEFAULT_TOKEN), stored_scopes)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token and not reauth:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(client_secret_path), SCOPES)
            print("[*] Opening your default browser (Firefox) for Google OAuth sign-in...")
            print("[!] IMPORTANT: On the account/channel picker, select the 'RadiCalzMad' Brand account!")
            creds = flow.run_local_server(port=0, prompt="select_account")
        DEFAULT_TOKEN.write_text(creds.to_json(), encoding="utf-8")
        print(f"[OK] Saved OAuth token -> {DEFAULT_TOKEN}")

    return build("youtube", "v3", credentials=creds)


def verify_channel(youtube, expected_name: str = "RadiCalzMad") -> dict:
    resp = youtube.channels().list(part="snippet,statistics", mine=True).execute()
    items = resp.get("items", [])
    if not items:
        raise RuntimeError("No YouTube channel found on the authenticated Google account.")
    ch = items[0]
    title = ch["snippet"]["title"]
    ch_id = ch["id"]
    subs = ch.get("statistics", {}).get("subscriberCount", "?")
    print(f"[*] Authenticated Channel: '{title}' (ID: {ch_id}, Subs: {subs})")
    if expected_name and expected_name.lower() not in title.lower():
        raise RuntimeError(
            f"Authenticated as '{title}', NOT '{expected_name}'! "
            f"Re-run with --reauth and select the '{expected_name}' Brand account on Google's channel picker."
        )
    return ch


def upload_video(
    youtube,
    video_path: Path,
    title: str,
    description: str,
    tags: list[str],
    privacy: str = "public",
    category_id: str = "20",  # Gaming
    is_short: bool = False,
) -> dict:
    if not video_path.exists():
        raise FileNotFoundError(f"Video not found: {video_path}")

    body = {
        "snippet": {
            "title": title[:100],
            "description": description[:5000],
            "tags": tags,
            "categoryId": category_id,
            "defaultLanguage": "en",
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
        },
    }

    media = MediaFileUpload(
        str(video_path),
        mimetype="video/mp4",
        chunksize=8 * 1024 * 1024,
        resumable=True,
    )

    print(f"\n[*] Uploading: {video_path.name} ({video_path.stat().st_size / (1024*1024):.1f} MB)")
    print(f"    Title: {title}")
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    response = None
    retries = 0
    while response is None:
        try:
            status, response = request.next_chunk()
            if status:
                print(f"    Progress: {int(status.progress() * 100)}%", flush=True)
        except HttpError as e:
            if e.resp.status in [500, 502, 503, 504] and retries < 5:
                retries += 1
                wait = 2 ** retries
                print(f"[!] Transient HTTP {e.resp.status}, retrying in {wait}s...", flush=True)
                time.sleep(wait)
            else:
                raise

    vid_id = response["id"]
    actual_privacy = response.get("status", {}).get("privacyStatus", "unknown")
    url = f"https://youtube.com/shorts/{vid_id}" if is_short else f"https://youtu.be/{vid_id}"
    print(f"[OK] Uploaded ID={vid_id} | Privacy={actual_privacy} | URL={url}", flush=True)
    if privacy == "public" and actual_privacy != "public":
        print(
            f"[!] Note: YouTube API locked this upload to '{actual_privacy}' (expected for unverified/testing OAuth apps). "
            f"You can flip it to Public in 1 click inside YouTube Studio.",
            flush=True,
        )
    return {"id": vid_id, "privacy": actual_privacy, "url": url, "title": title}


def main():
    parser = argparse.ArgumentParser(description="Upload Valorant videos to RadiCalzMad via YouTube Data API v3")
    parser.add_argument("--client-secret", type=str, default=None, help="Path to Google OAuth client_secret.json")
    parser.add_argument("--reauth", action="store_true", help="Force fresh browser OAuth consent (switch channel)")
    parser.add_argument("--auth-only", action="store_true", help="Authenticate & verify RadiCalzMad channel without uploading")
    parser.add_argument("--batch-nov", action="store_true", help="Upload all 4 November Valorant videos")
    parser.add_argument("--batch-ace1", action="store_true", help="Upload Batch 1 (4 Each-Kill Shorts + 6-Ace 16:9)")
    parser.add_argument("--batch-ace2", action="store_true", help="Upload Batch 2 (4 More Shorts + 5-Act 16:9)")
    parser.add_argument("--batch-ace3", action="store_true", help="Upload Batch 3 (5 Dec/22HP Shorts + Dec 4-Ace 16:9)")
    parser.add_argument("--batch-4", action="store_true", help="Upload Batch 4 (6 Apr-Aug 2026 minimal-HUD Shorts + 16:9)")
    parser.add_argument("--batch-5", action="store_true", help="Upload Batch 5 (6 2023 Throwback Shorts + 16:9)")
    parser.add_argument("--batch-6", action="store_true", help="Upload Batch 6 (6 Cross-Era 2023-2026 Shorts + 16:9)")
    parser.add_argument("--batch-op1", action="store_true", help="Upload Outplayed Canary Pair (M03 WIN + M11 LOSS)")
    parser.add_argument("--batch-op2", action="store_true", help="Upload fixed M03 Hush + remaining 6 Outplayed matches")
    parser.add_argument("--batch-ewv2", action="store_true", help="Upload 5 Eggwick v2 Shorts from M03")
    parser.add_argument("--batch-ewv2-b2", action="store_true", help="Upload 6 Eggwick v2 Batch 2 Shorts")
    parser.add_argument("--batch-ewv2-b3", action="store_true", help="Upload 8 Eggwick v2 Batch 3 Shorts")
    parser.add_argument("--batch-ewv2-b4", action="store_true", help="Upload 8 Eggwick v2 Batch 4 Shorts (new Dec 23-24 games)")
    parser.add_argument("--batch-ewv2-b5", action="store_true", help="Upload 8 Eggwick v2 Batch 5 Shorts (incl. 6K Ace on Sunset)")
    parser.add_argument("--batch-ewv2-b6", action="store_true", help="Upload 8 Eggwick v2 Batch 6 Shorts (Skye/Omen 3Ks + 0.3s double HS)")
    parser.add_argument("--batch-ewv2-b7", action="store_true", help="Upload 8 Eggwick v2 Batch 7 Shorts (Thrifty 561 dmg + 606 dmg + censored 3K)")
    parser.add_argument("--batch-ewv2-b8", action="store_true", help="Upload 8 Dec 27 Batch 8 Shorts (38K Lotus + new 3s animated Kei outro)")
    parser.add_argument("--batch-op3", action="store_true", help="Upload 2 new Outplayed 16:9 Recaps (M03 Bind 39K + M24 Corrode 33K) w/ thumbnails")
    parser.add_argument("--batch-op4", action="store_true", help="Upload 3 new Outplayed 16:9 Recaps (M31 Lotus 42K, M15 Sunset 34K, M32 Sunset 21/5) w/ thumbnails")
    parser.add_argument("--batch-op5", action="store_true", help="Upload 4 new Outplayed 16:9 Recaps (M41 Haven 29K, M12 Bind 28K, M08b Corrode 27K, M39 Omen Abyss 24K) w/ thumbnails")
    parser.add_argument("--batch-op6", action="store_true", help="Upload 4 new Outplayed 16:9 Recaps (M09b Sunset 6K Ace, M11b Corrode 25K, M14 Bind 26K, M40 Raze Abyss 65%% HS) w/ thumbnails")
    parser.add_argument("--batch-op7", action="store_true", help="Upload OP7 M30 Lotus 38K w/ Week 2 Kei mascot + censor pass")
    parser.add_argument("--batch-op8", action="store_true", help="Upload OP8 (M33 Summit, M36 Sunset, M38 Summit) debuting remaining 3 Week 2 Kei outfits + censor pass")
    parser.add_argument("--batch-op9", action="store_true", help="Upload OP9 (M49 Bind 26K, M50 Summit 30K) w/ Week 3 Kei + Like/Share/Sub outro + censor pass")
    parser.add_argument("--batch-op10", action="store_true", help="Upload OP10 (M07 Bind 27K, M05 Summit 26K, M13 Lotus 24K) w/ Week 3 Kei + Like/Share/Sub outro")
    parser.add_argument("--batch-op11", action="store_true", help="Upload OP11 (M60 Reyna Sunset 42K, M40 Hush Haven 35K, M41 Hush Bind 30K) w/ Week 3 Kei + Like/Share/Sub outro")
    parser.add_argument("--batch-op12", action="store_true", help="Upload OP12 (M44 Abyss 74%% HS, M43 Corrode 27K, M61 Bind 61%% HS) w/ Week 3 Kei + Like/Share/Sub outro")
    parser.add_argument("--batch-op13", action="store_true", help="Upload OP13 (M57 Summit 65%% HS, M00 Summit 23K, M01 Bind 23K) w/ Week 3 Kei + Like/Share/Sub outro")
    parser.add_argument("--batch-op14", action="store_true", help="Upload OP14 (M66 Chamber Corrode 30K, M65 Hush Lotus 25K, M51 Skye Haven 17K) w/ Week 3 Kei")
    parser.add_argument("--batch-op15", action="store_true", help="Upload OP15 (M67 Sunset 56%% HS, M10 Lotus 60%% HS, M42 Lotus 14/9) debuting Week 4 Kei")
    parser.add_argument("--batch-op16", action="store_true", help="Upload OP16 (M34 Haven 57%% HS 4K, M02 Lotus 17K 3K, M06 Lotus 17/15, M52 Haven 16K 3K) w/ all 4 Week 4 Kei outfits")
    parser.add_argument("--batch-ewv2-b9", action="store_true", help="Upload 8 Dec 28 Batch 9 Shorts (M49 Bind + M50 Summit, Week 3 Kei outro)")
    parser.add_argument("--batch-ewv2-b10", action="store_true", help="Upload 8 Batch 10 zoomed Shorts (M07/M05/M13, Week 3 Kei outro)")
    parser.add_argument("--batch-ewv2-b11", action="store_true", help="Upload 8 Batch 11 zoomed Shorts (M60/M40/M41, Week 3 Kei outro + new music)")
    parser.add_argument("--batch-ewv2-b12", action="store_true", help="Upload 8 Batch 12 zoomed Shorts (OP12/OP13, Week 3 Kei outro + related_video_id)")
    parser.add_argument("--batch-ewv2-b13", action="store_true", help="Upload 8 Batch 13 zoomed Shorts (OP14 Chamber/Hush/Skye + related_video_id)")
    parser.add_argument("--batch-ewv2-b14", action="store_true", help="Upload 8 Batch 14 Week 4 Kei zoomed Shorts + related_video_id")
    parser.add_argument("--batch-ewv2-b15", action="store_true", help="Upload 8 Batch 15 Censor-v2 Week 4 Kei zoomed Shorts + OP16 related_video_id")
    parser.add_argument("--auto-link", action="store_true", help="Auto-link uploaded Shorts with related_video_id/title via Playwright Studio profile")
    parser.add_argument("--delete-video-id", type=str, default=None, help="Delete an existing YouTube video ID")
    parser.add_argument("--thumbnail", type=str, default=None, help="Optional JPEG/PNG thumbnail path (with --file or --video-id)")
    parser.add_argument("--video-id", type=str, default=None, help="Existing YouTube video ID to update or set --thumbnail on")
    parser.add_argument("--update-meta", action="store_true", help="Update title/description/tags/privacy on --video-id")
    parser.add_argument("--tags", type=str, default=None, help="Comma-separated tags for --update-meta")
    parser.add_argument("--file", type=str, default=None, help="Single MP4 path to upload")
    parser.add_argument("--title", type=str, default=None, help="Video title")
    parser.add_argument("--description", type=str, default="", help="Video description")
    parser.add_argument("--privacy", choices=["public", "unlisted", "private"], default=None)
    parser.add_argument("--short", action="store_true", help="Format output URL as /shorts/")
    parser.add_argument("--expected-channel", type=str, default="RadiCalzMad")
    args = parser.parse_args()

    secret_path = locate_client_secret(args.client_secret)
    youtube = get_youtube_service(secret_path, reauth=args.reauth)
    verify_channel(youtube, expected_name=args.expected_channel)

    if args.auth_only:
        print("[OK] Auth verification complete.")
        return

    if args.delete_video_id:
        youtube.videos().delete(id=args.delete_video_id).execute()
        print(f"[OK] Deleted video ID={args.delete_video_id}")
        return

    if args.video_id and args.update_meta:
        cur = youtube.videos().list(part="snippet,status", id=args.video_id).execute().get("items", [])
        if not cur:
            raise RuntimeError(f"Video not found: {args.video_id}")
        item = cur[0]
        snip = item["snippet"]
        parts = []
        body = {"id": args.video_id}
        if args.title or args.description or args.tags is not None:
            new_snip = {
                "title": (args.title or snip["title"])[:100],
                "description": (args.description if args.description else snip.get("description", ""))[:5000],
                "categoryId": snip.get("categoryId", "20"),
                "tags": [t.strip() for t in args.tags.split(",") if t.strip()] if args.tags is not None else snip.get("tags", []),
            }
            if "defaultLanguage" in snip:
                new_snip["defaultLanguage"] = snip["defaultLanguage"]
            body["snippet"] = new_snip
            parts.append("snippet")
        if args.privacy:
            body["status"] = {
                "privacyStatus": args.privacy,
                "selfDeclaredMadeForKids": bool(item["status"].get("selfDeclaredMadeForKids", False)),
            }
            parts.append("status")
        if not parts:
            raise ValueError("--update-meta requires at least one of --title, --description, --tags, or --privacy")
        updated = youtube.videos().update(part=",".join(parts), body=body).execute()
        new_title = updated.get("snippet", {}).get("title", snip["title"])
        new_priv = updated.get("status", {}).get("privacyStatus", item["status"]["privacyStatus"])
        print(f"[OK] Updated {args.video_id} | Title={new_title} | Privacy={new_priv}")
        if args.thumbnail:
            thumb_p = Path(args.thumbnail)
            youtube.thumbnails().set(videoId=args.video_id, media_body=MediaFileUpload(str(thumb_p), mimetype="image/jpeg")).execute()
            print(f"[OK] Set thumbnail for {args.video_id} <- {thumb_p}")
        return

    if args.video_id and args.thumbnail:
        thumb_p = Path(args.thumbnail)
        youtube.thumbnails().set(videoId=args.video_id, media_body=MediaFileUpload(str(thumb_p), mimetype="image/jpeg")).execute()
        print(f"[OK] Set thumbnail for {args.video_id} <- {thumb_p}")
        return

    effective_privacy = args.privacy or "public"
    results = []
    if args.batch_nov or args.batch_ace1 or args.batch_ace2 or args.batch_ace3 or args.batch_4 or args.batch_5 or args.batch_6 or args.batch_op1 or args.batch_op2 or args.batch_op3 or args.batch_op4 or args.batch_op5 or args.batch_op6 or args.batch_op7 or args.batch_op8 or args.batch_op9 or args.batch_op10 or args.batch_op11 or args.batch_op12 or args.batch_op13 or args.batch_op14 or args.batch_op15 or args.batch_op16 or args.batch_ewv2 or args.batch_ewv2_b2 or args.batch_ewv2_b3 or args.batch_ewv2_b4 or args.batch_ewv2_b5 or args.batch_ewv2_b6 or args.batch_ewv2_b7 or args.batch_ewv2_b8 or args.batch_ewv2_b9 or args.batch_ewv2_b10 or args.batch_ewv2_b11 or args.batch_ewv2_b12 or args.batch_ewv2_b13 or args.batch_ewv2_b14 or args.batch_ewv2_b15:
        batch = (
            NOV_BATCH if args.batch_nov
            else ACE_BATCH_1 if args.batch_ace1
            else ACE_BATCH_2 if args.batch_ace2
            else ACE_BATCH_3 if args.batch_ace3
            else ACE_BATCH_4 if args.batch_4
            else ACE_BATCH_5 if args.batch_5
            else ACE_BATCH_6 if args.batch_6
            else OUTPLAYED_BATCH_1 if args.batch_op1
            else OUTPLAYED_BATCH_2 if args.batch_op2
            else OUTPLAYED_BATCH_3 if args.batch_op3
            else OUTPLAYED_BATCH_4 if args.batch_op4
            else OUTPLAYED_BATCH_5 if args.batch_op5
            else OUTPLAYED_BATCH_6 if args.batch_op6
            else OUTPLAYED_BATCH_7 if args.batch_op7
            else OUTPLAYED_BATCH_8 if args.batch_op8
            else OUTPLAYED_BATCH_9 if args.batch_op9
            else OUTPLAYED_BATCH_10 if args.batch_op10
            else OUTPLAYED_BATCH_11 if args.batch_op11
            else OUTPLAYED_BATCH_12 if args.batch_op12
            else OUTPLAYED_BATCH_13 if args.batch_op13
            else OUTPLAYED_BATCH_14 if args.batch_op14
            else OUTPLAYED_BATCH_15 if args.batch_op15
            else OUTPLAYED_BATCH_16 if args.batch_op16
            else EWV2_M03_BATCH if args.batch_ewv2
            else EWV2_BATCH_2 if args.batch_ewv2_b2
            else EWV2_BATCH_3 if args.batch_ewv2_b3
            else EWV2_BATCH_4 if args.batch_ewv2_b4
            else EWV2_BATCH_5 if args.batch_ewv2_b5
            else EWV2_BATCH_6 if args.batch_ewv2_b6
            else EWV2_BATCH_7 if args.batch_ewv2_b7
            else EWV2_BATCH_8 if args.batch_ewv2_b8
            else EWV2_BATCH_9 if args.batch_ewv2_b9
            else EWV2_BATCH_10 if args.batch_ewv2_b10
            else EWV2_BATCH_11 if args.batch_ewv2_b11
            else EWV2_BATCH_12 if args.batch_ewv2_b12
            else EWV2_BATCH_13 if args.batch_ewv2_b13
            else EWV2_BATCH_14 if args.batch_ewv2_b14
            else EWV2_BATCH_15
        )
        for item in batch:
            res = upload_video(
                youtube,
                video_path=item["file"],
                title=item["title"],
                description=item["description"],
                tags=item["tags"],
                privacy=effective_privacy,
                is_short=item["is_short"],
            )
            if item.get("thumbnail") and Path(item["thumbnail"]).exists():
                tp = Path(item["thumbnail"])
                youtube.thumbnails().set(videoId=res["id"], media_body=MediaFileUpload(str(tp), mimetype="image/jpeg")).execute()
                print(f"[OK] Set thumbnail for {res['id']} <- {tp.name}", flush=True)
            if item.get("related_video_id"):
                res["related_video_id"] = item["related_video_id"]
            if item.get("related_video_title"):
                res["related_video_title"] = item["related_video_title"]
            results.append(res)
    elif args.file:
        if not args.title:
            raise ValueError("--title is required when uploading a single --file")
        res = upload_video(
            youtube,
            video_path=Path(args.file),
            title=args.title,
            description=args.description,
            tags=["valorant", "gaming", "radicalzmad"],
            privacy=effective_privacy,
            is_short=args.short,
        )
        results.append(res)
    else:
        parser.print_help()
        return

    summary_path = SECRETS_DIR / "last_upload_results.json"
    summary_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\n=== UPLOAD COMPLETE ({len(results)} video(s)) ===")
    for r in results:
        print(f"  - {r['title']} -> {r['url']} (privacy: {r['privacy']})")

    if args.auto_link:
        link_items = [
            {
                "short_id": r["id"],
                "target_id": r.get("related_video_id", ""),
                "target_title": r.get("related_video_title", ""),
            }
            for r in results
            if r.get("related_video_id") or r.get("related_video_title")
        ]
        if link_items:
            import subprocess
            import sys
            link_map_path = SECRETS_DIR / "last_link_map.json"
            link_map_path.write_text(json.dumps(link_items, indent=2), encoding="utf-8")
            linker = Path(__file__).resolve().parent / "link_related_videos.py"
            print(f"\n[*] Auto-linking {len(link_items)} Short(s) via {linker.name}...", flush=True)
            subprocess.run([sys.executable, str(linker), "--map", str(link_map_path)], check=False)
        else:
            print("\n[*] --auto-link skipped: no items carried related_video_id/title.", flush=True)


if __name__ == "__main__":
    main()
