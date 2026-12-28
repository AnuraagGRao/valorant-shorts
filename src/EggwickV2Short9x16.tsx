import React from "react";
import {
  AbsoluteFill,
  Audio,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { KaraokeCaption, WordCaption } from "./components/KaraokeCaption";
import { KeiMascotOverlay, KeiOutfitPack, KeiVibe } from "./components/KeiMascotOverlay";
import { KeiShortsOutro } from "./components/KeiShortsOutro";

export interface EggwickV2Event {
  t: number;
  type: "kill" | "death";
  k?: number;
  d?: number;
}

export interface EggwickV2Props {
  clipFile: string;
  /** Optional pre-mixed censored audio WAV/AAC (Game + surgically censored Mic) */
  audioFile?: string;
  durationSec: number;
  bgmFile: string;
  bgmVolume?: number;
  /** Hook badge appears right after cold-open (e.g. 0.45s) or immediately if 0 */
  hookDelaySec?: number;
  agent: string;
  map: string;
  dateLabel?: string;
  badge: string;
  events: EggwickV2Event[];
  words: WordCaption[];
  /** Windows where BGM cuts to dead silence for comedic/punchline impact */
  silenceWindows?: { start: number; end: number }[];
  /** Show magnified top-right killfeed PIP crop above gameplay frame */
  showKillfeedPip?: boolean;
  /** Grayscale + zoom freeze on final death? */
  deathFreezeSec?: number;
  /** Duration of animated Kei outro card (e.g. 3.0s). 0 or omitted = no outro. */
  outroSec?: number;
  /** Kei outfit vibe for live mascot & outro card */
  keiVibe?: KeiVibe;
  /** Wardrobe pack ("w1" original, "w2" Week 2 drop) */
  keiOutfitPack?: KeiOutfitPack;
  /** Optional headline for linked full-match 16:9 recap shown in outro */
  recapLabel?: string;
  /** Optional short line for Kei in the outro speech bubble */
  outroLine?: string;
  /** Gameplay framing: "classic" (1080x608 16:9), "zoom" (1080x1180 tall crop, drops minimap), "fullscreen" (1080x1920 cover) */
  framingMode?: "classic" | "zoom" | "fullscreen";
}

export const EggwickV2Short9x16: React.FC<Record<string, unknown>> = (rawProps) => {
  const {
    clipFile,
    audioFile,
    durationSec,
    bgmFile,
    bgmVolume = 0.20,
    hookDelaySec = 0.35,
    agent,
    map,
    dateLabel,
    badge,
    events = [],
    words = [],
    silenceWindows = [],
    showKillfeedPip = true,
    deathFreezeSec,
    outroSec = 0,
    keiVibe,
    keiOutfitPack = "w1",
    recapLabel,
    outroLine,
    framingMode = "classic",
  } = rawProps as unknown as EggwickV2Props;

  const isZoom = framingMode === "zoom";
  const isFull = framingMode === "fullscreen";

  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;
  const totalSec = durationInFrames / fps;
  const clipFrames = Math.max(1, Math.round(durationSec * fps));
  const outroFrames = Math.max(0, durationInFrames - clipFrames);
  const inOutro = outroSec > 0 && frame >= clipFrames;

  // Voice-reactive BGM ducking (auto-ducks smoothly when Radi is talking, swells gently on outro!)
  const isSpeaking = !inOutro && words.some((w) => t >= w.start - 0.12 && t <= w.end + 0.18);
  const inSilence = !inOutro && silenceWindows.some((sw) => t >= sw.start && t <= sw.end);
  let effectiveBgm = inOutro ? bgmVolume * 1.25 : inSilence ? 0 : isSpeaking ? bgmVolume * 0.32 : bgmVolume;
  if (t > totalSec - 0.7) {
    effectiveBgm *= interpolate(t, [totalSec - 0.7, totalSec], [1, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
  }

  // Track kills & deaths live
  const killEvents = events.filter((e) => e.type === "kill");
  const deathEvents = events.filter((e) => e.type === "death");
  const killsSoFar = killEvents.filter((e) => t >= e.t).length;
  const deathsSoFar = deathEvents.filter((e) => t >= e.t).length;

  const activeKill = [...killEvents].reverse().find((e) => t >= e.t && t < e.t + 0.45);
  const activeDeath = [...deathEvents].reverse().find((e) => t >= e.t && t < e.t + 0.65);
  const recentKill = [...killEvents].reverse().find((e) => t >= e.t && t < e.t + 1.15);
  const recentDeath = [...deathEvents].reverse().find((e) => t >= e.t && t < e.t + 1.25);
  const resolvedVibe: KeiVibe =
    keiVibe ?? (deathFreezeSec !== undefined ? "tilt_chaos" : killEvents.length >= 4 ? "hype_ace" : "throwback_vault");

  // Subtle screen shake & zoom punch on kills/deaths
  let shakeX = 0;
  let shakeY = 0;
  let zoom = 1.0;
  let flashBg = "transparent";
  if (activeKill) {
    const dt = t - activeKill.t;
    const damp = 1 - dt / 0.45;
    const isLast = killsSoFar === killEvents.length;
    const mag = isLast ? 20 : 12;
    shakeX = Math.sin(dt * 95) * mag * damp;
    shakeY = Math.cos(dt * 105) * (mag * 0.7) * damp;
    zoom = 1.0 + (isLast ? 0.10 : 0.05) * damp;
    if (dt < 0.12) {
      flashBg = `rgba(255, 230, 0, ${(1 - dt / 0.12) * (isLast ? 0.35 : 0.18)})`;
    }
  } else if (activeDeath) {
    const dt = t - activeDeath.t;
    const damp = 1 - dt / 0.65;
    shakeX = Math.sin(dt * 85) * 18 * damp;
    shakeY = Math.cos(dt * 95) * 12 * damp;
    zoom = 1.08;
    if (dt < 0.16) {
      flashBg = `rgba(255, 70, 85, ${(1 - dt / 0.16) * 0.38})`;
    }
  }

  const inDeathGray = deathFreezeSec !== undefined && t >= deathFreezeSec;
  if (inDeathGray) {
    zoom = 1.12;
  }

  // Badge pops cleanly after brief cold-open tension
  const badgePop = spring({
    frame: Math.max(0, frame - Math.round(hookDelaySec * fps)),
    fps,
    config: { damping: 12, stiffness: 220, mass: 0.6 },
  });
  const showBadge = t >= hookDelaySec;

  const progressPct = Math.min(100, (frame / Math.max(1, durationInFrames - 1)) * 100);
  const borderColor = inDeathGray || activeDeath ? "#FF4655" : activeKill ? "#00E59B" : "#FFE600";

  return (
    <AbsoluteFill style={{ backgroundColor: "#070A13" }}>
      <Audio src={staticFile(bgmFile)} volume={effectiveBgm} loop />

      {/* Pre-mixed Game + surgically censored Mic audio (stopped cleanly when outro starts) */}
      {audioFile && (
        <Sequence durationInFrames={clipFrames}>
          <Audio src={staticFile(audioFile)} volume={1.0} />
        </Sequence>
      )}

      {/* Main gameplay layer (runs strictly during clipFrames) */}
      <Sequence durationInFrames={clipFrames}>
        <AbsoluteFill>

      {/* Ambient blurred 9:16 backdrop */}
      <AbsoluteFill
        style={{
          filter: `blur(28px) brightness(0.38) ${inDeathGray ? "grayscale(1)" : ""}`,
          transform: "scale(1.18)",
        }}
      >
        <OffthreadVideo
          src={staticFile(clipFile)}
          muted
          style={{ width: "100%", height: "100%", objectFit: "cover" }}
        />
      </AbsoluteFill>

      {/* Magnified Killfeed PIP (top-right crop of 1920x1080 blown up cleanly above gameplay!) */}
      {showKillfeedPip && (
        <div
          style={{
            position: "absolute",
            top: isFull ? 268 : isZoom ? 228 : 356,
            left: "50%",
            transform: "translateX(-50%)",
            width: isZoom || isFull ? 444 : 660,
            height: isZoom || isFull ? 148 : 196,
            borderRadius: 14,
            overflow: "hidden",
            border: `2.5px solid ${activeKill ? "#00E59B" : activeDeath ? "#FF4655" : "rgba(255,255,255,0.28)"}`,
            boxShadow: "0 10px 28px rgba(0,0,0,0.8)",
            backgroundColor: "rgba(7,10,19,0.78)",
            zIndex: 35,
          }}
        >
          <div
            style={{
              width: 1920,
              height: 1080,
              transform: isZoom || isFull
                ? "translate(-1455px, -68px) scale(0.96)"
                : "translate(-1455px, -68px) scale(1.10)",
              transformOrigin: "top left",
            }}
          >
            <OffthreadVideo
              src={staticFile(clipFile)}
              muted
              style={{ width: 1920, height: 1080, filter: inDeathGray ? "grayscale(1)" : undefined }}
            />
          </div>
          <div
            style={{
              position: "absolute",
              top: 6,
              left: 10,
              background: "rgba(7,10,19,0.85)",
              color: "#00F0FF",
              fontFamily: "'Arial Black', sans-serif",
              fontSize: 13,
              letterSpacing: 1.8,
              padding: "2px 8px",
              borderRadius: 5,
            }}
          >
            KILLFEED
          </div>
        </div>
      )}

      {/* Main crisp gameplay window (classic 1080x608 / zoom 1080x1180 / fullscreen 1080x1920) */}
      {isFull ? (
        <AbsoluteFill style={{ transform: `translate(${shakeX}px, ${shakeY}px)` }}>
          <div
            style={{
              width: "100%",
              height: "100%",
              transform: `scale(${zoom})`,
              filter: inDeathGray ? "grayscale(1) contrast(1.12)" : undefined,
            }}
          >
            <OffthreadVideo
              src={staticFile(clipFile)}
              muted={Boolean(audioFile)}
              style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "center center" }}
            />
          </div>
          {flashBg !== "transparent" && (
            <div style={{ position: "absolute", inset: 0, backgroundColor: flashBg, pointerEvents: "none" }} />
          )}
        </AbsoluteFill>
      ) : (
        <AbsoluteFill
          style={{
            justifyContent: isZoom ? "flex-start" : "center",
            alignItems: "center",
            paddingTop: isZoom ? 448 : 0,
            transform: `translate(${shakeX}px, ${shakeY}px)`,
          }}
        >
          <div
            style={{
              width: 1080,
              height: isZoom ? 1180 : 608,
              borderTop: `4px solid ${borderColor}`,
              borderBottom: `4px solid ${borderColor}`,
              overflow: "hidden",
              position: "relative",
              boxShadow: "0 20px 60px rgba(0,0,0,0.92)",
            }}
          >
            <div
              style={{
                width: "100%",
                height: "100%",
                transform: `scale(${zoom})`,
                filter: inDeathGray ? "grayscale(1) contrast(1.12)" : undefined,
              }}
            >
              <OffthreadVideo
                src={staticFile(clipFile)}
                muted={Boolean(audioFile)}
                style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "center center" }}
              />
            </div>
            {flashBg !== "transparent" && (
              <div style={{ position: "absolute", inset: 0, backgroundColor: flashBg, pointerEvents: "none" }} />
            )}
          </div>
        </AbsoluteFill>
      )}

      {/* Top Hook Header (pops right after cold-open!) */}
      {showBadge && (
        <div
          style={{
            position: "absolute",
            top: isZoom || isFull ? 82 : 165,
            left: 24,
            right: 24,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 10,
            transform: `scale(${0.82 + badgePop * 0.18})`,
            zIndex: 45,
          }}
        >
          <div
            style={{
              background: "#FFE600",
              color: "#070A13",
              fontFamily: "'Impact', 'Arial Black', sans-serif",
              fontSize: isZoom || isFull ? 40 : 44,
              padding: isZoom || isFull ? "6px 22px" : "8px 26px",
              borderRadius: 10,
              border: "4px solid #000000",
              boxShadow: "0 6px 0 #000000",
              letterSpacing: 1.5,
              textAlign: "center",
            }}
          >
            {badge}
          </div>
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 12,
              background: "rgba(7, 10, 19, 0.9)",
              border: "2px solid rgba(0, 240, 255, 0.7)",
              borderRadius: 8,
              padding: "5px 16px",
              fontFamily: "'Arial Black', sans-serif",
              fontSize: 18,
              color: "#00F0FF",
              letterSpacing: 1.8,
            }}
          >
            <span>{agent}</span>
            <span style={{ opacity: 0.4 }}>·</span>
            <span>{map}</span>
            {dateLabel && (
              <>
                <span style={{ opacity: 0.4 }}>·</span>
                <span style={{ color: "#CBD5E1" }}>{dateLabel}</span>
              </>
            )}
          </div>
        </div>
      )}

      {/* Live Win vs Fail / Skull Strip right above gameplay */}
      <div
        style={{
          position: "absolute",
          top: isFull ? 430 : isZoom ? 386 : 582,
          left: 36,
          right: 36,
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          zIndex: 40,
        }}
      >
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 10,
            background: "rgba(7, 10, 19, 0.92)",
            border: `2.5px solid ${killsSoFar > 0 ? "#00E59B" : "rgba(255,255,255,0.25)"}`,
            borderRadius: 12,
            padding: "8px 18px",
          }}
        >
          {killEvents.map((_, idx) => (
            <span
              key={idx}
              style={{
                fontSize: 28,
                filter: idx < killsSoFar ? "drop-shadow(0 0 8px #00E59B)" : "grayscale(1) opacity(0.32)",
                display: "inline-block",
              }}
            >
              💀
            </span>
          ))}
          <span style={{ marginLeft: 6, fontFamily: "'Impact', sans-serif", fontSize: 26, color: "#00E59B", letterSpacing: 1.4 }}>
            {killsSoFar}/{killEvents.length}
          </span>
        </div>

        {deathsSoFar > 0 && (
          <div
            style={{
              background: "#FF4655",
              color: "#FFFFFF",
              fontFamily: "'Impact', sans-serif",
              fontSize: 26,
              padding: "8px 18px",
              borderRadius: 10,
              border: "3px solid #000000",
              boxShadow: "0 4px 0 #000000",
              letterSpacing: 1.4,
            }}
          >
            DEATH #{deathsSoFar}
          </div>
        )}
      </div>

      {/* Compact Live Kei Mascot Reaction Badge tucked cleanly between gameplay & captions */}
      {outroSec > 0 && (
        <div
          style={{
            position: "absolute",
            left: isZoom || isFull ? 24 : 44,
            top: isZoom || isFull ? 1260 : 1278,
            width: isZoom || isFull ? 168 : 196,
            height: isZoom || isFull ? 220 : 250,
            zIndex: 42,
            pointerEvents: "none",
          }}
        >
          <KeiMascotOverlay
            vibe={resolvedVibe}
            outfitPack={keiOutfitPack}
            killDt={recentKill ? t - recentKill.t : undefined}
            deathDt={recentDeath ? t - recentDeath.t : undefined}
            killCount={killsSoFar}
            deathCount={deathsSoFar}
            size={isZoom || isFull ? 148 : 172}
          />
        </div>
      )}

      {/* Word-Level Karaoke Captions (with masked swears) */}
      <KaraokeCaption words={words} bottomPx={isZoom || isFull ? 290 : 220} fontSize={isZoom || isFull ? 58 : 64} />
        </AbsoluteFill>
      </Sequence>

      {/* Full 3.0s Animated Kei Outro Card + LIKE/SHARE/SUB + Full-Match Recap Link Teaser */}
      {outroSec > 0 && outroFrames > 0 && (
        <Sequence from={clipFrames} durationInFrames={outroFrames}>
          <KeiShortsOutro
            vibe={resolvedVibe}
            outfitPack={keiOutfitPack}
            recapLabel={recapLabel}
            contextTag={`${agent} · ${map}`}
            keiLine={outroLine ?? (recapLabel ? "Want the full match?" : "Want more clips like this?")}
          />
        </Sequence>
      )}

      {/* Bottom retention progress bar */}
      <div style={{ position: "absolute", bottom: 0, left: 0, right: 0, height: 10, background: "rgba(255,255,255,0.12)" }}>
        <div
          style={{
            width: `${progressPct}%`,
            height: "100%",
            background: inDeathGray ? "#FF4655" : "linear-gradient(90deg, #00F0FF, #FFE600, #00E59B)",
          }}
        />
      </div>
    </AbsoluteFill>
  );
};
