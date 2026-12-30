import React from "react";
import {
  Img,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

export type KeiVibe = "hype_ace" | "chill_zen" | "throwback_vault" | "tilt_chaos";
export type KeiOutfitPack = "w1" | "w2" | "w3" | "w4";

export interface KeiMascotOverlayProps {
  /** Base outfit/vibe shown during idle moments. */
  vibe?: KeiVibe;
  /** Wardrobe pack ("w1" original, "w2" Week 2 drop). */
  outfitPack?: KeiOutfitPack;
  /** Seconds since the most recent kill (undefined if not inside active kill window). */
  killDt?: number;
  /** Seconds since the most recent death (undefined if not inside active death window). */
  deathDt?: number;
  /** Active multi-kill burst label (e.g. "TRIPLE KILL", "4K BURST"). */
  burstLabel?: string;
  /** Monotonic kill / death counters for rotating punchy micro-captions. */
  killCount?: number;
  deathCount?: number;
  /** Optional explicit override size in px (default 230px wide on 1920x1080). */
  size?: number;
}

const resolveVibeFile = (vibe: KeiVibe, pack: KeiOutfitPack = "w1"): string =>
  pack === "w1" ? `kei/kei_${vibe}.png` : `kei/kei_${vibe}_${pack}.png`;

const KILL_QUIPS = [
  "CLEAN.",
  "TOO EASY.",
  "ONE TAP.",
  "NICE SHOT.",
  "LOCKED IN.",
  "HE'S COOKING.",
];

const BURST_QUIPS = [
  "UNREAL!",
  "STOP HIM!",
  "DIFFED.",
  "SO CLEAN!",
];

const DEATH_QUIPS = [
  "UNLUCKY.",
  "WAIT—WHAT?!",
  "RESET.",
  "NT, GO AGAIN.",
  "OH NO...",
];

/**
 * Animated Kei Mascot Corner Overlay (Hybrid Cutout Sprite-Swap + Breathing &
 * Spring Secondary-Bounce Rig + Procedural Asset Burst VFX).
 *
 * - Continuous harmonic breathing loop at idle (anchored at bottom-center)
 * - Out-of-phase damped spring bounce on Kill / Multi-Kill Burst / Death
 * - Automatic expression swap across the 4 locked canonical Kei cutouts
 * - Subtle radial slash / firefly / glitch ring VFX behind the HUD card
 */
export const KeiMascotOverlay: React.FC<KeiMascotOverlayProps> = ({
  vibe = "hype_ace",
  outfitPack = "w1",
  killDt,
  deathDt,
  burstLabel,
  killCount = 0,
  deathCount = 0,
  size = 228,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  const isBurst = Boolean(burstLabel);
  const isKill = !isBurst && killDt !== undefined && killDt >= 0 && killDt < 1.15;
  const isDeath = !isBurst && !isKill && deathDt !== undefined && deathDt >= 0 && deathDt < 1.25;

  // Determine active pose/vibe & accent color
  let activeVibe: KeiVibe = vibe;
  let accent = "#00E8FF";
  let accent2 = "#FFC43D";
  let statusText = "KEI // LIVE";

  if (isBurst) {
    activeVibe = "throwback_vault";
    accent = "#FFC43D";
    accent2 = "#00E8FF";
    statusText = BURST_QUIPS[killCount % BURST_QUIPS.length];
  } else if (isKill) {
    activeVibe = "hype_ace";
    accent = "#00E59B";
    accent2 = "#00F0FF";
    statusText = KILL_QUIPS[killCount % KILL_QUIPS.length];
  } else if (isDeath) {
    activeVibe = "tilt_chaos";
    accent = "#FF4655";
    accent2 = "#FFA94D";
    statusText = DEATH_QUIPS[deathCount % DEATH_QUIPS.length];
  }

  // 1) Continuous idle breathing loop (soft, natural, zero stiffness)
  const breathPhase = Math.sin(t * 2.25);
  const breathPhaseLag = Math.sin(t * 2.25 - 0.55); // slight secondary lag on torso
  const breathScaleY = 1 + breathPhase * 0.014;
  const breathScaleX = 1 - breathPhase * 0.008;
  const breathY = -breathPhase * 2.2;

  // 2) Secondary spring recoil / jiggle follow-through on Kill, Burst, or Death
  let eventPopScale = 1;
  let eventY = 0;
  let eventX = 0;
  let secondaryBounceY = breathPhaseLag * 1.4;
  let secondaryScaleY = 1 + breathPhaseLag * 0.016;
  let vfxProgress = -1;

  if (isKill && killDt !== undefined) {
    const s = spring({
      frame: Math.round(killDt * fps),
      fps,
      config: { damping: 9, stiffness: 280, mass: 0.45 },
    });
    const wave = Math.exp(-killDt * 6.8) * Math.sin(killDt * 34);
    eventPopScale = 1 + (s * 0.075) * (1 - Math.min(1, killDt / 1.15) * 0.5);
    eventY = -Math.abs(wave) * 9;
    secondaryBounceY += wave * 4.2;
    secondaryScaleY += wave * 0.042;
    vfxProgress = Math.min(1, killDt / 0.55);
  } else if (isBurst) {
    const pulse = Math.sin(t * 14);
    eventPopScale = 1.08 + pulse * 0.025;
    eventY = -Math.abs(pulse) * 6;
    secondaryBounceY += Math.sin(t * 14 - 0.7) * 3.8;
    secondaryScaleY += Math.sin(t * 14 - 0.7) * 0.036;
    vfxProgress = (t * 1.8) % 1;
  } else if (isDeath && deathDt !== undefined) {
    const wave = Math.exp(-deathDt * 6.0) * Math.sin(deathDt * 30);
    eventPopScale = 1 - Math.exp(-deathDt * 5.0) * 0.04;
    eventX = wave * 7.5;
    eventY = Math.exp(-deathDt * 4.0) * 8;
    secondaryBounceY += -wave * 4.6;
    secondaryScaleY += wave * 0.04;
    vfxProgress = Math.min(1, deathDt / 0.65);
  }

  const cardHeight = Math.round(size * 1.16);
  const src = staticFile(resolveVibeFile(activeVibe, outfitPack));

  // Burst/Kill/Death radial shockwave ring scale & opacity
  const ringScale = vfxProgress >= 0 ? interpolate(vfxProgress, [0, 1], [0.55, 1.55]) : 0;
  const ringOpacity = vfxProgress >= 0 ? interpolate(vfxProgress, [0, 0.25, 1], [0, 0.85, 0]) : 0;

  return (
    <div
      style={{
        position: "absolute",
        right: 22,
        bottom: 20,
        width: size,
        height: cardHeight + 38,
        pointerEvents: "none",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "flex-end",
      }}
    >
      {/* Animated Radial Asset Ring VFX behind Kei */}
      {ringOpacity > 0.01 && (
        <div
          style={{
            position: "absolute",
            right: -12,
            bottom: 34,
            width: size + 24,
            height: size + 24,
            borderRadius: "50%",
            border: `4px solid ${accent}`,
            boxShadow: `0 0 28px ${accent}, inset 0 0 20px ${accent2}`,
            transform: `scale(${ringScale})`,
            opacity: ringOpacity,
          }}
        />
      )}

      {/* Firefly Spark Accent Dots on Kill / Burst */}
      {(isKill || isBurst) && (
        <>
          {[0, 1, 2, 3].map((i) => {
            const ang = t * 3.4 + (i * Math.PI) / 2;
            const rad = size * 0.48 + Math.sin(t * 7 + i) * 10;
            const sx = size * 0.5 + Math.cos(ang) * rad;
            const sy = cardHeight * 0.42 + Math.sin(ang) * rad * 0.65;
            return (
              <div
                key={i}
                style={{
                  position: "absolute",
                  left: sx,
                  top: sy,
                  width: 8,
                  height: 8,
                  borderRadius: "50%",
                  background: i % 2 === 0 ? accent2 : accent,
                  boxShadow: `0 0 12px 3px ${i % 2 === 0 ? accent2 : accent}`,
                  opacity: 0.9,
                }}
              />
            );
          })}
        </>
      )}

      {/* Backlit Vibe Halo + Rounded Character Stage */}
      <div
        style={{
          position: "relative",
          width: size,
          height: cardHeight,
          display: "flex",
          alignItems: "flex-end",
          justifyContent: "center",
          transform: `translate(${eventX}px, ${eventY + breathY}px) scale(${eventPopScale * breathScaleX}, ${eventPopScale * breathScaleY})`,
          transformOrigin: "50% 94%",
          filter: isDeath
            ? `drop-shadow(0 0 18px ${accent}aa) saturate(0.85)`
            : `drop-shadow(0 0 18px ${accent}88) drop-shadow(0 8px 18px rgba(0,0,0,0.72))`,
        }}
      >
        {/* Base Canonical Cutout */}
        <Img
          src={src}
          style={{
            position: "absolute",
            bottom: 0,
            width: "100%",
            height: "100%",
            objectFit: "contain",
            objectPosition: "bottom center",
          }}
        />

        {/* Secondary Follow-Through Soft-Motion Layer (chest/torso region only, feathered) */}
        <div
          style={{
            position: "absolute",
            inset: 0,
            pointerEvents: "none",
            WebkitMaskImage:
              "radial-gradient(ellipse 46% 24% at 50% 56%, rgba(0,0,0,0.88) 0%, rgba(0,0,0,0.4) 58%, transparent 100%)",
            maskImage:
              "radial-gradient(ellipse 46% 24% at 50% 56%, rgba(0,0,0,0.88) 0%, rgba(0,0,0,0.4) 58%, transparent 100%)",
            transform: `translateY(${secondaryBounceY}px) scaleY(${secondaryScaleY})`,
            transformOrigin: "50% 52%",
          }}
        >
          <Img
            src={src}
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

      {/* Compact Frosted Glass Status Tag */}
      <div
        style={{
          marginTop: -10,
          zIndex: 5,
          display: "flex",
          alignItems: "center",
          gap: 8,
          background: "rgba(9, 13, 22, 0.9)",
          border: `2px solid ${accent}`,
          borderRadius: 999,
          padding: "4px 14px",
          boxShadow: `0 6px 18px rgba(0,0,0,0.7), 0 0 12px ${accent}55`,
          fontFamily: "'Bahnschrift', 'Arial Black', sans-serif",
          fontWeight: 800,
          fontSize: 15,
          letterSpacing: 1.2,
          color: "#FFFFFF",
          whiteSpace: "nowrap",
        }}
      >
        <span
          style={{
            width: 8,
            height: 8,
            borderRadius: "50%",
            backgroundColor: accent2,
            boxShadow: `0 0 8px ${accent2}`,
          }}
        />
        <span>{statusText}</span>
      </div>
    </div>
  );
};
