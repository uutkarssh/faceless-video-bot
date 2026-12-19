"""History of Computers (Hindi) — the shot plan.
Every visual matches the exact spoken line (times from transcript.json); cuts every ~1.0-1.6 s,
each shot >= 0.75 s, nothing important in the top 250 px / bottom 400 px, 4-6 glitch cuts,
a dedicated timeline block (1822 1946 1947 1971 1981 1991 2007), counters for the big numbers,
line-draw SVG illustrations for the machines, and real photos (Ken Burns + grain) where we have them.
Run: python3 work/history-of-computers/build.py
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import plan
from plan import shot

SLUG = "history-of-computers"
plan.setup(SLUG, fps=30)
DUR = 96.5

MEDIA = json.loads((plan.ROOT / "public" / "reels" / SLUG / "media.json").read_text()) if (plan.ROOT / "public" / "reels" / SLUG / "media.json").exists() else {}
has = lambda a: a in MEDIA
img = lambda a: MEDIA[a]["file"]
def credit(a, what="Photo"):
    m = MEDIA[a]
    src = (m.get("source") or m.get("page") or "")
    dom = "Wikimedia Commons" if "wikimedia" in src else ("Pixabay" if "pixabay" in src or "pixabay" in (m.get("url") or "") else "source")
    author = re.sub(r"(Unknown author)+", "Unknown author", str(m.get("author")))[:28]
    return f"{what}: {author} • {str(m.get('license'))[:34]} • {dom}"

OLD_FX = ["grain", "scanlines"]
NEW_FX = ["grain"]

S = []

# ===================================================================== BEAT 1 — HOOK (0-14.2)
S.append(shot("H1", "FgHookTitle", 0.0, 2.05, bg="particles", cam="none",
              words=[{"text": "साल", "at": 0.05}, {"text": "1946", "at": 0.50}],
              sub={"text": "computer की कहानी", "at": 1.30}))
S.append(shot("H2", "FgKinetic", 2.05, 4.12, bg="particles",
              lines=[{"words": [{"text": w, "at": t} for w, t in
                                [("दुनिया", 2.08), ("का", 2.48), ("पहला", 2.68)]], "mode": "rise", "size": 66},
                     {"words": [{"text": w, "at": t} for w, t in
                                [("electronic", 3.00), ("computer", 3.48)]], "mode": "rise", "size": 66, "color": "#22E4FF"}]))
S.append(shot("H3", "FgKinetic", 4.12, 6.90, bg="rain", cam="whipL", glitch=True,
              lines=[{"words": [{"text": "ENIAC", "at": 4.15}], "mode": "slam", "size": 150, "color": "#22E4FF"}]))
S.append(shot("H4", "FgCountUp", 6.90, 7.92, bg="particles", cam="pullOut",
              to=30, at=6.95, dur=0.6, unit="टन", label=None))
S.append(shot("H5", "FgKinetic", 7.92, 9.62, bg="grid",
              lines=[{"words": [{"text": w, "at": t} for w, t in [("पूरा", 7.95), ("कमरा", 8.15), ("जितना", 8.35), ("बड़ा", 8.50)]],
                      "mode": "slideL", "size": 78}]))
S.append(shot("H6", "FgSplit", 9.62, 11.42, bg="grid", cam="none",
              left=({"src": img("eniac"), "label": "ENIAC (1946)", "at": 9.70} if has("eniac")
                    else {"text": "कमरा", "label": "ENIAC 1946", "at": 9.70}),
              right={"src": img("smartphone_modern"), "label": "आपका phone", "at": 10.30},
              sweepAt=9.68, vs=True))
S.append(shot("H7", "FgKinetic", 11.42, 12.52, bg="grid", cam="drift",
              lines=[{"words": [{"text": w, "at": t} for w, t in [("करोड़ों", 11.45), ("गुना", 11.75), ("ताकतवर!", 12.05)]],
                      "mode": "slam", "size": 96, "color": "#FFB020"}]))
S.append(shot("H8", "FgKinetic", 12.52, 14.18, bg="grid", cam="whipR",
              lines=[{"words": [{"text": w, "at": t} for w, t in [("चलिए", 12.60), ("देखते", 12.85), ("हैं", 13.10)]],
                      "mode": "rise", "size": 54, "color": "#8FA3C2"},
                     {"words": [{"text": w, "at": t} for w, t in [("computer", 13.35), ("की", 13.55), ("पूरी", 13.70), ("कहानी", 13.90)]],
                      "mode": "rise", "size": 54}]))

# ===================================================================== BEAT 2 — ABACUS & PASCAL (14.2-23.3)
S.append(shot("A1", "FgKinetic", 14.18, 16.22, bg="grid",
              lines=[{"words": [{"text": w, "at": t} for w, t in [("हज़ारों", 14.22), ("साल", 14.75), ("पहले", 14.95)]],
                      "mode": "rise", "size": 62},
                     {"words": [{"text": w, "at": t} for w, t in [("गणना", 15.30), ("शुरू", 15.58), ("हुई", 15.88)]],
                      "mode": "rise", "size": 62, "color": "#22E4FF"}]))
S.append(shot("A2", "FgSVGDraw", 16.22, 18.24, bg="particles", cam="pushIn",
              ill="abacus", at=0.10, caption="ऐबेकस", captionAt=0.12,
              credit=credit("abacus") if has("abacus") else None))
S.append(shot("A3", "FgKinetic", 18.24, 19.32, bg="grid", cam="whipR",
              lines=[{"words": [{"text": w, "at": t} for w, t in [("मनके", 18.30), ("गिनकर", 18.60), ("जोड़-घटाव", 18.85)]],
                      "mode": "slideR", "size": 62}]))
S.append(shot("A4", "FgYearSlam", 19.32, 21.10, bg="particles", cam="none", fx=["leak"],
              year="1642", at=0.10, label="Pascal की calculator", labelAt=1.05))
S.append(shot("A5", "FgSVGDraw", 21.10, 23.32, bg="grid",
              ill="gear", at=0.10, caption="mechanical calculator", captionAt=0.25))

# ===================================================================== BEAT 3 — BABBAGE & ADA (23.3-36.4)
S.append(shot("B1", "FgYearSlam", 23.32, 24.50, bg="particles", cam="none",
              year="1822", at=0.05, label="Charles Babbage", labelAt=1.05))
if has("babbage"):
    S.append(shot("B2", "FgPhoto", 24.50, 26.30, cam="pushIn", fx=OLD_FX, bw=True, sepia=0.25,
                  src=img("babbage"), credit=credit("babbage"), z0=1.10, z1=1.22, panX=-30,
                  caption={"text": "Charles Babbage", "at": 0.15}))
else:
    S.append(shot("B2", "FgKinetic", 24.50, 26.30, bg="grid",
                  lines=[{"words": [{"text": w, "at": t} for w, t in [("Charles", 24.55), ("Babbage", 24.85)]], "mode": "slam", "size": 88}]))
S.append(shot("B3", "FgKinetic", 26.30, 27.62, bg="grid", cam="whipL",
              lines=[{"words": [{"text": w, "at": t} for w, t in [("Difference", 26.35), ("Engine", 26.60), ("का", 26.95), ("idea", 27.05)]],
                      "mode": "slideL", "size": 62}]))
S.append(shot("B4", "FgYearSlam", 27.62, 29.20, bg="particles", cam="none",
              year="1837", at=0.08, label="Analytical Engine", labelAt=1.05))
if has("difference_engine"):
    S.append(shot("B5", "FgPhoto", 29.20, 32.02, cam="pushIn", fx=OLD_FX, sepia=0.3, torn=True,
                  src=img("difference_engine"), credit=credit("difference_engine"), z0=1.06, z1=1.18, panX=40,
                  caption={"text": "modern computer का जनक", "at": 1.10}))
else:
    S.append(shot("B5", "FgSVGDraw", 29.20, 32.02, bg="particles",
                  ill="gear", at=0.10, caption="modern computer का जनक", captionAt=1.05))
if has("ada"):
    S.append(shot("B6", "FgPhoto", 32.02, 33.92, cam="pullOut", fx=OLD_FX, bw=True, sepia=0.25,
                  src=img("ada"), credit=credit("ada"), z0=1.12, z1=1.04, panY=30,
                  caption={"text": "Ada Lovelace", "at": 0.15}))
else:
    S.append(shot("B6", "FgKinetic", 32.02, 33.92, bg="particles",
                  lines=[{"words": [{"text": w, "at": t} for w, t in [("Ada", 32.10), ("Lovelace", 32.40)]], "mode": "slam", "size": 88}]))
S.append(shot("B7", "FgKinetic", 33.92, 35.12, bg="rain", cam="pushIn",
              lines=[{"words": [{"text": w, "at": t} for w, t in [("दुनिया", 33.95), ("की", 34.20), ("पहली", 34.40), ("program", 34.60)]],
                      "mode": "slam", "size": 66, "color": "#22E4FF"}]))
S.append(shot("B8", "FgKinetic", 35.12, 36.42, bg="rain", cam="whipL",
              lines=[{"words": [{"text": w, "at": t} for w, t in [("पहली", 35.15), ("programmer!", 35.40)]],
                      "mode": "slam", "size": 96, "color": "#FFB020"}]))

# ===================================================================== BEAT 4 — TURING & ENIGMA (36.4-43.6)
S.append(shot("T1", "FgKinetic", 36.42, 38.02, bg="grid", cam="whipL", glitch=True,
              lines=[{"words": [{"text": w, "at": t} for w, t in [("दूसरे", 36.45), ("विश्व", 36.75), ("युद्ध", 37.15)]],
                      "mode": "slam", "size": 80, "color": "#FFB020"}]))
if has("turing"):
    S.append(shot("T2", "FgPhoto", 38.02, 39.72, cam="pushIn", fx=OLD_FX, bw=True, sepia=0.2,
                  src=img("turing"), credit=credit("turing"), z0=1.08, z1=1.2, panX=-40,
                  caption={"text": "Alan Turing", "at": 0.15}))
else:
    S.append(shot("T2", "FgKinetic", 38.02, 39.72, bg="particles",
                  lines=[{"words": [{"text": w, "at": t} for w, t in [("Alan", 38.10), ("Turing", 38.45)]], "mode": "slam", "size": 88}]))
S.append(shot("T3", "FgMatrix", 39.72, 41.92, bg="rain", cam="none",
              word="Enigma", at=0.20, sub="गुप्त code — तोड़ दिया!", subAt=1.20))
if has("enigma"):
    S.append(shot("T4", "FgPhoto", 41.92, 43.62, cam="pushIn", fx=OLD_FX, sepia=0.25,
                  src=img("enigma"), credit=credit("enigma"), z0=1.10, z1=1.24, panX=50,
                  caption={"text": "computer science की नींव", "at": 0.30}))
else:
    S.append(shot("T4", "FgKinetic", 41.92, 43.62, bg="rain",
                  lines=[{"words": [{"text": w, "at": t} for w, t in [("computer", 42.00), ("science", 42.40), ("की", 42.70), ("नींव", 42.85), ("रखी", 43.10)]],
                          "mode": "rise", "size": 62}]))

# ===================================================================== BEAT 5 — ENIAC NUMBERS (43.6-50.7)
if has("eniac"):
    S.append(shot("E1", "FgPhoto", 43.62, 45.02, cam="pushIn", fx=OLD_FX, glitch=True, sepia=0.2, torn=True,
                  src=img("eniac"), credit=credit("eniac"), z0=1.08, z1=1.16,
                  caption={"text": "ENIAC", "at": 0.20}))
else:
    S.append(shot("E1", "FgKinetic", 43.62, 45.02, bg="rain", glitch=True,
                  lines=[{"words": [{"text": "ENIAC", "at": 0.15}], "mode": "slam", "size": 120, "color": "#22E4FF"}]))
S.append(shot("E2", "FgCountUp", 45.02, 46.98, bg="particles",
              to=17000, at=0.10, dur=1.1, unit="tubes", label="vacuum tubes!", labelAt=1.35))
S.append(shot("E3", "FgCountUp", 46.98, 49.18, bg="grid", cam="pullOut",
              to=70000, at=0.10, dur=0.9, unit="resistors", label="70 हज़ार resistors", labelAt=1.15))
if has("vacuum_tube"):
    S.append(shot("E4", "FgPhoto", 49.18, 50.72, cam="pushIn", fx=OLD_FX, sepia=0.15,
                  src=img("vacuum_tube"), credit=credit("vacuum_tube"), z0=1.15, z1=1.28,
                  caption={"text": "पूरा कमरा खा गया!", "at": 0.25}))
else:
    S.append(shot("E4", "FgSVGDraw", 49.18, 50.72, bg="particles", color="#FFB020",
                  ill="vacuum", at=0.08, caption="पूरा कमरा खा गया!", captionAt=0.30))

# ===================================================================== BEAT 6 — TRANSISTOR & CHIP (50.7-64.6)
S.append(shot("R1", "FgKinetic", 50.72, 51.92, bg="rain", cam="whipR", glitch=True,
              lines=[{"words": [{"text": w, "at": t} for w, t in [("फिर", 50.75), ("revolution!", 50.95)]],
                      "mode": "slam", "size": 100, "color": "#FFB020"}]))
S.append(shot("R2", "FgYearSlam", 51.92, 54.12, bg="particles", cam="none",
              year="1947", at=0.05, label="Bell Labs — transistor जन्मा", labelAt=1.00))
if has("transistor"):
    S.append(shot("R3", "FgPhoto", 54.12, 55.02, cam="pushIn", fx=NEW_FX,
                  src=img("transistor"), credit=credit("transistor"), z0=1.18, z1=1.30, panY=-30))
else:
    S.append(shot("R3", "FgSVGDraw", 54.12, 55.02, bg="grid",
                  ill="transistor", at=0.05, caption=None))
S.append(shot("R4", "FgListPops", 55.02, 57.62, bg="grid", cam="pushIn",
              title="transistor = ", titleAt=0.10,
              items=[{"text": "छोटा", "at": 0.15}, {"text": "सस्ता", "at": 0.75}, {"text": "भरोसेमंद!", "at": 1.45, "hot": True}]))
S.append(shot("R5", "FgYearSlam", 57.62, 59.72, bg="particles", cam="none",
              year="1958", at=0.05, label="integrated circuit", labelAt=0.95))
S.append(shot("R6", "FgYearSlam", 59.72, 61.32, bg="particles", cam="none",
              year="1971", at=0.05, label="Intel 4004", labelAt=1.10))
if has("intel4004"):
    S.append(shot("R7", "FgPhoto", 61.32, 63.72, cam="pushIn", fx=NEW_FX,
                  src=img("intel4004"), credit=credit("intel4004"), z0=1.16, z1=1.28,
                  caption={"text": "पूरा computer एक चिप पर!", "at": 1.15}))
else:
    S.append(shot("R7", "FgSVGDraw", 61.32, 63.72, bg="particles",
                  ill="chip", at=0.10, caption="पूरा computer एक चिप पर!", captionAt=1.10))

# ===================================================================== BEAT 7 — PERSONAL COMPUTERS (64.6-70.4)
S.append(shot("P1", "FgYearSlam", 63.72, 66.02, bg="particles", cam="none",
              year="1981", at=0.55, label="IBM PC • Apple", labelAt=1.75))
if has("ibm_pc"):
    S.append(shot("P2", "FgPhoto", 66.02, 68.32, cam="pushIn", fx=NEW_FX,
                  src=img("ibm_pc"), credit=credit("ibm_pc"), z0=1.08, z1=1.2, panX=-30,
                  caption={"text": "computer अब घर-घर", "at": 0.80}))
elif has("apple2"):
    S.append(shot("P2", "FgPhoto", 66.02, 68.32, cam="pushIn", fx=NEW_FX,
                  src=img("apple2"), credit=credit("apple2"), z0=1.08, z1=1.2, panX=-30,
                  caption={"text": "computer अब घर-घर", "at": 0.80}))
else:
    S.append(shot("P2", "FgKinetic", 66.02, 68.32, bg="grid",
                  lines=[{"words": [{"text": w, "at": t} for w, t in [("computer", 66.10), ("अब", 66.60), ("घर-घर!", 67.00)]],
                          "mode": "slam", "size": 90, "color": "#22E4FF"}]))
if has("apple2"):
    S.append(shot("P3", "FgPhoto", 68.32, 70.42, cam="whipR", fx=NEW_FX,
                  src=img("apple2"), credit=credit("apple2"), z0=1.06, z1=1.18, panX=40,
                  caption={"text": "Microsoft का software हर जगह", "at": 0.55}))
else:
    S.append(shot("P3", "FgKinetic", 68.32, 70.42, bg="rain", cam="whipR",
                  lines=[{"words": [{"text": w, "at": t} for w, t in [("Microsoft", 68.40), ("का", 68.80), ("software", 69.00), ("हर", 69.35), ("जगह", 69.55)]],
                          "mode": "slideR", "size": 60, "color": "#22E4FF"}]))

# ===================================================================== BEAT 8 — WWW (70.4-76.3)
S.append(shot("N1", "FgYearSlam", 70.42, 71.92, bg="particles", cam="none",
              year="1991", at=0.05, label="World Wide Web", labelAt=0.95))
if has("berners_lee"):
    S.append(shot("N2", "FgPhoto", 71.92, 73.62, cam="pushIn", fx=NEW_FX,
                  src=img("berners_lee"), credit=credit("berners_lee"), z0=1.10, z1=1.22, panX=-30,
                  caption={"text": "Tim Berners-Lee", "at": 0.15}))
else:
    S.append(shot("N2", "FgKinetic", 71.92, 73.62, bg="grid",
                  lines=[{"words": [{"text": w, "at": t} for w, t in [("Tim", 72.00), ("Berners-Lee", 72.30)]], "mode": "slam", "size": 84}]))
if has("first_website"):
    S.append(shot("N3", "FgPhoto", 73.62, 75.00, cam="pushIn", fx=NEW_FX,
                  src=img("first_website"), credit=credit("first_website"), z0=1.05, z1=1.12, panY=-25,
                  caption={"text": "जानकारी seconds में", "at": 0.30}))
    S.append(shot("N4", "FgPhoto", 75.00, 76.32, cam="whipR", fx=NEW_FX,
                  src=img("first_website"), credit=credit("first_website"), z0=1.10, z1=1.20, panX=30,
                  caption={"text": "दुनिया भर में!", "at": 0.15}))
else:
    S.append(shot("N3", "FgSVGDraw", 73.62, 75.00, bg="particles",
                  ill="network", at=0.10, caption="जानकारी seconds में", captionAt=0.30))
    S.append(shot("N4", "FgKinetic", 75.00, 76.32, bg="particles", cam="whipR",
                  lines=[{"words": [{"text": w, "at": t} for w, t in [("दुनिया", 75.02), ("भर", 75.32), ("में!", 75.50)]],
                          "mode": "slam", "size": 90, "color": "#22E4FF"}]))

# ===================================================================== BEAT 9 — iPHONE & AI (76.3-89.9)
S.append(shot("I1", "FgYearSlam", 76.32, 78.22, bg="particles", cam="none",
              year="2007", at=0.05, label="iPhone", labelAt=0.85))
if has("phone_hand"):
    S.append(shot("I2", "FgBRoll", 78.22, 80.42, cam="none",
                  src=img("phone_hand"), startSec=1.0, credit=credit("phone_hand", "Video"),
                  caption={"text": "पूरा computer आपकी हथेली में", "at": 0.20}))
else:
    S.append(shot("I2", "FgSVGDraw", 78.22, 80.42, bg="grid",
                  ill="phone", at=0.10, caption="पूरा computer आपकी हथेली में", captionAt=0.20))
S.append(shot("I3", "FgPhoto", 80.42, 81.82, cam="pushIn", fx=NEW_FX,
              src=img("circuit_macro"), credit=credit("circuit_macro"), z0=1.12, z1=1.26, panY=-30,
              caption={"text": "आज की चिप", "at": 0.55}))
S.append(shot("I4", "FgCountUp", 81.82, 84.02, bg="particles",
              to=92, at=0.10, dur=1.0, unit="अरब", label="transistors — एक चिप में!", labelAt=1.30))
S.append(shot("I5", "FgPhoto", 84.02, 85.82, cam="pullOut", fx=NEW_FX,
              src=img("ai_neural"), credit=credit("ai_neural"), z0=1.14, z1=1.04, panX=30,
              caption={"text": "आज AI का दौर", "at": 0.30}))
S.append(shot("I6", "FgKinetic", 85.82, 87.42, bg="rain", cam="whipL", glitch=True,
              lines=[{"words": [{"text": w, "at": t} for w, t in [("ChatGPT", 85.88), ("जैसे", 86.50), ("tools", 86.85)]],
                      "mode": "slam", "size": 76, "color": "#22E4FF"}]))
S.append(shot("I7", "FgBRoll", 87.42, 89.92, cam="none",
              src=img("server_room"), startSec=2.0, credit=credit("server_room", "Video"),
              caption={"text": "करोड़ों लोग रोज़ इस्तेमाल करते हैं", "at": 0.35}))

# ===================================================================== BEAT 10 — TIMELINE RECAP + ENDING (89.9-96.5)
S.append(shot("Z1", "FgTimeline", 89.92, 91.60, bg="grid", cam="none",
              title="कमरे से जेब तक", titleAt=0.10,
              drawAt=0.05,
              years=[{"y": "1822", "label": "Babbage", "at": 0.10},
                     {"y": "1946", "label": "ENIAC", "at": 0.32},
                     {"y": "1947", "label": "transistor", "at": 0.54},
                     {"y": "1971", "label": "Intel 4004", "at": 0.76},
                     {"y": "1981", "label": "IBM PC", "at": 0.98},
                     {"y": "1991", "label": "WWW", "at": 1.20},
                     {"y": "2007", "label": "iPhone", "at": 1.42}]))
S.append(shot("Z2", "FgSplit", 91.60, 93.90, bg="grid", cam="none",
              left={"src": img("eniac"), "label": "1946: पूरा कमरा", "at": 0.10} if has("eniac")
              else {"text": "कमरा", "label": "1946: पूरा कमरा", "at": 0.10},
              right={"src": img("smartphone_modern"), "label": "आज: आपकी जेब", "at": 0.55},
              sweepAt=0.08, vs=True))
S.append(shot("Z3", "FgEndCard", 93.90, 96.50, bg="particles", cam="pushIn", glitch=True,
              lines=[{"text": "कमरे से जेब तक!", "at": 0.35, "size": 96, "color": "#22E4FF"},
                     {"text": "ऐसी कहानियाँ चाहिए?", "at": 0.75, "size": 62, "color": "#F5F8FF"}],
              cta="FOLLOW करें", ctaAt=1.55))

used = sorted({s["props"].get("src", "").split("/")[-1] for s in S if s["props"].get("src")})
print("media used:", used)
plan.build(SLUG, "History of Computers — कमरे से जेब तक (Hindi)", DUR, S)
