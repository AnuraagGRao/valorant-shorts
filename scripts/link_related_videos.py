r"""
Automated YouTube Studio Shorts "Related Video" Linker (Kei OS // RadiCalzMad)

Uses a dedicated, gitignored Playwright persistent Chrome profile
(`secrets/studio_profile/`) so you only sign in to `RadiCalzMad` ONCE.
After that, every Short batch links straight to its 16:9 recap in Studio with
zero manual `chrome://inspect/#remote-debugging` toggles.

Usage:
  1. One-time login:
     .venv\Scripts\python.exe scripts\link_related_videos.py --login

  2. Link Batch 11 preset:
     .venv\Scripts\python.exe scripts\link_related_videos.py --batch-b11

  3. Link arbitrary pairs (by target video ID or exact title):
     .venv\Scripts\python.exe scripts\link_related_videos.py --pair SHORT_ID=TARGET_VIDEO_ID

  4. Link from JSON manifest:
     .venv\Scripts\python.exe scripts\link_related_videos.py --map links.json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
SECRETS_DIR = PROJECT_DIR / "secrets"
PROFILE_DIR = SECRETS_DIR / "studio_profile"
TOKEN_FILE = SECRETS_DIR / "youtube_token.json"
EXPECTED_CHANNEL_ID = "UCXSuYk6Zxc4x4rbg1ZgFVJw"

BATCH_11_LINKS = [
    ("rdvUfOjt1-8", "Do6todxaUXw", "42 Kills Reyna + 5K Ace on Sunset (Full Match) — Win or Lose? | Valorant"),
    ("eg9XI0VNNOQ", "Do6todxaUXw", "42 Kills Reyna + 5K Ace on Sunset (Full Match) — Win or Lose? | Valorant"),
    ("pDxtOGFz8eI", "Do6todxaUXw", "42 Kills Reyna + 5K Ace on Sunset (Full Match) — Win or Lose? | Valorant"),
    ("dzLnQBbR3CM", "89rHbFHR2Yo", "35 Kills & 2 Clutches on Haven (Hush Full Match) — Win or Lose? | Valorant"),
    ("3AWH6HsTmNs", "89rHbFHR2Yo", "35 Kills & 2 Clutches on Haven (Hush Full Match) — Win or Lose? | Valorant"),
    ("Nw3LM5S6vKw", "89rHbFHR2Yo", "35 Kills & 2 Clutches on Haven (Hush Full Match) — Win or Lose? | Valorant"),
    ("hg4XB_0A0Mg", "dmqozAxV7VM", "30 Kills & Clutch on Bind (Hush Full Match) — Win or Lose? | Valorant"),
    ("96trf0c3LV8", "dmqozAxV7VM", "30 Kills & Clutch on Bind (Hush Full Match) — Win or Lose? | Valorant"),
]


def resolve_titles_via_api(video_ids: list[str]) -> dict[str, str]:
    """Fetch exact video titles from YouTube Data API using saved OAuth token."""
    needed = [vid for vid in dict.fromkeys(video_ids) if re.fullmatch(r"[A-Za-z0-9_-]{11}", vid)]
    if not needed or not TOKEN_FILE.exists():
        return {}
    try:
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build

        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE))
        yt = build("youtube", "v3", credentials=creds)
        titles: dict[str, str] = {}
        for i in range(0, len(needed), 50):
            resp = yt.videos().list(part="snippet", id=",".join(needed[i : i + 50])).execute()
            for item in resp.get("items", []):
                titles[item["id"]] = item["snippet"]["title"]
        return titles
    except Exception as exc:
        print(f"[WARN] Could not resolve titles via API: {exc}", flush=True)
        return {}


def launch_context(pw, headless: bool):
    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    # Use installed real Google Chrome so Google Sign-In works cleanly without bundling Chromium.
    return pw.chromium.launch_persistent_context(
        user_data_dir=str(PROFILE_DIR),
        channel="chrome",
        headless=headless,
        viewport={"width": 1366, "height": 900},
        args=[
            "--disable-blink-features=AutomationControlled",
            "--no-first-run",
            "--no-default-browser-check",
        ],
    )


def do_login() -> int:
    from playwright.sync_api import sync_playwright

    print(f"[*] Opening dedicated Chrome profile at: {PROFILE_DIR}", flush=True)
    print(f"[*] Sign in to YouTube Studio for RadiCalzMad ({EXPECTED_CHANNEL_ID}).", flush=True)
    with sync_playwright() as pw:
        ctx = launch_context(pw, headless=False)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto("https://studio.youtube.com/", wait_until="domcontentloaded", timeout=60000)
        input("\n>>> Once YouTube Studio loads your RadiCalzMad dashboard, press ENTER here to save the session... ")
        print(f"[OK] Current URL: {page.url}", flush=True)
        ctx.close()
    print("[OK] Session saved cleanly inside gitignored secrets/studio_profile/.", flush=True)
    return 0


def link_one_short(page, short_id: str, target_title: str, dry_run: bool = False) -> str:
    edit_url = f"https://studio.youtube.com/video/{short_id}/edit"
    print(f"\n[*] {short_id} -> '{target_title}'", flush=True)
    page.goto(edit_url, wait_until="domcontentloaded", timeout=45000)

    # Catch signed-out redirect early
    if "accounts.google.com" in page.url:
        raise RuntimeError(
            "Studio session is signed out! Run:\n"
            r"  .venv\Scripts\python.exe scripts\link_related_videos.py --login"
        )

    related_btn = page.get_by_role("button", name=re.compile(r"^Related video\b", re.I)).first
    related_btn.wait_for(state="visible", timeout=30000)

    current_label = (related_btn.get_attribute("aria-label") or related_btn.inner_text() or "").strip()
    if target_title in current_label:
        print(f"  [ALREADY_LINKED] {short_id}", flush=True)
        return "already_linked"

    related_btn.click()
    time.sleep(0.8)

    # Try locating the option directly in the picker dialog
    opt_pattern = re.compile(re.escape(target_title), re.I)
    option = page.get_by_role("option", name=opt_pattern).first
    if option.count() == 0 or not option.is_visible():
        # Filter using the search input inside the picker dialog if present
        search_box = page.locator("tp-yt-paper-dialog input, ytcp-video-pick-dialog input").first
        if search_box.count() > 0:
            search_box.click()
            search_box.fill(target_title[:60])
            time.sleep(1.2)
        option = page.get_by_role("option", name=opt_pattern).first

    option.wait_for(state="visible", timeout=15000)
    if dry_run:
        print(f"  [DRY_RUN] Found option matching '{target_title}' (not saving).", flush=True)
        page.keyboard.press("Escape")
        return "dry_run_ok"

    option.click()
    time.sleep(0.6)

    save_btn = page.get_by_role("button", name=re.compile(r"^Save$", re.I)).first
    save_btn.wait_for(state="visible", timeout=10000)
    if save_btn.is_disabled():
        print(f"  [NO_CHANGE] Save stayed disabled for {short_id}", flush=True)
        return "no_change"

    save_btn.click()
    page.get_by_text(re.compile(r"Changes saved", re.I)).first.wait_for(state="visible", timeout=20000)
    print(f"  [SAVED] {short_id} -> {target_title}", flush=True)
    return "saved"


def link_pairs(pairs: list[tuple[str, str, str]], headless: bool = True, dry_run: bool = False) -> list[dict]:
    from playwright.sync_api import sync_playwright

    if not PROFILE_DIR.exists():
        raise SystemExit(
            f"[ERR] No saved Studio profile at {PROFILE_DIR}.\n"
            r"Run one-time setup first: .venv\Scripts\python.exe scripts\link_related_videos.py --login"
        )

    results = []
    with sync_playwright() as pw:
        ctx = launch_context(pw, headless=headless)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        for short_id, target_id, target_title in pairs:
            try:
                status = link_one_short(page, short_id, target_title, dry_run=dry_run)
                results.append({"short_id": short_id, "target_id": target_id, "target_title": target_title, "status": status})
            except RuntimeError:
                ctx.close()
                raise
            except Exception as exc:
                print(f"  [ERR] {short_id}: {exc}", flush=True)
                results.append({"short_id": short_id, "target_id": target_id, "target_title": target_title, "status": f"error: {exc}"})
        ctx.close()
    return results


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Auto-link YouTube Shorts Related Videos in Studio")
    p.add_argument("--login", action="store_true", help="One-time interactive Google/YouTube Studio login into secrets/studio_profile/")
    p.add_argument("--batch-b11", action="store_true", help="Link all 8 Batch 11 Shorts to their OP11 recaps")
    p.add_argument("--pair", action="append", default=[], help="SHORT_ID=TARGET_VIDEO_ID_OR_TITLE (repeatable)")
    p.add_argument("--map", type=str, default=None, help="JSON file of [{short_id, target_id?, target_title?}]")
    p.add_argument("--headed", action="store_true", help="Show the Chrome window while linking (default: headless)")
    p.add_argument("--dry-run", action="store_true", help="Open picker and verify target exists without saving")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    if args.login:
        return do_login()

    pairs: list[tuple[str, str, str]] = []
    if args.batch_b11:
        pairs.extend(BATCH_11_LINKS)

    if args.map:
        items = json.loads(Path(args.map).read_text(encoding="utf-8"))
        for it in items:
            sid = it["short_id"].strip()
            tid = (it.get("target_id") or "").strip()
            ttl = (it.get("target_title") or "").strip()
            pairs.append((sid, tid, ttl))

    for raw in args.pair:
        if "=" not in raw:
            raise ValueError(f"Invalid --pair '{raw}' (expected SHORT_ID=TARGET)")
        sid, rhs = raw.split("=", 1)
        sid, rhs = sid.strip(), rhs.strip()
        if re.fullmatch(r"[A-Za-z0-9_-]{11}", rhs):
            pairs.append((sid, rhs, ""))
        else:
            pairs.append((sid, "", rhs))

    if not pairs:
        print("Nothing to link. Use --login, --batch-b11, --pair, or --map.", flush=True)
        return 1

    # Resolve missing titles via YouTube Data API
    missing_ids = [tid for _, tid, ttl in pairs if not ttl and tid]
    if missing_ids:
        title_map = resolve_titles_via_api(missing_ids)
        pairs = [(sid, tid, ttl or title_map.get(tid, "")) for sid, tid, ttl in pairs]

    unresolved = [sid for sid, _, ttl in pairs if not ttl]
    if unresolved:
        raise SystemExit(f"[ERR] Could not resolve target title for: {unresolved}")

    results = link_pairs(pairs, headless=not args.headed, dry_run=args.dry_run)
    ok = sum(1 for r in results if r["status"] in {"saved", "already_linked", "dry_run_ok"})
    print(f"\n=== LINK SUMMARY: {ok}/{len(results)} OK ===", flush=True)
    for r in results:
        print(f"  {r['short_id']} -> {r['target_id'] or r['target_title']} : {r['status']}", flush=True)
    return 0 if ok == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
