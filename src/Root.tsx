import React from "react";
import { Composition } from "remotion";
import { ValorantShort, valorantShortSchema } from "./ValorantShort";
import { RadiAceClutchShort } from "./RadiAceClutchShort";
import { MultiKillMontageShort } from "./MultiKillMontageShort";
import { AllKillsMontageShort } from "./AllKillsMontageShort";
import { DeathMontageShort } from "./DeathMontageShort";
import { EggwickTripleAce16x9 } from "./EggwickTripleAce16x9";
import { EggwickAceShort9x16 } from "./EggwickAceShort9x16";
import { NovemberAces16x9 } from "./NovemberAces16x9";
import { NovEggwickShort9x16 } from "./NovEggwickShort9x16";
import { BeatAceShort9x16 } from "./BeatAceShort9x16";
import { BeatAceCompilation16x9 } from "./BeatAceCompilation16x9";
import { MatchRecap16x9, MatchRecapProps } from "./MatchRecap16x9";
import { EggwickV2Short9x16, EggwickV2Props } from "./EggwickV2Short9x16";

export const Root: React.FC = () => {
  return (
    <>
      {/* 1. MASTER REEL 1: "WOW HE'S SO COOL" - RADI'S 1v5 ACE CLUTCH (39.83s @ 60fps = 2390 frames) */}
      <Composition
        id="RadiAceClutchShort"
        component={RadiAceClutchShort}
        durationInFrames={2390}
        fps={60}
        width={1080}
        height={1920}
      />

      {/* 2. MASTER REEL 2: "I FAIL EVERY DAY" - CORRODE TRAGEDY MEME REEL (22.63s @ 60fps = 1358 frames) */}
      <Composition
        id="DeathMontageShort"
        component={DeathMontageShort}
        durationInFrames={1358}
        fps={60}
        width={1080}
        height={1920}
      />

      {/* 3. All-Kills Match Montage (26s @ 60fps = 1560 frames) */}
      <Composition
        id="AllKillsMontageShort"
        component={AllKillsMontageShort}
        durationInFrames={1560}
        fps={60}
        width={1080}
        height={1920}
      />

      {/* 4. Multi-Kill Round Highlights (19s @ 60fps = 1140 frames) */}
      <Composition
        id="MultiKillMontageShort"
        component={MultiKillMontageShort}
        durationInFrames={1140}
        fps={60}
        width={1080}
        height={1920}
      />

      {/* 5. Fast 6s Headshot Highlight Short */}
      <Composition
        id="ValorantShort"
        component={ValorantShort}
        durationInFrames={360}
        fps={60}
        width={1080}
        height={1920}
        schema={valorantShortSchema}
        defaultProps={{
          title: "CLEAN 1-TAP // RADIANT AIM",
          playerName: "RadiCalzMad",
          agent: "Reyna",
          rank: "Radiant",
          showSubtitles: true,
          showFacecam: false,
          musicVolume: 0.8,
        }}
      />

      {/* 6. EGGWICK 16:9 YOUTUBE HIGHLIGHT: 3 ACES IN ONE VIDEO (78s @ 60fps = 4680 frames) */}
      <Composition
        id="EggwickTripleAce16x9"
        component={EggwickTripleAce16x9}
        durationInFrames={4680}
        fps={60}
        width={1920}
        height={1080}
      />

      {/* 7. EGGWICK 9:16 SHORT 1: HAVEN CLOVE ACE */}
      <Composition
        id="EggwickHavenAceShort"
        component={EggwickAceShort9x16}
        durationInFrames={1320}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "ew_clips/haven_ace.mp4",
          startSec: 12,
          durationSec: 22,
          aceSec: 16.5,
          badge: "\"I'M SO BAD AT THIS\" -> ACE 💀",
          cues: [
            { startSec: 0.4, endSec: 2.8, text: "\"I'M SO BAD AT THIS...\"", accentWord: "SO BAD", accentColor: "#FF4655" },
            { startSec: 3.0, endSec: 6.0, text: "NARRATOR: HE LIED.", accentWord: "LIED", accentColor: "#FFE600" },
            { startSec: 8.5, endSec: 12.5, text: "\"HE'S COMING HERE!!\"", accentWord: "COMING", accentColor: "#00F0FF" },
            { startSec: 16.2, endSec: 21.5, text: "HAVEN CLOVE ACE 🏆", accentWord: "ACE", accentColor: "#FFE600", sub: "240 FPS SHADOWPLAY" },
          ],
        }}
      />

      {/* 8. EGGWICK 9:16 SHORT 2: BIND ELBOW MENACE ACE */}
      <Composition
        id="EggwickBindAceShort"
        component={EggwickAceShort9x16}
        durationInFrames={1680}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "ew_clips/bind_ace.mp4",
          startSec: 24,
          durationSec: 28,
          aceSec: 23.0,
          badge: "BIND ELBOW MENACE 🎯",
          cues: [
            { startSec: 0.5, endSec: 4.0, text: "\"TWO ELBOWS!!\" 😱", accentWord: "ELBOWS", accentColor: "#FFE600" },
            { startSec: 9.0, endSec: 13.0, text: "\"WE HAVE TO KILL THEM\"", accentWord: "KILL", accentColor: "#FF4655" },
            { startSec: 14.0, endSec: 18.0, text: "\"WHERE ARE THEY?! MARK THEM!\"", accentWord: "MARK", accentColor: "#00F0FF" },
            { startSec: 22.8, endSec: 27.5, text: "\"WHAT IS THIS?!\" -> ACE 💀", accentWord: "ACE", accentColor: "#FFE600", sub: "BIND CLOVE 5K" },
          ],
        }}
      />

      {/* 9. NOVEMBER 2026 MAIN YOUTUBE HIGHLIGHT (16:9 @ 60fps = 121.5s = 7290 frames) */}
      <Composition
        id="NovemberAces16x9"
        component={NovemberAces16x9}
        durationInFrames={7290}
        fps={60}
        width={1920}
        height={1080}
      />

      {/* 10. NOVEMBER SHORT 1: LOTUS 0.80s GAME OF THE YEAR 5K ACE (30s) */}
      <Composition
        id="NovGotyAceShort"
        component={NovEggwickShort9x16}
        durationInFrames={1800}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "nov_clips/lotus_goty_5k_ace.mp4",
          segments: [
            { startSec: 7.0, durationSec: 6.5 },
            { startSec: 23.0, durationSec: 23.5 },
          ],
          bgmFile: "music/Full_Throttle_Logic.mp3",
          bgmVolume: 0.22,
          badge: "0.80s LEFT -> 5K ACE 🏆",
          subBadge: "11-8 LOTUS CLUTCH // 240 FPS",
          targetKills: 5,
          killTimesSec: [2.0, 4.5, 8.0, 10.5, 11.5],
          impactSec: 11.5,
          wonBannerSec: 12.6,
          wonTitle: "0.80 SEC ACE",
          wonSubtitle: "GAME OF THE YEAR EDITION",
          zoomWindows: [
            { startSec: 11.5, endSec: 14.5, scale: 1.14 },
            { startSec: 26.0, endSec: 29.8, scale: 1.12 },
          ],
          sfxHits: [
            { sec: 6.4, file: "ew_sfx/whoosh.wav", volume: 0.7 },
            { sec: 11.8, file: "ew_sfx/vine_boom.wav", volume: 0.9 },
            { sec: 26.5, file: "ew_sfx/vine_boom.wav", volume: 0.8 },
          ],
          silenceWindows: [{ startSec: 26.0, endSec: 29.2 }],
          cues: [
            { startSec: 0.3, endSec: 3.0, text: "11-8 LOTUS // 2 DOWN 🔥", accentWord: "2 DOWN", accentColor: "#FFE600" },
            { startSec: 3.4, endSec: 6.2, text: "CLOCK TICKING... 3v5", accentWord: "CLOCK", accentColor: "#FF4655" },
            { startSec: 7.0, endSec: 10.2, text: "NEON + PHOENIX DELETED 💀", accentWord: "DELETED", accentColor: "#00F0FF" },
            { startSec: 10.8, endSec: 14.5, text: "0.80 SECONDS LEFT -> ACE!! ⏳", accentWord: "0.80 SECONDS", accentColor: "#FFE600" },
            { startSec: 15.5, endSec: 21.5, text: "\"BRO HE IS GOATED!!\" 👑", accentWord: "GOATED", accentColor: "#FFE600" },
            { startSec: 25.5, endSec: 29.5, text: "\"GAME OF THE YEAR EDITION!!\"", accentWord: "GAME OF THE YEAR", accentColor: "#00F0FF", sub: "RADICALZMAD // NOV 2026" },
          ],
        }}
      />

      {/* 11. NOVEMBER SHORT 2: GHOST ONLY 5K ACE (24s) */}
      <Composition
        id="NovGhostAceShort"
        component={NovEggwickShort9x16}
        durationInFrames={1440}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "nov_clips/ghost_5k_ace.mp4",
          segments: [
            { startSec: 0.0, durationSec: 10.5 },
            { startSec: 31.5, durationSec: 13.5 },
          ],
          bgmFile: "music/Full_Throttle_Logic.mp3",
          bgmVolume: 0.22,
          badge: "GHOST ONLY 5K ACE 💀",
          subBadge: "ZERO RIFLES NEEDED // 240 FPS",
          targetKills: 5,
          killTimesSec: [2.0, 4.2, 8.5, 14.5, 17.5],
          impactSec: 17.5,
          wonBannerSec: 19.0,
          wonTitle: "GHOST ACE",
          wonSubtitle: "REVERSE ACE LOCKED",
          zoomWindows: [
            { startSec: 17.2, endSec: 20.5, scale: 1.14 },
          ],
          sfxHits: [
            { sec: 10.4, file: "ew_sfx/whoosh.wav", volume: 0.7 },
            { sec: 17.5, file: "ew_sfx/vine_boom.wav", volume: 0.9 },
          ],
          silenceWindows: [],
          cues: [
            { startSec: 0.3, endSec: 3.8, text: "GHOST ROUND... 2 DOWN 🎯", accentWord: "2 DOWN", accentColor: "#00F0FF" },
            { startSec: 4.5, endSec: 9.8, text: "ANOTHER ONE!! (3 / 5) 🔥", accentWord: "3 / 5", accentColor: "#FFE600" },
            { startSec: 11.2, endSec: 15.8, text: "FOURTH WITH THE GHOST...", accentWord: "FOURTH", accentColor: "#FF4655" },
            { startSec: 16.5, endSec: 20.5, text: "5K GHOST ACE!! 👑", accentWord: "5K GHOST", accentColor: "#FFE600" },
            { startSec: 20.8, endSec: 23.8, text: "\"REYNA WAS LIKE: REVERSE ACE!\"", accentWord: "REVERSE ACE", accentColor: "#00F0FF" },
          ],
        }}
      />

      {/* 12. NOVEMBER SHORT 3: SUNSET PISTOL 4K + "YOU COWARD!" (25s) */}
      <Composition
        id="NovPistolCowardShort"
        component={NovEggwickShort9x16}
        durationInFrames={1500}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "nov_clips/sunset_pistol_4k.mp4",
          segments: [{ startSec: 11.5, durationSec: 25.0 }],
          bgmFile: "music/The_Sudden_Trip_Downstairs.mp3",
          bgmVolume: 0.2,
          badge: "15 HP PISTOL 4K + 'YOU COWARD!' 😂",
          subBadge: "SUNSET ROUND 1 // 240 FPS",
          targetKills: 4,
          killTimesSec: [1.5, 6.5, 11.5, 15.0],
          impactSec: 15.0,
          zoomWindows: [
            { startSec: 16.5, endSec: 20.2, scale: 1.16 },
          ],
          sfxHits: [
            { sec: 15.0, file: "ew_sfx/vine_boom.wav", volume: 0.85 },
            { sec: 16.7, file: "ew_sfx/bonk.wav", volume: 0.78 },
          ],
          silenceWindows: [{ startSec: 16.5, endSec: 20.0 }],
          cues: [
            { startSec: 0.3, endSec: 4.5, text: "PISTOL ROUND CHAOS 🎯", accentWord: "CHAOS", accentColor: "#00F0FF" },
            { startSec: 6.5, endSec: 10.5, text: "15 HP INSIDE THE BUBBLE!! 😱", accentWord: "15 HP", accentColor: "#FFE600" },
            { startSec: 11.5, endSec: 16.0, text: "4K DEFUSE CLUTCH!! 🔥", accentWord: "4K", accentColor: "#FF4655" },
            { startSec: 16.5, endSec: 20.5, text: "\"WHY DID YOU DISPLACE ME, COWARD?!\"", accentWord: "COWARD", accentColor: "#FFE600" },
            { startSec: 21.0, endSec: 24.8, text: "CHAT: \"HAHAHAHA W\" 🏆", accentWord: "HAHAHAHA W", accentColor: "#00F0FF" },
          ],
        }}
      />

      {/* 13. BEAT ACE SHORT 1: SPLIT SHERIFF-ONLY 5K ACE (25s = 1500 frames) */}
      <Composition
        id="BeatSplitSheriffAceShort"
        component={BeatAceShort9x16}
        durationInFrames={1500}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "ace_clips/ace6_split_sheriff.mp4",
          segments: [{ startSec: 1.5, durationSec: 25.0 }],
          bgmFile: "music/Full_Throttle_Logic.mp3",
          bgmVolume: 0.24,
          bpm: 150,
          badge: "SHERIFF ONLY 5K ACE 🎯",
          subBadge: "SPLIT // ALL 5 KILLS IN 22s",
          kills: [
            { sec: 1.4, label: "KILL 1/5 // 1-TAP" },
            { sec: 2.1, label: "KILL 2/5 // DOUBLE" },
            { sec: 8.9, label: "KILL 3/5 // SMOKE" },
            { sec: 16.4, label: "KILL 4/5 // EMPRESS" },
            { sec: 21.6, label: "5/5 SHERIFF ACE!!" },
          ],
          wonBannerSec: 22.2,
          wonTitle: "SHERIFF ACE",
          wonSubtitle: "5 KILLS // ZERO RIFLES",
          zoomWindows: [
            { startSec: 1.2, endSec: 2.8, scale: 1.08 },
            { startSec: 21.3, endSec: 24.5, scale: 1.14 },
          ],
          sfxHits: [
            { sec: 21.6, file: "ew_sfx/vine_boom.wav", volume: 0.9 },
          ],
          cues: [
            { startSec: 0.3, endSec: 3.4, text: "SHERIFF ONLY... 2 DOWN IN 2s! 🎯", accentWord: "2 DOWN", accentColor: "#FFE600" },
            { startSec: 7.5, endSec: 10.6, text: "THROUGH THE SMOKE -> 3 / 5 🔥", accentWord: "3 / 5", accentColor: "#00F0FF" },
            { startSec: 15.2, endSec: 18.2, text: "4 / 5... POPS EMPRESS! 👑", accentWord: "EMPRESS", accentColor: "#C77DFF" },
            { startSec: 20.5, endSec: 24.6, text: "5K SHERIFF ACE!! 💀", accentWord: "5K SHERIFF", accentColor: "#FFE600", sub: "ALL 5 KILLS // RADICALZMAD" },
          ],
        }}
      />

      {/* 14. BEAT ACE SHORT 2: CORRODE ELDERFLAME VANDAL 5K ACE (17s = 1020 frames) */}
      <Composition
        id="BeatCorrodeDragonAceShort"
        component={BeatAceShort9x16}
        durationInFrames={1020}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "ace_clips/ace1_corrode_dragon.mp4",
          segments: [
            { startSec: 2.3, durationSec: 4.2 },
            { startSec: 11.6, durationSec: 12.8 },
          ],
          bgmFile: "music/Asfalto_Quente.mp3",
          bgmVolume: 0.24,
          bpm: 128,
          badge: "ELDERFLAME 5K ACE 🔥",
          subBadge: "CORRODE // EVERY KILL 1/5 -> 5/5",
          kills: [
            { sec: 2.0, label: "KILL 1/5 // CARRIER" },
            { sec: 6.2, label: "KILL 2/5 // STAIRS" },
            { sec: 9.4, label: "KILL 3/5 // ARCH" },
            { sec: 10.8, label: "KILL 4/5 // FLICK" },
            { sec: 12.1, label: "5/5 DRAGON ACE!!" },
          ],
          wonBannerSec: 12.8,
          wonTitle: "DRAGON ACE",
          wonSubtitle: "4 KILLS IN 6 SECONDS",
          zoomWindows: [
            { startSec: 11.8, endSec: 15.8, scale: 1.14 },
          ],
          sfxHits: [
            { sec: 12.1, file: "ew_sfx/vine_boom.wav", volume: 0.9 },
          ],
          cues: [
            { startSec: 0.2, endSec: 3.6, text: "SPIKE CARRIER DOWN (1 / 5) 🎯", accentWord: "1 / 5", accentColor: "#00F0FF" },
            { startSec: 5.0, endSec: 8.2, text: "STAIRS PICK -> 2 / 5 🔥", accentWord: "2 / 5", accentColor: "#FFE600" },
            { startSec: 8.6, endSec: 11.6, text: "3 / 5... 4 / 5 BACK TO BACK!! ⚡", accentWord: "4 / 5", accentColor: "#FF4655" },
            { startSec: 11.8, endSec: 16.6, text: "ELDERFLAME FINISHER ACE!! 🐉", accentWord: "ACE", accentColor: "#FFE600", sub: "5 / 5 CONFIRMED" },
          ],
        }}
      />

      {/* 15. BEAT ACE SHORT 3: SPLIT EMPRESS PHANTOM 5K ACE (25s = 1500 frames) */}
      <Composition
        id="BeatSplitPhantomAceShort"
        component={BeatAceShort9x16}
        durationInFrames={1500}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "ace_clips/ace5_split_phantom.mp4",
          segments: [
            { startSec: 1.0, durationSec: 4.2 },
            { startSec: 11.2, durationSec: 12.8 },
            { startSec: 26.0, durationSec: 8.0 },
          ],
          bgmFile: "music/Full_Throttle_Logic.mp3",
          bgmVolume: 0.24,
          bpm: 150,
          badge: "REYNA EMPRESS 5K ACE 👑",
          subBadge: "SPLIT // PHANTOM + DISMISS CHAIN",
          kills: [
            { sec: 2.0, label: "KILL 1/5 // MID" },
            { sec: 6.2, label: "KILL 2/5 // HEAVEN" },
            { sec: 9.5, label: "KILL 3/5 // RAMPS" },
            { sec: 14.4, label: "KILL 4/5 // EMPRESS" },
            { sec: 20.1, label: "5/5 SPLIT ACE!!" },
          ],
          wonBannerSec: 20.7,
          wonTitle: "EMPRESS ACE",
          wonSubtitle: "ALL 5 KILLS // SPLIT",
          zoomWindows: [
            { startSec: 19.8, endSec: 23.5, scale: 1.14 },
          ],
          sfxHits: [
            { sec: 20.1, file: "ew_sfx/vine_boom.wav", volume: 0.9 },
          ],
          cues: [
            { startSec: 0.3, endSec: 3.6, text: "FIRST PICK MID -> DISMISS (1 / 5)", accentWord: "1 / 5", accentColor: "#00F0FF" },
            { startSec: 5.0, endSec: 8.4, text: "B HEAVEN CARRIER DOWN (2 / 5) 🎯", accentWord: "2 / 5", accentColor: "#FFE600" },
            { startSec: 8.6, endSec: 12.5, text: "3 / 5 -> POPS EMPRESS! ⚡", accentWord: "EMPRESS", accentColor: "#C77DFF" },
            { startSec: 13.4, endSec: 16.5, text: "FOURTH DOWN... 1 LEFT! 💀", accentWord: "1 LEFT", accentColor: "#FF4655" },
            { startSec: 19.2, endSec: 24.4, text: "5K SPLIT ACE LOCKED!! 🏆", accentWord: "5K SPLIT", accentColor: "#FFE600" },
          ],
        }}
      />

      {/* 16. BEAT ACE SHORT 4: ASCENT NEON OVERDRIVE 5K ACE (22s = 1320 frames) */}
      <Composition
        id="BeatAscentNeonAceShort"
        component={BeatAceShort9x16}
        durationInFrames={1320}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "ace_clips/ace4_ascent_neon.mp4",
          segments: [
            { startSec: 1.2, durationSec: 3.8 },
            { startSec: 16.8, durationSec: 4.0 },
            { startSec: 27.8, durationSec: 6.5 },
            { startSec: 44.8, durationSec: 7.7 },
          ],
          bgmFile: "music/Asfalto_Queima.mp3",
          bgmVolume: 0.24,
          bpm: 128,
          badge: "NEON SPEED 5K ACE ⚡",
          subBadge: "ASCENT // FULL TEAM WIPE",
          kills: [
            { sec: 2.0, label: "KILL 1/5 // MID" },
            { sec: 5.8, label: "KILL 2/5 // LOGS" },
            { sec: 9.9, label: "KILL 3/5 // SLIDE" },
            { sec: 12.0, label: "KILL 4/5 // MARKET" },
            { sec: 17.3, label: "5/5 NEON ACE!!" },
          ],
          wonBannerSec: 18.0,
          wonTitle: "NEON ACE",
          wonSubtitle: "5 KILLS // ASCENT",
          zoomWindows: [
            { startSec: 17.0, endSec: 21.0, scale: 1.14 },
          ],
          sfxHits: [
            { sec: 17.3, file: "ew_sfx/vine_boom.wav", volume: 0.9 },
          ],
          cues: [
            { startSec: 0.2, endSec: 3.5, text: "TOP MID OPENER (1 / 5) 🎯", accentWord: "1 / 5", accentColor: "#00F0FF" },
            { startSec: 4.2, endSec: 7.5, text: "B LOGS PICK -> 2 / 5 🔥", accentWord: "2 / 5", accentColor: "#FFE600" },
            { startSec: 8.2, endSec: 13.8, text: "SLIDE DOUBLE -> 4 / 5!! ⚡", accentWord: "4 / 5", accentColor: "#FF4655" },
            { startSec: 16.5, endSec: 21.5, text: "5K ASCENT ACE!! 🏆", accentWord: "5K ASCENT", accentColor: "#FFE600", sub: "ZERO SKIPPED KILLS" },
          ],
        }}
      />

      {/* 17. BEAT-SYNCED 6-ACE 16:9 MONTAGE: EVERY KILL 1/5 -> 5/5 (129.6s = 7776 frames) */}
      <Composition
        id="BeatSixAces16x9"
        component={BeatAceCompilation16x9}
        durationInFrames={7776}
        fps={60}
        width={1920}
        height={1080}
        defaultProps={{
          bgmFile: "music/Velocity_Spike.mp3",
          bgmVolume: 0.22,
          bpm: 119,
          acts: [
            {
              id: "ace6",
              title: "ACT 1 // SPLIT SHERIFF 5K",
              mapLabel: "SPLIT",
              weaponLabel: "SHERIFF ONLY",
              clipFile: "ace_clips/ace6_split_sheriff.mp4",
              segments: [{ startSec: 1.5, durationSec: 25.0 }],
              killRelSecs: [1.4, 2.1, 8.9, 16.4, 21.6],
              wonTitle: "ACE 1 / 6",
              wonSubtitle: "SPLIT SHERIFF-ONLY 5K",
              cues: [
                { startSec: 0.4, endSec: 4.0, text: "ACE 1 // SHERIFF-ONLY SPLIT 5K 🎯", accentWord: "SHERIFF-ONLY", accentColor: "#FFE600" },
                { startSec: 8.0, endSec: 11.5, text: "THROUGH THE SMOKE (3 / 5) 🔥", accentWord: "3 / 5", accentColor: "#00F0FF" },
                { startSec: 15.5, endSec: 19.0, text: "EMPRESS ACTIVATED (4 / 5) 👑", accentWord: "4 / 5", accentColor: "#C77DFF" },
                { startSec: 21.0, endSec: 24.6, text: "SHERIFF 5K ACE!! 💀", accentWord: "5K ACE", accentColor: "#FFE600" },
              ],
            },
            {
              id: "ace1",
              title: "ACT 2 // CORRODE ELDERFLAME 5K",
              mapLabel: "CORRODE",
              weaponLabel: "ELDERFLAME VANDAL",
              clipFile: "ace_clips/ace1_corrode_dragon.mp4",
              segments: [
                { startSec: 2.3, durationSec: 4.2 },
                { startSec: 11.6, durationSec: 12.8 },
              ],
              killRelSecs: [2.0, 6.2, 9.4, 10.8, 12.1],
              wonTitle: "ACE 2 / 6",
              wonSubtitle: "CORRODE ELDERFLAME 5K",
              cues: [
                { startSec: 0.3, endSec: 3.8, text: "ACE 2 // CORRODE DRAGON VANDAL 🔥", accentWord: "DRAGON", accentColor: "#FF4655" },
                { startSec: 5.2, endSec: 8.5, text: "STAIRS PICK -> 2 / 5", accentWord: "2 / 5", accentColor: "#00F0FF" },
                { startSec: 9.0, endSec: 11.8, text: "3 / 5 -> 4 / 5 RAPID FIRE ⚡", accentWord: "4 / 5", accentColor: "#FFE600" },
                { startSec: 12.0, endSec: 16.6, text: "DRAGON FINISHER ACE!! 🐉", accentWord: "ACE", accentColor: "#FFE600" },
              ],
            },
            {
              id: "ace5",
              title: "ACT 3 // SPLIT EMPRESS PHANTOM 5K",
              mapLabel: "SPLIT",
              weaponLabel: "PHANTOM + EMPRESS",
              clipFile: "ace_clips/ace5_split_phantom.mp4",
              segments: [
                { startSec: 1.0, durationSec: 4.2 },
                { startSec: 11.2, durationSec: 12.8 },
                { startSec: 26.0, durationSec: 8.0 },
              ],
              killRelSecs: [2.0, 6.2, 9.5, 14.4, 20.1],
              wonTitle: "ACE 3 / 6",
              wonSubtitle: "SPLIT PHANTOM EMPRESS 5K",
              cues: [
                { startSec: 0.4, endSec: 3.8, text: "ACE 3 // SPLIT PHANTOM 5K 👑", accentWord: "PHANTOM", accentColor: "#00F0FF" },
                { startSec: 5.4, endSec: 11.5, text: "HEAVEN + RAMPS -> 3 / 5", accentWord: "3 / 5", accentColor: "#FFE600" },
                { startSec: 13.6, endSec: 17.5, text: "EMPRESS CHAIN (4 / 5) 💀", accentWord: "4 / 5", accentColor: "#C77DFF" },
                { startSec: 19.5, endSec: 24.5, text: "3 / 6 ACES LOCKED!! 🏆", accentWord: "3 / 6", accentColor: "#FFE600" },
              ],
            },
            {
              id: "ace4",
              title: "ACT 4 // ASCENT NEON 5K",
              mapLabel: "ASCENT",
              weaponLabel: "NEON OVERDRIVE",
              clipFile: "ace_clips/ace4_ascent_neon.mp4",
              segments: [
                { startSec: 1.2, durationSec: 3.8 },
                { startSec: 16.8, durationSec: 4.0 },
                { startSec: 27.8, durationSec: 6.5 },
                { startSec: 44.8, durationSec: 7.7 },
              ],
              killRelSecs: [2.0, 5.8, 9.9, 12.0, 17.3],
              wonTitle: "ACE 4 / 6",
              wonSubtitle: "ASCENT NEON 5K",
              cues: [
                { startSec: 0.3, endSec: 3.5, text: "ACE 4 // ASCENT NEON SPEED ⚡", accentWord: "NEON", accentColor: "#00F0FF" },
                { startSec: 4.5, endSec: 13.5, text: "LOGS -> SLIDE -> MARKET (4 / 5) 🔥", accentWord: "4 / 5", accentColor: "#FF4655" },
                { startSec: 16.6, endSec: 21.5, text: "4 / 6 ACES COMPLETED!! 🏆", accentWord: "4 / 6", accentColor: "#FFE600" },
              ],
            },
            {
              id: "ace3",
              title: "ACT 5 // LOTUS EMPRESS 5K",
              mapLabel: "LOTUS",
              weaponLabel: "VANDAL + EMPRESS",
              clipFile: "ace_clips/ace3_lotus_empress.mp4",
              segments: [
                { startSec: 1.0, durationSec: 8.8 },
                { startSec: 17.0, durationSec: 4.5 },
                { startSec: 30.5, durationSec: 7.0 },
              ],
              killRelSecs: [1.8, 4.2, 7.0, 10.6, 15.8],
              wonTitle: "ACE 5 / 6",
              wonSubtitle: "LOTUS EMPRESS 5K",
              cues: [
                { startSec: 0.4, endSec: 8.5, text: "ACE 5 // LOTUS 3 QUICK IN A MAIN 🎯", accentWord: "3 QUICK", accentColor: "#00F0FF" },
                { startSec: 9.2, endSec: 13.0, text: "4 / 5 -> EMPRESS POPPED! 👑", accentWord: "EMPRESS", accentColor: "#C77DFF" },
                { startSec: 15.2, endSec: 19.8, text: "5 / 6 ACES COMPLETED!! 🔥", accentWord: "5 / 6", accentColor: "#FFE600" },
              ],
            },
            {
              id: "ace2",
              title: "ACT 6 // ABYSS GHOST TO VANDAL 5K",
              mapLabel: "ABYSS",
              weaponLabel: "GHOST + VANDAL",
              clipFile: "ace_clips/ace2_abyss_empress.mp4",
              segments: [
                { startSec: 1.5, durationSec: 9.5 },
                { startSec: 23.8, durationSec: 5.0 },
                { startSec: 36.2, durationSec: 5.8 },
              ],
              killRelSecs: [1.3, 2.5, 6.4, 11.3, 15.8],
              wonTitle: "6 / 6 ACES",
              wonSubtitle: "ALL 30 KILLS // RADICALZMAD",
              cues: [
                { startSec: 0.4, endSec: 8.8, text: "FINALE // ABYSS GHOST -> VANDAL 3K 💀", accentWord: "3K", accentColor: "#00F0FF" },
                { startSec: 9.8, endSec: 14.0, text: "4 / 5... DEFUSE BAIT?! 👀", accentWord: "DEFUSE", accentColor: "#FF4655" },
                { startSec: 15.0, endSec: 19.8, text: "6 ACES // 30 KILLS COMPLETE 👑", accentWord: "30 KILLS", accentColor: "#FFE600", sub: "RADICALZMAD // SUBSCRIBE" },
              ],
            },
          ],
        }}
      />

      {/* 18. BEAT ACE SHORT 5: LOTUS REYNA EMPRESS 5K ACE (20.3s = 1218 frames) */}
      <Composition
        id="BeatLotusEmpressAceShort"
        component={BeatAceShort9x16}
        durationInFrames={1218}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "ace_clips/ace3_lotus_empress.mp4",
          segments: [
            { startSec: 1.0, durationSec: 8.8 },
            { startSec: 17.0, durationSec: 4.5 },
            { startSec: 30.5, durationSec: 7.0 },
          ],
          bgmFile: "music/Asfalto_Quente.mp3",
          bgmVolume: 0.24,
          bpm: 128,
          badge: "LOTUS EMPRESS 5K ACE 👑",
          subBadge: "A MAIN TO B SITE // ALL 5 KILLS",
          kills: [
            { sec: 1.8, label: "KILL 1/5 // RUBBLE" },
            { sec: 4.2, label: "KILL 2/5 // DISMISS" },
            { sec: 7.0, label: "KILL 3/5 // CARRIER" },
            { sec: 10.6, label: "KILL 4/5 // EMPRESS" },
            { sec: 15.8, label: "5/5 LOTUS ACE!!" },
          ],
          wonBannerSec: 16.5,
          wonTitle: "LOTUS ACE",
          wonSubtitle: "5 KILLS // REYNA EMPRESS",
          zoomWindows: [
            { startSec: 15.5, endSec: 19.5, scale: 1.14 },
          ],
          sfxHits: [
            { sec: 15.8, file: "ew_sfx/vine_boom.wav", volume: 0.9 },
          ],
          cues: [
            { startSec: 0.2, endSec: 4.0, text: "2 QUICK IN A RUBBLE (2 / 5) 🎯", accentWord: "2 / 5", accentColor: "#00F0FF" },
            { startSec: 4.8, endSec: 8.8, text: "CARRIER DELETED -> 3 / 5 🔥", accentWord: "3 / 5", accentColor: "#FFE600" },
            { startSec: 9.4, endSec: 13.0, text: "4 / 5 -> EMPRESS POPPED! 👑", accentWord: "EMPRESS", accentColor: "#C77DFF" },
            { startSec: 15.0, endSec: 20.0, text: "5K LOTUS ACE LOCKED!! 🏆", accentWord: "5K LOTUS", accentColor: "#FFE600", sub: "ALL 5 KILLS // RADICALZMAD" },
          ],
        }}
      />

      {/* 19. BEAT ACE SHORT 6: ABYSS GHOST TO VANDAL 5K ACE (20.3s = 1218 frames) */}
      <Composition
        id="BeatAbyssEmpressAceShort"
        component={BeatAceShort9x16}
        durationInFrames={1218}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "ace_clips/ace2_abyss_empress.mp4",
          segments: [
            { startSec: 1.5, durationSec: 9.5 },
            { startSec: 23.8, durationSec: 5.0 },
            { startSec: 36.2, durationSec: 5.8 },
          ],
          bgmFile: "music/Full_Throttle_Logic.mp3",
          bgmVolume: 0.24,
          bpm: 150,
          badge: "GHOST -> VANDAL 5K ACE 💀",
          subBadge: "ABYSS // ZERO SKIPPED KILLS",
          kills: [
            { sec: 1.3, label: "KILL 1/5 // GHOST" },
            { sec: 2.5, label: "KILL 2/5 // GHOST" },
            { sec: 6.4, label: "KILL 3/5 // VANDAL" },
            { sec: 11.3, label: "KILL 4/5 // EMPRESS" },
            { sec: 15.8, label: "5/5 ABYSS ACE!!" },
          ],
          wonBannerSec: 16.5,
          wonTitle: "ABYSS ACE",
          wonSubtitle: "GHOST + VANDAL 5K",
          zoomWindows: [
            { startSec: 15.5, endSec: 19.5, scale: 1.14 },
          ],
          sfxHits: [
            { sec: 15.8, file: "ew_sfx/vine_boom.wav", volume: 0.9 },
          ],
          cues: [
            { startSec: 0.2, endSec: 3.8, text: "GHOST DOUBLE -> 2 / 5 🎯", accentWord: "2 / 5", accentColor: "#00F0FF" },
            { startSec: 5.2, endSec: 9.0, text: "UPGRADED TO VANDAL (3 / 5) 🔥", accentWord: "3 / 5", accentColor: "#FFE600" },
            { startSec: 9.8, endSec: 13.8, text: "4 / 5 -> DEFUSE BAIT! 👀", accentWord: "DEFUSE", accentColor: "#FF4655" },
            { startSec: 15.0, endSec: 20.0, text: "5K ABYSS ACE!! 👑", accentWord: "5K ABYSS", accentColor: "#FFE600", sub: "ALL 5 KILLS // RADICALZMAD" },
          ],
        }}
      />

      {/* 20. BEAT ACE SHORT 7: BIND VIPER'S PIT 5K ACE (24.0s = 1440 frames) */}
      <Composition
        id="BeatBindViperPitAceShort"
        component={BeatAceShort9x16}
        durationInFrames={1440}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "ace_clips/ace7_bind_viper_pit.mp4",
          segments: [
            { startSec: 2.0, durationSec: 8.2 },
            { startSec: 13.0, durationSec: 15.8 },
          ],
          bgmFile: "music/Asfalto_Queima.mp3",
          bgmVolume: 0.24,
          bpm: 128,
          badge: "VIPER'S PIT 5K ACE ☠️",
          subBadge: "BIND A SITE // EVERY KILL 1/5 -> 5/5",
          kills: [
            { sec: 2.2, label: "KILL 1/5 // PIT ENTRY" },
            { sec: 6.6, label: "KILL 2/5 // SMOKE" },
            { sec: 10.2, label: "KILL 3/5 // SITE" },
            { sec: 16.9, label: "KILL 4/5 // CARRIER" },
            { sec: 20.5, label: "5/5 VIPER PIT ACE!!" },
          ],
          wonBannerSec: 21.2,
          wonTitle: "BIND ACE",
          wonSubtitle: "5 KILLS INSIDE VIPER PIT",
          zoomWindows: [
            { startSec: 20.2, endSec: 23.6, scale: 1.14 },
          ],
          sfxHits: [
            { sec: 20.5, file: "ew_sfx/vine_boom.wav", volume: 0.9 },
          ],
          cues: [
            { startSec: 0.2, endSec: 4.5, text: "WALKED INTO VIPER'S PIT... (1 / 5)", accentWord: "1 / 5", accentColor: "#00F0FF" },
            { startSec: 5.2, endSec: 9.0, text: "SECOND THROUGH THE SMOKE (2 / 5) 🔥", accentWord: "2 / 5", accentColor: "#FFE600" },
            { startSec: 9.4, endSec: 14.0, text: "3 / 5 ON SITE -> PUSHING!! ⚡", accentWord: "3 / 5", accentColor: "#FF4655" },
            { startSec: 15.8, endSec: 19.2, text: "SPIKE CARRIER DOWN (4 / 5) 💀", accentWord: "4 / 5", accentColor: "#FFE600" },
            { startSec: 19.8, endSec: 23.8, text: "5K BIND ACE IN VIPER PIT!! 🏆", accentWord: "5K BIND", accentColor: "#FFE600" },
          ],
        }}
      />

      {/* 21. BEAT CLUTCH SHORT 8: BIND REYNA EMPRESS 1v4 CLUTCH (25.0s = 1500 frames) */}
      <Composition
        id="BeatBindEmpressClutchShort"
        component={BeatAceShort9x16}
        durationInFrames={1500}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "nov_clips/bind_empress_clutch.mp4",
          segments: [
            { startSec: 0.0, durationSec: 10.5 },
            { startSec: 19.0, durationSec: 6.5 },
            { startSec: 34.5, durationSec: 8.0 },
          ],
          bgmFile: "music/Full_Throttle_Logic.mp3",
          bgmVolume: 0.22,
          bpm: 150,
          badge: "REYNA EMPRESS 1v4 CLUTCH 👑",
          subBadge: "BIND // EVERY KILL + DEFUSE",
          kills: [
            { sec: 3.0, label: "KILL 1/4 // EMPRESS" },
            { sec: 8.4, label: "KILL 2/4 // A SITE" },
            { sec: 13.7, label: "KILL 3/4 // SHOWERS" },
            { sec: 19.7, label: "4/4 CLUTCH!!" },
          ],
          wonBannerSec: 20.5,
          wonTitle: "1v4 CLUTCH",
          wonSubtitle: "EMPRESS DEFUSE LOCKED",
          zoomWindows: [
            { startSec: 19.4, endSec: 23.5, scale: 1.14 },
          ],
          sfxHits: [
            { sec: 19.7, file: "ew_sfx/vine_boom.wav", volume: 0.9 },
          ],
          cues: [
            { startSec: 0.2, endSec: 4.5, text: "EMPRESS POPPED -> 1 DOWN 👑", accentWord: "EMPRESS", accentColor: "#C77DFF" },
            { startSec: 6.5, endSec: 10.2, text: "2 / 4 ON SITE 🎯", accentWord: "2 / 4", accentColor: "#00F0FF" },
            { startSec: 12.0, endSec: 16.5, text: "3 / 4 -> ONE LEFT!! 🔥", accentWord: "3 / 4", accentColor: "#FFE600" },
            { startSec: 18.8, endSec: 24.5, text: "1v4 EMPRESS CLUTCH!! 🏆", accentWord: "1v4", accentColor: "#FFE600", sub: "RADICALZMAD // BIND" },
          ],
        }}
      />

      {/* 22. BATCH 2 16:9 COMPILATION: 3 ACES + 2 CLUTCHES (111.6s = 6696 frames) */}
      <Composition
        id="BeatBatch2AcesAndClutches16x9"
        component={BeatAceCompilation16x9}
        durationInFrames={6696}
        fps={60}
        width={1920}
        height={1080}
        defaultProps={{
          bgmFile: "music/Asfalto_Queima.mp3",
          bgmVolume: 0.21,
          bpm: 128,
          acts: [
            {
              id: "lotus_ace",
              title: "ACT 1 // LOTUS EMPRESS 5K",
              mapLabel: "LOTUS",
              weaponLabel: "VANDAL + EMPRESS",
              clipFile: "ace_clips/ace3_lotus_empress.mp4",
              segments: [
                { startSec: 1.0, durationSec: 8.8 },
                { startSec: 17.0, durationSec: 4.5 },
                { startSec: 30.5, durationSec: 7.0 },
              ],
              killRelSecs: [1.8, 4.2, 7.0, 10.6, 15.8],
              wonTitle: "ACE 1 / 3",
              wonSubtitle: "LOTUS EMPRESS 5K",
              cues: [
                { startSec: 0.3, endSec: 4.0, text: "ACT 1 // LOTUS EMPRESS 5K ACE 👑", accentWord: "LOTUS", accentColor: "#C77DFF" },
                { startSec: 5.0, endSec: 12.5, text: "3 QUICK IN A MAIN -> 4 / 5 🎯", accentWord: "4 / 5", accentColor: "#00F0FF" },
                { startSec: 15.0, endSec: 19.8, text: "5K LOTUS ACE LOCKED!! 🔥", accentWord: "5K LOTUS", accentColor: "#FFE600" },
              ],
            },
            {
              id: "abyss_ace",
              title: "ACT 2 // ABYSS GHOST TO VANDAL 5K",
              mapLabel: "ABYSS",
              weaponLabel: "GHOST + VANDAL",
              clipFile: "ace_clips/ace2_abyss_empress.mp4",
              segments: [
                { startSec: 1.5, durationSec: 9.5 },
                { startSec: 23.8, durationSec: 5.0 },
                { startSec: 36.2, durationSec: 5.8 },
              ],
              killRelSecs: [1.3, 2.5, 6.4, 11.3, 15.8],
              wonTitle: "ACE 2 / 3",
              wonSubtitle: "ABYSS GHOST + VANDAL 5K",
              cues: [
                { startSec: 0.3, endSec: 4.0, text: "ACT 2 // ABYSS GHOST DOUBLE 🎯", accentWord: "GHOST", accentColor: "#00F0FF" },
                { startSec: 5.5, endSec: 13.0, text: "VANDAL SWAP -> 4 / 5 👀", accentWord: "4 / 5", accentColor: "#FFE600" },
                { startSec: 15.0, endSec: 19.8, text: "5K ABYSS ACE!! 💀", accentWord: "5K ABYSS", accentColor: "#FFE600" },
              ],
            },
            {
              id: "bind_viper_ace",
              title: "ACT 3 // BIND VIPER PIT 5K",
              mapLabel: "BIND",
              weaponLabel: "VANDAL IN VIPER PIT",
              clipFile: "ace_clips/ace7_bind_viper_pit.mp4",
              segments: [
                { startSec: 2.0, durationSec: 8.2 },
                { startSec: 13.0, durationSec: 15.8 },
              ],
              killRelSecs: [2.2, 6.6, 10.2, 16.9, 20.5],
              wonTitle: "ACE 3 / 3",
              wonSubtitle: "BIND VIPER PIT 5K",
              cues: [
                { startSec: 0.3, endSec: 7.0, text: "ACT 3 // INSIDE VIPER'S PIT ☠️", accentWord: "VIPER'S PIT", accentColor: "#00F0FF" },
                { startSec: 9.5, endSec: 18.0, text: "3 / 5... 4 / 5 THROUGH SMOKE!! 🔥", accentWord: "4 / 5", accentColor: "#FF4655" },
                { startSec: 19.8, endSec: 23.6, text: "5K BIND VIPER PIT ACE!! 🏆", accentWord: "5K BIND", accentColor: "#FFE600" },
              ],
            },
            {
              id: "bind_clutch",
              title: "BONUS 1 // BIND EMPRESS 1v4",
              mapLabel: "BIND",
              weaponLabel: "EMPRESS 1v4 CLUTCH",
              clipFile: "nov_clips/bind_empress_clutch.mp4",
              segments: [
                { startSec: 0.0, durationSec: 10.5 },
                { startSec: 19.0, durationSec: 6.5 },
                { startSec: 34.5, durationSec: 8.0 },
              ],
              killRelSecs: [3.0, 8.4, 13.7, 19.7],
              wonTitle: "1v4 CLUTCH",
              wonSubtitle: "BIND EMPRESS DEFUSE",
              cues: [
                { startSec: 0.3, endSec: 9.0, text: "BONUS // BIND 1v4 EMPRESS CLUTCH 👑", accentWord: "1v4", accentColor: "#C77DFF" },
                { startSec: 18.5, endSec: 24.5, text: "4/4 CLUTCH DEFUSE!! ⚡", accentWord: "CLUTCH", accentColor: "#FFE600" },
              ],
            },
            {
              id: "corrode_22hp",
              title: "BONUS 2 // 22 HP GHOST 4K",
              mapLabel: "CORRODE",
              weaponLabel: "22 HP GHOST 4K",
              clipFile: "nov_clips/ghost_22hp_4k.mp4",
              segments: [
                { startSec: 0.0, durationSec: 12.5 },
                { startSec: 20.0, durationSec: 9.5 },
              ],
              killRelSecs: [1.4, 8.6, 14.6, 17.3],
              wonTitle: "22 HP 4K",
              wonSubtitle: "I SHOT GOOD // RADICALZMAD",
              cues: [
                { startSec: 0.4, endSec: 9.5, text: "FINALE // 22 HP GHOST 4K 😱", accentWord: "22 HP", accentColor: "#FF4655" },
                { startSec: 14.0, endSec: 21.5, text: "\"I SHOT GOOD.\" (4/4 LOCKED) 🏆", accentWord: "SHOT GOOD", accentColor: "#FFE600", sub: "RADICALZMAD // SUBSCRIBE" },
              ],
            },
          ],
        }}
      />

      {/* 23. BEAT ACE SHORT 9: DEC 18 SUNSET CLOVE PHANTOM 5K ACE (20.5s = 1230 frames) */}
      <Composition
        id="BeatDec18SunsetCloveAceShort"
        component={BeatAceShort9x16}
        durationInFrames={1230}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "ace_clips/ace8_dec18_sunset_clove.mp4",
          segments: [
            { startSec: 3.5, durationSec: 4.3 },
            { startSec: 13.8, durationSec: 5.7 },
            { startSec: 27.0, durationSec: 3.5 },
            { startSec: 35.5, durationSec: 7.0 },
          ],
          bgmFile: "music/Full_Throttle_Logic.mp3",
          bgmVolume: 0.24,
          bpm: 150,
          badge: "CLOVE SMOKE 5K ACE 🔥",
          subBadge: "SUNSET // EVERY KILL 1/5 -> 5/5",
          kills: [
            { sec: 2.0, label: "KILL 1/5 // SMOKE" },
            { sec: 6.0, label: "KILL 2/5 // MARKET" },
            { sec: 8.3, label: "KILL 3/5 // B MAIN" },
            { sec: 11.5, label: "KILL 4/5 // MID" },
            { sec: 15.5, label: "5/5 SUNSET ACE!!" },
          ],
          wonBannerSec: 16.4,
          wonTitle: "SUNSET ACE",
          wonSubtitle: "CLOVE PHANTOM 5K",
          zoomWindows: [
            { startSec: 15.2, endSec: 19.5, scale: 1.14 },
          ],
          sfxHits: [
            { sec: 15.5, file: "ew_sfx/vine_boom.wav", volume: 0.9 },
          ],
          cues: [
            { startSec: 0.2, endSec: 3.8, text: "SPRAYED THROUGH THE SMOKE (1 / 5) 🎯", accentWord: "1 / 5", accentColor: "#00F0FF" },
            { startSec: 4.6, endSec: 9.6, text: "DOUBLE IN MARKET -> 3 / 5 🔥", accentWord: "3 / 5", accentColor: "#FFE600" },
            { startSec: 10.2, endSec: 13.2, text: "MID PICK (4 / 5) -> 1 LEFT 💀", accentWord: "4 / 5", accentColor: "#FF4655" },
            { startSec: 14.5, endSec: 20.0, text: "5K SUNSET CLOVE ACE!! 🏆", accentWord: "5K SUNSET", accentColor: "#FFE600" },
          ],
        }}
      />

      {/* 24. BEAT ACE SHORT 10: DEC 15 LOTUS CLOVE VANDAL 5K ACE (22.5s = 1350 frames) */}
      <Composition
        id="BeatDec15LotusCloveAceShort"
        component={BeatAceShort9x16}
        durationInFrames={1350}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "ace_clips/ace9_dec15_lotus_clove.mp4",
          segments: [
            { startSec: 2.0, durationSec: 9.0 },
            { startSec: 13.5, durationSec: 4.0 },
            { startSec: 23.5, durationSec: 3.5 },
            { startSec: 32.5, durationSec: 6.0 },
          ],
          bgmFile: "music/Asfalto_Quente.mp3",
          bgmVolume: 0.24,
          bpm: 128,
          badge: "LOTUS CLOVE 5K ACE 👑",
          subBadge: "DEC 15 // ALL 5 KILLS SHOWN",
          kills: [
            { sec: 1.3, label: "KILL 1/5 // B MAIN" },
            { sec: 7.2, label: "KILL 2/5 // PILLARS" },
            { sec: 10.8, label: "KILL 3/5 // MEDDLE" },
            { sec: 14.5, label: "KILL 4/5 // A SITE" },
            { sec: 17.5, label: "5/5 LOTUS ACE!!" },
          ],
          wonBannerSec: 18.2,
          wonTitle: "LOTUS ACE",
          wonSubtitle: "ALL 5 KILLS // CLOVE",
          zoomWindows: [
            { startSec: 17.2, endSec: 21.5, scale: 1.14 },
          ],
          sfxHits: [
            { sec: 17.5, file: "ew_sfx/vine_boom.wav", volume: 0.9 },
          ],
          cues: [
            { startSec: 0.2, endSec: 3.8, text: "CLEAN OPENER B MAIN (1 / 5) 🎯", accentWord: "1 / 5", accentColor: "#00F0FF" },
            { startSec: 5.5, endSec: 9.0, text: "SECOND DOWN -> 2 / 5 🔥", accentWord: "2 / 5", accentColor: "#FFE600" },
            { startSec: 9.4, endSec: 12.8, text: "MEDDLE + SWING (3 / 5) ⚡", accentWord: "3 / 5", accentColor: "#C77DFF" },
            { startSec: 13.4, endSec: 16.4, text: "FOURTH ON SITE -> 4 / 5 💀", accentWord: "4 / 5", accentColor: "#FF4655" },
            { startSec: 17.0, endSec: 22.0, text: "5K LOTUS ACE LOCKED!! 🏆", accentWord: "5K LOTUS", accentColor: "#FFE600" },
          ],
        }}
      />

      {/* 25. BEAT CLUTCH SHORT 11: CORRODE 22 HP GHOST 4K (22.0s = 1320 frames) */}
      <Composition
        id="BeatCorrode22HpGhost4kShort"
        component={BeatAceShort9x16}
        durationInFrames={1320}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "nov_clips/ghost_22hp_4k.mp4",
          segments: [
            { startSec: 0.0, durationSec: 12.5 },
            { startSec: 20.0, durationSec: 9.5 },
          ],
          bgmFile: "music/Asfalto_Queima.mp3",
          bgmVolume: 0.21,
          bpm: 128,
          badge: "22 HP GHOST 4K CLUTCH 😱",
          subBadge: "CORRODE // \"I SHOT GOOD.\"",
          kills: [
            { sec: 1.4, label: "KILL 1/4 // GHOST" },
            { sec: 8.6, label: "KILL 2/4 // 22 HP!" },
            { sec: 14.6, label: "KILL 3/4 // ONE MORE" },
            { sec: 17.3, label: "4/4 I SHOT GOOD!!" },
          ],
          wonBannerSec: 18.2,
          wonTitle: "22 HP 4K",
          wonSubtitle: "I SHOT GOOD // CORRODE",
          zoomWindows: [
            { startSec: 9.2, endSec: 12.2, scale: 1.12 },
            { startSec: 17.0, endSec: 21.2, scale: 1.14 },
          ],
          sfxHits: [
            { sec: 17.3, file: "ew_sfx/vine_boom.wav", volume: 0.9 },
          ],
          cues: [
            { startSec: 0.3, endSec: 4.0, text: "GHOST OPENER (1 / 4) 🎯", accentWord: "1 / 4", accentColor: "#00F0FF" },
            { startSec: 8.0, endSec: 12.2, text: "SURVIVED ON 22 HP -> \"HELP ME!!\" 😱", accentWord: "22 HP", accentColor: "#FF4655" },
            { startSec: 13.0, endSec: 16.5, text: "\"ONE MORE... ONE MORE!\" (3 / 4) 🔥", accentWord: "3 / 4", accentColor: "#FFE600" },
            { startSec: 17.0, endSec: 21.5, text: "\"I SHOT GOOD.\" -> 4K LOCKED 🏆", accentWord: "SHOT GOOD", accentColor: "#FFE600" },
          ],
        }}
      />

      {/* 26. BEAT ACE SHORT 12: DEC 08 PEARL CLOVE 5K ACE (19.5s = 1170 frames) */}
      <Composition
        id="BeatDec08PearlCloveAceShort"
        component={BeatAceShort9x16}
        durationInFrames={1170}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "ace_clips/ace10_dec08_pearl_4k.mp4",
          segments: [
            { startSec: 2.5, durationSec: 8.0 },
            { startSec: 19.5, durationSec: 3.5 },
            { startSec: 28.5, durationSec: 3.5 },
            { startSec: 34.5, durationSec: 4.5 },
          ],
          bgmFile: "music/Full_Throttle_Logic.mp3",
          bgmVolume: 0.24,
          bpm: 150,
          badge: "PEARL CLOVE 5K ACE 🎯",
          subBadge: "DEC 8 // EVERY KILL 1/5 -> 5/5",
          kills: [
            { sec: 1.9, label: "KILL 1/5 // VANDAL" },
            { sec: 6.1, label: "KILL 2/5 // SWAP" },
            { sec: 9.8, label: "KILL 3/5 // LONG" },
            { sec: 13.2, label: "KILL 4/5 // LINK" },
            { sec: 17.7, label: "5/5 PEARL ACE!!" },
          ],
          wonBannerSec: 18.0,
          wonTitle: "PEARL ACE",
          wonSubtitle: "ALL 5 KILLS // CLOVE",
          zoomWindows: [
            { startSec: 17.0, endSec: 19.4, scale: 1.14 },
          ],
          sfxHits: [
            { sec: 17.7, file: "ew_sfx/vine_boom.wav", volume: 0.9 },
          ],
          cues: [
            { startSec: 0.2, endSec: 3.6, text: "OPENING PICK + SWAP (1 / 5) 🎯", accentWord: "1 / 5", accentColor: "#00F0FF" },
            { startSec: 4.5, endSec: 7.8, text: "CLEAN 2 / 5 🔥", accentWord: "2 / 5", accentColor: "#FFE600" },
            { startSec: 8.2, endSec: 11.4, text: "LONG RANGE -> 3 / 5 ⚡", accentWord: "3 / 5", accentColor: "#C77DFF" },
            { startSec: 11.8, endSec: 14.8, text: "FOURTH DOWN -> 1 LEFT 💀", accentWord: "1 LEFT", accentColor: "#FF4655" },
            { startSec: 15.6, endSec: 19.3, text: "5K PEARL ACE!! 🏆", accentWord: "5K PEARL", accentColor: "#FFE600" },
          ],
        }}
      />

      {/* 27. BEAT ACE SHORT 13: DEC 08 9-SECOND FAST 5K ACE (14.0s = 840 frames) */}
      <Composition
        id="BeatDec08NineSecondAceShort"
        component={BeatAceShort9x16}
        durationInFrames={840}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "ace_clips/ace11_dec08_fast_5k.mp4",
          segments: [{ startSec: 4.5, durationSec: 14.0 }],
          bgmFile: "music/Full_Throttle_Logic.mp3",
          bgmVolume: 0.25,
          bpm: 150,
          badge: "9-SECOND 5K ACE ⚡",
          subBadge: "PHANTOM 4K + CLASSIC FINISH",
          kills: [
            { sec: 2.4, label: "KILL 1/5" },
            { sec: 3.5, label: "KILL 2/5 // CARRIER" },
            { sec: 5.2, label: "KILL 3/5" },
            { sec: 7.9, label: "KILL 4/5 // EMPTY" },
            { sec: 10.4, label: "5/5 CLASSIC ACE!!" },
          ],
          wonBannerSec: 11.1,
          wonTitle: "9 SEC ACE",
          wonSubtitle: "0 AMMO -> CLASSIC FINISH",
          zoomWindows: [
            { startSec: 10.1, endSec: 13.6, scale: 1.15 },
          ],
          sfxHits: [
            { sec: 10.4, file: "ew_sfx/vine_boom.wav", volume: 0.9 },
          ],
          cues: [
            { startSec: 0.2, endSec: 4.4, text: "PUSHED A MAIN -> 2 DOWN IN 3s! 🔥", accentWord: "2 DOWN", accentColor: "#00F0FF" },
            { startSec: 4.8, endSec: 8.8, text: "3 / 5 -> 4 / 5... OUT OF AMMO!! 😱", accentWord: "OUT OF AMMO", accentColor: "#FF4655" },
            { startSec: 9.2, endSec: 13.6, text: "SWAPPED TO CLASSIC -> 5K ACE!! 🏆", accentWord: "CLASSIC", accentColor: "#FFE600" },
          ],
        }}
      />

      {/* 28. BATCH 3 16:9 COMPILATION: 4 DECEMBER ACES + 22HP 4K (98.5s = 5910 frames) */}
      <Composition
        id="BeatDecFourAces16x9"
        component={BeatAceCompilation16x9}
        durationInFrames={5910}
        fps={60}
        width={1920}
        height={1080}
        defaultProps={{
          bgmFile: "music/Velocity_Spike.mp3",
          bgmVolume: 0.22,
          bpm: 119,
          acts: [
            {
              id: "dec08_9s",
              title: "ACT 1 // 9-SECOND 5K ACE",
              mapLabel: "SPLIT",
              weaponLabel: "PHANTOM + CLASSIC",
              clipFile: "ace_clips/ace11_dec08_fast_5k.mp4",
              segments: [{ startSec: 4.5, durationSec: 14.0 }],
              killRelSecs: [2.4, 3.5, 5.2, 7.9, 10.4],
              wonTitle: "ACE 1 / 4",
              wonSubtitle: "9-SECOND 5K ACE",
              cues: [
                { startSec: 0.3, endSec: 4.4, text: "ACE 1 // 9-SECOND SPLIT 5K ⚡", accentWord: "9-SECOND", accentColor: "#FFE600" },
                { startSec: 5.0, endSec: 8.8, text: "PHANTOM 4K -> ZERO AMMO! 😱", accentWord: "ZERO AMMO", accentColor: "#FF4655" },
                { startSec: 9.3, endSec: 13.6, text: "CLASSIC SWAP 5K ACE!! 🏆", accentWord: "CLASSIC", accentColor: "#FFE600" },
              ],
            },
            {
              id: "dec18_sunset",
              title: "ACT 2 // DEC 18 SUNSET CLOVE 5K",
              mapLabel: "SUNSET",
              weaponLabel: "PHANTOM + CLOVE",
              clipFile: "ace_clips/ace8_dec18_sunset_clove.mp4",
              segments: [
                { startSec: 3.5, durationSec: 4.3 },
                { startSec: 13.8, durationSec: 5.7 },
                { startSec: 27.0, durationSec: 3.5 },
                { startSec: 35.5, durationSec: 7.0 },
              ],
              killRelSecs: [2.0, 6.0, 8.3, 11.5, 15.5],
              wonTitle: "ACE 2 / 4",
              wonSubtitle: "DEC 18 SUNSET 5K",
              cues: [
                { startSec: 0.3, endSec: 4.0, text: "ACE 2 // SMOKE SPRAY OPENER (1 / 5)", accentWord: "1 / 5", accentColor: "#00F0FF" },
                { startSec: 5.0, endSec: 12.8, text: "MARKET + MID -> 4 / 5 🔥", accentWord: "4 / 5", accentColor: "#FF4655" },
                { startSec: 14.8, endSec: 20.0, text: "SUNSET CLOVE 5K ACE!! 👑", accentWord: "5K ACE", accentColor: "#FFE600" },
              ],
            },
            {
              id: "dec15_lotus",
              title: "ACT 3 // DEC 15 LOTUS CLOVE 5K",
              mapLabel: "LOTUS",
              weaponLabel: "VANDAL + CLOVE",
              clipFile: "ace_clips/ace9_dec15_lotus_clove.mp4",
              segments: [
                { startSec: 2.0, durationSec: 9.0 },
                { startSec: 13.5, durationSec: 4.0 },
                { startSec: 23.5, durationSec: 3.5 },
                { startSec: 32.5, durationSec: 6.0 },
              ],
              killRelSecs: [1.3, 7.2, 10.8, 14.5, 17.5],
              wonTitle: "ACE 3 / 4",
              wonSubtitle: "DEC 15 LOTUS 5K",
              cues: [
                { startSec: 0.3, endSec: 8.5, text: "ACE 3 // B MAIN TO PILLARS (2 / 5) 🎯", accentWord: "2 / 5", accentColor: "#00F0FF" },
                { startSec: 9.5, endSec: 15.8, text: "MEDDLE + SITE -> 4 / 5 💀", accentWord: "4 / 5", accentColor: "#FFE600" },
                { startSec: 16.8, endSec: 22.0, text: "3 / 4 DECEMBER ACES LOCKED!! 🔥", accentWord: "3 / 4", accentColor: "#FFE600" },
              ],
            },
            {
              id: "dec08_pearl",
              title: "ACT 4 // DEC 08 PEARL CLOVE 5K",
              mapLabel: "PEARL",
              weaponLabel: "VANDAL 5K",
              clipFile: "ace_clips/ace10_dec08_pearl_4k.mp4",
              segments: [
                { startSec: 2.5, durationSec: 8.0 },
                { startSec: 19.5, durationSec: 3.5 },
                { startSec: 28.5, durationSec: 3.5 },
                { startSec: 34.5, durationSec: 4.5 },
              ],
              killRelSecs: [1.9, 6.1, 9.8, 13.2, 17.7],
              wonTitle: "ACE 4 / 4",
              wonSubtitle: "DEC 08 PEARL 5K",
              cues: [
                { startSec: 0.3, endSec: 7.5, text: "ACE 4 // PEARL OPENER + SWAP (2 / 5)", accentWord: "2 / 5", accentColor: "#00F0FF" },
                { startSec: 8.5, endSec: 14.5, text: "LONG -> LINK -> 4 / 5 ⚡", accentWord: "4 / 5", accentColor: "#C77DFF" },
                { startSec: 15.5, endSec: 19.2, text: "4 / 4 DECEMBER ACES COMPLETE!! 🏆", accentWord: "4 / 4", accentColor: "#FFE600" },
              ],
            },
            {
              id: "bonus_22hp",
              title: "BONUS // 22 HP GHOST 4K",
              mapLabel: "CORRODE",
              weaponLabel: "22 HP GHOST 4K",
              clipFile: "nov_clips/ghost_22hp_4k.mp4",
              segments: [
                { startSec: 0.0, durationSec: 12.5 },
                { startSec: 20.0, durationSec: 9.5 },
              ],
              killRelSecs: [1.4, 8.6, 14.6, 17.3],
              wonTitle: "22 HP 4K",
              wonSubtitle: "I SHOT GOOD // RADICALZMAD",
              cues: [
                { startSec: 0.4, endSec: 9.5, text: "BONUS // 22 HP GHOST CLUTCH 😱", accentWord: "22 HP", accentColor: "#FF4655" },
                { startSec: 14.0, endSec: 21.5, text: "\"I SHOT GOOD.\" 🏆", accentWord: "SHOT GOOD", accentColor: "#FFE600", sub: "RADICALZMAD // SUBSCRIBE" },
              ],
            },
          ],
        }}
      />

      {/* 29. BATCH 4 (MINIMAL HUD): APR 24 2026 REYNA 5K ACE (32.5s = 1950 frames) */}
      <Composition
        id="Beat26Apr24AceShort"
        component={BeatAceShort9x16}
        durationInFrames={1950}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "y_clips/c26_apr24_ace.mp4",
          segments: [
            { startSec: 1.5, durationSec: 4.0 },
            { startSec: 24.5, durationSec: 12.0 },
            { startSec: 49.5, durationSec: 16.5 },
          ],
          bgmFile: "music/Velocity_Spike.mp3",
          bgmVolume: 0.23,
          bpm: 119,
          minimalHud: true,
          dateLabel: "APR 24, 2026",
          badge: "5K ACE",
          kills: [
            { sec: 1.8 },
            { sec: 6.1 },
            { sec: 13.0 },
            { sec: 17.9 },
            { sec: 28.5 },
          ],
          zoomWindows: [{ startSec: 27.5, endSec: 31.8, scale: 1.12 }],
          sfxHits: [{ sec: 28.5, file: "ew_sfx/vine_boom.wav", volume: 0.88 }],
          cues: [],
        }}
      />

      {/* 30. BATCH 4 (MINIMAL HUD): MAY 08 2026 5K ACE (SPIKE LOST) (28.0s = 1680 frames) */}
      <Composition
        id="Beat26May08AceShort"
        component={BeatAceShort9x16}
        durationInFrames={1680}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "y_clips/c26_may08_ace.mp4",
          segments: [{ startSec: 0.5, durationSec: 28.0 }],
          bgmFile: "music/Full_Throttle_Logic.mp3",
          bgmVolume: 0.24,
          bpm: 150,
          minimalHud: true,
          dateLabel: "MAY 08, 2026",
          badge: "5K ACE",
          kills: [
            { sec: 1.7 },
            { sec: 5.8 },
            { sec: 18.4 },
            { sec: 22.5 },
            { sec: 24.0 },
          ],
          zoomWindows: [{ startSec: 23.0, endSec: 27.5, scale: 1.12 }],
          sfxHits: [{ sec: 24.0, file: "ew_sfx/vine_boom.wav", volume: 0.88 }],
          cues: [],
        }}
      />

      {/* 31. BATCH 4 (MINIMAL HUD): MAY 25 2026 5K ACE (28.0s = 1680 frames) */}
      <Composition
        id="Beat26May25AceShort"
        component={BeatAceShort9x16}
        durationInFrames={1680}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "y_clips/c26_may25_ace.mp4",
          segments: [
            { startSec: 1.5, durationSec: 5.0 },
            { startSec: 10.5, durationSec: 3.0 },
            { startSec: 20.5, durationSec: 20.0 },
          ],
          bgmFile: "music/Before_the_Match.mp3",
          bgmVolume: 0.23,
          bpm: 132,
          minimalHud: true,
          dateLabel: "MAY 25, 2026",
          badge: "5K ACE",
          kills: [
            { sec: 2.6 },
            { sec: 9.8 },
            { sec: 14.7 },
            { sec: 21.6 },
            { sec: 24.4 },
          ],
          zoomWindows: [{ startSec: 23.5, endSec: 27.4, scale: 1.12 }],
          sfxHits: [{ sec: 24.4, file: "ew_sfx/vine_boom.wav", volume: 0.88 }],
          cues: [],
        }}
      />

      {/* 32. BATCH 4 (MINIMAL HUD): MAY 08 2026 4K CLUTCH DEFUSE (25.5s = 1530 frames) */}
      <Composition
        id="Beat26May08ClutchShort"
        component={BeatAceShort9x16}
        durationInFrames={1530}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "y_clips/c26_may08_clutch.mp4",
          segments: [
            { startSec: 1.0, durationSec: 4.5 },
            { startSec: 13.5, durationSec: 8.0 },
            { startSec: 26.5, durationSec: 13.0 },
          ],
          bgmFile: "music/Asfalto_Queima.mp3",
          bgmVolume: 0.22,
          bpm: 128,
          minimalHud: true,
          dateLabel: "MAY 08, 2026",
          badge: "4K CLUTCH DEFUSE",
          kills: [
            { sec: 1.6 },
            { sec: 6.3 },
            { sec: 9.4 },
            { sec: 15.0 },
          ],
          zoomWindows: [{ startSec: 14.2, endSec: 17.5, scale: 1.12 }],
          sfxHits: [{ sec: 15.0, file: "ew_sfx/vine_boom.wav", volume: 0.86 }],
          cues: [],
        }}
      />

      {/* 33. BATCH 4 (MINIMAL HUD): AUG 22 2026 SHERIFF 4K CLUTCH (21.0s = 1260 frames) */}
      <Composition
        id="Beat26Aug22ClutchShort"
        component={BeatAceShort9x16}
        durationInFrames={1260}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "y_clips/c26_aug22_clutch.mp4",
          segments: [
            { startSec: 1.5, durationSec: 5.0 },
            { startSec: 18.0, durationSec: 4.0 },
            { startSec: 28.5, durationSec: 12.0 },
          ],
          bgmFile: "music/Asfalto_Quente.mp3",
          bgmVolume: 0.22,
          bpm: 130,
          minimalHud: true,
          dateLabel: "AUG 22, 2026",
          badge: "SHERIFF 4K CLUTCH",
          kills: [
            { sec: 2.1 },
            { sec: 6.8 },
            { sec: 10.7 },
            { sec: 16.2 },
          ],
          zoomWindows: [{ startSec: 15.4, endSec: 19.5, scale: 1.14 }],
          sfxHits: [{ sec: 16.2, file: "ew_sfx/vine_boom.wav", volume: 0.88 }],
          cues: [],
        }}
      />

      {/* 34. BATCH 4 (MINIMAL HUD): APR 28 2026 4K PISTOL CLUTCH (20.7s = 1242 frames) */}
      <Composition
        id="Beat26Apr28PistolShort"
        component={BeatAceShort9x16}
        durationInFrames={1242}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "y_clips/c26_apr28_pistol.mp4",
          segments: [
            { startSec: 0.8, durationSec: 13.7 },
            { startSec: 28.0, durationSec: 7.0 },
          ],
          bgmFile: "music/The_Sudden_Trip_Downstairs.mp3",
          bgmVolume: 0.23,
          bpm: 126,
          minimalHud: true,
          dateLabel: "APR 28, 2026",
          badge: "4K PISTOL CLUTCH",
          kills: [
            { sec: 1.8 },
            { sec: 5.2 },
            { sec: 11.0 },
            { sec: 16.0 },
          ],
          zoomWindows: [{ startSec: 15.2, endSec: 19.5, scale: 1.12 }],
          sfxHits: [{ sec: 16.0, file: "ew_sfx/vine_boom.wav", volume: 0.86 }],
          cues: [],
        }}
      />

      {/* 35. BATCH 4 16:9 COMPILATION (MINIMAL HUD): 6 UNTOUCHED APR-AUG 2026 HIGHLIGHTS (155.7s = 9342 frames) */}
      <Composition
        id="Beat26VaultAces16x9"
        component={BeatAceCompilation16x9}
        durationInFrames={9342}
        fps={60}
        width={1920}
        height={1080}
        defaultProps={{
          bgmFile: "music/Velocity_Spike.mp3",
          bgmVolume: 0.21,
          bpm: 119,
          minimalHud: true,
          counterLabel: "HIGHLIGHTS",
          acts: [
            {
              id: "apr24_ace",
              title: "APR 24, 2026",
              mapLabel: "",
              weaponLabel: "",
              dateLabel: "2026-04-24",
              clipFile: "y_clips/c26_apr24_ace.mp4",
              segments: [
                { startSec: 1.5, durationSec: 4.0 },
                { startSec: 24.5, durationSec: 12.0 },
                { startSec: 49.5, durationSec: 16.5 },
              ],
              killRelSecs: [1.8, 6.1, 13.0, 17.9, 28.5],
              wonTitle: "",
              wonSubtitle: "",
              cues: [],
            },
            {
              id: "apr28_pistol",
              title: "APR 28, 2026",
              mapLabel: "",
              weaponLabel: "",
              dateLabel: "2026-04-28",
              clipFile: "y_clips/c26_apr28_pistol.mp4",
              segments: [
                { startSec: 0.8, durationSec: 13.7 },
                { startSec: 28.0, durationSec: 7.0 },
              ],
              killRelSecs: [1.8, 5.2, 11.0, 16.0],
              wonTitle: "",
              wonSubtitle: "",
              cues: [],
            },
            {
              id: "may08_ace",
              title: "MAY 08, 2026",
              mapLabel: "",
              weaponLabel: "",
              dateLabel: "2026-05-08",
              clipFile: "y_clips/c26_may08_ace.mp4",
              segments: [{ startSec: 0.5, durationSec: 28.0 }],
              killRelSecs: [1.7, 5.8, 18.4, 22.5, 24.0],
              wonTitle: "",
              wonSubtitle: "",
              cues: [],
            },
            {
              id: "may08_clutch",
              title: "MAY 08, 2026",
              mapLabel: "",
              weaponLabel: "",
              dateLabel: "2026-05-08",
              clipFile: "y_clips/c26_may08_clutch.mp4",
              segments: [
                { startSec: 1.0, durationSec: 4.5 },
                { startSec: 13.5, durationSec: 8.0 },
                { startSec: 26.5, durationSec: 13.0 },
              ],
              killRelSecs: [1.6, 6.3, 9.4, 15.0],
              wonTitle: "",
              wonSubtitle: "",
              cues: [],
            },
            {
              id: "may25_ace",
              title: "MAY 25, 2026",
              mapLabel: "",
              weaponLabel: "",
              dateLabel: "2026-05-25",
              clipFile: "y_clips/c26_may25_ace.mp4",
              segments: [
                { startSec: 1.5, durationSec: 5.0 },
                { startSec: 10.5, durationSec: 3.0 },
                { startSec: 20.5, durationSec: 20.0 },
              ],
              killRelSecs: [2.6, 9.8, 14.7, 21.6, 24.4],
              wonTitle: "",
              wonSubtitle: "",
              cues: [],
            },
            {
              id: "aug22_clutch",
              title: "AUG 22, 2026",
              mapLabel: "",
              weaponLabel: "",
              dateLabel: "2026-08-22",
              clipFile: "y_clips/c26_aug22_clutch.mp4",
              segments: [
                { startSec: 1.5, durationSec: 5.0 },
                { startSec: 18.0, durationSec: 4.0 },
                { startSec: 28.5, durationSec: 12.0 },
              ],
              killRelSecs: [2.1, 6.8, 10.7, 16.2],
              wonTitle: "",
              wonSubtitle: "",
              cues: [],
            },
          ],
        }}
      />

      {/* 36. BATCH 5 (THROWBACK 2023 MINIMAL HUD): OCT 20 2023 NEON 13s 5K ACE (18.0s = 1080 frames) */}
      <Composition
        id="Beat23Oct20AceShort"
        component={BeatAceShort9x16}
        durationInFrames={1080}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "y_clips/y23_1020_ace.mp4",
          segments: [{ startSec: 0.5, durationSec: 18.0 }],
          bgmFile: "music/Full_Throttle_Logic.mp3",
          bgmVolume: 0.24,
          bpm: 150,
          minimalHud: true,
          dateLabel: "OCT 20, 2023",
          badge: "13s NEON 5K ACE",
          kills: [{ sec: 3.2 }, { sec: 5.2 }, { sec: 9.1 }, { sec: 10.7 }, { sec: 14.5 }],
          zoomWindows: [{ startSec: 13.8, endSec: 17.5, scale: 1.13 }],
          sfxHits: [{ sec: 14.5, file: "ew_sfx/vine_boom.wav", volume: 0.88 }],
          cues: [],
        }}
      />

      {/* 37. BATCH 5 (THROWBACK 2023 MINIMAL HUD): OCT 21 2023 SKYE 5K ACE (26.0s = 1560 frames) */}
      <Composition
        id="Beat23Oct21AceShort"
        component={BeatAceShort9x16}
        durationInFrames={1560}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "y_clips/y23_1021_ace.mp4",
          segments: [
            { startSec: 0.5, durationSec: 16.5 },
            { startSec: 36.0, durationSec: 9.5 },
          ],
          bgmFile: "music/Velocity_Spike.mp3",
          bgmVolume: 0.22,
          bpm: 119,
          minimalHud: true,
          dateLabel: "OCT 21, 2023",
          badge: "5K ACE",
          kills: [{ sec: 1.5 }, { sec: 4.4 }, { sec: 12.9 }, { sec: 19.4 }, { sec: 23.0 }],
          zoomWindows: [{ startSec: 22.0, endSec: 25.5, scale: 1.12 }],
          sfxHits: [{ sec: 23.0, file: "ew_sfx/vine_boom.wav", volume: 0.88 }],
          cues: [],
        }}
      />

      {/* 38. BATCH 5 (THROWBACK 2023 MINIMAL HUD): OCT 23 2023 YORU 5K ACE (34.5s = 2070 frames) */}
      <Composition
        id="Beat23Oct23AceShort"
        component={BeatAceShort9x16}
        durationInFrames={2070}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "y_clips/y23_1023_ace.mp4",
          segments: [
            { startSec: 1.0, durationSec: 5.5 },
            { startSec: 15.5, durationSec: 29.0 },
          ],
          bgmFile: "music/Before_the_Match.mp3",
          bgmVolume: 0.22,
          bpm: 132,
          minimalHud: true,
          dateLabel: "OCT 23, 2023",
          badge: "5K ACE",
          kills: [{ sec: 2.1 }, { sec: 7.5 }, { sec: 13.3 }, { sec: 20.7 }, { sec: 30.9 }],
          zoomWindows: [{ startSec: 29.8, endSec: 34.0, scale: 1.12 }],
          sfxHits: [{ sec: 30.9, file: "ew_sfx/vine_boom.wav", volume: 0.88 }],
          cues: [],
        }}
      />

      {/* 39. BATCH 5 (THROWBACK 2023 MINIMAL HUD): NOV 13 2023 YORU 5K ACE (25.5s = 1530 frames) */}
      <Composition
        id="Beat23Nov13AceShort"
        component={BeatAceShort9x16}
        durationInFrames={1530}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "y_clips/y23_1113_ace.mp4",
          segments: [{ startSec: 1.0, durationSec: 25.5 }],
          bgmFile: "music/Asfalto_Queima.mp3",
          bgmVolume: 0.22,
          bpm: 128,
          minimalHud: true,
          dateLabel: "NOV 13, 2023",
          badge: "5K ACE",
          kills: [{ sec: 2.2 }, { sec: 6.2 }, { sec: 11.7 }, { sec: 14.1 }, { sec: 22.2 }],
          zoomWindows: [{ startSec: 21.3, endSec: 25.0, scale: 1.12 }],
          sfxHits: [{ sec: 22.2, file: "ew_sfx/vine_boom.wav", volume: 0.88 }],
          cues: [],
        }}
      />

      {/* 40. BATCH 5 (THROWBACK 2023 MINIMAL HUD): DEC 20 2023 NEON 5K ACE (26.0s = 1560 frames) */}
      <Composition
        id="Beat23Dec20AceShort"
        component={BeatAceShort9x16}
        durationInFrames={1560}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "y_clips/y23_1220_ace.mp4",
          segments: [
            { startSec: 1.0, durationSec: 16.5 },
            { startSec: 27.5, durationSec: 9.5 },
          ],
          bgmFile: "music/Asfalto_Quente.mp3",
          bgmVolume: 0.22,
          bpm: 130,
          minimalHud: true,
          dateLabel: "DEC 20, 2023",
          badge: "NEON 5K ACE",
          kills: [{ sec: 2.5 }, { sec: 6.2 }, { sec: 13.5 }, { sec: 18.9 }, { sec: 22.9 }],
          zoomWindows: [{ startSec: 22.0, endSec: 25.5, scale: 1.12 }],
          sfxHits: [{ sec: 22.9, file: "ew_sfx/vine_boom.wav", volume: 0.88 }],
          cues: [],
        }}
      />

      {/* 41. BATCH 5 (THROWBACK 2023 MINIMAL HUD): OCT 09 2023 2 HP 4K CLUTCH (33.5s = 2010 frames) */}
      <Composition
        id="Beat23Oct09TwoHpShort"
        component={BeatAceShort9x16}
        durationInFrames={2010}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "y_clips/y23_1009_2hp.mp4",
          segments: [{ startSec: 0.5, durationSec: 33.5 }],
          bgmFile: "music/The_Sudden_Trip_Downstairs.mp3",
          bgmVolume: 0.22,
          bpm: 126,
          minimalHud: true,
          dateLabel: "OCT 09, 2023",
          badge: "2 HP 4K CLUTCH",
          kills: [{ sec: 1.5 }, { sec: 16.7 }, { sec: 19.6 }, { sec: 26.9 }],
          zoomWindows: [{ startSec: 26.0, endSec: 32.0, scale: 1.12 }],
          sfxHits: [{ sec: 26.9, file: "ew_sfx/vine_boom.wav", volume: 0.88 }],
          cues: [],
        }}
      />

      {/* 42. BATCH 5 16:9 COMPILATION (THROWBACK 2023 MINIMAL HUD): 5 ACES + 2 HP CLUTCH (163.5s = 9810 frames) */}
      <Composition
        id="Beat23ThrowbackAces16x9"
        component={BeatAceCompilation16x9}
        durationInFrames={9810}
        fps={60}
        width={1920}
        height={1080}
        defaultProps={{
          bgmFile: "music/Before_the_Match.mp3",
          bgmVolume: 0.21,
          bpm: 132,
          minimalHud: true,
          counterLabel: "THROWBACKS",
          acts: [
            {
              id: "y23_1020",
              title: "OCT 20, 2023",
              mapLabel: "",
              weaponLabel: "",
              dateLabel: "2023-10-20",
              clipFile: "y_clips/y23_1020_ace.mp4",
              segments: [{ startSec: 0.5, durationSec: 18.0 }],
              killRelSecs: [3.2, 5.2, 9.1, 10.7, 14.5],
              wonTitle: "",
              wonSubtitle: "",
              cues: [],
            },
            {
              id: "y23_1021",
              title: "OCT 21, 2023",
              mapLabel: "",
              weaponLabel: "",
              dateLabel: "2023-10-21",
              clipFile: "y_clips/y23_1021_ace.mp4",
              segments: [
                { startSec: 0.5, durationSec: 16.5 },
                { startSec: 36.0, durationSec: 9.5 },
              ],
              killRelSecs: [1.5, 4.4, 12.9, 19.4, 23.0],
              wonTitle: "",
              wonSubtitle: "",
              cues: [],
            },
            {
              id: "y23_1023",
              title: "OCT 23, 2023",
              mapLabel: "",
              weaponLabel: "",
              dateLabel: "2023-10-23",
              clipFile: "y_clips/y23_1023_ace.mp4",
              segments: [
                { startSec: 1.0, durationSec: 5.5 },
                { startSec: 15.5, durationSec: 29.0 },
              ],
              killRelSecs: [2.1, 7.5, 13.3, 20.7, 30.9],
              wonTitle: "",
              wonSubtitle: "",
              cues: [],
            },
            {
              id: "y23_1113",
              title: "NOV 13, 2023",
              mapLabel: "",
              weaponLabel: "",
              dateLabel: "2023-11-13",
              clipFile: "y_clips/y23_1113_ace.mp4",
              segments: [{ startSec: 1.0, durationSec: 25.5 }],
              killRelSecs: [2.2, 6.2, 11.7, 14.1, 22.2],
              wonTitle: "",
              wonSubtitle: "",
              cues: [],
            },
            {
              id: "y23_1220",
              title: "DEC 20, 2023",
              mapLabel: "",
              weaponLabel: "",
              dateLabel: "2023-12-20",
              clipFile: "y_clips/y23_1220_ace.mp4",
              segments: [
                { startSec: 1.0, durationSec: 16.5 },
                { startSec: 27.5, durationSec: 9.5 },
              ],
              killRelSecs: [2.5, 6.2, 13.5, 18.9, 22.9],
              wonTitle: "",
              wonSubtitle: "",
              cues: [],
            },
            {
              id: "y23_1009",
              title: "OCT 09, 2023",
              mapLabel: "",
              weaponLabel: "",
              dateLabel: "2023-10-09",
              clipFile: "y_clips/y23_1009_2hp.mp4",
              segments: [{ startSec: 0.5, durationSec: 33.5 }],
              killRelSecs: [1.5, 16.7, 19.6, 26.9],
              wonTitle: "",
              wonSubtitle: "",
              cues: [],
            },
          ],
        }}
      />

      {/* 43. BATCH 6 (CROSS-ERA 2023-2026): JUN 08 2025 CLASSIC->SHERIFF 5K ACE (19.5s = 1170 frames) */}
      <Composition
        id="Beat25Jun08AceShort"
        component={BeatAceShort9x16}
        durationInFrames={1170}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "y_clips/b6_y25_0608_ace.mp4",
          segments: [{ startSec: 6.5, durationSec: 19.5 }],
          bgmFile: "music/Full_Throttle_Logic.mp3",
          bgmVolume: 0.23,
          bpm: 150,
          minimalHud: true,
          dateLabel: "JUN 08, 2025",
          badge: "CLASSIC TO SHERIFF 5K ACE",
          kills: [{ sec: 3.1 }, { sec: 8.5 }, { sec: 9.1 }, { sec: 11.8 }, { sec: 15.2 }],
          zoomWindows: [{ startSec: 14.5, endSec: 19.0, scale: 1.13 }],
          sfxHits: [{ sec: 15.2, file: "ew_sfx/vine_boom.wav", volume: 0.88 }],
          cues: [],
        }}
      />

      {/* 44. BATCH 6 (CROSS-ERA 2023-2026): SEP 18 2024 ICEBOX YORU 5K ACE + DEFUSE (28.0s = 1680 frames) */}
      <Composition
        id="Beat24Sep18AceShort"
        component={BeatAceShort9x16}
        durationInFrames={1680}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "y_clips/b6_y24_0918_ice.mp4",
          segments: [
            { startSec: 15.0, durationSec: 23.0 },
            { startSec: 41.0, durationSec: 5.0 },
          ],
          bgmFile: "music/Velocity_Spike.mp3",
          bgmVolume: 0.22,
          bpm: 119,
          minimalHud: true,
          dateLabel: "SEP 18, 2024",
          badge: "5K ACE DEFUSE",
          kills: [{ sec: 3.0 }, { sec: 4.1 }, { sec: 11.1 }, { sec: 17.6 }, { sec: 19.6 }],
          zoomWindows: [{ startSec: 19.0, endSec: 22.8, scale: 1.13 }],
          sfxHits: [{ sec: 19.6, file: "ew_sfx/vine_boom.wav", volume: 0.88 }],
          cues: [],
        }}
      />

      {/* 45. BATCH 6 (CROSS-ERA 2023-2026): APR 28 2026 REYNA EMPRESS 4K CLUTCH WIN (29.0s = 1740 frames) */}
      <Composition
        id="Beat26Apr28ClutchWinShort"
        component={BeatAceShort9x16}
        durationInFrames={1740}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "y_clips/c26_apr28_win.mp4",
          segments: [
            { startSec: 0.5, durationSec: 11.5 },
            { startSec: 25.0, durationSec: 17.5 },
          ],
          bgmFile: "music/Asfalto_Queima.mp3",
          bgmVolume: 0.22,
          bpm: 128,
          minimalHud: true,
          dateLabel: "APR 28, 2026",
          badge: "EMPRESS 4K WIN",
          kills: [{ sec: 1.6 }, { sec: 13.5 }, { sec: 26.1 }, { sec: 27.3 }],
          zoomWindows: [{ startSec: 25.8, endSec: 28.8, scale: 1.12 }],
          sfxHits: [{ sec: 27.3, file: "ew_sfx/vine_boom.wav", volume: 0.86 }],
          cues: [],
        }}
      />

      {/* 46. BATCH 6 (CROSS-ERA 2023-2026): NOV 03 2026 HAVEN REYNA 3K DEFUSE WIN (25.5s = 1530 frames) */}
      <Composition
        id="Beat26Nov03DefuseShort"
        component={BeatAceShort9x16}
        durationInFrames={1530}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "y_clips/b6_nov03_4k.mp4",
          segments: [
            { startSec: 0.5, durationSec: 13.0 },
            { startSec: 16.5, durationSec: 12.5 },
          ],
          bgmFile: "music/Asfalto_Quente.mp3",
          bgmVolume: 0.22,
          bpm: 130,
          minimalHud: true,
          dateLabel: "NOV 03, 2026",
          badge: "4K ROUND DEFUSE",
          kills: [{ sec: 2.5 }, { sec: 3.8 }, { sec: 11.2 }],
          zoomWindows: [{ startSec: 10.6, endSec: 13.2, scale: 1.11 }],
          sfxHits: [{ sec: 11.2, file: "ew_sfx/vine_boom.wav", volume: 0.84 }],
          cues: [],
        }}
      />

      {/* 47. BATCH 6 (CROSS-ERA 2023-2026): OCT 15 2023 3K FLAWLESS (18.0s = 1080 frames) */}
      <Composition
        id="Beat23Oct15FlawlessShort"
        component={BeatAceShort9x16}
        durationInFrames={1080}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "y_clips/b6_y23_1015_flaw.mp4",
          segments: [
            { startSec: 2.5, durationSec: 12.0 },
            { startSec: 44.5, durationSec: 6.0 },
          ],
          bgmFile: "music/Before_the_Match.mp3",
          bgmVolume: 0.22,
          bpm: 132,
          minimalHud: true,
          dateLabel: "OCT 15, 2023",
          badge: "3K FLAWLESS",
          kills: [{ sec: 1.8 }, { sec: 2.8 }, { sec: 8.1 }],
          zoomWindows: [{ startSec: 7.6, endSec: 10.8, scale: 1.11 }],
          sfxHits: [{ sec: 8.1, file: "ew_sfx/vine_boom.wav", volume: 0.84 }],
          cues: [],
        }}
      />

      {/* 48. BATCH 6 (CROSS-ERA 2023-2026): SEP 18 2023 BIND YORU 3K WIN (18.5s = 1110 frames) */}
      <Composition
        id="Beat23Sep18Yoru3kShort"
        component={BeatAceShort9x16}
        durationInFrames={1110}
        fps={60}
        width={1080}
        height={1920}
        defaultProps={{
          clipFile: "y_clips/b6_y23_0918_yoru.mp4",
          segments: [{ startSec: 18.5, durationSec: 18.5 }],
          bgmFile: "music/The_Sudden_Trip_Downstairs.mp3",
          bgmVolume: 0.22,
          bpm: 126,
          minimalHud: true,
          dateLabel: "SEP 18, 2023",
          badge: "YORU 3K WIN",
          kills: [{ sec: 2.3 }, { sec: 5.2 }, { sec: 16.2 }],
          zoomWindows: [{ startSec: 15.6, endSec: 18.2, scale: 1.11 }],
          sfxHits: [{ sec: 16.2, file: "ew_sfx/vine_boom.wav", volume: 0.84 }],
          cues: [],
        }}
      />

      {/* 49. BATCH 6 16:9 COMPILATION (2023-2026 CROSS-ERA VAULT): 2 ACES + 4 ROUND WINS (138.5s = 8310 frames) */}
      <Composition
        id="BeatCrossEraVault16x9"
        component={BeatAceCompilation16x9}
        durationInFrames={8310}
        fps={60}
        width={1920}
        height={1080}
        defaultProps={{
          bgmFile: "music/Velocity_Spike.mp3",
          bgmVolume: 0.21,
          bpm: 119,
          minimalHud: true,
          counterLabel: "HIGHLIGHTS",
          acts: [
            {
              id: "y25_0608",
              title: "JUN 08, 2025",
              mapLabel: "",
              weaponLabel: "",
              dateLabel: "2025-06-08",
              clipFile: "y_clips/b6_y25_0608_ace.mp4",
              segments: [{ startSec: 6.5, durationSec: 19.5 }],
              killRelSecs: [3.1, 8.5, 9.1, 11.8, 15.2],
              wonTitle: "",
              wonSubtitle: "",
              cues: [],
            },
            {
              id: "y24_0918",
              title: "SEP 18, 2024",
              mapLabel: "",
              weaponLabel: "",
              dateLabel: "2024-09-18",
              clipFile: "y_clips/b6_y24_0918_ice.mp4",
              segments: [
                { startSec: 15.0, durationSec: 23.0 },
                { startSec: 41.0, durationSec: 5.0 },
              ],
              killRelSecs: [3.0, 4.1, 11.1, 17.6, 19.6],
              wonTitle: "",
              wonSubtitle: "",
              cues: [],
            },
            {
              id: "c26_apr28",
              title: "APR 28, 2026",
              mapLabel: "",
              weaponLabel: "",
              dateLabel: "2026-04-28",
              clipFile: "y_clips/c26_apr28_win.mp4",
              segments: [
                { startSec: 0.5, durationSec: 11.5 },
                { startSec: 25.0, durationSec: 17.5 },
              ],
              killRelSecs: [1.6, 13.5, 26.1, 27.3],
              wonTitle: "",
              wonSubtitle: "",
              cues: [],
            },
            {
              id: "nov03_4k",
              title: "NOV 03, 2026",
              mapLabel: "",
              weaponLabel: "",
              dateLabel: "2026-11-03",
              clipFile: "y_clips/b6_nov03_4k.mp4",
              segments: [
                { startSec: 0.5, durationSec: 13.0 },
                { startSec: 16.5, durationSec: 12.5 },
              ],
              killRelSecs: [2.5, 3.8, 11.2],
              wonTitle: "",
              wonSubtitle: "",
              cues: [],
            },
            {
              id: "y23_1015",
              title: "OCT 15, 2023",
              mapLabel: "",
              weaponLabel: "",
              dateLabel: "2023-10-15",
              clipFile: "y_clips/b6_y23_1015_flaw.mp4",
              segments: [
                { startSec: 2.5, durationSec: 12.0 },
                { startSec: 44.5, durationSec: 6.0 },
              ],
              killRelSecs: [1.8, 2.8, 8.1],
              wonTitle: "",
              wonSubtitle: "",
              cues: [],
            },
            {
              id: "y23_0918",
              title: "SEP 18, 2023",
              mapLabel: "",
              weaponLabel: "",
              dateLabel: "2023-09-18",
              clipFile: "y_clips/b6_y23_0918_yoru.mp4",
              segments: [{ startSec: 18.5, durationSec: 18.5 }],
              killRelSecs: [2.3, 5.2, 16.2],
              wonTitle: "",
              wonSubtitle: "",
              cues: [],
            },
          ],
        }}
      />

      {/* 50. REUSABLE WHOLE-MATCH "WIN OR LOSE" RECAP (Outplayed + Stream VODs — driven by --props JSON) */}
      <Composition
        id="MatchRecap16x9"
        component={MatchRecap16x9}
        durationInFrames={9000}
        fps={60}
        width={1920}
        height={1080}
        calculateMetadata={({ props }) => {
          const p = props as unknown as Partial<MatchRecapProps>;
          const dur = (p.videoDurSec ?? 145) + (p.outroSec ?? 4.8);
          return {
            durationInFrames: Math.max(60, Math.round(dur * 60)),
            fps: 60,
            width: 1920,
            height: 1080,
          };
        }}
        defaultProps={{
          matchId: "M03",
          date: "2026-12-23",
          agent: "HUSH",
          map: "ABYSS",
          isVictory: true,
          videoFile: "y_clips/op_M03.mp4",
          videoDurSec: 148.04,
          outroSec: 4.8,
          hookTitle: "36 KILLS — WIN OR LOSE?",
          stats: { kills: 36, deaths: 11, assists: 9, headshots: 18, hsPct: 50, clutches: 1 },
          events: [],
          bursts: [],
          bgmFile: "music/Velocity_Spike.mp3",
          bgmVolume: 0.08,
        }}
      />

      {/* 51. REUSABLE EGGWICK V2 9:16 SHORT (Whisper Mic karaoke + auto-censor + Killfeed PIP + silence punchlines) */}
      <Composition
        id="EggwickV2Short9x16"
        component={EggwickV2Short9x16}
        durationInFrames={960}
        fps={60}
        width={1080}
        height={1920}
        calculateMetadata={({ props }) => {
          const p = props as unknown as Partial<EggwickV2Props>;
          const dur = (p.durationSec ?? 16) + (p.outroSec ?? 0);
          return {
            durationInFrames: Math.max(60, Math.round(dur * 60)),
            fps: 60,
            width: 1080,
            height: 1920,
          };
        }}
        defaultProps={{
          clipFile: "y_clips/ewv2_m03_c00.mp4",
          audioFile: "y_clips/ewv2_m03_c00_mix.wav",
          durationSec: 16.3,
          bgmFile: "music/Full_Throttle_Logic.mp3",
          bgmVolume: 0.2,
          hookDelaySec: 0.35,
          agent: "HUSH",
          map: "ABYSS",
          dateLabel: "DEC 23, 2026",
          badge: "3K IN 4s... THEN THIS HAPPENED",
          events: [],
          words: [],
          silenceWindows: [],
          showKillfeedPip: true,
        }}
      />
    </>
  );
};
