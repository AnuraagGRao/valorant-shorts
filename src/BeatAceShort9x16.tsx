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

export interface AceSegment {
  startSec: number;
  durationSec: number;
  playbackRate?: number;
}

export interface AceKillEvent {
  /** Timeline time in seconds (within the rendered Short) when the kill lands */
  sec: number;
  label?: string;
}

export interface BeatAceShortProps {
  clipFile: string;
  segments: AceSegment[];
  bgmFile: string;
  bgmStartFromSec?: number;
  bgmVolume?: number;
  bpm?: number;
  beatOffsetSec?: number;
  badge: string;
  subBadge?: string;
  kills: AceKillEvent[];
  wonBannerSec?: number;
  wonTitle?: string;
  wonSubtitle?: string;
  zoomWindows?: { startSec: number; endSec: number; scale: number }[];
  sfxHits?: { sec: number; file: string; volume?: number }[];
  cues: EwCaptionCue[];
  minimalHud?: boolean;
  dateLabel?: string;
}

export const BeatAceShort9x16: React.FC<Record<string, unknown>> = (rawProps) => {
  const {
    clipFile,
    segments,
    bgmFile,
    bgmStartFromSec = 0,
    bgmVolume = 0.24,
    bpm = 132,
    beatOffsetSec = 0,
    badge,
    subBadge = "EVERY KILL // 240 FPS SHADOWPLAY",
    kills,
    wonBannerSec,
    wonTitle = "5K ACE",
    wonSubtitle = "ALL 5 KILLS // ZERO SKIPPED",
    zoomWindows = [],
    sfxHits = [],
    cues,
    minimalHud = false,
    dateLabel,
  } = rawProps as unknown as BeatAceShortProps;

  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;
  const totalSec = durationInFrames / fps;

  // Beat phase (0..1 sawtooth decay per beat) for subtle HUD & border pulse
  const beatPeriod = 60 / Math.max(60, bpm);
  const beatPos = ((Math.max(0, t - beatOffsetSec) % beatPeriod) / beatPeriod);
  const beatPulse = Math.max(0, 1 - beatPos * 2.6);

  // Fade BGM out cleanly in the last 1.2s
  const effectiveBgm =
    t > totalSec - 1.2
      ? bgmVolume *
        interpolate(t, [totalSec - 1.2, totalSec], [1, 0], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      : bgmVolume;

  // Build sequential timeline offsets from segments
  let runningFrame = 0;
  const cutFrames: number[] = [];
  const seqItems = segments.map((seg, idx) => {
    const rate = seg.playbackRate ?? 1;
    const from = runningFrame;
    const durFrames = Math.max(1, Math.round((seg.durationSec / rate) * fps));
    if (idx > 0) cutFrames.push(from);
    runningFrame += durFrames;
    return { ...seg, rate, from, durFrames, idx };
  });

  // Whip flash on segment cuts
  let cutFlash = 0;
  let cutZoom = 1.0;
  for (const cf of cutFrames) {
    const df = frame - cf;
    if (df >= 0 && df < 8) {
      cutFlash = Math.max(cutFlash, (1 - df / 8) * 0.25);
      cutZoom = Math.max(cutZoom, 1 + (1 - df / 8) * 0.08);
    }
  }

  // Punch-in zoom windows
  let zoom = cutZoom;
  for (const zw of zoomWindows) {
    if (t >= zw.startSec && t <= zw.endSec) {
      zoom = Math.max(zoom, zw.scale);
      break;
    }
  }

  // Screen shake & flash on all 5 kills (stronger on 5/5 Ace)
  const finalKillSec = kills.length > 0 ? kills[kills.length - 1].sec : totalSec - 2;
  let shakeX = 0;
  let shakeY = 0;
  let killFlash = 0;
  kills.forEach((k, idx) => {
    const dt = t - k.sec;
    const isFinal = idx === kills.length - 1;
    const dur = isFinal ? 0.48 : 0.22;
    const mag = isFinal ? 24 : 12;
    if (dt >= 0 && dt < dur) {
      const damp = 1 - dt / dur;
      shakeX += Math.sin(dt * 95) * mag * damp;
      shakeY += Math.cos(dt * 105) * (mag * 0.75) * damp;
      const flashDur = isFinal ? 0.18 : 0.09;
      if (dt < flashDur) {
        killFlash = Math.max(killFlash, (1 - dt / flashDur) * (isFinal ? 0.42 : 0.18));
      }
    }
  });

  const killsSoFar = kills.filter((k) => t >= k.sec).length;
  const activeKillBadgeIdx = kills.findIndex((k) => t >= k.sec && t < k.sec + 0.85);
  const progressPct = Math.min(100, (frame / Math.max(1, durationInFrames - 1)) * 100);

  return (
    <AbsoluteFill style={{ backgroundColor: "#070A13" }}>
      <Audio
        src={staticFile(bgmFile)}
        startFrom={Math.round(bgmStartFromSec * fps)}
        volume={effectiveBgm}
      />

      {/* Segment cut whooshes */}
      {cutFrames.map((cf, i) => (
        <Sequence key={`cut-sfx-${i}`} from={Math.max(0, cf - 3)} durationInFrames={22}>
          <Audio src={staticFile("ew_sfx/whoosh.wav")} volume={0.55} />
        </Sequence>
      ))}

      {/* Custom SFX hits */}
      {sfxHits.map((s, i) => (
        <Sequence key={`sfx-${i}`} from={Math.max(0, Math.round(s.sec * fps))} durationInFrames={65}>
          <Audio src={staticFile(s.file)} volume={s.volume ?? 0.82} />
        </Sequence>
      ))}

      {/* Blurred 9:16 ambient gameplay backdrop */}
      <AbsoluteFill style={{ filter: "blur(26px) brightness(0.4)", transform: "scale(1.18)" }}>
        {seqItems.map((s) => (
          <Sequence key={`bg-${s.idx}`} from={s.from} durationInFrames={s.durFrames}>
            <OffthreadVideo
              src={staticFile(clipFile)}
              startFrom={Math.round(s.startSec * fps)}
              endAt={Math.round((s.startSec + s.durationSec) * fps)}
              playbackRate={s.rate}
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
            borderTop: `4px solid ${beatPulse > 0.5 ? "#00F0FF" : "#FFE600"}`,
            borderBottom: `4px solid ${beatPulse > 0.5 ? "#00F0FF" : "#FFE600"}`,
            overflow: "hidden",
            boxShadow: `0 20px ${50 + beatPulse * 18}px rgba(0,0,0,0.92)`,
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
                  playbackRate={s.rate}
                  style={{ width: "100%", height: "100%", objectFit: "cover" }}
                />
              </Sequence>
            ))}
          </div>

          <TargetLockReticle impactFrame={Math.round(finalKillSec * fps)} x={50} y={48} />

          {/* Kill callout chip inside top-right of gameplay frame */}
          {!minimalHud && activeKillBadgeIdx >= 0 && (
            <div
              style={{
                position: "absolute",
                top: 18,
                left: 20,
                background:
                  activeKillBadgeIdx === kills.length - 1 ? "#FFE600" : "#FF4655",
                color: activeKillBadgeIdx === kills.length - 1 ? "#070A13" : "#FFFFFF",
                fontFamily: "'Impact', 'Arial Black', sans-serif",
                fontSize: 30,
                padding: "4px 16px",
                borderRadius: 8,
                border: "3px solid #000000",
                boxShadow: "0 4px 0 #000000",
                letterSpacing: 1.4,
                zIndex: 30,
              }}
            >
              {kills[activeKillBadgeIdx].label ??
                (activeKillBadgeIdx === kills.length - 1
                  ? `5/5 ACE!!`
                  : `KILL ${activeKillBadgeIdx + 1}/5`)}
            </div>
          )}

          {(killFlash > 0 || cutFlash > 0) && (
            <div
              style={{
                position: "absolute",
                inset: 0,
                backgroundColor:
                  killFlash > cutFlash
                    ? `rgba(255, 230, 0, ${killFlash})`
                    : `rgba(255, 255, 255, ${cutFlash})`,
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
          top: minimalHud ? 210 : 112,
          left: 0,
          right: 0,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 12,
        }}
      >
        {minimalHud ? (
          <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
            {dateLabel && (
              <div
                style={{
                  background: "rgba(7, 10, 19, 0.92)",
                  border: "2.5px solid #00F0FF",
                  borderRadius: 10,
                  padding: "6px 16px",
                  fontFamily: "'Arial Black', sans-serif",
                  fontSize: 22,
                  color: "#00F0FF",
                  letterSpacing: 1.5,
                }}
              >
                {dateLabel}
              </div>
            )}
            {badge && (
              <div
                style={{
                  background: "#FFE600",
                  color: "#070A13",
                  fontFamily: "'Impact', 'Arial Black', sans-serif",
                  fontSize: 34,
                  padding: "6px 22px",
                  borderRadius: 10,
                  border: "3px solid #000000",
                  boxShadow: "0 4px 0 #000000",
                  letterSpacing: 1.4,
                  transform: `scale(${1 + beatPulse * 0.025})`,
                }}
              >
                {badge}
              </div>
            )}
          </div>
        ) : (
          <>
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
                transform: `scale(${1 + beatPulse * 0.025})`,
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
          </>
        )}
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
            background: "rgba(7, 10, 19, 0.92)",
            border: `2.5px solid ${killsSoFar >= kills.length ? "#FFE600" : "#FF4655"}`,
            borderRadius: 12,
            padding: "8px 18px",
            boxShadow: "0 8px 24px rgba(0,0,0,0.75)",
          }}
        >
          {kills.map((k, idx) => {
            const lit = idx < killsSoFar;
            const pop = lit
              ? spring({
                  frame: Math.max(0, frame - Math.round(k.sec * fps)),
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
                  transform: `scale(${lit ? 0.9 + pop * 0.28 : 0.9})`,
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
              color: killsSoFar >= kills.length ? "#FFE600" : "#FFFFFF",
              letterSpacing: 1.5,
            }}
          >
            {killsSoFar} / {kills.length}
          </span>
        </div>

        {!minimalHud && (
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
        )}
      </div>

      {/* Won / Ace Banner overlay */}
      {!minimalHud && wonBannerSec !== undefined && (
        <Sequence from={Math.round(wonBannerSec * fps)} durationInFrames={Math.round(2.2 * fps)}>
          <WonBannerFreeze title={wonTitle} subtitle={wonSubtitle} />
        </Sequence>
      )}

      {!minimalHud && cues.length > 0 && <EggwickCaption cues={cues} bottomPx={220} fontSize={58} />}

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
