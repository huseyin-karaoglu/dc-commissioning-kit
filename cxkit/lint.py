"""MOP/SOP metin denetimi: operasyonel eksikleri satır numarasıyla bulur.

Kural seti kasıtlı olarak dar: her kural, sahada gerçekten arıza üretmiş bir eksik türü.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

ROLLBACK = re.compile(r"(geri\s*d[öo]n[üu][şs]|rollback|geri\s*alma)", re.I)
VERIFY = re.compile(r"(kabul|do[ğg]rulama|verification|test\s*sonucu)", re.I)
STOP = re.compile(r"(durma|checkpoint|kontrol\s*noktas[ıi]|karar\s*noktas[ıi])", re.I)
STEP = re.compile(r"^\s*(\d+)[.)]\s+(.+)$")
OWNER = re.compile(r"(@[A-Za-zÇĞİÖŞÜçğıöşü0-9_-]+|sorumlu\s*:|sahip\s*:|owner\s*:|\(([A-ZÇĞİÖŞÜ][a-zçğıöşü]+)\))", re.I)


@dataclass
class Finding:
    line: int
    rule: str
    severity: str  # high | medium
    message: str


def _section(text: str, pattern: re.Pattern) -> list[str]:
    """Başlık eşleşen bölümün gövde satırlarını döndürür."""
    lines = text.splitlines()
    out: list[str] = []
    inside = False
    level = 0
    for ln in lines:
        m = re.match(r"^(#{1,6})\s+(.*)$", ln)
        if m:
            if inside and len(m.group(1)) <= level:
                inside = False
            if pattern.search(m.group(2)):
                inside = True
                level = len(m.group(1))
                continue
        elif inside:
            out.append(ln)
    return out


def lint(text: str) -> list[Finding]:
    findings: list[Finding] = []
    lines = text.splitlines()

    rb = [x for x in _section(text, ROLLBACK) if x.strip()]
    if not rb:
        findings.append(Finding(0, "rollback", "high", "Geri dönüş (rollback) bölümü yok."))
    elif len(rb) < 3:
        findings.append(Finding(0, "rollback", "medium", f"Geri dönüş bölümü çok kısa ({len(rb)} satır)."))

    vf = [x for x in _section(text, VERIFY) if x.strip()]
    if not vf:
        findings.append(Finding(0, "dogrulama", "high", "Kabul/doğrulama bölümü yok: iş bitti mi, nasıl anlaşılır?"))

    st = [x for x in _section(text, STOP) if x.strip()]
    if not st:
        findings.append(Finding(0, "durma-noktasi", "medium", "Durma/kontrol noktası tanımlı değil."))

    steps = [(i + 1, m.group(2)) for i, ln in enumerate(lines) if (m := STEP.match(ln))]
    if not steps:
        findings.append(Finding(0, "adim", "high", "Numaralı adım bulunamadı (1. 2. 3. biçimi)."))
    else:
        no_owner = [(n, t) for n, t in steps if not OWNER.search(t)]
        ratio = len(no_owner) / len(steps)
        if ratio > 0.2:
            findings.append(Finding(no_owner[0][0], "adim-sahibi", "high",
                                    f"{len(no_owner)}/{len(steps)} adımın sahibi yok (ilk: {no_owner[0][0]}. satır)."))
        for n, t in steps:
            if len(t) > 300:
                findings.append(Finding(n, "adim-uzunlugu", "medium", "Adım 300 karakteri aşıyor; bölünmeli."))

    if re.search(r"\bTBD\b|\bTODO\b|\?\?\?", text):
        findings.append(Finding(0, "bosluk", "high", "Metinde TBD/TODO/??? var: yayımlanmadan kapatılmalı."))
    return findings


def render(findings: list[Finding], path: str) -> str:
    if not findings:
        return f"OK: {path} — kural ihlali yok."
    out = [f"{path}: {len(findings)} bulgu"]
    for f in findings:
        where = f"satır {f.line}" if f.line else "belge"
        out.append(f"  [{f.severity}] {f.rule} ({where}): {f.message}")
    return "\n".join(out)
