# KisanRates daily Short: 4 crops x 5 Hadoti mandis. Usage: python3 hadoti.py DATA_DIR YYYY-MM-DD OUT_DIR
import json, sys, os, subprocess, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from kokoro_onnx import Kokoro
DATA, DAY, OUT = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(OUT, exist_ok=True)
M = {'Ramganjmandi APMC':'रामगंजमंडी','Kota APMC':'कोटा','Baran APMC':'बारां','Bundi APMC':'बूंदी','Khanpur APMC':'खानपुर'}
C = [('Corriander seed','धनिया'),('Soyabean','सोयाबीन'),('Garlic','लहसुन'),('Mustard','सरसों')]
MONTHS = "जनवरी फ़रवरी मार्च अप्रैल मई जून जुलाई अगस्त सितंबर अक्टूबर नवंबर दिसंबर".split()
y, m, d = map(int, DAY.split('-')); DATE = f"{d} {MONTHS[m-1]} {y}"; SAY_DATE = f"{U_d} {MONTHS[m-1]}" if False else None
rows = json.load(open(f"{DATA}/{DAY}.json"))
P = {}
for r in rows:
    if r[0]=='Rajasthan' and r[2] in M:
        for en, hi in C:
            if r[3]==en: P.setdefault(hi,{})[M[r[2]]] = max(P.get(hi,{}).get(M[r[2]],0), r[8])
crops = [(hi, P[hi]) for _, hi in C if len(P.get(hi,{})) >= 2]
if not crops: sys.exit("not enough mandis reported")

# --- Hindi number words for the voice (lakh-free, up to 99,999) ---
U = "शून्य एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उन्यासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे".split()
def words(n):
    n = int(round(n / 10.0) * 10); out = []
    if n >= 1000: out.append(U[n//1000] + " हज़ार"); n %= 1000
    if n >= 100: out.append(U[n//100] + " सौ"); n %= 100
    if n: out.append(U[n])
    return " ".join(out) or U[0]
inr = lambda n: "₹" + format(int(round(n)), ",")

# --- scenes: hook, one per crop, end ---
best = {hi: max(v.items(), key=lambda kv: kv[1]) for hi, v in crops}
hook_crop = crops[0][0]; hm, hv = best[hook_crop]
lines = [("hook", f"हाड़ौती मंडी भाव, {U[d]} {MONTHS[m-1]}। {hook_crop} सबसे महंगा {hm} में, {words(hv)} रुपये।")]
for hi, v in crops:
    bm, bv = best[hi]; others = sorted(v.items(), key=lambda kv: -kv[1])[1:3]
    lines.append((hi, f"{hi}: {bm} {words(bv)}, " + ", ".join(f"{m} {words(p)}" for m, p in others) + "।"))
lines.append(("end", "पाँच मंडियों के भाव, रोज़ सुबह नौ बजे। सब देखें किसान रेट्स डॉट कॉम पर।"))

W, H = 1080, 1920
G, G2, MUS, CH, INK, GREY = "#12402a", "#0b2e1d", "#f2c230", "#f4f1e6", "#c9d8cc", "#6f8a78"
def F(s, w="Bold"): return ImageFont.truetype(f"/usr/share/fonts/truetype/google-fonts/Poppins-{w}.ttf", s, layout_engine=ImageFont.Layout.RAQM)
def ctr(d, t, yy, f, col): d.text(((W - d.textlength(t, font=f)) / 2, yy), t, font=f, fill=col)
def base():
    im = Image.new("RGB", (W, H), G); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 230), fill=G2); d.rectangle((0, 230, W, 240), fill=MUS)
    d.rounded_rectangle((60, 70, 140, 150), 10, fill=MUS)
    for yy in (95, 118): d.line((78, yy, 122, yy), fill=G, width=7)
    d.text((165, 58), "KisanRates · हाड़ौती मंडी भाव", font=F(50), fill=MUS)
    d.text((168, 140), f"{DATE} · ₹ प्रति क्विंटल (औसत भाव)", font=F(32, "Medium"), fill=INK)
    d.rectangle((0, H - 130, W, H), fill=G2); ctr(d, "kisanrates.com", H - 100, F(44), MUS)
    return im, d
def frame(key):
    im, d = base()
    if key == "hook":
        ctr(d, f"{hook_crop} सबसे महंगा", 430, F(66, "Medium"), CH)
        ctr(d, hm, 560, F(130), CH); ctr(d, inr(hv), 740, F(190), MUS)
        ctr(d, "5 मंडियाँ: " + " · ".join(M.values()), 1060, F(40, "Medium"), INK)
        ctr(d, " · ".join(hi for hi, _ in crops), 1140, F(52), CH)
    elif key == "end":
        ctr(d, "5 मंडियों के भाव", 500, F(80), CH); ctr(d, "रोज़ सुबह 9 बजे", 610, F(64, "Medium"), INK)
        d.rounded_rectangle((90, 760, W - 90, 960), 40, fill=MUS); ctr(d, "kisanrates.com", 805, F(92), G)
        ctr(d, "Subscribe करें · KisanRates", 1100, F(60), CH)
        ctr(d, "भाव फ़सल की गुणवत्ता के अनुसार बदलते हैं।", 1300, F(38, "Medium"), INK)
        ctr(d, "स्रोत: Agmarknet, भारत सरकार", 1360, F(38, "Medium"), INK)
    else:
        v = dict(crops)[key]; items = sorted(v.items(), key=lambda kv: -kv[1])
        ctr(d, f"{key} कहाँ बेचें?", 320, F(84), CH)
        lo = min(p for _, p in items) * 0.9; hi_ = max(p for _, p in items); yy = 520
        for i, (mn, p) in enumerate(items):
            d.text((80, yy), mn, font=F(54), fill=CH)
            w = int(220 + (p - lo) / (hi_ - lo or 1) * (W - 160 - 220)); col = MUS if i == 0 else GREY
            d.rounded_rectangle((80, yy + 85, 80 + w, yy + 160), 16, fill=col)
            t = inr(p); f = F(52); tw = d.textlength(t, font=f)
            d.text((80 + w - tw - 22, yy + 92), t, font=f, fill=G if i == 0 else CH)
            yy += 215
        if len(items) > 1:
            gap = items[0][1] - items[1][1]
            if 50 <= gap <= 0.12 * items[1][1]: ctr(d, f"{items[0][0]} में ₹{int(round(gap)):,} ज़्यादा", 1620, F(64), MUS)
            elif gap > 0.12 * items[1][1]: ctr(d, "बड़ा अंतर: माल की क्वालिटी भी देखें", 1620, F(52), INK)   # big gaps are usually quality, not a better mandi
    p = f"{OUT}/{key}.png"; im.save(p); return p

TTS = os.environ.get("KR_TTS", "/home/claude/fc2027/one/tts"); MODEL = next(p for p in (f"{TTS}/kokoro.onnx", f"{TTS}/kokoro-v1.0.int8.onnx") if os.path.exists(p)); K = Kokoro(MODEL, f"{TTS}/voices-v1.0.bin")
parts = []
for i, (key, text) in enumerate(lines):
    png = frame(key); a, sr = K.create(text, voice="hf_alpha", speed=1.1, lang="hi")
    wav = f"{OUT}/{i}.wav"; sf.write(wav, a, sr); dur = round(len(a) / sr + 0.6, 2)
    tmp, mp4 = f"{OUT}/tmp_{i}.mp4", f"{OUT}/p{i}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", png, "-i", wav, "-filter_complex",
        f"[0]format=yuv420p,loop=-1:1,trim=duration={dur},fade=t=in:d=0.2[v];[1]apad,atrim=duration={dur}[a]",
        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p",
        "-r", "30", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2", tmp], check=True)
    os.replace(tmp, mp4); parts.append(mp4); print(key, dur, "|", text)
open(f"{OUT}/list.txt", "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
final = f"{OUT}/KisanRates_Hadoti_{DAY}.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-c", "copy", final], check=True)
print(final)
