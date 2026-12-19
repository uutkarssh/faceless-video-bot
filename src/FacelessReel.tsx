import type React from "react";
import { AbsoluteFill, Sequence, useVideoConfig } from "remotion";
import { Backdrop, CameraMove, FxOverlay, getBlock, type Shot } from "./FgBlocks";
import { Glitch } from "./Glitch";

export type Plan = {
  meta: {
    slug: string;
    fps: number;
    durationSec: number;
    stage?: string;
    title?: string;
    voice?: string;
  };
  shots: Shot[];
};

/** one faceless reel = a list of shots; every shot plays as a Sequence with its block.
 *  Plan times are already shot-local (tools/plan.py localises every *At / at / in key).
 *  The final render is video-only; tools/sfx_mix.py lays voice + SFX + music on top. */
export const FacelessReel: React.FC<{ plan: Plan }> = ({ plan }) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ backgroundColor: plan.meta.stage ?? "#05070F" }}>
      {plan.shots.map((s) => {
        const from = Math.round(s.start * fps);
        const dur = Math.max(1, Math.round((s.end - s.start) * fps));
        return (
          <Sequence key={s.id} from={from} durationInFrames={dur} name={s.id}>
            <ShotView shot={s} dur={(s.end - s.start)} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};

const ShotView: React.FC<{ shot: Shot; dur: number }> = ({ shot, dur }) => {
  const Comp = getBlock(shot.block);
  const props = { durationSec: dur, ...(shot.props ?? {}) };
  const isPhoto = shot.block === "FgPhoto" || shot.block === "FgBRoll";
  const content = (
    <div style={{ position: "absolute", inset: 0 }}>
      {isPhoto ? null : <Backdrop variant={shot.bg ?? "grid"} />}
      <CameraMove cam={shot.cam ?? "pushIn"}>
        <Comp {...props} />
      </CameraMove>
      {isPhoto ? null : <FxOverlay fx={shot.fx} />}
    </div>
  );
  return shot.glitch ? <Glitch dur={0.24}>{content}</Glitch> : content;
};
