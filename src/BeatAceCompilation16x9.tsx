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
import { AceSegment } from "./BeatAceShort9x16";

export interface AceActConfig {
  id: string;
  title: string;
  mapLabel: string;
  weaponLabel: string;
  clipFile: string;
  segments: AceSegment[];
  /** Relative kill timestamps in seconds within this act */
  killRelSecs: number[];
  wonTitle: string;
  wonSubtitle: string;
  cues: EwCaptionCue[];
  dateLabel?: string;
}

export interface BeatAceCompilationProps {
  acts: AceActConfig[];
  bgmFile: string;
  bgmVolume?: number;
  bpm?: number;
  minimalHud?: boolean;
  counterLabel?: string;
}

export const BeatAceCompilation16x9: React.FC<Record<string, unknown>> = (rawProps) => {
  const {
    acts,
    bgmFile,
    bgmVolume = 0.22,
    bpm = 132,
    minimalHud = false,
    counterLabel = "ACES",
  } = rawProps as unknown as BeatAceCompilationProps;

  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;
  const totalSec = durationInFrames / fps;

  const beatPeriod = 60 / Math.max(60, bpm);
  const beatPos = (t % beatPeriod) / beatPeriod;
  const beatPulse = Math.max(0, 1 - beatPos * 2.6);

  const effectiveBgm =
    t > totalSec - 1.8
      ? bgmVolume *
        interpolate(t, [totalSec - 1.8, totalSec], [1, 0], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      : bgmVolume;

  // Flatten acts & segments into global frame offsets
  let cursorFrame = 0;
  const cutFrames: number[] = [];
  const allKillGlobals: { sec: number; actIdx: number; killIdx: number }[] = [];
  const allCues: EwCaptionCue[] = [];
  const actMeta: {
    actIdx: number;
    act: AceActConfig;
    startSec: number;
    endSec: number;
    finalKillSec: number;
    segs: (AceSegment & { from: number; durFrames: number; rate: number; idx: number })[];
  }[] = [];

  acts.forEach((act, actIdx) => {
    const actStartSec = cursorFrame / fps;
    const segs = act.segments.map((seg, idx) => {
      const rate = seg.playbackRate ?? 1;
      const from = cursorFrame;
      const durFrames = Math.max(1, Math.round((seg.durationSec / rate) * fps));
      if (from > 0) cutFrames.push(from);
      cursorFrame += durFrames;
      return { ...seg, rate, from, durFrames, idx };
    });
    const actEndSec = cursorFrame / fps;

    act.killRelSecs.forEach((rk, kIdx) => {
      allKillGlobals.push({ sec: actStartSec + rk, actIdx, killIdx: kIdx });
    });

    act.cues.forEach((c) => {
      allCues.push({
        ...c,
        startSec: actStartSec + c.startSec,
        endSec: actStartSec + c.endSec,
      });
    });

    const lastRel =
      act.killRelSecs.length > 0 ? act.killRelSecs[act.killRelSecs.length - 1] : actEndSec - actStartSec - 2;
    actMeta.push({
      actIdx,
      act,
      startSec: actStartSec,
      endSec: actEndSec,
      finalKillSec: actStartSec + lastRel,
      segs,
    });
  });

  const currentAct =
    actMeta.find((a) => t >= a.startSec && t < a.endSec) ?? actMeta[actMeta.length - 1];

  const killsInCurrentAct = currentAct
    ? currentAct.act.killRelSecs.filter((rk) => t >= currentAct.startSec + rk).length
    : 0;
  const acesCompleted = actMeta.filter((a) => t >= a.finalKillSec).length;

  // Active kill pop inside current act
  const activeKill = allKillGlobals.find((k) => t >= k.sec && t < k.sec + 0.85);

  // Screen shake & flash on every kill
  let shakeX = 0;
  let shakeY = 0;
  let killFlash = 0;
  for (const k of allKillGlobals) {
    const dt = t - k.sec;
    const actKillCount = actMeta[k.actIdx]?.act.killRelSecs.length ?? 5;
    const isAce = k.killIdx === actKillCount - 1;
    const dur = isAce ? 0.48 : 0.2;
    const mag = isAce ? 20 : 9;
    if (dt >= 0 && dt < dur) {
      const damp = 1 - dt / dur;
      shakeX += Math.sin(dt * 95) * mag * damp;
      shakeY += Math.cos(dt * 105) * (mag * 0.75) * damp;
      const flashDur = isAce ? 0.16 : 0.08;
      if (dt < flashDur) {
        killFlash = Math.max(killFlash, (1 - dt / flashDur) * (isAce ? 0.38 : 0.14));
      }
    }
  }

  let cutZoom = 1.0;
  for (const cf of cutFrames) {
    const df = frame - cf;
    if (df >= 0 && df < 8) {
      cutZoom = Math.max(cutZoom, 1 + (1 - df / 8) * 0.06);
    }
  }

  const progressPct = Math.min(100, (frame / Math.max(1, durationInFrames - 1)) * 100);

  return (
    <AbsoluteFill style={{ backgroundColor: "#070A13" }}>
      <Audio src={staticFile(bgmFile)} volume={effectiveBgm} />

      {cutFrames.map((cf, i) => (
        <Sequence key={`cut-sfx-${i}`} from={Math.max(0, cf - 3)} durationInFrames={20}>
          <Audio src={staticFile("ew_sfx/whoosh.wav")} volume={0.5} />
        </Sequence>
      ))}

      {actMeta.map((am) => (
        <Sequence
          key={`boom-${am.actIdx}`}
          from={Math.max(0, Math.round(am.finalKillSec * fps))}
          durationInFrames={65}
        >
          <Audio src={staticFile("ew_sfx/vine_boom.wav")} volume={0.85} />
        </Sequence>
      ))}

      {/* Video Layer */}
      <AbsoluteFill style={{ transform: `scale(${cutZoom}) translate(${shakeX}px, ${shakeY}px)` }}>
        {actMeta.map((am) =>
          am.segs.map((s) => (
            <Sequence key={`act-${am.actIdx}-seg-${s.idx}`} from={s.from} durationInFrames={s.durFrames}>
              <OffthreadVideo
                src={staticFile(am.act.clipFile)}
                startFrom={Math.round(s.startSec * fps)}
                endAt={Math.round((s.startSec + s.durationSec) * fps)}
                playbackRate={s.rate}
                style={{ width: "100%", height: "100%", objectFit: "cover" }}
              />
            </Sequence>
          ))
        )}
      </AbsoluteFill>

      {/* TargetLockReticle on every Ace final kill */}
      {actMeta.map((am) => (
        <TargetLockReticle
          key={`reticle-${am.actIdx}`}
          impactFrame={Math.round(am.finalKillSec * fps)}
          x={50}
          y={50}
        />
      ))}

      {killFlash > 0 && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            backgroundColor: `rgba(255, 230, 0, ${killFlash})`,
            pointerEvents: "none",
          }}
        />
      )}

      {/* Top-Left Compilation HUD: Ace Counter + Live 5-Skull Tracker */}
      <div
        style={{
          position: "absolute",
          top: 26,
          left: 30,
          display: "flex",
          flexDirection: "column",
          gap: 10,
          zIndex: 35,
        }}
      >
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 14,
            background: "rgba(7, 10, 19, 0.9)",
            border: `3px solid ${beatPulse > 0.5 ? "#00F0FF" : "#FFE600"}`,
            borderRadius: 12,
            padding: "8px 18px",
            boxShadow: "4px 4px 0 #000000",
          }}
        >
          <span
            style={{
              fontFamily: "'Impact', 'Arial Black', sans-serif",
              fontSize: 28,
              color: "#FFFFFF",
              letterSpacing: 1.5,
            }}
          >
            {counterLabel}:{" "}
            <span style={{ color: "#FFE600" }}>
              {acesCompleted} / {acts.length}
            </span>
          </span>
          {currentAct && !minimalHud && (
            <span
              style={{
                fontFamily: "'Arial Black', sans-serif",
                fontSize: 18,
                color: "#00F0FF",
                letterSpacing: 1.2,
              }}
            >
              // {currentAct.act.mapLabel} ({currentAct.act.weaponLabel})
            </span>
          )}
          {currentAct && minimalHud && currentAct.act.dateLabel && (
            <span
              style={{
                fontFamily: "'Arial Black', sans-serif",
                fontSize: 18,
                color: "#00F0FF",
                letterSpacing: 1.2,
              }}
            >
              {currentAct.act.dateLabel}
            </span>
          )}
        </div>

        {currentAct && (
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 8,
              background: "rgba(7, 10, 19, 0.88)",
              border: "2px solid #FF4655",
              borderRadius: 10,
              padding: "6px 14px",
              width: "fit-content",
            }}
          >
            {currentAct.act.killRelSecs.map((rk, idx) => {
              const lit = idx < killsInCurrentAct;
              const pop = lit
                ? spring({
                    frame: Math.max(0, frame - Math.round((currentAct.startSec + rk) * fps)),
                    fps,
                    config: { damping: 9, stiffness: 240, mass: 0.4 },
                  })
                : 1;
              return (
                <span
                  key={idx}
                  style={{
                    fontSize: 24,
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
                marginLeft: 6,
                fontFamily: "'Impact', 'Arial Black', sans-serif",
              fontSize: 22,
              color: killsInCurrentAct >= currentAct.act.killRelSecs.length ? "#FFE600" : "#FFFFFF",
            }}
          >
            {killsInCurrentAct} / {currentAct.act.killRelSecs.length}
          </span>
        </div>
      )}

      {!minimalHud && activeKill && (
        <div
          style={{
            background:
              activeKill.killIdx === (actMeta[activeKill.actIdx]?.act.killRelSecs.length ?? 5) - 1
                ? "#FFE600"
                : "#FF4655",
            color:
              activeKill.killIdx === (actMeta[activeKill.actIdx]?.act.killRelSecs.length ?? 5) - 1
                ? "#070A13"
                : "#FFFFFF",
            fontFamily: "'Impact', 'Arial Black', sans-serif",
            fontSize: 26,
            padding: "4px 14px",
            borderRadius: 8,
            border: "3px solid #000000",
            boxShadow: "0 4px 0 #000000",
            width: "fit-content",
          }}
        >
          {(() => {
            const totalK = actMeta[activeKill.actIdx]?.act.killRelSecs.length ?? 5;
            if (activeKill.killIdx === totalK - 1) {
              return totalK === 5 ? "5/5 ACE!!" : `${totalK}/${totalK} CLUTCH!!`;
            }
            return `KILL ${activeKill.killIdx + 1}/${totalK}`;
          })()}
        </div>
      )}
      </div>

      {/* Ace celebration banner */}
      {!minimalHud &&
        actMeta.map((am) => (
          <Sequence
            key={`won-${am.actIdx}`}
            from={Math.round((am.finalKillSec + 0.5) * fps)}
            durationInFrames={Math.round(2.1 * fps)}
          >
            <WonBannerFreeze title={am.act.wonTitle} subtitle={am.act.wonSubtitle} />
          </Sequence>
        ))}

      {!minimalHud && allCues.length > 0 && <EggwickCaption cues={allCues} bottomPx={72} fontSize={56} />}

      <div
        style={{
          position: "absolute",
          bottom: 0,
          left: 0,
          right: 0,
          height: 8,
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
