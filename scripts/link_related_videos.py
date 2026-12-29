r"""
Automated YouTube Studio Shorts "Related Video" Linker (Kei OS // RadiCalzMad)

Uses real Google Chrome directly over CDP (`websocket-client`, NO Playwright / Node driver)
with a dedicated, gitignored profile at `secrets/studio_profile/` so you sign in ONCE.
After that, every Short batch links straight to its 16:9 recap in YouTube Studio with
zero manual `chrome://inspect/#remote-debugging` toggles.

Usage:
  1. One-time login (opens normal Chrome window instantly):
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
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
SECRETS_DIR = PROJECT_DIR / "secrets"
PROFILE_DIR = SECRETS_DIR / "studio_profile"
TOKEN_FILE = SECRETS_DIR / "youtube_token.json"
EXPECTED_CHANNEL_ID = "UCXSuYk6Zxc4x4rbg1ZgFVJw"
CDP_PORT = 9223

CHROME_CANDIDATES = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
]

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


def find_chrome() -> str:
    for p in CHROME_CANDIDATES:
        if p.exists():
            return str(p)
    raise FileNotFoundError("Google Chrome not found in standard Program Files paths.")


def resolve_titles_via_api(video_ids: list[str]) -> dict[str, str]:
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


class CDPClient:
    def __init__(self, ws_url: str, timeout: float = 20.0):
        import websocket

        self.ws = websocket.create_connection(ws_url, timeout=timeout, suppress_origin=True)
        self._seq = 0

    def send(self, method: str, params: dict | None = None) -> dict:
        self._seq += 1
        msg_id = self._seq
        payload = {"id": msg_id, "method": method}
        if params:
            payload["params"] = params
        self.ws.send(json.dumps(payload))
        while True:
            raw = self.ws.recv()
            data = json.loads(raw)
            if data.get("id") == msg_id:
                if "error" in data:
                    raise RuntimeError(f"CDP {method} error: {data['error']}")
                return data.get("result", {})

    def eval_js(self, expression: str):
        res = self.send(
            "Runtime.evaluate",
            {"expression": expression, "returnByValue": True, "awaitPromise": True},
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS error: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def close(self):
        try:
            self.ws.close()
        except Exception:
            pass


def do_login() -> int:
    chrome = find_chrome()
    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    print(f"[*] Launching real Google Chrome with profile: {PROFILE_DIR}", flush=True)
    print(f"[*] Sign in to YouTube Studio for RadiCalzMad ({EXPECTED_CHANNEL_ID}).", flush=True)
    print("[*] Close that Chrome window (or press ENTER here) once Studio loads.", flush=True)

    # Normal Chrome launch (no automation flags) so Google Sign-In works cleanly.
    proc = subprocess.Popen(
        [
            chrome,
            f"--user-data-dir={PROFILE_DIR}",
            "--no-first-run",
            "--no-default-browser-check",
            "--new-window",
            "https://studio.youtube.com/",
        ]
    )
    try:
        input("\n>>> Press ENTER once you're signed into RadiCalzMad in YouTube Studio... ")
    except EOFError:
        proc.wait()
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
    print("[OK] Dedicated Studio profile saved in gitignored secrets/studio_profile/.", flush=True)
    return 0


def wait_for_cdp(port: int, timeout: float = 15.0) -> str:
    deadline = time.time() + timeout
    url = f"http://127.0.0.1:{port}/json/list"
    last_err = None
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2) as r:
                tabs = json.loads(r.read().decode("utf-8"))
            for t in tabs:
                if t.get("type") == "page" and t.get("webSocketDebuggerUrl"):
                    return t["webSocketDebuggerUrl"]
        except Exception as exc:
            last_err = exc
        time.sleep(0.4)
    raise RuntimeError(f"Chrome CDP port {port} did not come up in {timeout}s: {last_err}")


def link_one_short(cdp: CDPClient, short_id: str, target_title: str, dry_run: bool = False) -> str:
    edit_url = f"https://studio.youtube.com/video/{short_id}/edit"
    print(f"\n[*] {short_id} -> '{target_title}'", flush=True)
    cdp.send("Page.navigate", {"url": edit_url})

    # Wait for YouTube Studio's ytcp-shorts-content-links-picker (or login redirect)
    deadline = time.time() + 30.0
    rel_state = None
    while time.time() < deadline:
        info = cdp.eval_js(
            """(() => {
              const href = location.href;
              if (href.includes('accounts.google.com')) return {state: 'login'};
              const picker = document.querySelector('ytcp-shorts-content-links-picker');
              if (picker) return {state: 'ready', label: (picker.innerText || '').trim()};
              return {state: 'loading', href};
            })()"""
        )
        if info and info.get("state") == "login":
            raise RuntimeError(
                "Studio profile is signed out! Run:\n"
                r"  .venv\Scripts\python.exe scripts\link_related_videos.py --login"
            )
        if info and info.get("state") == "ready":
            rel_state = info
            break
        time.sleep(0.6)

    if not rel_state:
        raise TimeoutError(f"Timed out waiting for ytcp-shorts-content-links-picker on {edit_url}")

    if target_title.lower() in (rel_state.get("label") or "").lower():
        print(f"  [ALREADY_LINKED] {short_id}", flush=True)
        return "already_linked"

    # Click the trigger inside ytcp-shorts-content-links-picker (supports Shadow DOM)
    clicked = cdp.eval_js(
        """(() => {
          const picker = document.querySelector('ytcp-shorts-content-links-picker');
          if (!picker) return false;
          picker.scrollIntoView({block: 'center'});
          const trigger = picker.querySelector('ytcp-dropdown-trigger, button, [role="button"], #trigger')
            || (picker.shadowRoot && picker.shadowRoot.querySelector('ytcp-dropdown-trigger, button, [role="button"], #trigger'))
            || picker;
          trigger.click();
          return true;
        })()"""
    )
    if not clicked:
        raise RuntimeError("Failed to click Related video picker")

    # Wait for matching card/option inside the pick dialog (with search fallback)
    target_json = json.dumps(target_title)
    deadline = time.time() + 18.0
    typed_search = False
    found_option = False
    while time.time() < deadline:
        res = cdp.eval_js(
            f"""(() => {{
              const needle = {target_json}.toLowerCase();
              const hits = [];
              const walk = (root) => {{
                for (const el of root.querySelectorAll('ytcp-entity-card, [role="option"], ytcp-video-list-cell-video')) {{
                  const t = ((el.getAttribute && el.getAttribute('aria-label')) || el.innerText || '').toLowerCase();
                  if (t.includes(needle)) hits.push(el);
                }}
                for (const el of root.querySelectorAll('*')) {{
                  if (el.shadowRoot) walk(el.shadowRoot);
                }}
              }};
              walk(document);
              if (hits.length > 0) {{
                hits[0].scrollIntoView({{block: 'center'}});
                return 'found';
              }}
              const dlg = document.querySelector('ytcp-video-pick-dialog, tp-yt-paper-dialog');
              const inp = dlg ? (dlg.querySelector('input') || (dlg.shadowRoot && dlg.shadowRoot.querySelector('input'))) : null;
              return inp ? 'need_search' : 'waiting';
            }})()"""
        )
        if res == "found":
            found_option = True
            break
        if res == "need_search" and not typed_search:
            typed_search = True
            q_json = json.dumps(target_title[:55])
            cdp.eval_js(
                f"""(() => {{
                  const dlg = document.querySelector('ytcp-video-pick-dialog, tp-yt-paper-dialog');
                  const inp = dlg ? (dlg.querySelector('input') || (dlg.shadowRoot && dlg.shadowRoot.querySelector('input'))) : null;
                  if (!inp) return false;
                  inp.focus();
                  inp.value = {q_json};
                  inp.dispatchEvent(new Event('input', {{bubbles: true}}));
                  inp.dispatchEvent(new Event('change', {{bubbles: true}}));
                  return true;
                }})()"""
            )
        time.sleep(0.6)

    if not found_option:
        raise TimeoutError(f"Could not find picker option matching '{target_title}'")

    if dry_run:
        print(f"  [DRY_RUN] Found option matching '{target_title}' (not saving).", flush=True)
        return "dry_run_ok"

    # Click the matching option
    opt_clicked = cdp.eval_js(
        f"""(() => {{
          const needle = {target_json}.toLowerCase();
          let hit = null;
          const walk = (root) => {{
            if (hit) return;
            for (const el of root.querySelectorAll('ytcp-entity-card, [role="option"], ytcp-video-list-cell-video')) {{
              const t = ((el.getAttribute && el.getAttribute('aria-label')) || el.innerText || '').toLowerCase();
              if (t.includes(needle)) {{ hit = el; return; }}
            }}
            for (const el of root.querySelectorAll('*')) {{
              if (el.shadowRoot) walk(el.shadowRoot);
            }}
          }};
          walk(document);
          if (!hit) return false;
          hit.click();
          return true;
        }})()"""
    )
    if not opt_clicked:
        raise RuntimeError("Failed to click target option")

    time.sleep(0.9)

    # Click Save
    save_res = cdp.eval_js(
        """(() => {
          const host = document.querySelector('ytcp-button#save');
          const btn = (host && host.querySelector('button'))
            || (host && host.shadowRoot && host.shadowRoot.querySelector('button'))
            || host
            || Array.from(document.querySelectorAll('button')).find(b => (b.innerText || '').trim().toLowerCase() === 'save');
          if (!btn) return 'missing';
          const dis = btn.disabled || btn.getAttribute('aria-disabled') === 'true' || (host && host.hasAttribute('disabled'));
          if (dis) return 'disabled';
          btn.click();
          return 'clicked';
        })()"""
    )
    if save_res == "disabled":
        print(f"  [NO_CHANGE] Save stayed disabled for {short_id}", flush=True)
        return "no_change"
    if save_res != "clicked":
        raise RuntimeError(f"Save button state: {save_res}")

    # Wait for "Changes saved" confirmation (or Save button returning disabled)
    deadline = time.time() + 20.0
    while time.time() < deadline:
        saved = cdp.eval_js(
            """(() => {
              const txt = (document.body.innerText || '').toLowerCase();
              const host = document.querySelector('ytcp-button#save');
              const btn = host ? (host.querySelector('button') || (host.shadowRoot && host.shadowRoot.querySelector('button'))) : null;
              const dis = btn ? (btn.disabled || btn.getAttribute('aria-disabled') === 'true') : (host ? host.hasAttribute('disabled') : false);
              return txt.includes('changes saved') || dis;
            })()"""
        )
        if saved:
            print(f"  [SAVED] {short_id} -> {target_title}", flush=True)
            return "saved"
        time.sleep(0.5)
    raise TimeoutError(f"Timed out waiting for Save confirmation on {short_id}")


def link_pairs(pairs: list[tuple[str, str, str]], headed: bool = False, dry_run: bool = False) -> list[dict]:
    if not PROFILE_DIR.exists():
        raise SystemExit(
            f"[ERR] No saved Studio profile at {PROFILE_DIR}.\n"
            r"Run one-time setup first: .venv\Scripts\python.exe scripts\link_related_videos.py --login"
        )

    chrome = find_chrome()
    args = [
        chrome,
        f"--user-data-dir={PROFILE_DIR}",
        f"--remote-debugging-port={CDP_PORT}",
        "--remote-allow-origins=*",
        "--no-first-run",
        "--no-default-browser-check",
        "--window-size=1366,900",
    ]
    if not headed:
        args.append("--headless=new")
    args.append("about:blank")

    proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    cdp = None
    results = []
    try:
        ws_url = wait_for_cdp(CDP_PORT, timeout=15.0)
        cdp = CDPClient(ws_url, timeout=25.0)
        cdp.send("Page.enable")
        cdp.send("Runtime.enable")
        if not headed:
            # Strip HeadlessChrome from UA so YouTube Studio doesn't serve the unsupported-browser interstitial.
            ua = (cdp.eval_js("navigator.userAgent") or "").replace("HeadlessChrome", "Chrome")
            if ua:
                cdp.send("Network.setUserAgentOverride", {"userAgent": ua})
        for short_id, target_id, target_title in pairs:
            try:
                status = link_one_short(cdp, short_id, target_title, dry_run=dry_run)
                results.append({"short_id": short_id, "target_id": target_id, "target_title": target_title, "status": status})
            except RuntimeError:
                raise
            except Exception as exc:
                print(f"  [ERR] {short_id}: {exc}", flush=True)
                results.append({"short_id": short_id, "target_id": target_id, "target_title": target_title, "status": f"error: {exc}"})
    finally:
        if cdp:
            try:
                cdp.send("Browser.close")
            except Exception:
                pass
            cdp.close()
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
    return results


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Auto-link YouTube Shorts Related Videos in Studio via Chrome CDP")
    p.add_argument("--login", action="store_true", help="One-time normal Chrome login into secrets/studio_profile/")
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
            pairs.append((it["short_id"].strip(), (it.get("target_id") or "").strip(), (it.get("target_title") or "").strip()))

    for raw in args.pair:
        if "=" not in raw:
            raise ValueError(f"Invalid --pair '{raw}' (expected SHORT_ID=TARGET)")
        sid, rhs = raw.split("=", 1)
        sid, rhs = sid.strip(), rhs.strip()
        pairs.append((sid, rhs, "") if re.fullmatch(r"[A-Za-z0-9_-]{11}", rhs) else (sid, "", rhs))

    if not pairs:
        print("Nothing to link. Use --login, --batch-b11, --pair, or --map.", flush=True)
        return 1

    missing_ids = [tid for _, tid, ttl in pairs if not ttl and tid]
    if missing_ids:
        title_map = resolve_titles_via_api(missing_ids)
        pairs = [(sid, tid, ttl or title_map.get(tid, "")) for sid, tid, ttl in pairs]

    unresolved = [sid for sid, _, ttl in pairs if not ttl]
    if unresolved:
        raise SystemExit(f"[ERR] Could not resolve target title for: {unresolved}")

    results = link_pairs(pairs, headed=args.headed, dry_run=args.dry_run)
    ok = sum(1 for r in results if r["status"] in {"saved", "already_linked", "dry_run_ok"})
    print(f"\n=== LINK SUMMARY: {ok}/{len(results)} OK ===", flush=True)
    for r in results:
        print(f"  {r['short_id']} -> {r['target_id'] or r['target_title']} : {r['status']}", flush=True)
    return 0 if ok == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
