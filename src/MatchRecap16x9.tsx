import React from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { KeiMascotOverlay, type KeiOutfitPack, type KeiVibe } from "./components/KeiMascotOverlay";

const OUTRO_VIBE_THEME: Record<
  KeiVibe,
  { accent: string; accent2: string; winLine: string; lossLine: string }
> = {
  hype_ace: {
    accent: "#00E8FF",
    accent2: "#FFC43D",
    winLine: "GG EZ! Like, share & sub for more!",
    lossLine: "Next game's ours — sub for the runback!",
  },
  chill_zen: {
    accent: "#FFC45C",
    accent2: "#76E0D0",
    winLine: "Clean lobby. Hit like & subscribe!",
    lossLine: "Close one — drop a like & sub!",
  },
  throwback_vault: {
    accent: "#FF984A",
    accent2: "#FFDE7D",
    winLine: "Locked in W! Like, share & sub!",
    lossLine: "Still went crazy — sub for more!",
  },
  tilt_chaos: {
    accent: "#FF4655",
    accent2: "#FFBE44",
    winLine: "Pure chaos W! Like, share & sub!",
    lossLine: "Absolute pain — like & sub anyway!",
  },
};

const HeartIcon: React.FC<{ color: string; size?: number }> = ({ color, size = 26 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill={color}>
    <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z" />
  </svg>
);

const ShareIcon: React.FC<{ color: string; size?: number }> = ({ color, size = 26 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round">
    <path d="M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8" />
    <polyline points="16 6 12 2 8 6" />
    <line x1="12" y1="2" x2="12" y2="15" />
  </svg>
);

const BellIcon: React.FC<{ color: string; size?: number }> = ({ color, size = 28 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill={color}>
    <path d="M12 22a2.5 2.5 0 0 0 2.45-2h-4.9A2.5 2.5 0 0 0 12 22zm6.3-6.29-.8-.8V11a5.5 5.5 0 0 0-4.2-5.34V5a1.3 1.3 0 1 0-2.6 0v.66A5.5 5.5 0 0 0 6.5 11v3.91l-.8.8A1 1 0 0 0 6.4 17.5h11.2a1 1 0 0 0 .7-1.79z" />
  </svg>
);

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
    outroSec = 6.4,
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
  const outroFrame = Math.max(0, Math.round(outroLocal * fps));
  const outroPop = spring({
    frame: outroFrame,
    fps,
    config: { damping: 14, stiffness: 180, mass: 0.7 },
  });
  const outroTheme = OUTRO_VIBE_THEME[keiVibe] ?? OUTRO_VIBE_THEME.hype_ace;
  const outroKeiImg =
    keiOutfitPack === "w1" ? `kei/kei_${keiVibe}.png` : `kei/kei_${keiVibe}_${keiOutfitPack}.png`;
  const keiPop = spring({
    frame: outroFrame,
    fps,
    config: { damping: 11, stiffness: 170, mass: 0.7 },
  });
  const breath = Math.sin(outroLocal * 2.8);
  const likePop = spring({ frame: Math.max(0, outroFrame - Math.round(0.32 * fps)), fps, config: { damping: 11, stiffness: 240, mass: 0.55 } });
  const sharePop = spring({ frame: Math.max(0, outroFrame - Math.round(0.54 * fps)), fps, config: { damping: 11, stiffness: 240, mass: 0.55 } });
  const subPop = spring({ frame: Math.max(0, outroFrame - Math.round(0.76 * fps)), fps, config: { damping: 10, stiffness: 240, mass: 0.55 } });
  const subPulse = 1 + Math.max(0, Math.sin((outroLocal - 0.85) * 6.2)) * 0.048;
  const shimmerX = interpolate((outroLocal % 1.8) / 1.8, [0, 1], [-180, 460]);

  // Subtle non-intrusive mid-video Like/Share/Sub pill (42s -> 46.2s if video >= 90s)
  const midStart = 42.0;
  const midEnd = 46.2;
  const showMidCta = !isOutro && videoDurSec >= 90 && t >= midStart && t <= midEnd;
  const midCtaX = showMidCta
    ? interpolate(t, [midStart, midStart + 0.35, midEnd - 0.35, midEnd], [-380, 0, 0, -380], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      })
    : -380;
  const midCtaOpacity = showMidCta
    ? interpolate(t, [midStart, midStart + 0.3, midEnd - 0.3, midEnd], [0, 1, 1, 0], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      })
    : 0;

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

      {/* Non-intrusive mid-match LIKE / SHARE / SUB slide-in pill (top-left, clear of HUD & Kei) */}
      {showMidCta && (
        <div
          style={{
            position: "absolute",
            top: 84,
            left: 32,
            transform: `translateX(${midCtaX}px)`,
            opacity: midCtaOpacity,
            display: "flex",
            alignItems: "center",
            gap: 14,
            background: "rgba(9, 13, 24, 0.90)",
            border: `2px solid ${outroTheme.accent}`,
            borderRadius: 999,
            padding: "9px 22px",
            boxShadow: `0 10px 26px rgba(0,0,0,0.75), 0 0 20px ${outroTheme.accent}44`,
            pointerEvents: "none",
          }}
        >
          <span style={{ display: "flex", alignItems: "center", gap: 6, color: "#FFFFFF", fontFamily: "'Arial Black', sans-serif", fontSize: 16, letterSpacing: 1 }}>
            <HeartIcon color="#FF4D6D" size={18} /> LIKE
          </span>
          <span style={{ opacity: 0.3, color: "#FFFFFF" }}>·</span>
          <span style={{ display: "flex", alignItems: "center", gap: 6, color: "#FFFFFF", fontFamily: "'Arial Black', sans-serif", fontSize: 16, letterSpacing: 1 }}>
            <ShareIcon color={outroTheme.accent2} size={18} /> SHARE
          </span>
          <span style={{ opacity: 0.3, color: "#FFFFFF" }}>·</span>
          <span
            style={{
              display: "flex",
              alignItems: "center",
              gap: 6,
              background: "#FF2E4D",
              color: "#FFFFFF",
              borderRadius: 999,
              padding: "4px 14px",
              fontFamily: "'Arial Black', sans-serif",
              fontSize: 15,
              letterSpacing: 1.2,
            }}
          >
            <BellIcon color="#FFFFFF" size={16} /> SUB
          </span>
        </div>
      )}

      {/* Subtle SFX on outro buttons */}
      <Sequence from={Math.round(videoDurSec * fps)} durationInFrames={30}>
        <Audio src={staticFile("ew_sfx/whoosh.wav")} volume={0.3} />
      </Sequence>
      <Sequence from={Math.round((videoDurSec + 0.32) * fps)} durationInFrames={20}>
        <Audio src={staticFile("ew_sfx/pop_in.wav")} volume={0.26} />
      </Sequence>
      <Sequence from={Math.round((videoDurSec + 0.54) * fps)} durationInFrames={20}>
        <Audio src={staticFile("ew_sfx/pop_in.wav")} volume={0.26} />
      </Sequence>
      <Sequence from={Math.round((videoDurSec + 0.76) * fps)} durationInFrames={24}>
        <Audio src={staticFile("ew_sfx/pop_in.wav")} volume={0.34} />
      </Sequence>

      {/* Final WIN / LOSS Reveal Card + Animated Kei LIKE / SHARE / SUBSCRIBE Stage */}
      {isOutro && (
        <AbsoluteFill
          style={{
            flexDirection: "row",
            justifyContent: "center",
            alignItems: "center",
            gap: 64,
            padding: "0 96px",
          }}
        >
          {/* Left: Match Result Stats Card */}
          <div
            style={{
              transform: `scale(${0.86 + outroPop * 0.14})`,
              background: "rgba(7, 10, 19, 0.94)",
              border: `4px solid ${accent}`,
              borderRadius: 22,
              padding: "42px 54px",
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: 20,
              boxShadow: `0 24px 80px rgba(0,0,0,0.9), 0 0 42px ${isVictory ? "rgba(0,229,155,0.28)" : "rgba(255,70,85,0.28)"}`,
            }}
          >
            <div style={{ fontFamily: "'Arial Black', sans-serif", fontSize: 22, color: "#CBD5E1", letterSpacing: 3 }}>
              {date} · {agent} · {map}
            </div>
            <div
              style={{
                fontFamily: "'Impact', 'Arial Black', sans-serif",
                fontSize: 112,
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
                gap: 34,
                marginTop: 8,
                fontFamily: "'Arial Black', sans-serif",
                fontSize: 32,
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
                  <div style={{ fontSize: 15, color: "#94A3B8", letterSpacing: 2 }}>
                    {stats.clutches === 1 ? "CLUTCH" : "CLUTCHES"}
                  </div>
                </div>
              )}
            </div>
            <div style={{ fontFamily: "'Arial Black', sans-serif", fontSize: 18, color: "#94A3B8", letterSpacing: 3.5, marginTop: 6 }}>
              RADICALZMAD
            </div>
          </div>

          {/* Right: Animated Kei + LIKE / SHARE / SUBSCRIBE CTA */}
          <div
            style={{
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: 20,
              minWidth: 520,
            }}
          >
            {/* Kei Portrait Halo Stage */}
            <div
              style={{
                position: "relative",
                width: 390,
                height: 390,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              <div
                style={{
                  position: "absolute",
                  width: 360,
                  height: 360,
                  borderRadius: "50%",
                  border: `3.5px dashed ${outroTheme.accent}bb`,
                  transform: `rotate(${outroLocal * 28}deg) scale(${0.86 + keiPop * 0.14})`,
                  boxShadow: `0 0 36px ${outroTheme.accent}44`,
                }}
              />
              <div
                style={{
                  position: "absolute",
                  width: 310,
                  height: 310,
                  borderRadius: "50%",
                  background: `radial-gradient(circle, ${outroTheme.accent}44 0%, ${outroTheme.accent2}1a 58%, transparent 74%)`,
                  transform: `scale(${0.92 + breath * 0.04})`,
                }}
              />
              {[0, 1, 2, 3].map((i) => {
                const ang = outroLocal * 2.0 + (i * Math.PI) / 2;
                const rad = 180 + Math.sin(outroLocal * 4.5 + i * 1.4) * 12;
                return (
                  <div
                    key={i}
                    style={{
                      position: "absolute",
                      left: 195 + Math.cos(ang) * rad - 6,
                      top: 195 + Math.sin(ang) * rad - 6,
                      width: 12,
                      height: 12,
                      borderRadius: "50%",
                      background: i % 2 === 0 ? outroTheme.accent2 : outroTheme.accent,
                      boxShadow: `0 0 14px 3px ${i % 2 === 0 ? outroTheme.accent2 : outroTheme.accent}`,
                    }}
                  />
                );
              })}
              <Img
                src={staticFile(outroKeiImg)}
                style={{
                  position: "relative",
                  width: 340,
                  height: 375,
                  objectFit: "contain",
                  objectPosition: "bottom center",
                  transform: `translateY(${(1 - keiPop) * 55 - breath * 4}px) scale(${0.78 + keiPop * 0.22})`,
                  filter: `drop-shadow(0 0 22px ${outroTheme.accent}88) drop-shadow(0 16px 26px rgba(0,0,0,0.85))`,
                }}
              />
            </div>

            {/* Kei Speech Pill */}
            <div
              style={{
                background: "rgba(10, 14, 24, 0.94)",
                border: `2.5px solid ${outroTheme.accent2}`,
                borderRadius: 16,
                padding: "10px 24px",
                boxShadow: `0 8px 24px rgba(0,0,0,0.75), 0 0 16px ${outroTheme.accent2}33`,
                display: "flex",
                alignItems: "center",
                gap: 10,
                transform: `scale(${0.86 + keiPop * 0.14})`,
              }}
            >
              <span style={{ fontFamily: "'Consolas', monospace", fontWeight: 900, fontSize: 17, color: outroTheme.accent2, letterSpacing: 1.4 }}>
                KEI //
              </span>
              <span style={{ fontFamily: "'Segoe UI', 'Arial Black', sans-serif", fontWeight: 800, fontSize: 22, color: "#FFFFFF" }}>
                {isVictory ? outroTheme.winLine : outroTheme.lossLine}
              </span>
            </div>

            {/* LIKE + SHARE Pills */}
            <div style={{ display: "flex", gap: 18, alignItems: "center" }}>
              <div
                style={{
                  transform: `scale(${likePop}) translateY(${(1 - likePop) * 26}px)`,
                  opacity: Math.min(1, likePop * 1.4),
                  display: "flex",
                  alignItems: "center",
                  gap: 10,
                  background: "rgba(14, 20, 34, 0.95)",
                  border: `3px solid ${outroTheme.accent}`,
                  borderRadius: 16,
                  padding: "13px 24px",
                  boxShadow: `0 6px 0 #000000, 0 0 20px ${outroTheme.accent}44`,
                }}
              >
                <HeartIcon color="#FF4D6D" size={28} />
                <span style={{ fontFamily: "'Impact', 'Arial Black', sans-serif", fontSize: 30, color: "#FFFFFF", letterSpacing: 1.5 }}>
                  LIKE
                </span>
              </div>
              <div
                style={{
                  transform: `scale(${sharePop}) translateY(${(1 - sharePop) * 26}px)`,
                  opacity: Math.min(1, sharePop * 1.4),
                  display: "flex",
                  alignItems: "center",
                  gap: 10,
                  background: "rgba(14, 20, 34, 0.95)",
                  border: `3px solid ${outroTheme.accent2}`,
                  borderRadius: 16,
                  padding: "13px 24px",
                  boxShadow: `0 6px 0 #000000, 0 0 20px ${outroTheme.accent2}44`,
                }}
              >
                <ShareIcon color={outroTheme.accent2} size={28} />
                <span style={{ fontFamily: "'Impact', 'Arial Black', sans-serif", fontSize: 30, color: "#FFFFFF", letterSpacing: 1.5 }}>
                  SHARE
                </span>
              </div>
            </div>

            {/* Hero SUBSCRIBE Pill */}
            <div
              style={{
                position: "relative",
                overflow: "hidden",
                transform: `scale(${subPop * subPulse}) translateY(${(1 - subPop) * 30}px)`,
                opacity: Math.min(1, subPop * 1.4),
                display: "flex",
                alignItems: "center",
                gap: 14,
                background: "linear-gradient(135deg, #FF2E4D 0%, #FF4655 55%, #D91E3A 100%)",
                border: "3.5px solid #FFFFFF",
                borderRadius: 999,
                padding: "15px 46px",
                boxShadow: "0 8px 0 #000000, 0 0 36px rgba(255, 70, 85, 0.6)",
              }}
            >
              <div
                style={{
                  position: "absolute",
                  top: -20,
                  left: shimmerX,
                  width: 68,
                  height: 120,
                  background: "linear-gradient(90deg, transparent, rgba(255,255,255,0.42), transparent)",
                  transform: "skewX(-22deg)",
                  pointerEvents: "none",
                }}
              />
              <BellIcon color="#FFFFFF" size={30} />
              <span
                style={{
                  fontFamily: "'Impact', 'Arial Black', sans-serif",
                  fontSize: 38,
                  color: "#FFFFFF",
                  letterSpacing: 2.5,
                  textShadow: "0 3px 0 rgba(0,0,0,0.45)",
                }}
              >
                SUBSCRIBE
              </span>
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
