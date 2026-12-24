import React from "react";
import {
  AbsoluteFill,
  Audio,
  OffthreadVideo,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { EggwickCaption, EwCaptionCue } from "./components/EggwickCaption";

const CUES: EwCaptionCue[] = [
  // Cold Open (0 - 6.5s): Haven Buy Phase comedy
  { startSec: 0.2, endSec: 2.3, text: "\"YOU LOOK SO BAD\"", accentWord: "BAD", accentColor: "#FF4655" },
  { startSec: 2.4, endSec: 5.0, text: "\"I'M SO BAD AT THIS...\" 💀", accentWord: "SO BAD", accentColor: "#FF4655", sub: "FAMOUS LAST WORDS" },
  { startSec: 5.1, endSec: 6.8, text: "NARRATOR: HE WAS NOT BAD.", accentWord: "NOT BAD", accentColor: "#FFE600" },

  // Act 1: Haven Clove ACE (7.0s -> 26.0s, maps to haven_ace.mp4 14s..33s)
  { startSec: 7.4, endSec: 10.0, text: "ACT 1 // HAVEN CLOVE ACE", accentWord: "ACE", accentColor: "#00F0FF", sub: "240 FPS SHADOWPLAY" },
  { startSec: 14.5, endSec: 17.5, text: "WAIT HE'S FRYING?! 🔥", accentWord: "FRYING", accentColor: "#FFE600" },
  { startSec: 18.2, endSec: 20.8, text: "\"HE'S COMING HERE!!\"", accentWord: "COMING", accentColor: "#FF4655" },
  { startSec: 21.5, endSec: 25.5, text: "HAVEN ACE LOCKED 🏆", accentWord: "ACE", accentColor: "#FFE600", sub: "1 / 3 ACES COMPLETED" },

  // Act 2: Bind Clove ACE (26.0s -> 54.0s, maps to bind_ace.mp4 24s..52s)
  { startSec: 26.5, endSec: 29.0, text: "ACT 2 // BIND ELBOW MENACE", accentWord: "MENACE", accentColor: "#00F0FF" },
  { startSec: 30.0, endSec: 33.2, text: "\"TWO ELBOWS!!\" 😱", accentWord: "ELBOWS", accentColor: "#FFE600" },
  { startSec: 35.5, endSec: 38.5, text: "\"WE HAVE TO KILL THEM\"", accentWord: "KILL", accentColor: "#FF4655" },
  { startSec: 39.0, endSec: 42.5, text: "\"WHERE ARE THE ELBOWS?! MARK THEM!\"", accentWord: "MARK", accentColor: "#00F0FF" },
  { startSec: 44.5, endSec: 48.0, text: "\"DEAD END!! DEAD END!!\"", accentWord: "DEAD END", accentColor: "#FF4655" },
  { startSec: 49.0, endSec: 53.5, text: "\"WHAT IS THIS?!\" -> BIND ACE 💀", accentWord: "BIND ACE", accentColor: "#FFE600", sub: "2 / 3 ACES COMPLETED" },

  // Act 3: Lotus Reyna ACE (54.0s -> 78.0s, maps to lotus_clutch.mp4 12s..36s)
  { startSec: 54.5, endSec: 57.5, text: "ACT 3 // LOTUS REYNA DIFF", accentWord: "REYNA", accentColor: "#C77DFF" },
  { startSec: 60.0, endSec: 64.0, text: "DISMISS -> HEAL -> RESET ⚡", accentWord: "RESET", accentColor: "#00F0FF" },
  { startSec: 68.0, endSec: 71.5, text: "\"I'M HITTING HIM IN THE BACK!\"", accentWord: "BACK", accentColor: "#FFE600" },
  { startSec: 72.0, endSec: 77.5, text: "3 ACES IN ONE VIDEO 👑", accentWord: "3 ACES", accentColor: "#FFE600", sub: "RADICALZMAD // SHADOWPLAY" },
];

export const EggwickTripleAce16x9: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  // Comedy music ducking + dead silence right on the "I'm so bad at this" punchline (2.4s - 5.0s)
  const bgmVol = interpolate(
    t,
    [0, 2.2, 2.4, 5.0, 5.2, 25.5, 53.5, 76.0, 78.0],
    [0.24, 0.24, 0.0, 0.0, 0.22, 0.25, 0.25, 0.25, 0.0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  // Punch-in zooms on punchlines & Ace impacts
  let zoom = 1.0;
  if (t >= 2.4 && t < 5.0) zoom = 1.18;
  else if (t >= 21.5 && t < 23.0) zoom = 1.14;
  else if (t >= 49.0 && t < 50.8) zoom = 1.14;
  else if (t >= 72.0 && t < 74.0) zoom = 1.14;

  // Screen shake on Ace impacts
  const impactTimes = [21.5, 49.0, 72.0];
  let shakeX = 0;
  let shakeY = 0;
  for (const imp of impactTimes) {
    const dt = t - imp;
    if (dt >= 0 && dt < 0.45) {
      const damp = 1 - dt / 0.45;
      shakeX += Math.sin(dt * 85) * 16 * damp;
      shakeY += Math.cos(dt * 95) * 12 * damp;
    }
  }

  return (
    <AbsoluteFill style={{ backgroundColor: "#070A13" }}>
      <Audio src={staticFile("music/The_Sudden_Trip_Downstairs.mp3")} volume={bgmVol} />

      {/* Meme SFX hits */}
      <Sequence from={Math.round(5.0 * fps)} durationInFrames={65}>
        <Audio src={staticFile("ew_sfx/vine_boom.wav")} volume={0.85} />
      </Sequence>
      <Sequence from={Math.round(6.8 * fps)} durationInFrames={20}>
        <Audio src={staticFile("ew_sfx/whoosh.wav")} volume={0.75} />
      </Sequence>
      <Sequence from={Math.round(21.5 * fps)} durationInFrames={65}>
        <Audio src={staticFile("ew_sfx/vine_boom.wav")} volume={0.9} />
      </Sequence>
      <Sequence from={Math.round(25.8 * fps)} durationInFrames={20}>
        <Audio src={staticFile("ew_sfx/whoosh.wav")} volume={0.75} />
      </Sequence>
      <Sequence from={Math.round(30.0 * fps)} durationInFrames={20}>
        <Audio src={staticFile("ew_sfx/bonk.wav")} volume={0.65} />
      </Sequence>
      <Sequence from={Math.round(49.0 * fps)} durationInFrames={65}>
        <Audio src={staticFile("ew_sfx/vine_boom.wav")} volume={0.9} />
      </Sequence>
      <Sequence from={Math.round(53.8 * fps)} durationInFrames={20}>
        <Audio src={staticFile("ew_sfx/whoosh.wav")} volume={0.75} />
      </Sequence>
      <Sequence from={Math.round(72.0 * fps)} durationInFrames={65}>
        <Audio src={staticFile("ew_sfx/vine_boom.wav")} volume={0.9} />
      </Sequence>

      <AbsoluteFill style={{ transform: `scale(${zoom}) translate(${shakeX}px, ${shakeY}px)` }}>
        {/* Cold Open: Haven Buy Phase (0 - 7s) */}
        <Sequence from={0} durationInFrames={Math.round(7.0 * fps)}>
          <OffthreadVideo src={staticFile("ew_clips/haven_ace.mp4")} startFrom={0} endAt={Math.round(7.0 * fps)} />
        </Sequence>

        {/* Act 1: Haven Clove ACE (7s - 26s => 14s..33s of haven_ace.mp4) */}
        <Sequence from={Math.round(7.0 * fps)} durationInFrames={Math.round(19.0 * fps)}>
          <OffthreadVideo
            src={staticFile("ew_clips/haven_ace.mp4")}
            startFrom={Math.round(14.0 * fps)}
            endAt={Math.round(33.0 * fps)}
          />
        </Sequence>

        {/* Act 2: Bind Clove ACE (26s - 54s => 24s..52s of bind_ace.mp4) */}
        <Sequence from={Math.round(26.0 * fps)} durationInFrames={Math.round(28.0 * fps)}>
          <OffthreadVideo
            src={staticFile("ew_clips/bind_ace.mp4")}
            startFrom={Math.round(24.0 * fps)}
            endAt={Math.round(52.0 * fps)}
          />
        </Sequence>

        {/* Act 3: Lotus Reyna ACE (54s - 78s => 12s..36s of lotus_clutch.mp4) */}
        <Sequence from={Math.round(54.0 * fps)} durationInFrames={Math.round(24.0 * fps)}>
          <OffthreadVideo
            src={staticFile("ew_clips/lotus_clutch.mp4")}
            startFrom={Math.round(12.0 * fps)}
            endAt={Math.round(36.0 * fps)}
          />
        </Sequence>
      </AbsoluteFill>

      {/* Top-left Eggwick-style Ace Counter Pill */}
      <div
        style={{
          position: "absolute",
          top: 28,
          left: 32,
          background: "rgba(7, 10, 19, 0.86)",
          border: "3px solid #FFE600",
          borderRadius: 12,
          padding: "8px 18px",
          fontFamily: "'Impact', 'Arial Black', sans-serif",
          fontSize: 28,
          color: "#FFFFFF",
          letterSpacing: 1.5,
          boxShadow: "4px 4px 0 #000000",
        }}
      >
        ACES:{" "}
        <span style={{ color: "#FFE600" }}>
          {t < 21.5 ? "0 / 3" : t < 49.0 ? "1 / 3 🔥" : t < 72.0 ? "2 / 3 🔥🔥" : "3 / 3 👑"}
        </span>
      </div>

      <EggwickCaption cues={CUES} bottomPx={72} fontSize={58} />
    </AbsoluteFill>
  );
};
