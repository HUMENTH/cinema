"""English words written in Devanagari the way they are pronounced (CMU Pronouncing Dictionary)."""
import re
from functools import lru_cache
from pathlib import Path

from cinema.translit import WORDS, hindi

C = dict(zip("B CH D DH F G HH JH K L M N NG P R S SH T TH V W Y Z ZH".split(), "ब च ड द फ ग ह ज क ल म न ंग प र स श ट थ व व य ज ज".split()))
V = {"AA": ("आ", "ा"), "AE": ("ऐ", "ै"), "AH": ("अ", ""), "AO": ("ऑ", "ॉ"), "AW": ("आउ", "ाउ"), "AY": ("आइ", "ाइ"), "EH": ("ए", "े"), "EY": ("ए", "े"), "IH": ("इ", "ि"), "IY": ("ई", "ी"), "OW": ("ओ", "ो"), "OY": ("ऑय", "ॉय"), "UH": ("उ", "ु"), "UW": ("ऊ", "ू")}
HINDI = set("ka ki ke ko se mein hai hain aur ek do main man hum tum dil jaan pyar ishq raja rani ram sita maa baap ghar sher dev kal aaj jai hari om meri mera tera teri na nahi kya kyun yeh woh bhai dulhan pati patni desh raat din".split())


def say(word, phones):
    out, cons, ph = "", False, [p.rstrip("012") for p in phones]
    for i, p in enumerate(ph):
        nxt = ph[i + 1] if i + 1 < len(ph) else ""
        if p == "ER":
            out += ("" if cons else "अ") + "र" + ("्" if nxt in C else "")
            cons = False
        elif p == "IY" and (nxt in V or nxt == "ER"):
            out, cons = out + ("ि" if cons else "इ") + "य", True
        elif p in V:
            if p == "AA" and "o" in word:
                p = "AO"
            if p == "AH" and not nxt and cons and word.endswith("a"):
                p = "AA"
            out += ("ाय" if cons else "आय") if p == "AY" and not nxt else V[p][1 if cons else 0]
            cons = False
        elif i and nxt in C and ph[i - 1] in (*V, "ER") and ((p == "N" and nxt not in ("Y", "N", "M")) or (p == "M" and nxt in ("P", "B")) or (p == "NG" and nxt in ("K", "G"))):
            out, cons = out + "ं", False
        else:
            letter = "स" if p == "Z" and not nxt and word.endswith("s") else C[p]
            out += ("्" if cons and p != "NG" else "") + letter
            cons = True
    return out


@lru_cache(maxsize=1)
def table():
    out = {}
    for line in (Path(__file__).parent / "data" / "pron.tsv").read_text(encoding="utf-8").splitlines():
        k, v = line.split("\t")
        out[k] = v
    return out


def lookup(w):
    """Dictionary pronunciation, also for stem+suffix (avengers) and simple compounds."""
    t = table()
    if w in t:
        return t[w]
    for suf, add in (("s", "स"), ("rs", "र्स"), ("ers", "र्स")):
        if w.endswith(suf) and len(w) - len(suf) >= 4 and w[: -len(suf)] in t:
            return t[w[: -len(suf)]] + add
    for end in ("day", "man", "men", "girl", "boy", "land", "house", "time", "light", "night", "fall", "wood", "fire", "love", "heart"):
        if w.endswith(end) and len(w) - len(end) >= 4 and w[: -len(end)] in t:
            return t[w[: -len(end)]] + t[end]
    return None


def english(title, lang, names):
    words = re.findall("[a-z']+", title.lower())
    if lang == "en":
        return bool(words)
    if not words or any(w in HINDI or w not in table() for w in words):
        return False
    return any(w in WORDS for w in words) or (len(words) > 1 and not any(names and w in names for w in words))


def speak(title, lang=None, real=None, names=None):
    """Hindi display title: pronunciation for English titles, the real Hindi name otherwise."""
    if not english(title, lang, names):
        return (real or hindi(title, names))[:140]
    text = re.sub("[A-Za-z']+", lambda m: WORDS.get(m[0].lower()) or lookup(m[0].lower()) or hindi(m[0], names), title)
    return text.translate(str.maketrans("0123456789", "०१२३४५६७८९"))[:140]
