import type React from "react";
import { Easing, Img, OffthreadVideo, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Backdrop, CameraMove, FGCOL, FxOverlay, Illustration, blurIn, p01, rand, shakeAt, textStyle, useT, type BackdropVariant, type CamMove, type FxName } from "./FgFx";
import { Glitch } from "./Glitch";
import { FG_FONTS } from "./fonts";

/** Faceless Graphics blocks (Fg*): full-bleed 1080x1920 motion-graphics shots for Hindi shorts.
 *  Every shot = one block from the plan (JSON, times already shot-local) wrapped in
 *  Backdrop + CameraMove + FxOverlay (+ Glitch on energy cuts). Nothing important in y<280 or y>1500. */

const W = 1080;
const fmtIN = (n: number) => Math.round(n).toLocaleString("en-IN");

export type Word = { text: string; at: number };

// -------------------------------------------------------------------------------------------------- hook title
/** the hook: words slam in one by one (scale 2.6->1, blur, shake, RGB split), a sub line under them */
export const FgHookTitle: React.FC<{ durationSec: number; words: Word[]; sub?: { text: string; at: number }; bg?: BackdropVariant }> = ({
  words, sub,
}) => {
  const t = useT();
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 560, display: "flex", flexDirection: "column", alignItems: "center", gap: 26 }}>
        {words.map((w, i) => {
          const at = w.at;
          const p = p01(t, at, 0.26, Easing.out(Easing.quad));
          const sc = interpolate(p, [0, 1], [2.6, 1]);
          const sh = shakeAt(t, at + 0.26, 14, 0.3);
          const size = 96 + (i % 2) * 22;
          return (
            <div
              key={i}
              style={{
                ...textStyle(size, 900, i % 3 === 2 ? FGCOL.cyan : FGCOL.white),
                opacity: p,
                transform: `scale(${sc}) translate(${sh}px, ${sh * 0.5}px)`,
                filter: `blur(${(1 - p) * 14}px) drop-shadow(0 0 ${26 * p}px rgba(34,228,255,${0.35 * p}))`,
                textShadow: p > 0.6 ? `-4px 0 rgba(255,60,90,0.55), 4px 0 rgba(34,228,255,0.55)` : "none",
              }}
            >
              {w.text}
            </div>
          );
        })}
        {sub ? (
          <div style={{ ...textStyle(52, 700, FGCOL.amber), marginTop: 26, ...blurIn(t, sub.at, 0.4) }}>{sub.text}</div>
        ) : null}
      </div>
    </div>
  );
};

// -------------------------------------------------------------------------------------------------- kinetic text
export type KineticMode = "slam" | "slideL" | "slideR" | "rise" | "scale" | "blur";
export type KineticLine = { words: Word[]; mode?: KineticMode; size?: number; color?: string; weight?: number; y?: number };

/** kinetic Hindi typography: every word animates on its exact spoken time */
export const FgKinetic: React.FC<{ durationSec: number; lines: KineticLine[]; align?: "center" | "left" }> = ({ lines, align = "center" }) => {
  const t = useT();
  return (
    <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", justifyContent: "center", alignItems: align === "center" ? "center" : "flex-start", gap: 30, paddingBottom: 260 }}>
      {lines.map((l, li) => (
        <div
          key={li}
          style={{
            display: "flex",
            flexWrap: "wrap",
            justifyContent: align === "center" ? "center" : "flex-start",
            columnGap: 26,
            rowGap: 10,
            maxWidth: 960,
            transform: `translateY(${(l.y ?? 0)}px)`,
          }}
        >
          {l.words.map((w, wi) => {
            const mode = l.mode ?? "rise";
            const at = w.at;
            const d = mode === "slam" ? 0.24 : mode === "scale" ? 0.34 : 0.36;
            const p = p01(t, at, d, mode === "slam" ? Easing.out(Easing.quad) : undefined);
            const sh = mode === "slam" ? shakeAt(t, at + d, 9, 0.3) : 0;
            const color = l.color ?? (wi === l.words.length - 1 && l.words.length > 2 ? FGCOL.cyan : FGCOL.white);
            let transform = `translate(${sh}px, ${sh * 0.5}px)`;
            if (mode === "slam") transform = `scale(${interpolate(p, [0, 1], [1.9, 1])}) ${transform}`;
            if (mode === "scale") transform = `scale(${interpolate(p, [0, 1], [0.3, 1])}) ${transform}`;
            if (mode === "slideL") transform = `translateX(${(1 - p) * -220}px) ${transform}`;
            if (mode === "slideR") transform = `translateX(${(1 - p) * 220}px) ${transform}`;
            if (mode === "rise" || mode === "blur") transform = `translateY(${(1 - p) * 46}px) ${transform}`;
            return (
              <span
                key={wi}
                style={{
                  ...textStyle(l.size ?? 72, l.weight ?? 800, color),
                  opacity: p,
                  transform,
                  filter: mode === "blur" || mode === "slam" ? `blur(${(1 - p) * 12}px)` : undefined,
                  display: "inline-block",
                  textShadow: `0 4px 26px rgba(2,4,10,0.8)`,
                }}
              >
                {w.text}
              </span>
            );
          })}
        </div>
      ))}
    </div>
  );
};

// -------------------------------------------------------------------------------------------------- year slam
/** a giant year slams in with RGB split + shake, label under it */
export const FgYearSlam: React.FC<{ durationSec: number; year: string; at?: number; label?: string; labelAt?: number; color?: string }> = ({
  year, at = 0.05, label, labelAt,
}) => {
  const t = useT();
  const p = p01(t, at, 0.3, Easing.out(Easing.quad));
  const sh = shakeAt(t, at + 0.3, 22, 0.4);
  const grow = 1 + 0.05 * p01(t, at + 0.3, 1.4, Easing.out(Easing.quad));
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 700,
          textAlign: "center",
          opacity: p,
          transform: `scale(${interpolate(p, [0, 1], [2.2, 1]) * grow}) translate(${sh}px, ${sh * 0.4}px)`,
          filter: `blur(${(1 - p) * 12}px)`,
        }}
      >
        <div style={{ ...textStyle(230, 900, FGCOL.cyan), letterSpacing: "0.02em", textShadow: `0 0 60px rgba(34,228,255,0.55), -6px 0 rgba(255,60,90,0.5), 6px 0 rgba(255,176,32,0.5)` }}>
          {year}
        </div>
      </div>
      <div style={{ position: "absolute", left: 40, right: 40, top: 1020, textAlign: "center" }}>
        {label ? <div style={{ ...textStyle(64, 800, FGCOL.white), ...blurIn(t, labelAt ?? at + 0.5, 0.4) }}>{label}</div> : null}
      </div>
    </div>
  );
};

// -------------------------------------------------------------------------------------------------- timeline
export type TlYear = { y: string; label?: string; at: number };

/** a glowing vertical timeline; the camera travels down it as years pop on their spoken times */
export const FgTimeline: React.FC<{ durationSec: number; years: TlYear[]; drawAt?: number; title?: string; titleAt?: number }> = ({
  years, drawAt = 0.1, title, titleAt = 0.2,
}) => {
  const t = useT();
  const D = Math.max(...years.map((y) => y.at)) + 0.8;
  const x = 300;
  const spanY = 1000;
  const yBase = 420;
  const lineP = p01(t, drawAt, 0.8);
  const positions = years.map((_, i) => yBase + (spanY * i) / Math.max(1, years.length - 1));
  const focus = years.findIndex((y) => t >= y.at && t < y.at + 1.2);
  const target = focus >= 0 ? Math.min(Math.max(0, positions[focus] - 900), Math.max(0, yBase + spanY - 900)) : 0;
  const cam = interpolate(t, [0.2, 0.6], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) * target;
  return (
    <div style={{ position: "absolute", inset: 0, overflow: "hidden" }}>
      <div style={{ position: "absolute", inset: 0, transform: `translateY(${-cam}px)` }}>
        {title ? (
          <div style={{ position: "absolute", left: 0, right: 0, top: 300, textAlign: "center" }}>
            <div style={{ ...textStyle(66, 900, FGCOL.white), ...blurIn(t, titleAt, 0.35) }}>{title}</div>
          </div>
        ) : null}
        {/* the rail */}
        <div style={{ position: "absolute", left: x - 5, top: yBase - 40, width: 10, height: spanY * lineP, borderRadius: 8, background: `linear-gradient(180deg, ${FGCOL.cyan}, ${FGCOL.amber})`, boxShadow: `0 0 26px rgba(34,228,255,0.6)` }} />
        <div style={{ position: "absolute", left: x - 5, top: yBase - 40, width: 10, height: spanY, borderRadius: 8, background: "rgba(143,163,194,0.12)" }} />
        {/* a light travelling along the drawn part */}
        <div style={{ position: "absolute", left: x - 16, top: yBase - 40 + spanY * lineP - 16, width: 32, height: 32, borderRadius: 32, background: FGCOL.white, boxShadow: `0 0 40px 12px rgba(34,228,255,0.8)` }} />
        {years.map((yv, i) => {
          const p = p01(t, yv.at, 0.3, Easing.out(Easing.back(2)));
          const yy = positions[i];
          const active = t >= yv.at && t < yv.at + 1.4;
          return (
            <div key={i} style={{ position: "absolute", left: 0, top: yy - 60, display: "flex", alignItems: "center", opacity: p }}>
              <div
                style={{
                  marginLeft: x - 26,
                  width: 42,
                  height: 42,
                  borderRadius: 42,
                  background: active ? FGCOL.cyan : FGCOL.panel,
                  border: `4px solid ${FGCOL.cyan}`,
                  boxShadow: active ? `0 0 30px rgba(34,228,255,0.9)` : "none",
                  transform: `scale(${p})`,
                }}
              />
              <div style={{ marginLeft: 40, transform: `translateX(${(1 - p) * -80}px)` }}>
                <div style={{ ...textStyle(84, 900, active ? FGCOL.cyan : FGCOL.white), textShadow: active ? `0 0 30px rgba(34,228,255,0.5)` : "none" }}>{yv.y}</div>
                {yv.label ? <div style={{ ...textStyle(44, 700, FGCOL.dim), marginTop: -8 }}>{yv.label}</div> : null}
              </div>
            </div>
          );
        })}
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1540, height: 380, background: "linear-gradient(180deg, transparent, rgba(2,4,10,0.9))" }} />
    </div>
  );
};

// -------------------------------------------------------------------------------------------------- count up
/** big number counting up with ticks (sound handled by the mixer), unit + label after it lands */
export const FgCountUp: React.FC<{ durationSec: number; to: number; from?: number; at?: number; dur?: number; unit?: string; label?: string; labelAt?: number; indian?: boolean }> = ({
  to, from = 0, at = 0.15, dur = 1.1, unit, label, labelAt, indian = true,
}) => {
  const t = useT();
  const p = p01(t, at, dur, Easing.out(Easing.cubic));
  const val = from + (to - from) * p;
  const pop = 1 + 0.08 * Math.sin(Math.PI * p01(t, at + dur, 0.3));
  const sh = shakeAt(t, at + dur, 8, 0.3);
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 700, display: "flex", flexDirection: "column", alignItems: "center" }}>
        <div style={{ display: "flex", alignItems: "baseline", gap: 24, transform: `scale(${pop}) translate(${sh}px, 0)` }}>
          <div style={{ ...textStyle(190, 900, FGCOL.white), fontVariantNumeric: "tabular-nums", textShadow: `0 0 50px rgba(34,228,255,0.35), -4px 0 rgba(255,60,90,0.35), 4px 0 rgba(34,228,255,0.35)` }}>
            {indian ? fmtIN(val) : Math.round(val).toLocaleString("en-US")}
          </div>
          {unit ? (
            <div style={{ ...textStyle(64, 800, FGCOL.cyan), ...blurIn(t, at + dur, 0.25) }}>{unit}</div>
          ) : null}
        </div>
        {label ? (
          <div style={{ ...textStyle(56, 700, FGCOL.dim), marginTop: 30, ...blurIn(t, labelAt ?? at + dur + 0.3, 0.4) }}>{label}</div>
        ) : null}
      </div>
    </div>
  );
};

// -------------------------------------------------------------------------------------------------- SVG illustration stage
/** a line-draw illustration centered, with an optional caption on top and credit line at the bottom of the safe zone */
export const FgSVGDraw: React.FC<{ durationSec: number; ill: string; at?: number; caption?: string; captionAt?: number; credit?: string; color?: string }> = ({
  ill, at = 0.1, caption, captionAt, credit, color,
}) => {
  const t = useT();
  const p = p01(t, at, 1.2);
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 620, display: "flex", justifyContent: "center", transform: `scale(${0.9 + 0.1 * p})` }}>
        <Illustration ill={ill as never} at={at} dur={1.1} color={color} />
      </div>
      {caption ? (
        <div style={{ position: "absolute", left: 40, right: 40, top: 420, textAlign: "center" }}>
          <div style={{ ...textStyle(64, 800, FGCOL.white), ...blurIn(t, captionAt ?? at + 0.2, 0.35) }}>{caption}</div>
        </div>
      ) : null}
      {credit ? (
        <div style={{ position: "absolute", left: 0, right: 0, top: 1458, textAlign: "center", ...textStyle(24, 400, FGCOL.dim), opacity: 0.85 }}>{credit}</div>
      ) : null}
    </div>
  );
};

// -------------------------------------------------------------------------------------------------- photo (Ken Burns)
/** full-bleed historical photo: Ken Burns zoom/pan, grain/scanlines/halftone, caption + small credit line */
export const FgPhoto: React.FC<{
  durationSec: number; src: string; credit?: string; caption?: { text: string; at: number }; torn?: boolean;
  fx?: FxName[]; z0?: number; z1?: number; panX?: number; panY?: number; bw?: number; sepia?: number; glitch?: boolean;
}> = ({ src, credit, caption, torn = false, fx = ["grain"], z0 = 1.08, z1 = 1.2, panX = 0, panY = 0, bw = false, sepia = 0 }) => {
  const t = useT();
  const D = useVideoConfig().durationInFrames / useVideoConfig().fps;
  const p = interpolate(t, [0, D], [0, 1]);
  const z = z0 + (z1 - z0) * p;
  const px = panX * (p - 0.5) * 2;
  const py = panY * (p - 0.5) * 2;
  const rot = torn ? -1.6 : 0;
  return (
    <div style={{ position: "absolute", inset: 0, overflow: "hidden", background: "#000" }}>
      <div style={{ position: "absolute", inset: 0, transform: `scale(${z}) translate(${px}px, ${py}px) rotate(${rot}deg)` }}>
        <Img
          src={staticFile(src)}
          style={{ width: "100%", height: "100%", objectFit: "cover", filter: `saturate(${bw ? 0 : 0.9}) ${sepia ? `sepia(${sepia})` : ""} contrast(1.06)` }}
        />
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(2,4,10,0.35), transparent 30%, transparent 62%, rgba(2,4,10,0.6))" }} />
        <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 45%, transparent 55%, rgba(2,4,10,0.5))" }} />
      </div>
      <FxOverlay fx={fx} />
      {caption ? (
        <div style={{ position: "absolute", left: 50, right: 50, top: 1230 }}>
          <div
            style={{
              ...textStyle(62, 900, FGCOL.white),
              textShadow: "0 3px 24px rgba(0,0,0,0.9)",
              background: "rgba(5,7,15,0.55)",
              borderRadius: 20,
              padding: "20px 30px",
              ...blurIn(t, caption.at, 0.35),
            }}
          >
            {caption.text}
          </div>
        </div>
      ) : null}
      {credit ? (
        <div style={{ position: "absolute", left: 0, right: 0, top: 1458, textAlign: "center", ...textStyle(22, 400, "rgba(245,248,255,0.75)"), textShadow: "0 2px 10px rgba(0,0,0,0.9)" }}>
          {credit}
        </div>
      ) : null}
    </div>
  );
};

// -------------------------------------------------------------------------------------------------- B-roll video
/** stock clip, full-bleed, with optional caption */
export const FgBRoll: React.FC<{ durationSec: number; src: string; startSec?: number; caption?: { text: string; at: number }; credit?: string }> = ({
  src, startSec = 0, caption, credit,
}) => {
  const t = useT();
  const { fps } = useVideoConfig();
  return (
    <div style={{ position: "absolute", inset: 0, overflow: "hidden", background: "#000" }}>
      <OffthreadVideo
        src={staticFile(src)}
        muted
        startFrom={Math.round(startSec * fps)}
        style={{ width: "100%", height: "100%", objectFit: "cover", transform: "scale(1.04)" }}
      />
      <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(2,4,10,0.4), transparent 35%, transparent 60%, rgba(2,4,10,0.65))" }} />
      <FxOverlay fx={["grain"]} />
      {caption ? (
        <div style={{ position: "absolute", left: 50, right: 50, top: 1230 }}>
          <div style={{ ...textStyle(58, 900, FGCOL.white), textShadow: "0 3px 24px rgba(0,0,0,0.9)", ...blurIn(t, caption.at, 0.35) }}>{caption.text}</div>
        </div>
      ) : null}
      {credit ? (
        <div style={{ position: "absolute", left: 0, right: 0, top: 1458, textAlign: "center", ...textStyle(22, 400, "rgba(245,248,255,0.7)"), textShadow: "0 2px 10px rgba(0,0,0,0.9)" }}>
          {credit}
        </div>
      ) : null}
    </div>
  );
};

// -------------------------------------------------------------------------------------------------- split screen
/** then vs now split with a sweeping divider; each side an image or a big word */
export const FgSplit: React.FC<{
  durationSec: number; left: { src?: string; text?: string; label: string; at: number }; right: { src?: string; text?: string; label: string; at: number }; sweepAt?: number; vs?: boolean;
}> = ({ left, right, sweepAt = 0.05, vs = true }) => {
  const t = useT();
  const sweep = p01(t, sweepAt, 0.4, Easing.inOut(Easing.cubic));
  const half = 540 * sweep;
  const pl = p01(t, left.at, 0.3);
  const pr = p01(t, right.at, 0.3);
  const side = (s: typeof left, p: number, side: "left" | "right") => (
    <div style={{ position: "absolute", top: 300, bottom: 420, [side]: 0, width: 540, overflow: "hidden", opacity: p }}>
      {s.src ? (
        <Img src={staticFile(s.src)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${1.1})` }} />
      ) : (
        <div style={{ ...textStyle(120, 900, side === "left" ? FGCOL.amber : FGCOL.cyan), display: "flex", alignItems: "center", justifyContent: "center", height: "100%", padding: 20, textAlign: "center" }}>
          {s.text}
        </div>
      )}
      <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, background: "rgba(2,4,10,0.55)", padding: "14px 10px", textAlign: "center", ...textStyle(36, 700, FGCOL.white) }}>
        {s.label}
      </div>
    </div>
  );
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <div style={{ position: "absolute", left: 540 - half, top: 300, bottom: 420, width: 2 * half, background: "linear-gradient(90deg, rgba(255,176,32,0.25), rgba(34,228,255,0.25))", overflow: "hidden" }}>
        <div style={{ position: "absolute", inset: 0, display: "flex" }}>
          <div style={{ flex: 1, position: "relative" }}>{side(left, pl, "left")}</div>
          <div style={{ flex: 1, position: "relative" }}>{side(right, pr, "right")}</div>
        </div>
        <div style={{ position: "absolute", left: "50%", top: 0, bottom: 0, width: 6, background: `linear-gradient(180deg, ${FGCOL.cyan}, ${FGCOL.amber})`, boxShadow: "0 0 24px rgba(34,228,255,0.8)" }} />
        {vs ? (
          <div
            style={{
              position: "absolute",
              left: "50%",
              top: "44%",
              ...textStyle(52, 900, FGCOL.white),
              background: "rgba(2,4,10,0.85)",
              border: `3px solid ${FGCOL.cyan}`,
              borderRadius: 60,
              padding: "14px 26px",
              ...blurIn(t, sweepAt + 0.25, 0.2),
              transform: `translate(-50%,-50%) translateY(${(1 - p01(t, sweepAt + 0.25, 0.2)) * 12}px)`,
            }}
          >
            VS
          </div>
        ) : null}
      </div>
    </div>
  );
};

// -------------------------------------------------------------------------------------------------- list pops
/** chips/keywords popping one by one on their spoken times */
export const FgListPops: React.FC<{ durationSec: number; title?: string; titleAt?: number; items: { text: string; at: number; hot?: boolean }[]; layout?: "stack" | "grid" }> = ({
  title, titleAt = 0.1, items, layout = "stack",
}) => {
  const t = useT();
  return (
    <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 34, paddingBottom: 300 }}>
      {title ? <div style={{ ...textStyle(68, 900, FGCOL.white), ...blurIn(t, titleAt, 0.35) }}>{title}</div> : null}
      <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 26, maxWidth: 940 }}>
        {items.map((it, i) => {
          const p = p01(t, it.at, 0.3, Easing.out(Easing.back(2.2)));
          const sh = shakeAt(t, it.at + 0.3, 7, 0.28);
          return (
            <div
              key={i}
              style={{
                ...textStyle(56, 800, it.hot ? FGCOL.amber : FGCOL.white),
                background: it.hot ? "rgba(255,176,32,0.12)" : "rgba(11,21,38,0.92)",
                border: `3px solid ${it.hot ? FGCOL.amber : "rgba(34,228,255,0.55)"}`,
                borderRadius: 24,
                padding: "18px 34px",
                opacity: p,
                transform: `scale(${p}) translate(${sh}px, ${sh * 0.4}px)`,
                boxShadow: it.hot ? `0 0 ${34 * p}px rgba(255,176,32,${0.4 * p})` : `0 0 ${34 * p}px rgba(34,228,255,${0.30 * p})`,
                ...(layout === "grid" ? { minWidth: 280, textAlign: "center" as const } : {}),
              }}
            >
              {it.text}
            </div>
          );
        })}
      </div>
    </div>
  );
};

// -------------------------------------------------------------------------------------------------- matrix block
/** dominant code-rain with one huge word in the middle (Enigma / binary beats) */
export const FgMatrix: React.FC<{ durationSec: number; word: string; at?: number; sub?: string; subAt?: number }> = ({ word, at = 0.2, sub, subAt }) => {
  const t = useT();
  const p = p01(t, at, 0.3, Easing.out(Easing.quad));
  const sh = shakeAt(t, at + 0.3, 12, 0.35);
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <Backdrop variant="rain" />
      <div style={{ position: "absolute", left: 0, right: 0, top: 780, textAlign: "center", opacity: p, transform: `scale(${interpolate(p, [0, 1], [1.6, 1])}) translate(${sh}px, ${sh * 0.4}px)`, filter: `blur(${(1 - p) * 10}px)` }}>
        <div style={{ ...textStyle(150, 900, FGCOL.cyan), textShadow: `0 0 70px rgba(34,228,255,0.6), -5px 0 rgba(255,60,90,0.45), 5px 0 rgba(255,176,32,0.45)` }}>{word}</div>
      </div>
      {sub ? (
        <div style={{ position: "absolute", left: 0, right: 0, top: 1010, textAlign: "center" }}>
          <div style={{ ...textStyle(54, 700, FGCOL.white), ...blurIn(t, subAt ?? at + 0.4, 0.35) }}>{sub}</div>
        </div>
      ) : null}
    </div>
  );
};

// -------------------------------------------------------------------------------------------------- end card (CTA)
/** the punchy ending: recap line + a big FOLLOW button that pulses (no loop) */
export const FgEndCard: React.FC<{ durationSec: number; lines: { text: string; at: number; size?: number; color?: string }[]; cta: string; ctaAt: number }> = ({
  lines, cta, ctaAt,
}) => {
  const t = useT();
  const pulse = 1 + 0.045 * Math.sin((t - ctaAt) * 9);
  const p = p01(t, ctaAt, 0.32, Easing.out(Easing.back(2)));
  return (
    <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 38, paddingBottom: 240 }}>
      {lines.map((l, i) => (
        <div key={i} style={{ ...textStyle(l.size ?? 84, 900, l.color ?? FGCOL.white), textAlign: "center", maxWidth: 960, ...blurIn(t, l.at, 0.35) }}>
          {l.text}
        </div>
      ))}
      <div
        style={{
          marginTop: 30,
          ...textStyle(72, 900, "#05070F"),
          background: `linear-gradient(90deg, ${FGCOL.cyan}, ${FGCOL.amber})`,
          borderRadius: 80,
          padding: "26px 84px",
          opacity: p,
          transform: `scale(${pulse * p})`,
          boxShadow: `0 0 ${70 * p}px rgba(34,228,255,${0.55 * p})`,
        }}
      >
        {cta}
      </div>
    </div>
  );
};

// -------------------------------------------------------------------------------------------------- registry

// eslint-disable-next-line @typescript-eslint/no-explicit-any
const BLOCKS: Record<string, React.FC<any>> = {
  FgHookTitle,
  FgKinetic,
  FgYearSlam,
  FgTimeline,
  FgCountUp,
  FgSVGDraw,
  FgPhoto,
  FgBRoll,
  FgSplit,
  FgListPops,
  FgMatrix,
  FgEndCard,
};

export type Shot = {
  id: string;
  start: number;
  end: number;
  block: string;
  bg?: BackdropVariant;
  cam?: CamMove;
  glitch?: boolean;
  fx?: FxName[];
  props?: Record<string, unknown>;
};

export const getBlock = (name: string) => {
  const B = BLOCKS[name];
  if (!B) throw new Error(`unknown Fg block "${name}"`);
  return B;
};

export { Glitch, CameraMove, Backdrop, FxOverlay, FG_FONTS, rand, W };
