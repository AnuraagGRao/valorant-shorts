import React from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { KeiOutfitPack, KeiVibe } from "./KeiMascotOverlay";

export interface KeiShortsOutroProps {
  /** Base Kei pose/vibe for the outro card. */
  vibe?: KeiVibe;
  /** Wardrobe pack ("w1" original, "w2" Week 2 drop). */
  outfitPack?: KeiOutfitPack;
  /** Optional headline for the linked full-match 16:9 recap (e.g. "FULL 34K SUNSET MATCH"). */
  recapLabel?: string;
  /** Optional subline for the linked recap (e.g. "Win or Lose? Full match recap below"). */
  recapSub?: string;
  /** Agent / map micro-context tag (e.g. "HUSH · SUNSET"). */
  contextTag?: string;
  /** Short comedic/hype line from Kei (e.g. "Want the full game?"). */
  keiLine?: string;
}

const VIBE_THEME: Record<
  KeiVibe,
  { img: string; accent: string; accent2: string; badge: string }
> = {
  hype_ace: {
    img: "kei/kei_hype_ace.png",
    accent: "#00E8FF",
    accent2: "#FFC43D",
    badge: "LOCKED IN",
  },
  chill_zen: {
    img: "kei/kei_chill_zen.png",
    accent: "#FFC45C",
    accent2: "#76E0D0",
    badge: "TOO CLEAN",
  },
  throwback_vault: {
    img: "kei/kei_throwback_vault.png",
    accent: "#FF984A",
    accent2: "#FFDE7D",
    badge: "GG EZ",
  },
  tilt_chaos: {
    img: "kei/kei_tilt_chaos.png",
    accent: "#FF4655",
    accent2: "#FFBE44",
    badge: "PURE CHAOS",
  },
};

const HeartIcon: React.FC<{ color: string }> = ({ color }) => (
  <svg width="34" height="34" viewBox="0 0 24 24" fill={color}>
    <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z" />
  </svg>
);

const ShareIcon: React.FC<{ color: string }> = ({ color }) => (
  <svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round">
    <path d="M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8" />
    <polyline points="16 6 12 2 8 6" />
    <line x1="12" y1="2" x2="12" y2="15" />
  </svg>
);

const BellIcon: React.FC<{ color: string }> = ({ color }) => (
  <svg width="34" height="34" viewBox="0 0 24 24" fill={color}>
    <path d="M12 22a2.5 2.5 0 0 0 2.45-2h-4.9A2.5 2.5 0 0 0 12 22zm6.3-6.29-.8-.8V11a5.5 5.5 0 0 0-4.2-5.34V5a1.3 1.3 0 1 0-2.6 0v.66A5.5 5.5 0 0 0 6.5 11v3.91l-.8.8A1 1 0 0 0 6.4 17.5h11.2a1 1 0 0 0 .7-1.79z" />
  </svg>
);

const ArrowDownIcon: React.FC<{ color: string }> = ({ color }) => (
  <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
    <line x1="12" y1="4" x2="12" y2="19" />
    <polyline points="6 13 12 19 18 13" />
  </svg>
);

/**
 * Full 3.0s Animated Kei Outro Card for 9:16 YouTube Shorts (Kei OS // RadiCalzMad)
 * - Keeps bottom ~320px clear for YouTube Shorts mobile UI & Related Video link!
 * - Breathing + spring bounce Kei portrait with spinning halo & firefly sparks
 * - Sequential LIKE / SHARE / SUBSCRIBE pops with crisp tactile SFX
 * - Optional "WATCH FULL MATCH ↓" teaser card pointing directly to the 16:9 recap
 */
export const KeiShortsOutro: React.FC<KeiShortsOutroProps> = ({
  vibe = "throwback_vault",
  outfitPack = "w1",
  recapLabel,
  recapSub = "Tap the linked video below",
  contextTag,
  keiLine = "Want more clips like this?",
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const theme = VIBE_THEME[vibe] ?? VIBE_THEME.throwback_vault;
  const imgFile = outfitPack === "w1" ? theme.img : `kei/kei_${vibe}_${outfitPack}.png`;

  // Slide-in backdrop fade
  const cardIn = interpolate(frame, [0, 12], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  // Kei spring entrance + continuous breathing loop
  const keiPop = spring({ frame, fps, config: { damping: 11, stiffness: 170, mass: 0.7 } });
  const breath = Math.sin(t * 2.8);
  const breathLag = Math.sin(t * 2.8 - 0.6);
  const keiScaleX = (0.72 + keiPop * 0.28) * (1 - breath * 0.01);
  const keiScaleY = (0.72 + keiPop * 0.28) * (1 + breath * 0.018);
  const keiY = (1 - keiPop) * 90 - breath * 4;

  // Sequential button springs
  const likePop = spring({ frame: Math.max(0, frame - Math.round(0.28 * fps)), fps, config: { damping: 11, stiffness: 240, mass: 0.55 } });
  const sharePop = spring({ frame: Math.max(0, frame - Math.round(0.46 * fps)), fps, config: { damping: 11, stiffness: 240, mass: 0.55 } });
  const subPop = spring({ frame: Math.max(0, frame - Math.round(0.64 * fps)), fps, config: { damping: 10, stiffness: 240, mass: 0.55 } });
  const recapPop = spring({ frame: Math.max(0, frame - Math.round(0.84 * fps)), fps, config: { damping: 12, stiffness: 190, mass: 0.65 } });

  // Subtle looping pulse on Subscribe button & downward arrow
  const subPulse = 1 + Math.max(0, Math.sin((t - 0.7) * 6.5)) * 0.055;
  const arrowBob = Math.sin(t * 7.2) * 7;

  // Shimmer sweep across the subscribe button
  const shimmerX = interpolate((t % 1.8) / 1.8, [0, 1], [-180, 460]);

  return (
    <AbsoluteFill
      style={{
        opacity: cardIn,
        background: `radial-gradient(circle at 50% 34%, ${theme.accent}33 0%, rgba(9,13,24,0.96) 52%, #060913 100%)`,
        overflow: "hidden",
      }}
    >
      {/* Crisp subtle SFX sequence */}
      <Sequence from={0} durationInFrames={30}>
        <Audio src={staticFile("ew_sfx/whoosh.wav")} volume={0.34} />
      </Sequence>
      <Sequence from={Math.round(0.28 * fps)} durationInFrames={20}>
        <Audio src={staticFile("ew_sfx/pop_in.wav")} volume={0.28} />
      </Sequence>
      <Sequence from={Math.round(0.46 * fps)} durationInFrames={20}>
        <Audio src={staticFile("ew_sfx/pop_in.wav")} volume={0.28} />
      </Sequence>
      <Sequence from={Math.round(0.64 * fps)} durationInFrames={24}>
        <Audio src={staticFile("ew_sfx/pop_in.wav")} volume={0.36} />
      </Sequence>
      {recapLabel && (
        <Sequence from={Math.round(0.88 * fps)} durationInFrames={26}>
          <Audio src={staticFile("ew_sfx/censor_val_ping.wav")} volume={0.22} />
        </Sequence>
      )}

      {/* Atmospheric diagonal glass beam (matches 16:9 thumbnail aesthetic) */}
      <div
        style={{
          position: "absolute",
          top: -120,
          left: 520,
          width: 18,
          height: 2200,
          background: `linear-gradient(180deg, transparent, ${theme.accent}66, transparent)`,
          transform: "rotate(12deg)",
          filter: "blur(6px)",
          opacity: 0.75,
        }}
      />

      {/* Ambient corner color washes */}
      <div
        style={{
          position: "absolute",
          top: 120,
          right: -120,
          width: 560,
          height: 560,
          borderRadius: "50%",
          background: theme.accent,
          filter: "blur(140px)",
          opacity: 0.25,
        }}
      />
      <div
        style={{
          position: "absolute",
          top: 640,
          left: -140,
          width: 480,
          height: 480,
          borderRadius: "50%",
          background: theme.accent2,
          filter: "blur(140px)",
          opacity: 0.18,
        }}
      />

      {/* Top Brand Micro-Pill */}
      <div
        style={{
          position: "absolute",
          top: 138,
          left: 0,
          right: 0,
          display: "flex",
          justifyContent: "center",
          transform: `translateY(${(1 - keiPop) * -28}px)`,
        }}
      >
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 14,
            background: "rgba(9, 13, 22, 0.9)",
            border: `2.5px solid ${theme.accent}`,
            borderRadius: 999,
            padding: "10px 28px",
            boxShadow: `0 0 28px ${theme.accent}55`,
          }}
        >
          <span
            style={{
              width: 14,
              height: 14,
              borderRadius: "50%",
              backgroundColor: theme.accent2,
              boxShadow: `0 0 12px ${theme.accent2}`,
            }}
          />
          <span
            style={{
              fontFamily: "'Bahnschrift', 'Arial Black', sans-serif",
              fontWeight: 900,
              fontSize: 28,
              letterSpacing: 3,
              color: "#FFFFFF",
            }}
          >
            RADICALZMAD
          </span>
          {contextTag && (
            <span
              style={{
                fontFamily: "'Arial Black', sans-serif",
                fontSize: 20,
                color: theme.accent,
                letterSpacing: 1.5,
                opacity: 0.9,
              }}
            >
              · {contextTag}
            </span>
          )}
        </div>
      </div>

      {/* Animated Kei Stage (center upper half) */}
      <div
        style={{
          position: "absolute",
          top: 235,
          left: "50%",
          transform: "translateX(-50%)",
          width: 680,
          height: 680,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        {/* Outer rotating dashed halo ring */}
        <div
          style={{
            position: "absolute",
            width: 590,
            height: 590,
            borderRadius: "50%",
            border: `3.5px dashed ${theme.accent}aa`,
            transform: `rotate(${t * 28}deg) scale(${0.86 + keiPop * 0.14})`,
            boxShadow: `0 0 42px ${theme.accent}44, inset 0 0 36px ${theme.accent2}22`,
          }}
        />
        {/* Inner glowing aura disc */}
        <div
          style={{
            position: "absolute",
            width: 510,
            height: 510,
            borderRadius: "50%",
            background: `radial-gradient(circle, ${theme.accent}44 0%, ${theme.accent2}1a 55%, transparent 74%)`,
            transform: `scale(${0.92 + breath * 0.04})`,
          }}
        />

        {/* Orbiting firefly spark dots */}
        {[0, 1, 2, 3, 4, 5].map((i) => {
          const ang = t * 1.9 + (i * Math.PI) / 3;
          const rad = 280 + Math.sin(t * 4.5 + i * 1.4) * 18;
          return (
            <div
              key={i}
              style={{
                position: "absolute",
                left: 340 + Math.cos(ang) * rad - 7,
                top: 340 + Math.sin(ang) * rad - 7,
                width: i % 2 === 0 ? 14 : 10,
                height: i % 2 === 0 ? 14 : 10,
                borderRadius: "50%",
                background: i % 2 === 0 ? theme.accent2 : theme.accent,
                boxShadow: `0 0 18px 4px ${i % 2 === 0 ? theme.accent2 : theme.accent}`,
              }}
            />
          );
        })}

        {/* Kei Portrait with breathing + secondary torso follow-through */}
        <div
          style={{
            position: "relative",
            width: 540,
            height: 610,
            transform: `translateY(${keiY}px) scale(${keiScaleX}, ${keiScaleY})`,
            transformOrigin: "50% 92%",
            filter: `drop-shadow(0 0 28px ${theme.accent}99) drop-shadow(0 18px 34px rgba(0,0,0,0.85))`,
          }}
        >
          <Img
            src={staticFile(imgFile)}
            style={{
              position: "absolute",
              bottom: 0,
              width: "100%",
              height: "100%",
              objectFit: "contain",
              objectPosition: "bottom center",
            }}
          />
          <div
            style={{
              position: "absolute",
              inset: 0,
              pointerEvents: "none",
              WebkitMaskImage:
                "radial-gradient(ellipse 46% 24% at 50% 56%, rgba(0,0,0,0.88) 0%, rgba(0,0,0,0.35) 58%, transparent 100%)",
              maskImage:
                "radial-gradient(ellipse 46% 24% at 50% 56%, rgba(0,0,0,0.88) 0%, rgba(0,0,0,0.35) 58%, transparent 100%)",
              transform: `translateY(${breathLag * 3.5}px) scaleY(${1 + breathLag * 0.02})`,
              transformOrigin: "50% 52%",
            }}
          >
            <Img
              src={staticFile(imgFile)}
              style={{
                position: "absolute",
                bottom: 0,
                width: "100%",
                height: "100%",
                objectFit: "contain",
                objectPosition: "bottom center",
              }}
            />
          </div>
        </div>
      </div>

      {/* Kei Speech Bubble */}
      <div
        style={{
          position: "absolute",
          top: 902,
          left: 0,
          right: 0,
          display: "flex",
          justifyContent: "center",
          transform: `scale(${0.86 + keiPop * 0.14})`,
        }}
      >
        <div
          style={{
            background: "rgba(10, 14, 24, 0.92)",
            border: `2.5px solid ${theme.accent2}`,
            borderRadius: 20,
            padding: "14px 32px",
            boxShadow: `0 10px 28px rgba(0,0,0,0.75), 0 0 18px ${theme.accent2}33`,
            display: "flex",
            alignItems: "center",
            gap: 14,
          }}
        >
          <span
            style={{
              fontFamily: "'Consolas', monospace",
              fontWeight: 900,
              fontSize: 20,
              color: theme.accent2,
              letterSpacing: 1.4,
            }}
          >
            KEI //
          </span>
          <span
            style={{
              fontFamily: "'Segoe UI', 'Arial Black', sans-serif",
              fontWeight: 800,
              fontSize: 30,
              color: "#FFFFFF",
            }}
          >
            {keiLine}
          </span>
        </div>
      </div>

      {/* Sequential Animated LIKE / SHARE / SUBSCRIBE Row */}
      <div
        style={{
          position: "absolute",
          top: 1020,
          left: 60,
          right: 60,
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
          gap: 20,
        }}
      >
        {/* LIKE */}
        <div
          style={{
            transform: `scale(${likePop}) translateY(${(1 - likePop) * 35}px)`,
            opacity: Math.min(1, likePop * 1.4),
            display: "flex",
            alignItems: "center",
            gap: 12,
            background: "rgba(14, 20, 34, 0.94)",
            border: `3px solid ${theme.accent}`,
            borderRadius: 18,
            padding: "18px 26px",
            boxShadow: `0 8px 0 #000000, 0 0 22px ${theme.accent}44`,
          }}
        >
          <HeartIcon color="#FF4D6D" />
          <span style={{ fontFamily: "'Impact', 'Arial Black', sans-serif", fontSize: 36, color: "#FFFFFF", letterSpacing: 1.5 }}>
            LIKE
          </span>
        </div>

        {/* SHARE */}
        <div
          style={{
            transform: `scale(${sharePop}) translateY(${(1 - sharePop) * 35}px)`,
            opacity: Math.min(1, sharePop * 1.4),
            display: "flex",
            alignItems: "center",
            gap: 12,
            background: "rgba(14, 20, 34, 0.94)",
            border: `3px solid ${theme.accent2}`,
            borderRadius: 18,
            padding: "18px 26px",
            boxShadow: `0 8px 0 #000000, 0 0 22px ${theme.accent2}44`,
          }}
        >
          <ShareIcon color={theme.accent2} />
          <span style={{ fontFamily: "'Impact', 'Arial Black', sans-serif", fontSize: 36, color: "#FFFFFF", letterSpacing: 1.5 }}>
            SHARE
          </span>
        </div>
      </div>

      {/* Big Hero SUBSCRIBE Pill (with shimmer sweep + subtle pulse) */}
      <div
        style={{
          position: "absolute",
          top: 1138,
          left: 0,
          right: 0,
          display: "flex",
          justifyContent: "center",
          transform: `scale(${subPop * subPulse}) translateY(${(1 - subPop) * 40}px)`,
          opacity: Math.min(1, subPop * 1.4),
        }}
      >
        <div
          style={{
            position: "relative",
            overflow: "hidden",
            display: "flex",
            alignItems: "center",
            gap: 18,
            background: "linear-gradient(135deg, #FF2E4D 0%, #FF4655 55%, #D91E3A 100%)",
            border: "4px solid #FFFFFF",
            borderRadius: 999,
            padding: "20px 58px",
            boxShadow: "0 10px 0 #000000, 0 0 42px rgba(255, 70, 85, 0.65)",
          }}
        >
          {/* Shimmer streak */}
          <div
            style={{
              position: "absolute",
              top: -20,
              left: shimmerX,
              width: 72,
              height: 140,
              background: "linear-gradient(90deg, transparent, rgba(255,255,255,0.42), transparent)",
              transform: "skewX(-22deg)",
              pointerEvents: "none",
            }}
          />
          <BellIcon color="#FFFFFF" />
          <span
            style={{
              fontFamily: "'Impact', 'Arial Black', sans-serif",
              fontSize: 48,
              color: "#FFFFFF",
              letterSpacing: 3,
              textShadow: "0 3px 0 rgba(0,0,0,0.45)",
            }}
          >
            SUBSCRIBE
          </span>
        </div>
      </div>

      {/* Bonus: Whole-Match 16:9 Recap Funnel Card (sits right above YouTube's Related Video slot!) */}
      {recapLabel && (
        <div
          style={{
            position: "absolute",
            top: 1296,
            left: 84,
            right: 84,
            transform: `scale(${0.84 + recapPop * 0.16}) translateY(${(1 - recapPop) * 55}px)`,
            opacity: Math.min(1, recapPop * 1.4),
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 12,
          }}
        >
          <div
            style={{
              width: "100%",
              background: "rgba(9, 14, 26, 0.92)",
              border: `3px solid ${theme.accent}`,
              borderRadius: 24,
              padding: "24px 32px",
              boxShadow: `0 12px 34px rgba(0,0,0,0.82), 0 0 28px ${theme.accent}44`,
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: 8,
            }}
          >
            <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
              <span
                style={{
                  width: 11,
                  height: 11,
                  borderRadius: "50%",
                  background: theme.accent2,
                  boxShadow: `0 0 10px ${theme.accent2}`,
                }}
              />
              <span
                style={{
                  fontFamily: "'Bahnschrift', 'Arial Black', sans-serif",
                  fontWeight: 900,
                  fontSize: 22,
                  color: theme.accent2,
                  letterSpacing: 2.2,
                }}
              >
                WATCH FULL MATCH
              </span>
            </div>
            <div
              style={{
                fontFamily: "'Impact', 'Arial Black', sans-serif",
                fontSize: 44,
                color: "#FFFFFF",
                letterSpacing: 1.8,
                textAlign: "center",
                lineHeight: 1.08,
              }}
            >
              {recapLabel}
            </div>
            <div
              style={{
                fontFamily: "'Segoe UI', sans-serif",
                fontWeight: 700,
                fontSize: 23,
                color: "#CBD5E1",
              }}
            >
              {recapSub}
            </div>
          </div>

          {/* Bouncing downward pointer straight toward YouTube's Related Video link */}
          <div style={{ transform: `translateY(${arrowBob}px)`, filter: `drop-shadow(0 0 12px ${theme.accent})` }}>
            <ArrowDownIcon color={theme.accent} />
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};
