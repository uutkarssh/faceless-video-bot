import { Composition, Folder } from "remotion";
import { FacelessReel } from "./FacelessReel";
import { REELS } from "./reels";

/** every reel in src/reels/<slug>/editPlan.json shows up as FG-<slug> (run tools/register.py after adding one) */
export const RemotionRoot: React.FC = () => (
  <Folder name="Faceless">
    {Object.entries(REELS).map(([slug, r]) => (
      <Composition
        key={slug}
        id={`FG-${slug.replace(/_/g, "-")}`}
        component={FacelessReel}
        durationInFrames={Math.max(1, Math.round(r.plan.meta.durationSec * r.plan.meta.fps))}
        fps={r.plan.meta.fps}
        width={1080}
        height={1920}
        defaultProps={{ plan: r.plan }}
      />
    ))}
  </Folder>
);
