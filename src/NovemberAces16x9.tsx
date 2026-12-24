import React from "react";
import {
  AbsoluteFill,
  Audio,
  OffthreadVideo,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { EggwickCaption, EwCaptionCue } from "./components/EggwickCaption";
import { TargetLockReticle } from "./components/TargetLockReticle";
import { WonBannerFreeze } from "./components/WonBannerFreeze";

/*
 * NOVEMBER ACES & CHAOS — 16:9 YouTube Highlight Video (~105.5s @ 60fps = 6330 frames)
 * All segments sourced from untouched November 2026 240fps HDR10 ShadowPlay clips.
 *
 * Timeline breakdown:
 *   0.0 -  7.5s : Cold Open — 0.05s Defuse Pain ("I TOLD YOU I WAS WAITING FOR YOU TO DIE!")
 *   7.5 - 30.0s : Act 1 — 22 HP Ghost 4K on Corrode ("HELP ME! ... I SHOT GOOD.") [22.5s]
 *  30.0 - 55.0s : Act 2 — Sunset Pistol 4K Clutch ("WHY DID YOU DISPLACE ME, COWARD?!") [25.0s]
 *  55.0 - 77.0s : Act 3 — Ghost-Only 5K Ace ("REVERSE ACE!") [22.0s]
 *  77.0 - 96.5s : Act 4 — Lotus 11-8 -> 12-8 0.80s 5K Ace ("GAME OF THE YEAR EDITION!") [19.5s? Wait: let's give Act 4 28s!]
 *
 * Let's lock exact clean segment lengths:
 *   Cold Open:   0.0 ->  7.5s ( 7.5s) : pain_cold_open.mp4 [9.2 .. 16.7]
 *   Act 1:       7.5 -> 29.5s (22.0s) : ghost_22hp_4k.mp4 [0.0..12.5 (12.5s)] + [20.0..29.5 (9.5s)]
 *   Act 2:      29.5 -> 54.5s (25.0s) : sunset_pistol_4k.mp4 [11.5 .. 36.5]
 *   Act 3:      54.5 -> 78.5s (24.0s) : ghost_5k_ace.mp4 [0.0..10.5 (10.5s)] + [31.5..45.0 (13.5s)]
 *   Act 4:      78.5 ->108.5s (30.0s) : lotus_goty_5k_ace.mp4 [6.0..19.0 (13.0s)] + [23.0..40.0? Wait: GOTY audio is at 44.3..46.1s!]
 *   Wait: in lotus_goty_5k_ace.mp4:
 *     6.0..19.5 (13.5s) -> Kills #1, #2, #3, #4
 *     23.5..46.8 (23.3s) -> Kill #5 at 28.0s (0.80s left!), ACE banner at 32.0s, "GOATED / GAME OF THE YEAR EDITION" at 29..46.5s!
 *     So Act 4 = 36.8s OR if we trim 14.5..18.5? Actually 6.0..13.5 (7.5s) + 17.5..46.5 (29.0s)? Let's check: 27s is super punchy if we do 7.0..13.5 (6.5s) + 23.0..46.5 (23.5s) = 30.0s!
 *   Outro Stinger: 108.5 -> 121.5s (13.0s): sunset_360_stinger.mp4 [3.5 .. 16.5] -> "I ALWAYS DO 360 LIKE THIS!"
 * Total = 121.5s = 7290 frames @ 60fps!
 */

const CUES: EwCaptionCue[] = [
  // Cold Open (0 - 7.5s)
  { startSec: 0.3, endSec: 2.3, text: "\"I WAS WAITING FOR YOU TO DIE!\"", accentWord: "DIE", accentColor: "#FF4655", sub: "0.05s DEFUSE PAIN" },
  { startSec: 2.4, endSec: 5.1, text: "\"I KILLED 3 IN SAVE ROUND!!\"", accentWord: "KILLED 3", accentColor: "#FFE600" },
  { startSec: 5.3, endSec: 7.3, text: "SO HE STOPPED TRUSTING HIS TEAM.", accentWord: "STOPPED", accentColor: "#00F0FF" },

  // Act 1: 22 HP Ghost 4K (7.5 - 29.5s)
  { startSec: 7.7, endSec: 10.5, text: "ACT 1 // CORRODE GHOST 4K", accentWord: "GHOST 4K", accentColor: "#00F0FF", sub: "240 FPS SHADOWPLAY" },
  { startSec: 11.2, endSec: 14.5, text: "DOUBLE KILL -> \"HELP ME!!\" 😱", accentWord: "HELP ME", accentColor: "#FF4655" },
  { startSec: 15.5, endSec: 19.5, text: "SURVIVED ON 22 HP 💀", accentWord: "22 HP", accentColor: "#FFE600" },
  { startSec: 22.5, endSec: 25.5, text: "\"ONE MORE... ONE MORE!\"", accentWord: "ONE MORE", accentColor: "#00F0FF" },
  { startSec: 26.2, endSec: 29.2, text: "\"I SHOT GOOD.\" (4K LOCKED)", accentWord: "4K LOCKED", accentColor: "#FFE600" },

  // Act 2: Sunset Pistol 4K (29.5 - 54.5s)
  { startSec: 29.8, endSec: 32.8, text: "ACT 2 // SUNSET PISTOL 4K", accentWord: "PISTOL 4K", accentColor: "#00F0FF" },
  { startSec: 37.5, endSec: 41.2, text: "15 HP DEFUSE HOLD?! 👀", accentWord: "15 HP", accentColor: "#FFE600" },
  { startSec: 41.8, endSec: 45.8, text: "\"WHY DID YOU DISPLACE ME?!\"", accentWord: "DISPLACE", accentColor: "#FF4655" },
  { startSec: 46.2, endSec: 49.8, text: "\"YOU COWARD!!\" 😂", accentWord: "COWARD", accentColor: "#FFE600" },
  { startSec: 50.2, endSec: 54.2, text: "CHAT: \"HAHAHAHA W\" 🏆", accentWord: "HAHAHAHA W", accentColor: "#00F0FF", sub: "PISTOL ROUND 4K" },

  // Act 3: Ghost Only 5K Ace (54.5 - 78.5s)
  { startSec: 54.8, endSec: 57.8, text: "ACT 3 // GHOST-ONLY 5K ACE", accentWord: "5K ACE", accentColor: "#FFE600" },
  { startSec: 58.5, endSec: 63.5, text: "3 QUICK ONES WITH THE GHOST 🎯", accentWord: "3 QUICK", accentColor: "#00F0FF" },
  { startSec: 66.5, endSec: 71.0, text: "2 LEFT... NO RIFLE NEEDED", accentWord: "NO RIFLE", accentColor: "#FF4655" },
  { startSec: 72.0, endSec: 78.0, text: "5K ACE -> \"REVERSE ACE!!\" 💀", accentWord: "5K ACE", accentColor: "#FFE600", sub: "1 / 2 ACES COMPLETED" },

  // Act 4: Lotus 0.80s GOTY 5K Ace (78.5 - 108.5s)
  { startSec: 78.8, endSec: 82.0, text: "ACT 4 // 11-8 LOTUS CLUTCH", accentWord: "CLUTCH", accentColor: "#C77DFF", sub: "WATCH THE ROUND TIMER" },
  { startSec: 83.0, endSec: 86.5, text: "2 DOWN ON B SITE 🔥", accentWord: "2 DOWN", accentColor: "#FFE600" },
  { startSec: 87.5, endSec: 91.5, text: "0.80 SECONDS ON THE CLOCK!! ⏳", accentWord: "0.80 SECONDS", accentColor: "#FF4655" },
  { startSec: 92.5, endSec: 98.0, text: "\"BRO HE IS GOATED!!\" 👑", accentWord: "GOATED", accentColor: "#FFE600", sub: "2 / 2 ACES COMPLETED" },
  { startSec: 101.5, endSec: 108.0, text: "\"GAME OF THE YEAR EDITION!!\"", accentWord: "GAME OF THE YEAR", accentColor: "#00F0FF" },

  // Outro Stinger: Sunset 360 (108.5 - 121.5s)
  { startSec: 109.0, endSec: 113.0, text: "BONUS // THE 360° FINISH 🌀", accentWord: "360°", accentColor: "#FFE600" },
  { startSec: 113.5, endSec: 121.0, text: "\"I ALWAYS DO 360 LIKE THIS\" 😎", accentWord: "360", accentColor: "#00F0FF", sub: "RADICALZMAD // SUBSCRIBE" },
];

export const NovemberAces16x9: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  // Dynamic BGM volume: drop to dead silence on cold-open punchline & "YOU COWARD!" joke, swell on Aces
  const bgmVol = interpolate(
    t,
    [0, 5.1, 5.3, 7.3, 7.6, 45.8, 46.2, 49.5, 50.0, 91.5, 118.5, 121.5],
    [0.14, 0.14, 0.0, 0.0, 0.2, 0.2, 0.0, 0.0, 0.22, 0.28, 0.24, 0.0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  // Punch-in zooms on key comedy & clutch peaks
  let zoom = 1.0;
  if (t >= 5.3 && t < 7.5) zoom = 1.15;
  else if (t >= 46.2 && t < 49.5) zoom = 1.16;
  else if (t >= 72.5 && t < 75.0) zoom = 1.12;
  else if (t >= 89.0 && t < 93.5) zoom = 1.15;
  else if (t >= 112.5 && t < 115.0) zoom = 1.15;

  // Screen shake on Ace & big clutch impacts
  const impactTimes = [27.5, 44.5, 73.0, 90.0, 112.5];
  let shakeX = 0;
  let shakeY = 0;
  for (const imp of impactTimes) {
    const dt = t - imp;
    if (dt >= 0 && dt < 0.42) {
      const damp = 1 - dt / 0.42;
      shakeX += Math.sin(dt * 90) * 16 * damp;
      shakeY += Math.cos(dt * 100) * 12 * damp;
    }
  }

  const acesCount = t < 73.0 ? 0 : t < 90.0 ? 1 : 2;
  const actLabel =
    t < 7.5
      ? "COLD OPEN"
      : t < 29.5
      ? "ACT 1 // 22 HP 4K"
      : t < 54.5
      ? "ACT 2 // PISTOL 4K"
      : t < 78.5
      ? "ACT 3 // GHOST ACE"
      : t < 108.5
      ? "ACT 4 // 0.80s ACE"
      : "STINGER // 360°";

  return (
    <AbsoluteFill style={{ backgroundColor: "#070A13" }}>
      <Audio src={staticFile("music/Before_the_Match.mp3")} volume={bgmVol} />

      {/* Meme SFX hits */}
      <Sequence from={Math.round(5.3 * fps)} durationInFrames={65}>
        <Audio src={staticFile("ew_sfx/vine_boom.wav")} volume={0.85} />
      </Sequence>
      <Sequence from={Math.round(7.4 * fps)} durationInFrames={20}>
        <Audio src={staticFile("ew_sfx/whoosh.wav")} volume={0.7} />
      </Sequence>
      <Sequence from={Math.round(29.4 * fps)} durationInFrames={20}>
        <Audio src={staticFile("ew_sfx/whoosh.wav")} volume={0.7} />
      </Sequence>
      <Sequence from={Math.round(46.2 * fps)} durationInFrames={25}>
        <Audio src={staticFile("ew_sfx/bonk.wav")} volume={0.75} />
      </Sequence>
      <Sequence from={Math.round(54.4 * fps)} durationInFrames={20}>
        <Audio src={staticFile("ew_sfx/whoosh.wav")} volume={0.7} />
      </Sequence>
      <Sequence from={Math.round(73.0 * fps)} durationInFrames={65}>
        <Audio src={staticFile("ew_sfx/vine_boom.wav")} volume={0.9} />
      </Sequence>
      <Sequence from={Math.round(78.4 * fps)} durationInFrames={20}>
        <Audio src={staticFile("ew_sfx/whoosh.wav")} volume={0.7} />
      </Sequence>
      <Sequence from={Math.round(90.0 * fps)} durationInFrames={65}>
        <Audio src={staticFile("ew_sfx/vine_boom.wav")} volume={0.92} />
      </Sequence>
      <Sequence from={Math.round(108.4 * fps)} durationInFrames={20}>
        <Audio src={staticFile("ew_sfx/whoosh.wav")} volume={0.75} />
      </Sequence>
      <Sequence from={Math.round(112.5 * fps)} durationInFrames={65}>
        <Audio src={staticFile("ew_sfx/vine_boom.wav")} volume={0.85} />
      </Sequence>

      <AbsoluteFill style={{ transform: `scale(${zoom}) translate(${shakeX}px, ${shakeY}px)` }}>
        {/* Cold Open (0 - 7.5s): Pain 4K Defuse */}
        <Sequence from={0} durationInFrames={Math.round(7.5 * fps)}>
          <OffthreadVideo
            src={staticFile("nov_clips/pain_cold_open.mp4")}
            startFrom={Math.round(9.2 * fps)}
            endAt={Math.round(16.7 * fps)}
          />
        </Sequence>

        {/* Act 1 (7.5 - 29.5s): Corrode 22HP Ghost 4K */}
        <Sequence from={Math.round(7.5 * fps)} durationInFrames={Math.round(12.5 * fps)}>
          <OffthreadVideo
            src={staticFile("nov_clips/ghost_22hp_4k.mp4")}
            startFrom={0}
            endAt={Math.round(12.5 * fps)}
          />
        </Sequence>
        <Sequence from={Math.round(20.0 * fps)} durationInFrames={Math.round(9.5 * fps)}>
          <OffthreadVideo
            src={staticFile("nov_clips/ghost_22hp_4k.mp4")}
            startFrom={Math.round(20.0 * fps)}
            endAt={Math.round(29.5 * fps)}
          />
        </Sequence>

        {/* Act 2 (29.5 - 54.5s): Sunset Pistol 4K */}
        <Sequence from={Math.round(29.5 * fps)} durationInFrames={Math.round(25.0 * fps)}>
          <OffthreadVideo
            src={staticFile("nov_clips/sunset_pistol_4k.mp4")}
            startFrom={Math.round(11.5 * fps)}
            endAt={Math.round(36.5 * fps)}
          />
        </Sequence>

        {/* Act 3 (54.5 - 78.5s): Ghost-Only 5K Ace */}
        <Sequence from={Math.round(54.5 * fps)} durationInFrames={Math.round(10.5 * fps)}>
          <OffthreadVideo
            src={staticFile("nov_clips/ghost_5k_ace.mp4")}
            startFrom={0}
            endAt={Math.round(10.5 * fps)}
          />
        </Sequence>
        <Sequence from={Math.round(65.0 * fps)} durationInFrames={Math.round(13.5 * fps)}>
          <OffthreadVideo
            src={staticFile("nov_clips/ghost_5k_ace.mp4")}
            startFrom={Math.round(31.5 * fps)}
            endAt={Math.round(45.0 * fps)}
          />
        </Sequence>

        {/* Act 4 (78.5 - 108.5s): Lotus 0.80s GOTY 5K Ace */}
        <Sequence from={Math.round(78.5 * fps)} durationInFrames={Math.round(6.5 * fps)}>
          <OffthreadVideo
            src={staticFile("nov_clips/lotus_goty_5k_ace.mp4")}
            startFrom={Math.round(7.0 * fps)}
            endAt={Math.round(13.5 * fps)}
          />
        </Sequence>
        <Sequence from={Math.round(85.0 * fps)} durationInFrames={Math.round(23.5 * fps)}>
          <OffthreadVideo
            src={staticFile("nov_clips/lotus_goty_5k_ace.mp4")}
            startFrom={Math.round(23.0 * fps)}
            endAt={Math.round(46.5 * fps)}
          />
        </Sequence>

        {/* Outro Stinger (108.5 - 121.5s): Sunset 360 Final Kill */}
        <Sequence from={Math.round(108.5 * fps)} durationInFrames={Math.round(13.0 * fps)}>
          <OffthreadVideo
            src={staticFile("nov_clips/sunset_360_stinger.mp4")}
            startFrom={Math.round(3.5 * fps)}
            endAt={Math.round(16.5 * fps)}
          />
        </Sequence>
      </AbsoluteFill>

      {/* Reticle lock-on right on the 0.80s Ace final kill */}
      <TargetLockReticle impactFrame={Math.round(90.0 * fps)} x={50} y={48} />

      {/* Brief hype banner on the 0.80s GOTY Ace */}
      <Sequence from={Math.round(91.1 * fps)} durationInFrames={Math.round(2.0 * fps)}>
        <WonBannerFreeze title="0.80 SEC ACE" subtitle="GAME OF THE YEAR EDITION" />
      </Sequence>

      {/* Top-Left HUD Pill: Act + Ace Counter */}
      <div
        style={{
          position: "absolute",
          top: 14,
          left: 24,
          display: "flex",
          gap: 10,
          alignItems: "center",
        }}
      >
        <div
          style={{
            background: "rgba(7, 10, 19, 0.88)",
            border: "2.5px solid #FFE600",
            borderRadius: 10,
            padding: "5px 14px",
            fontFamily: "'Impact', 'Arial Black', sans-serif",
            fontSize: 22,
            color: "#FFFFFF",
            letterSpacing: 1.4,
            boxShadow: "3px 3px 0 #000000",
          }}
        >
          ACES:{" "}
          <span style={{ color: "#FFE600" }}>
            {acesCount === 0 ? "0 / 2" : acesCount === 1 ? "1 / 2 🔥" : "2 / 2 👑"}
          </span>
        </div>

        <div
          style={{
            background: "rgba(7, 10, 19, 0.85)",
            border: "2px solid #00F0FF",
            borderRadius: 10,
            padding: "5px 12px",
            fontFamily: "'Arial Black', sans-serif",
            fontSize: 17,
            color: "#00F0FF",
            letterSpacing: 1.1,
            boxShadow: "3px 3px 0 #000000",
          }}
        >
          {actLabel}
        </div>
      </div>

      <EggwickCaption cues={CUES} bottomPx={68} fontSize={58} />
    </AbsoluteFill>
  );
};
