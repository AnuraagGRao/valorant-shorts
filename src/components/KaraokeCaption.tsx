import React from "react";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";

export interface WordCaption {
  word: string;
  start: number;
  end: number;
  censored?: boolean;
}

/**
 * Word-level bouncing karaoke captions driven by auto_censor_whisper.py's captions.json.
 * Groups words into crisp 2-4 word phrases, pops the active word in yellow (or crimson if censored).
 */
export const KaraokeCaption: React.FC<{
  words: WordCaption[];
  maxWordsPerLine?: number;
  bottomPx?: number;
  fontSize?: number;
}> = ({ words, maxWordsPerLine = 3, bottomPx = 225, fontSize = 62 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  if (!words || words.length === 0) return null;

  // Group into short readable chunks (break on pause > 0.65s or maxWordsPerLine)
  const chunks: WordCaption[][] = [];
  let cur: WordCaption[] = [];
  for (const w of words) {
    if (cur.length > 0) {
      const gap = w.start - cur[cur.length - 1].end;
      if (cur.length >= maxWordsPerLine || gap > 0.65) {
        chunks.push(cur);
        cur = [];
      }
    }
    cur.push(w);
  }
  if (cur.length > 0) chunks.push(cur);

  // Active chunk stays visible briefly (0.35s) after its last word finishes
  const activeChunk = chunks.find(
    (ch) => t >= ch[0].start - 0.08 && t <= ch[ch.length - 1].end + 0.35
  );
  if (!activeChunk) return null;

  const chunkStartFrame = Math.max(0, Math.round(activeChunk[0].start * fps));
  const chunkPop = spring({
    frame: Math.max(0, frame - chunkStartFrame),
    fps,
    config: { damping: 12, stiffness: 260, mass: 0.55 },
  });
  const chunkScale = 0.88 + chunkPop * 0.12;

  return (
    <div
      style={{
        position: "absolute",
        left: 24,
        right: 24,
        bottom: bottomPx,
        display: "flex",
        flexWrap: "wrap",
        justifyContent: "center",
        alignItems: "center",
        gap: "8px 16px",
        pointerEvents: "none",
        transform: `scale(${chunkScale})`,
        zIndex: 60,
      }}
    >
      {activeChunk.map((w, idx) => {
        const isActive = t >= w.start - 0.03 && t <= w.end + 0.08;
        const wordPop = isActive
          ? spring({
              frame: Math.max(0, frame - Math.round(w.start * fps)),
              fps,
              config: { damping: 9, stiffness: 300, mass: 0.38 },
            })
          : 1;
        const color = w.censored
          ? "#FF4655"
          : isActive
            ? "#FFE600"
            : t > w.end
              ? "#FFFFFF"
              : "rgba(255,255,255,0.68)";
        return (
          <span
            key={`${w.start}-${idx}`}
            style={{
              display: "inline-block",
              fontFamily: "'Impact', 'Arial Black', sans-serif",
              fontSize,
              fontWeight: 900,
              letterSpacing: 1.5,
              textTransform: "uppercase",
              color,
              WebkitTextStroke: "4px #000000",
              textShadow: isActive
                ? "0 6px 0 #000000, 0 0 22px rgba(255,230,0,0.45)"
                : "0 5px 0 #000000",
              transform: `scale(${isActive ? 1.0 + Math.min(0.18, wordPop * 0.16) : 1.0})`,
              lineHeight: 1.05,
            }}
          >
            {w.word}
          </span>
        );
      })}
    </div>
  );
};
