import type React from "react";
import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

/** Faceless Graphics (Fg*) shared kit: palette, easing, backdrops, full-frame effects,
 *  camera moves and line-draw SVG illustrations. Everything renders full-bleed 1080x1920.
 *  Content must stay inside the safe zone y 280..1500 (Instagram/YouTube UI chrome). */

export const FGCOL = {
  stage: "#05070F",
  panel: "#0B1526",
  cyan: "#22E4FF",
  amber: "#FFB020",
  white: "#F5F8FF",
  dim: "#8FA3C2",
  cyanDim: "rgba(34,228,255,0.25)",
  amberDim: "rgba(255,176,32,0.25)",
};

export const SAFE = { top: 280, bottom: 1500 };

export const ease = Easing.bezier(0.16, 1, 0.3, 1);
export const p01 = (t: number, a: number, d: number, e = ease) =>
  interpolate(t, [a, a + d], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: e });
export const useT = () => useCurrentFrame() / useVideoConfig().fps;

/** deterministic pseudo-random from an index (same every render, no flicker) */
export const rand = (i: number, s = 0) => {
  const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453;
  return x - Math.floor(x);
};

/** shake value decaying after `at` — impact feel for slams */
export const shakeAt = (t: number, at: number, amp = 10, dur = 0.35, f = 34) => {
  if (t < at || t > at + dur) return 0;
  const x = (t - at) / dur;
  return Math.sin(x * f) * amp * (1 - x);
};

/** blur-in entrance */
export const blurIn = (t: number, at: number, d = 0.3) => {
  const p = p01(t, at, d);
  return { opacity: p, filter: `blur(${(1 - p) * 10}px)`, transform: `translateY(${(1 - p) * 12}px)` };
};

/** big-text style for Hindi (Devanagari needs generous line height so matras never clip) */
export const textStyle = (size: number, weight: number, color: string): React.CSSProperties => ({
  fontFamily: "'Noto Sans Devanagari', 'Mukta', sans-serif",
  fontWeight: weight,
  fontSize: size,
  lineHeight: 1.28,
  color,
  letterSpacing: "-0.01em",
});

// ---------------------------------------------------------------- backdrops

/** neon perspective grid floor + ceiling, slowly scrolling */
const Grid: React.FC = () => {
  const t = useT();
  const y = (t * 26) % 80;
  return (
    <div style={{ position: "absolute", inset: 0, overflow: "hidden" }}>
      <div
        style={{
          position: "absolute",
          inset: -100,
          transform: `translateY(${y}px)`,
          backgroundImage:
            "linear-gradient(rgba(34,228,255,0.10) 1px, transparent 1px), linear-gradient(90deg, rgba(34,228,255,0.10) 1px, transparent 1px)",
          backgroundSize: "80px 80px",
          maskImage: "radial-gradient(circle at 50% 46%, #000 0%, rgba(0,0,0,0.28) 72%)",
          WebkitMaskImage: "radial-gradient(circle at 50% 46%, #000 0%, rgba(0,0,0,0.28) 72%)",
        }}
      />
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 0,
          height: 420,
          background: "linear-gradient(180deg, rgba(34,228,255,0.07), transparent)",
        }}
      />
    </div>
  );
};

/** matrix-style binary rain, cyan + amber columns */
const Rain: React.FC = () => {
  const t = useT();
  const { fps } = useVideoConfig();
  void fps;
  const cols = 12;
  const chars = 16;
  return (
    <div style={{ position: "absolute", inset: 0, overflow: "hidden" }}>
      {Array.from({ length: cols }).map((_, c) => {
        const speed = 160 + rand(c) * 260;
        const y = ((t * speed + rand(c, 1) * 1900) % 2400) - 300;
        const size = 34 + rand(c, 2) * 18;
        return (
          <div
            key={c}
            style={{
              position: "absolute",
              left: (c / cols) * 1080 + 14,
              top: y,
              display: "flex",
              flexDirection: "column",
              opacity: 0.10 + rand(c, 3) * 0.14,
            }}
          >
            {Array.from({ length: chars }).map((_, r) => (
              <div
                key={r}
                style={{
                  fontFamily: "'Noto Sans Devanagari', monospace",
                  fontSize: size,
                  fontWeight: 700,
                  color: r === chars - 1 ? FGCOL.amber : FGCOL.cyan,
                  lineHeight: 1.05,
                  textShadow: r === chars - 1 ? `0 0 ${size * 0.6}px ${FGCOL.amber}` : "none",
                }}
              >
                {rand(c * 31 + r * 7) > 0.5 ? "1" : "0"}
              </div>
            ))}
          </div>
        );
      })}
    </div>
  );
};

/** drifting glowing particles */
const Particles: React.FC<{ count?: number; amberEvery?: number }> = ({ count = 42, amberEvery = 5 }) => {
  const t = useT();
  return (
    <div style={{ position: "absolute", inset: 0, overflow: "hidden" }}>
      {Array.from({ length: count }).map((_, i) => {
        const speed = 18 + rand(i, 5) * 40;
        const x = rand(i) * 1080;
        const y = 1920 - ((t * speed + rand(i, 1) * 2100) % 2200);
        const s = 3 + rand(i, 2) * 7;
        const amber = i % amberEvery === 0;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x,
              top: y,
              width: s,
              height: s,
              borderRadius: s,
              background: amber ? FGCOL.amber : FGCOL.cyan,
              opacity: 0.12 + rand(i, 3) * 0.3,
              boxShadow: `0 0 ${s * 3}px ${amber ? "rgba(255,176,32,0.8)" : "rgba(34,228,255,0.8)"}`,
            }}
          />
        );
      })}
    </div>
  );
};

export type BackdropVariant = "none" | "grid" | "rain" | "particles";

export const Backdrop: React.FC<{ variant?: BackdropVariant }> = ({ variant = "grid" }) => {
  const t = useT();
  const vign = (
    <div
      style={{
        position: "absolute",
        inset: 0,
        background: `radial-gradient(circle at 50% 40%, transparent 52%, rgba(2,4,10,${0.55 + 0.12 * Math.sin(t * 0.7)}) 100%)`,
      }}
    />
  );
  return (
    <div style={{ position: "absolute", inset: 0, background: FGCOL.stage }}>
      {variant === "grid" ? <Grid /> : variant === "rain" ? <Rain /> : variant === "particles" ? <Particles /> : null}
      {vign}
    </div>
  );
};

// ---------------------------------------------------------------- full-frame effects

export type FxName = "scanlines" | "grain" | "leak" | "halftone";

/** film grain (animated turbulence), scanlines, drifting warm light leak, halftone dots */
export const FxOverlay: React.FC<{ fx?: FxName[]; strength?: number }> = ({ fx = [], strength = 1 }) => {
  const t = useT();
  const frame = useCurrentFrame();
  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none", overflow: "hidden" }}>
      {fx.includes("grain") ? (
        <svg width={0} height={0} style={{ position: "absolute" }}>
          <filter id={`fg-grain-${frame % 3}`} x="0" y="0" width="100%" height="100%">
            <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={frame % 3} />
          </filter>
        </svg>
      ) : null}
      {fx.includes("grain") ? (
        <div style={{ position: "absolute", inset: 0, filter: `url(#fg-grain-${frame % 3})`, opacity: 0.09 * strength, mixBlendMode: "overlay" }} />
      ) : null}
      {fx.includes("scanlines") ? (
        <div
          style={{
            position: "absolute",
            inset: 0,
            opacity: 0.13 * strength,
            background:
              "repeating-linear-gradient(0deg, rgba(255,255,255,0.16) 0px, rgba(255,255,255,0.16) 2px, transparent 2px, transparent 7px)",
          }}
        />
      ) : null}
      {fx.includes("leak") ? (
        <div
          style={{
            position: "absolute",
            inset: 0,
            mixBlendMode: "screen",
            opacity: (0.16 + 0.1 * Math.sin(t * 1.7)) * strength,
            background: `radial-gradient(circle at ${70 - 30 * Math.sin(t * 0.8)}% ${18 + 10 * Math.cos(t * 0.6)}%, rgba(255,176,32,0.5), transparent 55%)`,
          }}
        />
      ) : null}
      {fx.includes("halftone") ? (
        <div
          style={{
            position: "absolute",
            inset: 0,
            opacity: 0.20 * strength,
            mixBlendMode: "multiply",
            backgroundImage: "radial-gradient(circle, rgba(5,7,15,0.9) 30%, transparent 32%)",
            backgroundSize: "9px 9px",
          }}
        />
      ) : null}
    </div>
  );
};

// ---------------------------------------------------------------- camera moves

export type CamMove = "none" | "pushIn" | "pullOut" | "whipL" | "whipR" | "drift";

export const CameraMove: React.FC<{ cam?: CamMove; children: React.ReactNode }> = ({ cam = "pushIn", children }) => {
  const t = useT();
  let transform = "none";
  let filter = "none";
  const whip = p01(t, 0, 0.22, Easing.out(Easing.quad));
  switch (cam) {
    case "pushIn":
      transform = `scale(${1 + 0.06 * p01(t, 0, Math.max(0.4, 3), Easing.inOut(Easing.quad))})`;
      break;
    case "pullOut":
      transform = `scale(${1.07 - 0.07 * p01(t, 0, Math.max(0.4, 3), Easing.out(Easing.quad))})`;
      break;
    case "whipL":
      transform = `translateX(${(1 - whip) * -240}px)`;
      filter = `blur(${(1 - whip) * 16}px)`;
      break;
    case "whipR":
      transform = `translateX(${(1 - whip) * 240}px)`;
      filter = `blur(${(1 - whip) * 16}px)`;
      break;
    case "drift":
      transform = `translateY(${-20 * p01(t, 0, 4, Easing.linear)}px) scale(1.03)`;
      break;
    default:
      break;
  }
  return (
    <div style={{ position: "absolute", inset: 0, transform, filter: filter === "none" ? undefined : filter }}>
      {children}
    </div>
  );
};

// ---------------------------------------------------------------- line-draw SVG illustrations

type IllKey =
  | "abacus"
  | "gear"
  | "vacuum"
  | "transistor"
  | "chip"
  | "traces"
  | "floppy"
  | "mouse"
  | "phone"
  | "network"
  | "rotors";

const Draw: React.FC<{ p: number; children: React.ReactNode; color?: string; width?: number; glow?: string }> = ({
  p,
  children,
  color = FGCOL.cyan,
  width = 4,
  glow = "rgba(34,228,255,0.55)",
}) => (
  <g
    strokeDasharray={1}
    strokeDashoffset={1 - Math.min(1, Math.max(0, p))}
    stroke={color}
    strokeWidth={width}
    strokeLinecap="round"
    strokeLinejoin="round"
    fill="none"
    style={{ filter: `drop-shadow(0 0 10px ${glow})` }}
  >
    {children}
  </g>
);

/** one line-draw illustration, viewBox 0 0 400 400, drawn over `dur` from `at` */
export const Illustration: React.FC<{ ill: IllKey; at?: number; dur?: number; color?: string; glow?: string }> = ({
  ill,
  at = 0.05,
  dur = 1.1,
  color,
  glow,
}) => {
  const t = useT();
  const p = p01(t, at, dur);
  const fill = p01(t, at + dur * 0.6, 0.5);
  const spin = ill === "gear" ? t * 20 : 0;
  const stroke = color ?? (ill === "vacuum" ? FGCOL.amber : ill === "floppy" || ill === "mouse" ? FGCOL.white : FGCOL.cyan);
  const g = glow ?? (ill === "vacuum" ? "rgba(255,176,32,0.6)" : undefined);
  return (
    <svg width={640} height={640} viewBox="0 0 400 400" style={{ display: "block" }}>
      <Draw p={p} color={stroke} glow={g}>
        {ill === "abacus" ? (
          <>
            <rect x="30" y="60" width="340" height="280" rx="16" pathLength={1} />
            {[110, 165, 220, 275, 330].map((y, i) => (
              <line key={y} x1="45" y1={y} x2="355" y2={y} pathLength={1} opacity={0.5 + 0.1 * i} />
            ))}
            {[110, 165, 220, 275, 330].map((y, r) =>
              [0, 1, 2, 3, 4, 5, 6].map((c) => (
                <circle
                  key={`${r}-${c}`}
                  cx={62 + c * 46 + (r % 2 === 0 ? 0 : 23)}
                  cy={y}
                  r="13"
                  pathLength={1}
                  fill={fill > 0.4 && (r + c) % 3 === 0 ? "rgba(34,228,255,0.18)" : "none"}
                />
              )),
            )}
          </>
        ) : null}
        {ill === "gear" ? (
          <>
            <g transform="rotate(-8 200 200)">
              <g transform={`rotate(${spin} 140 160)`}>
                <circle cx="140" cy="160" r="52" pathLength={1} />
                <circle cx="140" cy="160" r="18" pathLength={1} />
                {Array.from({ length: 12 }).map((_, i) => (
                  <rect key={i} x="134" y="96" width="12" height="18" rx="3" pathLength={1} transform={`rotate(${i * 30} 140 160)`} />
                ))}
              </g>
            </g>
            <g transform={`rotate(${-spin * 1.4} 262 240)`}>
              <circle cx="262" cy="240" r="38" pathLength={1} />
              <circle cx="262" cy="240" r="13" pathLength={1} />
              {Array.from({ length: 10 }).map((_, i) => (
                <rect key={i} x="258" y="196" width="9" height="14" rx="3" pathLength={1} transform={`rotate(${i * 36} 262 240)`} />
              ))}
            </g>
            <line x1="30" y1="330" x2="370" y2="330" pathLength={1} opacity={0.35} />
          </>
        ) : null}
        {ill === "vacuum" ? (
          <>
            <path d="M120 90 Q120 40 200 40 Q280 40 280 90 L280 220 L120 220 Z" pathLength={1} />
            <rect x="112" y="220" width="176" height="34" rx="6" pathLength={1} />
            <rect x="170" y="254" width="60" height="26" pathLength={1} />
            {[184, 200, 216].map((x) => (
              <line key={x} x1={x} y1="280" x2={x} y2="330" pathLength={1} />
            ))}
            <path d="M160 210 L160 130 Q200 95 240 130 L240 210" pathLength={1} opacity={0.8} />
            <path d="M172 214 L172 150 Q200 120 228 150 L228 214" pathLength={1} opacity={fill > 0.3 ? 0.9 : 0.4} fill={fill > 0.3 ? "rgba(255,176,32,0.35)" : "none"} />
          </>
        ) : null}
        {ill === "transistor" ? (
          <>
            <path d="M110 250 L290 250 L290 310 L110 310 Z" pathLength={1} fill={fill > 0.4 ? "rgba(143,163,194,0.12)" : "none"} />
            <path d="M120 250 L120 120 L170 120" pathLength={1} />
            <path d="M280 250 L280 150 L230 150" pathLength={1} />
            <path d="M170 120 L230 150 L200 190 L170 120 Z" pathLength={1} fill={fill > 0.4 ? "rgba(255,176,32,0.25)" : "none"} stroke={FGCOL.amber} />
            <path d="M200 190 L200 250" pathLength={1} />
            <line x1="70" y1="310" x2="330" y2="310" pathLength={1} opacity={0.4} />
          </>
        ) : null}
        {ill === "chip" ? (
          <>
            <rect x="80" y="120" width="240" height="160" rx="10" pathLength={1} fill={fill > 0.4 ? "rgba(11,21,38,0.9)" : "none"} />
            <rect x="130" y="150" width="140" height="100" rx="4" pathLength={1} stroke={FGCOL.amber} />
            {Array.from({ length: 8 }).map((_, i) => (
              <line key={i} x1="105" y1={140 + i * 20} x2="80" y2={140 + i * 20} pathLength={1} />
            ))}
            {Array.from({ length: 8 }).map((_, i) => (
              <line key={`r${i}`} x1="320" y1={140 + i * 20} x2="295" y2={140 + i * 20} pathLength={1} />
            ))}
            {Array.from({ length: 6 }).map((_, i) => (
              <line key={`t${i}`} x1={145 + i * 22} y1="250" x2={145 + i * 22} y2="300" pathLength={1} stroke={FGCOL.amber} opacity={0.7} />
            ))}
          </>
        ) : null}
        {ill === "traces" ? (
          <>
            {[
              "M20 200 H140 V80 H260 V200 H380",
              "M20 260 H100 V340 H220 V260 H300 V340 H380",
              "M20 140 H60 V60 H180",
              "M380 120 H300 V40 H200 V60",
              "M380 300 H340 V240 H240",
            ].map((d, i) => (
              <path key={i} d={d} pathLength={1} opacity={0.9 - 0.12 * i} />
            ))}
            {[[140, 80], [260, 200], [100, 340], [220, 260], [60, 60], [300, 40], [340, 240]].map(([x, y], i) => (
              <circle key={i} cx={x} cy={y} r="9" pathLength={1} fill={fill > 0.4 ? "rgba(34,228,255,0.25)" : "none"} />
            ))}
          </>
        ) : null}
        {ill === "floppy" ? (
          <>
            <rect x="70" y="70" width="260" height="260" rx="14" pathLength={1} fill={fill > 0.4 ? "rgba(11,21,38,0.85)" : "none"} />
            <rect x="170" y="70" width="70" height="90" pathLength={1} />
            <rect x="192" y="70" width="26" height="46" pathLength={1} stroke={FGCOL.amber} />
            <rect x="130" y="200" width="140" height="130" rx="8" pathLength={1} opacity={0.85} />
            <line x1="130" y1="330" x2="270" y2="200" pathLength={1} opacity={0.4} />
          </>
        ) : null}
        {ill === "mouse" ? (
          <>
            <path d="M200 60 C 300 60 320 140 320 220 C 320 300 270 340 200 340 C 130 340 80 300 80 220 C 80 140 100 60 200 60 Z" pathLength={1} fill={fill > 0.4 ? "rgba(11,21,38,0.85)" : "none"} />
            <line x1="200" y1="60" x2="200" y2="140" pathLength={1} />
            <line x1="80" y1="140" x2="320" y2="140" pathLength={1} opacity={0.6} />
            <path d="M200 60 Q200 10 260 16 Q330 24 330 80" pathLength={1} stroke={FGCOL.amber} opacity={0.8} />
          </>
        ) : null}
        {ill === "phone" ? (
          <>
            <rect x="130" y="50" width="140" height="300" rx="26" pathLength={1} fill={fill > 0.4 ? "rgba(11,21,38,0.92)" : "none"} />
            <rect x="142" y="78" width="116" height="240" rx="8" pathLength={1} stroke={FGCOL.amber} opacity={0.9} />
            <line x1="180" y1="64" x2="220" y2="64" pathLength={1} opacity={0.8} />
            <circle cx="200" cy="332" r="7" pathLength={1} />
            {fill > 0.5 ? (
              <g opacity={fill - 0.5}>
                <line x1="160" y1="120" x2="240" y2="120" pathLength={1} opacity={0.5} />
                <line x1="160" y1="150" x2="230" y2="150" pathLength={1} opacity={0.5} />
                <line x1="160" y1="180" x2="245" y2="180" pathLength={1} opacity={0.5} stroke={FGCOL.amber} />
                <line x1="160" y1="210" x2="220" y2="210" pathLength={1} opacity={0.5} />
                <line x1="160" y1="240" x2="238" y2="240" pathLength={1} opacity={0.5} stroke={FGCOL.amber} />
              </g>
            ) : null}
          </>
        ) : null}
        {ill === "network" ? (
          <>
            {[[200, 60], [70, 180], [330, 180], [120, 320], [280, 320], [200, 200]].map(([x, y], i) => (
              <circle key={i} cx={x} cy={y} r={i === 5 ? 0 : 22} pathLength={i === 5 ? 0 : 1} />
            ))}
            {[
              "M200 82 L200 178",
              "M92 180 L178 196",
              "M308 180 L222 196",
              "M130 300 L190 214",
              "M270 300 L210 214",
              "M142 320 L258 320",
            ].map((d, i) => (
              <path key={i} d={d} pathLength={1} opacity={0.8} />
            ))}
            <circle cx="200" cy="200" r="30" pathLength={1} stroke={FGCOL.amber} fill={fill > 0.4 ? "rgba(255,176,32,0.2)" : "none"} />
          </>
        ) : null}
        {ill === "rotors" ? (
          <>
            {[100, 200, 300].map((cx, i) => (
              <g key={cx} transform={`rotate(${t * (18 + i * 9)} ${cx} 200)`}>
                <circle cx={cx} cy="200" r="52" pathLength={1} />
                <circle cx={cx} cy="200" r="6" pathLength={1} />
                {Array.from({ length: 26 }).map((_, k) => (
                  <line key={k} x1={cx} y1="172" x2={cx} y2="186" pathLength={1} transform={`rotate(${k * (360 / 26)} ${cx} 200)`} opacity={0.7} />
                ))}
              </g>
            ))}
            <rect x="40" y="96" width="320" height="208" rx="12" pathLength={1} opacity={0.35} />
          </>
        ) : null}
      </Draw>
    </svg>
  );
};
