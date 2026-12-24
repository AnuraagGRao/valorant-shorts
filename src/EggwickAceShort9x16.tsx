import React from "react";
import {
  AbsoluteFill,
  Audio,
  OffthreadVideo,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { EggwickCaption, EwCaptionCue } from "./components/EggwickCaption";

export interface EggwickShortProps {
  clipFile: string;
  startSec: number;
  durationSec: number;
  aceSec: number;
  badge: string;
  cues: EwCaptionCue[];
}

export const EggwickAceShort9x16: React.FC<Record<string, unknown>> = (rawProps) => {
  const { clipFile, startSec, durationSec, aceSec, badge, cues } =
    rawProps as unknown as EggwickShortProps;
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  const dtAce = t - aceSec;
  let shakeX = 0;
  let shakeY = 0;
  if (dtAce >= 0 && dtAce < 0.45) {
    const damp = 1 - dtAce / 0.45;
    shakeX = Math.sin(dtAce * 90) * 20 * damp;
    shakeY = Math.cos(dtAce * 95) * 16 * damp;
  }

  return (
    <AbsoluteFill style={{ backgroundColor: "#070A13" }}>
      <Audio src={staticFile("music/The_Sudden_Trip_Downstairs.mp3")} volume={0.2} />
      <Sequence from={Math.round(aceSec * fps)} durationInFrames={65}>
        <Audio src={staticFile("ew_sfx/vine_boom.wav")} volume={0.9} />
      </Sequence>

      {/* Blurred 9:16 ambient backdrop */}
      <AbsoluteFill style={{ filter: "blur(26px) brightness(0.45)", transform: "scale(1.18)" }}>
        <OffthreadVideo
          src={staticFile(clipFile)}
          startFrom={Math.round(startSec * fps)}
          endAt={Math.round((startSec + durationSec) * fps)}
          muted
          style={{ width: "100%", height: "100%", objectFit: "cover" }}
        />
      </AbsoluteFill>

      {/* Centered crisp 16:9 gameplay */}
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
            boxShadow: "0 18px 50px rgba(0,0,0,0.85)",
          }}
        >
          <OffthreadVideo
            src={staticFile(clipFile)}
            startFrom={Math.round(startSec * fps)}
            endAt={Math.round((startSec + durationSec) * fps)}
            style={{ width: "100%", height: "100%", objectFit: "cover" }}
          />
        </div>
      </AbsoluteFill>

      {/* Top badge */}
      <div
        style={{
          position: "absolute",
          top: 150,
          left: 0,
          right: 0,
          display: "flex",
          justifyContent: "center",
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
          }}
        >
          {badge}
        </div>
      </div>

      <EggwickCaption cues={cues} bottomPx={230} fontSize={62} />
    </AbsoluteFill>
  );
};
