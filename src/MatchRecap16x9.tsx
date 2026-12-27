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
import { KeiMascotOverlay, type KeiOutfitPack, type KeiVibe } from "./components/KeiMascotOverlay";

export interface MatchEvent {
  t: number;
  type: "kill" | "death";
  k: number;
  d: number;
}

export interface FightBurst {
  t: number;
  endT: number;
  label: string;
  kills: number;
}

export interface MatchRecapStats {
  kills: number;
  deaths: number;
  assists: number;
  headshots: number;
  hsPct: number;
  clutches: number;
}

export interface MatchRecapProps {
  matchId: string;
  date: string;
  agent: string;
  map: string;
  isVictory: boolean;
  videoFile: string;
  videoDurSec: number;
  outroSec?: number;
  hookTitle: string;
  stats: MatchRecapStats;
  events: MatchEvent[];
  bursts?: FightBurst[];
  bgmFile: string;
  bgmVolume?: number;
  keiOverlay?: boolean;
  keiVibe?: KeiVibe;
  keiOutfitPack?: KeiOutfitPack;
}

export const MatchRecap16x9: React.FC<Record<string, unknown>> = (rawProps) => {
  const {
    date,
    agent,
    map,
    isVictory,
    videoFile,
    videoDurSec,
    outroSec = 4.8,
    hookTitle,
    stats,
    events = [],
    bursts = [],
    bgmFile,
    bgmVolume = 0.08,
    keiOverlay = true,
    keiVibe = "hype_ace",
    keiOutfitPack = "w1",
  } = rawProps as unknown as MatchRecapProps;

  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;
  const totalSec = durationInFrames / fps;

  // Running spoiler-free live K / D state
  let liveK = 0;
  let liveD = 0;
  for (const ev of events) {
    if (t >= ev.t) {
      liveK = ev.k;
      liveD = ev.d;
    } else {
      break;
    }
  }

  // Recent event feedback
  const activeKill = [...events].reverse().find((e) => e.type === "kill" && t >= e.t && t < e.t + 0.65);
  const activeDeath = [...events].reverse().find((e) => e.type === "death" && t >= e.t && t < e.t + 0.8);
  const keiKill = [...events].reverse().find((e) => e.type === "kill" && t >= e.t && t < e.t + 1.15);
  const keiDeath = [...events].reverse().find((e) => e.type === "death" && t >= e.t && t < e.t + 1.25);
  const activeBurst = bursts.find((b) => t >= b.t && t <= b.endT);

  // Subtle screen punch on kill/death
  let shakeX = 0;
  let shakeY = 0;
  let flashBg = "transparent";
  if (activeKill) {
    const dt = t - activeKill.t;
    const damp = 1 - dt / 0.65;
    shakeX = Math.sin(dt * 90) * 6 * damp;
    shakeY = Math.cos(dt * 100) * 4 * damp;
    if (dt < 0.1) {
      flashBg = `rgba(0, 240, 255, ${(1 - dt / 0.1) * 0.14})`;
    }
  } else if (activeDeath) {
    const dt = t - activeDeath.t;
    const damp = 1 - dt / 0.8;
    shakeX = Math.sin(dt * 80) * 9 * damp;
    shakeY = Math.cos(dt * 95) * 6 * damp;
    if (dt < 0.18) {
      flashBg = `rgba(255, 70, 85, ${(1 - dt / 0.18) * 0.24})`;
    }
  }

  // Intro hook overlay (0 -> 3.0s)
  const showIntro = t < 3.0;
  const introOpacity =
    t < 2.3
      ? interpolate(t, [0, 0.25], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
      : interpolate(t, [2.3, 3.0], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  // Outro result reveal (videoDurSec -> end)
  const isOutro = t >= videoDurSec;
  const outroLocal = Math.max(0, t - videoDurSec);
  const outroPop = spring({
    frame: Math.round(outroLocal * fps),
    fps,
    config: { damping: 14, stiffness: 180, mass: 0.7 },
  });

  // BGM fades out cleanly during outro
  const bgmVol = isOutro
    ? bgmVolume * interpolate(t, [videoDurSec, totalSec], [0.5, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
    : t < 0.5
      ? bgmVolume * (t / 0.5)
      : bgmVolume;

  const progressPct = Math.min(100, (frame / Math.max(1, durationInFrames - 1)) * 100);
  const accent = isVictory ? "#00E59B" : "#FF4655";
  const kdPop = activeKill
    ? spring({ frame: Math.round((t - activeKill.t) * fps), fps, config: { damping: 10, stiffness: 260, mass: 0.45 } })
    : activeDeath
      ? spring({ frame: Math.round((t - activeDeath.t) * fps), fps, config: { damping: 10, stiffness: 260, mass: 0.45 } })
      : 1;

  return (
    <AbsoluteFill style={{ backgroundColor: "#070A13" }}>
      <Audio src={staticFile(bgmFile)} volume={bgmVol} loop />

      {/* Main Match Footage */}
      <Sequence from={0} durationInFrames={Math.round(videoDurSec * fps)}>
        <AbsoluteFill style={{ transform: `translate(${shakeX}px, ${shakeY}px)` }}>
          <OffthreadVideo
            src={staticFile(videoFile)}
            style={{ width: "100%", height: "100%", objectFit: "cover" }}
          />
        </AbsoluteFill>
      </Sequence>

      {/* Outro background hold (frozen tail blurred) */}
      {isOutro && (
        <AbsoluteFill style={{ filter: "blur(20px) brightness(0.28)", transform: "scale(1.06)" }}>
          <OffthreadVideo
            src={staticFile(videoFile)}
            startFrom={Math.max(0, Math.round((videoDurSec - 0.5) * fps))}
            muted
            style={{ width: "100%", height: "100%", objectFit: "cover" }}
          />
        </AbsoluteFill>
      )}

      {/* Kill / Death subtle edge flash */}
      {!isOutro && flashBg !== "transparent" && (
        <AbsoluteFill style={{ backgroundColor: flashBg, pointerEvents: "none" }} />
      )}

      {/* Live Spoiler-Free K / D Pill (tucked cleanly under top-center timer bar) */}
      {!isOutro && (
        <div
          style={{
            position: "absolute",
            top: 84,
            left: "50%",
            transform: `translateX(-50%) scale(${1 + (activeKill || activeDeath ? (1 - Math.min(1, Math.abs(kdPop - 1) * 0.2)) * 0.08 : 0)})`,
            display: "flex",
            alignItems: "center",
            gap: 14,
            background: "rgba(7, 10, 19, 0.88)",
            border: `2px solid ${activeDeath ? "#FF4655" : activeKill ? "#00E59B" : "rgba(255,255,255,0.2)"}`,
            borderRadius: 10,
            padding: "5px 16px",
            fontFamily: "'Arial Black', sans-serif",
            fontSize: 20,
            letterSpacing: 1.2,
            color: "#FFFFFF",
            boxShadow: "0 6px 20px rgba(0,0,0,0.65)",
          }}
        >
          <span style={{ color: "#00F0FF" }}>{agent}</span>
          <span style={{ opacity: 0.35 }}>|</span>
          <span>{map}</span>
          <span style={{ opacity: 0.35 }}>|</span>
          <span style={{ color: "#00E59B" }}>{liveK} K</span>
          <span style={{ opacity: 0.35 }}>/</span>
          <span style={{ color: "#FF4655" }}>{liveD} D</span>
        </div>
      )}

      {/* Multi-kill burst indicator (bottom-left empty floor area) */}
      {!isOutro && activeBurst && (
        <div
          style={{
            position: "absolute",
            left: 32,
            bottom: 120,
            background: "#FFE600",
            color: "#070A13",
            fontFamily: "'Impact', 'Arial Black', sans-serif",
            fontSize: 30,
            padding: "6px 18px",
            borderRadius: 8,
            border: "3px solid #000000",
            boxShadow: "0 4px 0 #000000",
            letterSpacing: 1.4,
          }}
        >
          {activeBurst.label}
        </div>
      )}

      {/* Death flash tag */}
      {!isOutro && activeDeath && !activeBurst && (
        <div
          style={{
            position: "absolute",
            left: 32,
            bottom: 120,
            background: "#FF4655",
            color: "#FFFFFF",
            fontFamily: "'Impact', 'Arial Black', sans-serif",
            fontSize: 26,
            padding: "5px 16px",
            borderRadius: 8,
            border: "3px solid #000000",
            boxShadow: "0 4px 0 #000000",
            letterSpacing: 1.3,
          }}
        >
          DEATH #{activeDeath.d}
        </div>
      )}

      {/* Spoiler-Free Opening Hook Card */}
      {showIntro && (
        <AbsoluteFill
          style={{
            justifyContent: "flex-end",
            alignItems: "center",
            paddingBottom: 140,
            opacity: introOpacity,
            pointerEvents: "none",
          }}
        >
          <div
            style={{
              background: "rgba(7, 10, 19, 0.92)",
              border: "3px solid #FFE600",
              borderRadius: 14,
              padding: "16px 34px",
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: 8,
              boxShadow: "0 18px 48px rgba(0,0,0,0.85)",
            }}
          >
            <div style={{ fontFamily: "'Arial Black', sans-serif", fontSize: 18, color: "#00F0FF", letterSpacing: 2.2 }}>
              {date} · {agent} · {map} · FULL MATCH RECAP
            </div>
            <div
              style={{
                fontFamily: "'Impact', 'Arial Black', sans-serif",
                fontSize: 52,
                color: "#FFE600",
                letterSpacing: 2,
                textShadow: "0 4px 0 #000000",
              }}
            >
              {hookTitle}
            </div>
          </div>
        </AbsoluteFill>
      )}

      {/* Final WIN / LOSS Reveal Card */}
      {isOutro && (
        <AbsoluteFill
          style={{
            justifyContent: "center",
            alignItems: "center",
            transform: `scale(${0.86 + outroPop * 0.14})`,
          }}
        >
          <div
            style={{
              background: "rgba(7, 10, 19, 0.94)",
              border: `4px solid ${accent}`,
              borderRadius: 20,
              padding: "36px 56px",
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: 20,
              boxShadow: `0 24px 80px rgba(0,0,0,0.9), 0 0 40px ${isVictory ? "rgba(0,229,155,0.25)" : "rgba(255,70,85,0.25)"}`,
            }}
          >
            <div style={{ fontFamily: "'Arial Black', sans-serif", fontSize: 22, color: "#CBD5E1", letterSpacing: 3 }}>
              {date} · {agent} · {map}
            </div>
            <div
              style={{
                fontFamily: "'Impact', 'Arial Black', sans-serif",
                fontSize: 108,
                color: accent,
                letterSpacing: 6,
                lineHeight: 1,
                textShadow: "0 8px 0 #000000",
              }}
            >
              {isVictory ? "VICTORY" : "DEFEAT"}
            </div>
            <div
              style={{
                display: "flex",
                gap: 32,
                marginTop: 8,
                fontFamily: "'Arial Black', sans-serif",
                fontSize: 30,
                color: "#FFFFFF",
              }}
            >
              <div style={{ textAlign: "center" }}>
                <div style={{ color: "#FFE600" }}>
                  {stats.kills} / {stats.deaths} / {stats.assists}
                </div>
                <div style={{ fontSize: 15, color: "#94A3B8", letterSpacing: 2 }}>K / D / A</div>
              </div>
              <div style={{ textAlign: "center" }}>
                <div style={{ color: "#00F0FF" }}>{stats.hsPct}%</div>
                <div style={{ fontSize: 15, color: "#94A3B8", letterSpacing: 2 }}>HS ({stats.headshots})</div>
              </div>
              {stats.clutches > 0 && (
                <div style={{ textAlign: "center" }}>
                  <div style={{ color: "#00E59B" }}>{stats.clutches}</div>
                  <div style={{ fontSize: 15, color: "#94A3B8", letterSpacing: 2 }}>CLUTCHES</div>
                </div>
              )}
            </div>
            <div style={{ fontFamily: "'Arial Black', sans-serif", fontSize: 18, color: "#94A3B8", letterSpacing: 3, marginTop: 8 }}>
              RADICALZMAD
            </div>
          </div>
        </AbsoluteFill>
      )}

      {/* Animated Kei Mascot Corner Reaction (breathing + spring secondary bounce + VFX) */}
      {!isOutro && keiOverlay && (
        <KeiMascotOverlay
          vibe={keiVibe}
          outfitPack={keiOutfitPack}
          killDt={keiKill ? t - keiKill.t : undefined}
          deathDt={keiDeath ? t - keiDeath.t : undefined}
          burstLabel={activeBurst?.label}
          killCount={liveK}
          deathCount={liveD}
        />
      )}

      {/* Subtle bottom progress bar */}
      <div style={{ position: "absolute", bottom: 0, left: 0, right: 0, height: 6, background: "rgba(255,255,255,0.1)" }}>
        <div style={{ width: `${progressPct}%`, height: "100%", background: isOutro ? accent : "linear-gradient(90deg, #00F0FF, #FFE600, #FF4655)" }} />
      </div>
    </AbsoluteFill>
  );
};
