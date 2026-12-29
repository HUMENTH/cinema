import re
import frappe

C = dict(zip("chh ksh ch kh gh jh th dh ph bh sh ck b c d f g h j k l m n p q r s t v w x y z".split(), "छ क्ष च ख घ झ थ ध फ भ श क ब क द फ ग ह ज क ल म न प क र स त व व क्स य ज".split()))
V = {"aa": ("आ", "ा"), "ee": ("ई", "ी"), "oo": ("ऊ", "ू"), "ai": ("ऐ", "ै"), "au": ("औ", "ौ"), "ou": ("औ", "ौ"), "ea": ("ई", "ी"), "a": ("अ", ""), "i": ("इ", "ि"), "u": ("उ", "ु"), "e": ("ए", "े"), "o": ("ओ", "ो")}


def word(w):
    t = re.findall("chh|ksh|ch|kh|gh|jh|th|dh|ph|bh|sh|ck|aa|ee|oo|ai|au|ou|ea|[a-z]", w)
    out, cons = "", False
    for i, x in enumerate(t):
        nxt = t[i + 1] if i + 1 < len(t) else ""
        if x == "y" and i and nxt not in V:
            x = "ee"
        if x in V:
            out += {"a": "ा", "i": "ी"}[x] if (not nxt and cons and x in ("a", "i")) else V[x][1 if cons else 0]
            cons = False
        elif i and t[i - 1] in V and nxt in C and ((x == "n" and nxt not in "nyh") or (x == "m" and nxt in ("p", "b", "bh"))):
            out, cons = out + "ं", False
        else:
            out, cons = out + C[x], True
            if nxt in C and (nxt == x or nxt in ("r", "y") or x == "r"):
                out += "्"
    return out


def hindi(text, names=None):
    def get(k):
        return names.get(k) if names is not None else frappe.db.get_value("Cinema Name Fix", k, "hi")

    s = (text or "").replace("&", "और")
    return get(s.lower()) or re.sub("[A-Za-z]+", lambda m: get(m[0].lower()) or word(m[0].lower()), s)
