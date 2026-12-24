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
import { EggwickCaption, EwCaptionCue } from "./components/EggwickCaption";
import { TargetLockReticle } from "./components/TargetLockReticle";
import { WonBannerFreeze } from "./components/WonBannerFreeze";

export interface ShortSegment {
  startSec: number;
  durationSec: number;
}

export interface NovShortProps {
  clipFile: string;
  segments: ShortSegment[];
  bgmFile: string;
  bgmVolume?: number;
  badge: string;
  subBadge?: string;
  targetKills: number;
  killTimesSec: number[];
  impactSec: number;
  wonBannerSec?: number;
  wonTitle?: string;
  wonSubtitle?: string;
  zoomWindows?: { startSec: number; endSec: number; scale: number }[];
  sfxHits?: { sec: number; file: string; volume?: number }[];
  silenceWindows?: { startSec: number; endSec: number }[];
  cues: EwCaptionCue[];
}

export const NovEggwickShort9x16: React.FC<Record<string, unknown>> = (rawProps) => {
  const {
    clipFile,
    segments,
    bgmFile,
    bgmVolume = 0.22,
    badge,
    subBadge = "240 FPS SHADOWPLAY // NOV 2026",
    targetKills,
    killTimesSec,
    impactSec,
    wonBannerSec,
    wonTitle = "ACE CLUTCH",
    wonSubtitle = "ENEMY TEAM ELIMINATED",
    zoomWindows = [],
    sfxHits = [],
    silenceWindows = [],
    cues,
  } = rawProps as unknown as NovShortProps;

  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;

  // Dynamic BGM ducking during speech & dead silence on punchlines
  let effectiveBgm = bgmVolume;
  for (const sw of silenceWindows) {
    if (t >= sw.startSec && t <= sw.endSec) {
      effectiveBgm = 0.0;
      break;
    }
  }
  if (t > durationInFrames / fps - 1.2) {
    effectiveBgm *= interpolate(
      t,
      [durationInFrames / fps - 1.2, durationInFrames / fps],
      [1, 0],
      { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
    );
  }

  // Punch-in zoom
  let zoom = 1.0;
  for (const zw of zoomWindows) {
    if (t >= zw.startSec && t <= zw.endSec) {
      zoom = zw.scale;
      break;
    }
  }

  // Screen shake on all kill times (stronger on final impact)
  let shakeX = 0;
  let shakeY = 0;
  let flashOpacity = 0;
  for (const kt of killTimesSec) {
    const dt = t - kt;
    const isFinal = Math.abs(kt - impactSec) < 0.25;
    const dur = isFinal ? 0.45 : 0.22;
    const mag = isFinal ? 22 : 11;
    if (dt >= 0 && dt < dur) {
      const damp = 1 - dt / dur;
      shakeX += Math.sin(dt * 95) * mag * damp;
      shakeY += Math.cos(dt * 105) * (mag * 0.75) * damp;
      if (isFinal && dt < 0.16) {
        flashOpacity = Math.max(flashOpacity, (1 - dt / 0.16) * 0.42);
      }
    }
  }

  const killsSoFar = killTimesSec.filter((kt) => t >= kt).length;
  const progressPct = Math.min(100, (frame / Math.max(1, durationInFrames - 1)) * 100);

  // Build sequential timeline offsets from segments
  let runningFrame = 0;
  const seqItems = segments.map((seg, idx) => {
    const from = runningFrame;
    const durFrames = Math.round(seg.durationSec * fps);
    runningFrame += durFrames;
    return { ...seg, from, durFrames, idx };
  });

  return (
    <AbsoluteFill style={{ backgroundColor: "#070A13" }}>
      <Audio src={staticFile(bgmFile)} volume={effectiveBgm} />

      {/* SFX hits */}
      {sfxHits.map((s, i) => (
        <Sequence key={i} from={Math.max(0, Math.round(s.sec * fps))} durationInFrames={65}>
          <Audio src={staticFile(s.file)} volume={s.volume ?? 0.82} />
        </Sequence>
      ))}

      {/* Blurred 9:16 ambient gameplay backdrop */}
      <AbsoluteFill style={{ filter: "blur(26px) brightness(0.42)", transform: "scale(1.18)" }}>
        {seqItems.map((s) => (
          <Sequence key={`bg-${s.idx}`} from={s.from} durationInFrames={s.durFrames}>
            <OffthreadVideo
              src={staticFile(clipFile)}
              startFrom={Math.round(s.startSec * fps)}
              endAt={Math.round((s.startSec + s.durationSec) * fps)}
              muted
              style={{ width: "100%", height: "100%", objectFit: "cover" }}
            />
          </Sequence>
        ))}
      </AbsoluteFill>

      {/* Main crisp 16:9 gameplay */}
      <AbsoluteFill
        style={{
          justifyContent: "center",
          alignItems: "center",
          transform: `translate(${shakeX}px, ${shakeY}px)`,
        }}
      >
        <div
          style={{
            width: 1080,
            height: 608,
            borderTop: "4px solid #FFE600",
            borderBottom: "4px solid #FFE600",
            overflow: "hidden",
            boxShadow: "0 20px 60px rgba(0,0,0,0.9)",
            position: "relative",
          }}
        >
          <div style={{ width: "100%", height: "100%", transform: `scale(${zoom})` }}>
            {seqItems.map((s) => (
              <Sequence key={`fg-${s.idx}`} from={s.from} durationInFrames={s.durFrames}>
                <OffthreadVideo
                  src={staticFile(clipFile)}
                  startFrom={Math.round(s.startSec * fps)}
                  endAt={Math.round((s.startSec + s.durationSec) * fps)}
                  style={{ width: "100%", height: "100%", objectFit: "cover" }}
                />
              </Sequence>
            ))}
          </div>

          <TargetLockReticle impactFrame={Math.round(impactSec * fps)} x={50} y={48} />

          {flashOpacity > 0 && (
            <div
              style={{
                position: "absolute",
                inset: 0,
                backgroundColor: `rgba(255, 230, 0, ${flashOpacity})`,
                pointerEvents: "none",
              }}
            />
          )}
        </div>
      </AbsoluteFill>

      {/* Top Hook Badge + Sub-badge */}
      <div
        style={{
          position: "absolute",
          top: 110,
          left: 0,
          right: 0,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 12,
        }}
      >
        <div
          style={{
            background: "#FFE600",
            color: "#070A13",
            fontFamily: "'Impact', 'Arial Black', sans-serif",
            fontSize: 42,
            padding: "8px 26px",
            borderRadius: 10,
            border: "4px solid #000000",
            boxShadow: "0 6px 0 #000000",
            letterSpacing: 1.5,
            textAlign: "center",
            maxWidth: 960,
          }}
        >
          {badge}
        </div>
        <div
          style={{
            background: "rgba(7, 10, 19, 0.85)",
            border: "2px solid rgba(0, 240, 255, 0.65)",
            borderRadius: 8,
            padding: "4px 14px",
            fontFamily: "'Arial Black', sans-serif",
            fontSize: 18,
            color: "#00F0FF",
            letterSpacing: 2,
          }}
        >
          {subBadge}
        </div>
      </div>

      {/* Live 5-Skull / Kill Counter Strip right above gameplay */}
      <div
        style={{
          position: "absolute",
          top: 560,
          left: 36,
          right: 36,
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
        }}
      >
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 10,
            background: "rgba(7, 10, 19, 0.9)",
            border: "2.5px solid #FF4655",
            borderRadius: 12,
            padding: "8px 18px",
            boxShadow: "0 8px 24px rgba(0,0,0,0.75)",
          }}
        >
          {Array.from({ length: targetKills }).map((_, idx) => {
            const lit = idx < killsSoFar;
            const pop = lit
              ? spring({
                  frame: Math.max(0, frame - Math.round(killTimesSec[idx] * fps)),
                  fps,
                  config: { damping: 9, stiffness: 240, mass: 0.4 },
                })
              : 1;
            return (
              <span
                key={idx}
                style={{
                  fontSize: 28,
                  filter: lit ? "drop-shadow(0 0 8px #FF4655)" : "grayscale(1) opacity(0.35)",
                  transform: `scale(${lit ? 0.9 + pop * 0.25 : 0.9})`,
                  display: "inline-block",
                }}
              >
                💀
              </span>
            );
          })}
          <span
            style={{
              marginLeft: 8,
              fontFamily: "'Impact', 'Arial Black', sans-serif",
              fontSize: 26,
              color: killsSoFar >= targetKills ? "#FFE600" : "#FFFFFF",
              letterSpacing: 1.5,
            }}
          >
            {killsSoFar} / {targetKills}
          </span>
        </div>

        <div
          style={{
            background: "rgba(7, 10, 19, 0.9)",
            border: "2px solid rgba(255,255,255,0.22)",
            borderRadius: 10,
            padding: "8px 16px",
            fontFamily: "'Arial Black', sans-serif",
            fontSize: 20,
            color: "#FFFFFF",
            letterSpacing: 1.2,
          }}
        >
          RADICALZMAD
        </div>
      </div>

      {/* Optional Won / Ace Banner overlay */}
      {wonBannerSec !== undefined && (
        <Sequence from={Math.round(wonBannerSec * fps)} durationInFrames={Math.round(2.4 * fps)}>
          <WonBannerFreeze title={wonTitle} subtitle={wonSubtitle} />
        </Sequence>
      )}

      <EggwickCaption cues={cues} bottomPx={220} fontSize={60} />

      {/* Bottom retention progress bar */}
      <div
        style={{
          position: "absolute",
          bottom: 0,
          left: 0,
          right: 0,
          height: 10,
          backgroundColor: "rgba(255,255,255,0.12)",
        }}
      >
        <div
          style={{
            width: `${progressPct}%`,
            height: "100%",
            background: "linear-gradient(90deg, #00F0FF, #FFE600, #FF4655)",
          }}
        />
      </div>
    </AbsoluteFill>
  );
};
