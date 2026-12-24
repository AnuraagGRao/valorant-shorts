import React from "react";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";

export interface EwCaptionCue {
  startSec: number;
  endSec: number;
  text: string;
  accentWord?: string;
  accentColor?: string;
  sub?: string;
  zoom?: number;
}

export const EggwickCaption: React.FC<{
  cues: EwCaptionCue[];
  bottomPx?: number;
  fontSize?: number;
}> = ({ cues, bottomPx = 110, fontSize = 62 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  const active = cues.find((c) => t >= c.startSec && t <= c.endSec);
  if (!active) return null;

  const localFrame = Math.max(0, Math.round((t - active.startSec) * fps));
  const pop = spring({
    frame: localFrame,
    fps,
    config: { damping: 10, stiffness: 260, mass: 0.6 },
  });
  const scale = 0.72 + pop * 0.28;
  const tilt = (localFrame % 2 === 0 ? -1.2 : 1.2) * Math.max(0, 1 - localFrame / 10);

  const renderText = () => {
    if (!active.accentWord) return active.text;
    const idx = active.text.toUpperCase().indexOf(active.accentWord.toUpperCase());
    if (idx === -1) return active.text;
    const before = active.text.slice(0, idx);
    const match = active.text.slice(idx, idx + active.accentWord.length);
    const after = active.text.slice(idx + active.accentWord.length);
    return (
      <>
        {before}
        <span style={{ color: active.accentColor || "#FFE600" }}>{match}</span>
        {after}
      </>
    );
  };

  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        bottom: bottomPx,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        pointerEvents: "none",
        transform: `scale(${scale}) rotate(${tilt}deg)`,
        zIndex: 50,
      }}
    >
      <div
        style={{
          fontFamily: "'Impact', 'Arial Black', sans-serif",
          fontSize,
          fontWeight: 900,
          letterSpacing: 1.5,
          color: "#FFFFFF",
          textTransform: "uppercase",
          textAlign: "center",
          WebkitTextStroke: "4px #000000",
          textShadow: "0 6px 0 #000000, 0 10px 24px rgba(0,0,0,0.85)",
          padding: "0 28px",
          lineHeight: 1.08,
        }}
      >
        {renderText()}
      </div>
      {active.sub && (
        <div
          style={{
            marginTop: 8,
            background: "rgba(10, 12, 20, 0.88)",
            border: "2px solid #FFE600",
            borderRadius: 8,
            padding: "4px 16px",
            fontFamily: "'Arial Black', sans-serif",
            fontSize: Math.round(fontSize * 0.36),
            color: "#FFE600",
            letterSpacing: 2,
            textTransform: "uppercase",
          }}
        >
          {active.sub}
        </div>
      )}
    </div>
  );
};
