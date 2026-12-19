import { loadFont as loadNoto } from "@remotion/google-fonts/NotoSansDevanagari";
import { loadFont as loadMukta } from "@remotion/google-fonts/Mukta";

/** Devanagari-capable fonts ONLY (Inter/Anton/Instrument Serif have no Devanagari glyphs).
 *  Noto Sans Devanagari = body + titles (weights 400/700/900), Mukta = display/numbers. */
const noto = loadNoto("normal", { weights: ["400", "700", "900"] });
const mukta = loadMukta("normal", { weights: ["400", "600", "800"] });

export const FG_FONTS = {
  sans: `'${noto.fontFamily}', 'Mukta', sans-serif`,
  display: `'${mukta.fontFamily}', 'Noto Sans Devanagari', sans-serif`,
};
