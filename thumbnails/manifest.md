# RadiCalzMad — Kei Mascot Thumbnail & Reaction System

Canonical visual kit for **Valorant `16:9` videos only** (Re:Zero / DBZ What-If videos stay on their franchise thumbnails).

## Locked Character Canon (Kei)
- **Identity:** Young adult anime beauty, midnight navy-black layered hair with subtle cyan & warm amber-gold inner highlights, amber-gold irises, glowing amber-cyan **firefly hairpin** anchored on her **left side**.
- **Facing:** 3/4 left (sits cleanly on right edge of `1280×720` thumbnail, looking toward gameplay + Glass HUD Reaction Pill).
- **Appeal:** Bold PG-13 glamorous streetwear silhouette (YouTube-safe, zero ad throttling, zero explicit nudity).

## 4 Canonical Vibes (`thumbnails/refs/` → `thumbnails/cutouts/` → `public/kei/`)
| Vibe Key | Outfit & Energy | Accent | Used For |
| :--- | :--- | :--- | :--- |
| `hype_ace` | Off-shoulder black/slate techwear jacket + sweetheart crop top, collar-tug smirk | Cyan `#00E8FF` / Amber `#FFC43D` | Aces, high-HS pops, Hush/Chamber carry recaps |
| `chill_zen` | Off-shoulder cream knit cardigan + fitted dark tank + matte neck headphones, soft half-smile | Golden `#FFC45C` / Jade `#76E0D0` | Vibe/flow reels, calm games, cross-era retrospectives |
| `throwback_vault` | Retro 90s espresso/cream varsity bomber + gold-trimmed halter crop top, playful wink + peace sign | Coral-Amber `#FF984A` / Gold `#FFDE7D` | 2023/2026 Throwback Vaults, Corrode |
| `tilt_chaos` | Unzipped off-shoulder dark hoodie + rose-trimmed cropped sports tank + iced coffee, deadpan side-eye | Crimson `#FF4866` / Amber `#FFBE44` | Chaos clips, high-death/close-loss suspense recaps |

## Live `16:9` Video Manifest (`15` Videos on `RadiCalzMad`)
- `wh-oYIkJeC0` — `op_m03_hush_abyss_36k_16x9.mp4` (`hype_ace`, spoiler-free)
- `esOczb_Ih8I` — `op_m01_chamber_haven_30k_16x9.mp4` (`hype_ace`, spoiler-free)
- `cfpXPNWZIlo` — `op_m02_hush_lotus_26k_16x9.mp4` (`chill_zen`, spoiler-free)
- `3BzZf60dU2w` — `op_m07_hush_bind_16k_16x9.mp4` (`chill_zen`, spoiler-free)
- `H8hRgfB6BoI` — `op_m08_hush_summit_22k_16x9.mp4` (`hype_ace`, spoiler-free)
- `e5D_TJr2Hgk` — `op_m09_hush_abyss_21k_16x9.mp4` (`tilt_chaos`, spoiler-free)
- `UzZImxfk4Vc` — `op_m10_hush_corrode_25k_16x9.mp4` (`throwback_vault`, spoiler-free)
- `ps4mhaaOCPs` — `op_m11_reyna_sunset_22k_16x9.mp4` (`tilt_chaos`, spoiler-free)
- `UrklD55H3SU` — `beat_cross_era_vault_16x9.mp4` (`chill_zen`)
- `2-NQ2-2HGgk` — `beat_23_throwback_aces_16x9.mp4` (`throwback_vault`)
- `-R7J4GP5P8M` — `beat_26_vault_aces_16x9.mp4` (`throwback_vault`)
- `0hPtKxJDK8M` — `eggwick_3_aces_youtube_16x9.mp4` (`hype_ace`)
- `5-paI0YMEb8` — `beat_batch2_aces_clutches_16x9.mp4` (`hype_ace`)
- `IRKvwM6auLo` — `beat_six_aces_each_kill_16x9.mp4` (`hype_ace`)
- `jOPLj99dNOU` — `november_aces_and_chaos_16x9.mp4` (`tilt_chaos`)

## Commands
- Render all thumbnails: `python scripts/build_kei_thumbnails.py`
- Render + upload all to YouTube: `python scripts/build_kei_thumbnails.py --upload`
- Render/upload specific video ID(s): `python scripts/build_kei_thumbnails.py wh-oYIkJeC0 --upload`

## Weekly Wardrobe Expansion (Rotating Seasonal Drops)
All 4 canonical vibes (`hype_ace`, `chill_zen`, `throwback_vault`, `tilt_chaos`) are active in BOTH `16:9` thumbnails/overlays and `9:16` Shorts outros (`KeiShortsOutro.tsx`). When generating weekly outfit drops (via `image-generator` **1 at a time** to avoid `503` burst limits, or `google-flow-batch`), keep the locked identity (midnight navy-black hair w/ cyan & amber highlights, amber-gold eyes, left-side firefly hairpin, 3/4 left facing, flat `#DCE1E8` studio bg for clean flood-fill cutout):

### Week 2 Drop (`_w2`, LIVE in `thumbnails/refs/`, `thumbnails/cutouts/`, `public/kei/` — `2026-12-27`)
| File | Outfit & Energy | Cutout |
| :--- | :--- | :--- |
| `kei_hype_ace_w2.png` | Cyber-Neon Streetwear (cropped cyan/amber windbreaker + fingerless gloves) | `1221 KB`, spotless |
| `kei_chill_zen_w2.png` | Cozy Winter Café (cream cable-knit turtleneck, slate scarf, matte-black mug) | `1237 KB`, spotless |
| `kei_throwback_vault_w2.png` | Pro Esports Jersey (black/gold/coral cropped jersey, arm sleeve, winking salute) | `1032 KB`, spotless |
| `kei_tilt_chaos_w2.png` | Late-Night Ramen Hoodie (deadpan side-eye, plain ramen cup, chopsticks, white ribbed tank) | `1041 KB`, spotless |

- **Next Drop Ideas (`_w4`+):** Cyber Samurai Techwear, Cozy Winter Blanket Café, Music Festival Streetwear, Formal Suit & Tie.
- **Note:** `image-generator` backend (`gemini-nano-banana-3`) sheds concurrent 4x bursts with `HTTP 503` — always fire **1 portrait at a time**.
- **ComfyUI Local Alternative:** `Y:\Utils\ComfyUI\ComfyUI\` has `animagine-xl-4.0-opt.safetensors` (`6.46 GB`) + `CLIP-ViT-H-14` (`2.35 GB`) + `ip-adapter-plus_sdxl_vit-h.safetensors` (`13.6s/img` on RTX 4070); UI-format Gala workflow saved at `Y:\valorant-work\kei_bakeoff\kei_gala_ipadapter_workflow.json`.

### Week 3 Drop (`_w3`, LIVE in `thumbnails/refs/`, `thumbnails/cutouts/`, `public/kei/` — `2026-12-28`)
| File | Outfit & Energy | Cutout |
| :--- | :--- | :--- |
| `kei_hype_ace_w3.png` | Valorant Tactical Jacket (charcoal field jacket, cyan straps, amber chest pin, fingerless gloves) | `1073 KB`, spotless |
| `kei_chill_zen_w3.png` | Summer Café Sunset (off-shoulder ivory linen wrap top, sun pendant, sunglasses, iced matcha) | `1197 KB`, clean |
| `kei_throwback_vault_w3.png` | Awards Gala (obsidian satin off-shoulder blazer, champagne-gold cocktail dress, winking) | `1151 KB`, spotless |
| `kei_tilt_chaos_w3.png` | Rainy Street Trench (dark-espresso cropped trench w/ crimson lining, compact umbrella, side-eye) | `1101 KB`, spotless |
