"""Bağımlılıksız mini YAML okuyucu.

Desteklenen alt küme: iç içe sözlükler, '- ' listeleri, '- anahtar: değer' kayıtları,
tırnaklı/tırnaksız skalerler, tam sayı/ondalık, true/false, # yorumları.
Harici paket yok; amaç proje dosyasını insan gibi yazıp makine gibi okumak.
"""
from __future__ import annotations

import re


def _scalar(raw: str):
    s = raw.strip()
    if s and s[0] not in ("'", '"') and " #" in s:
        s = s.split(" #", 1)[0].rstrip()
    if s == "":
        return None
    if (s.startswith('"') and s.endswith('"')) or (s.startswith("'") and s.endswith("'")):
        return s[1:-1]
    low = s.lower()
    if low in ("true", "yes", "evet"):
        return True
    if low in ("false", "no", "hayir", "hayır"):
        return False
    if low in ("null", "none", "~"):
        return None
    if re.fullmatch(r"-?\d+", s):
        return int(s)
    if re.fullmatch(r"-?\d+[.,]\d+", s):
        return float(s.replace(",", "."))
    if s.startswith("[") and s.endswith("]"):
        inner = s[1:-1].strip()
        return [_scalar(x) for x in inner.split(",")] if inner else []
    return s


def loads(text: str) -> dict:
    lines = []
    for raw in text.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        lines.append((indent, raw.strip()))

    pos = 0

    def block(indent: int):
        nonlocal pos
        # liste mi sözlük mü?
        if pos < len(lines) and lines[pos][1].startswith("- "):
            return seq(indent)
        return mapping(indent)

    def mapping(indent: int):
        nonlocal pos
        out: dict = {}
        while pos < len(lines):
            ind, txt = lines[pos]
            if ind < indent or txt.startswith("- "):
                break
            if ":" not in txt:
                raise ValueError(f"geçersiz satır: {txt!r}")
            key, _, rest = txt.partition(":")
            key = key.strip()
            rest = rest.strip()
            pos += 1
            if rest:
                out[key] = _scalar(rest)
            else:
                if pos < len(lines) and lines[pos][0] > ind:
                    out[key] = block(lines[pos][0])
                elif pos < len(lines) and lines[pos][0] == ind and lines[pos][1].startswith("- "):
                    out[key] = seq(ind)
                else:
                    out[key] = None
        return out

    def seq(indent: int):
        nonlocal pos
        out: list = []
        while pos < len(lines):
            ind, txt = lines[pos]
            if ind != indent or not txt.startswith("- "):
                break
            item = txt[2:].strip()
            pos += 1
            if ":" in item and "://" not in item and re.fullmatch(r"[A-Za-z0-9_.-]+", item.partition(":")[0].strip()):
                key, _, rest = item.partition(":")
                rec = {key.strip(): _scalar(rest.strip()) if rest.strip() else None}
                while pos < len(lines) and lines[pos][0] > indent:
                    sub_ind, sub_txt = lines[pos]
                    if sub_txt.startswith("- "):
                        break
                    k2, _, r2 = sub_txt.partition(":")
                    pos += 1
                    if r2.strip():
                        rec[k2.strip()] = _scalar(r2.strip())
                    elif pos < len(lines) and lines[pos][0] > sub_ind:
                        rec[k2.strip()] = block(lines[pos][0])
                    else:
                        rec[k2.strip()] = None
                out.append(rec)
            else:
                out.append(_scalar(item))
        return out

    result = block(0)
    if pos != len(lines):
        raise ValueError(f"ayrıştırılamayan satır: {lines[pos][1]!r}")
    return result if isinstance(result, dict) else {"items": result}
