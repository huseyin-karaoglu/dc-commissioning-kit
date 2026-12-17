"""dc-commissioning-kit komut satırı: ITP üret, MOP denetle, kanıt sicili çıkar."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import yamllite
from .itp import write_evidence, write_itp
from .lint import lint, render

DEMO_PROJECT = """project: "ADO Genişleme — AKM/FKM"
client: "Örnek İşveren A.Ş."
contractor: "Örnek Yüklenici Ltd."
revision: "R1"
date: "2026-12-16"
disciplines:
  - name: "Elektrik"
    items:
      - id: "E-01"
        activity: "Trafo devreye alma"
        method: "Görsel + ölçüm"
        acceptance: "İzolasyon direnci > 1 MΩ; faz sırası doğru"
        point: "hold"
        evidence: "Ölçüm formu + imza"
      - id: "E-02"
        activity: "UPS transfer testi"
        method: "Fonksiyon testi"
        acceptance: "Transfer < 10 ms; yük etkilenmedi"
        point: "witness"
        evidence: "Olay kaydı + ekran görüntüsü"
  - name: "Mekanik"
    items:
      - id: "M-01"
        activity: "Chiller N+1 failover"
        method: "Senaryo testi"
        acceptance: "Sıcaklık 5 dk içinde set-point'te"
        point: "hold"
        evidence: "Sıcaklık trendi"
"""

DEMO_GOOD = """# MOP — B2 chiller bakımı

## Kapsam
B2 chiller ünitesinde kompresör bakımı; N+1 yedek devrede kalacak.

## Adımlar
1. İşletme onayını ve bakım penceresini doğrula (@vardiya-lideri)
2. B2 chiller'ı manuel olarak devreden çıkar (Sorumlu: mekanik teknisyen)
3. Yedek ünitenin devrede olduğunu ve sıcaklığı doğrula (@mekanik)
4. Kompresör bakımını yap (@mekanik)
5. Üniteyi kademeli devreye al (Sorumlu: mekanik teknisyen)

## Durma noktaları
- Sıcaklık 2 °C üstüne çıkarsa DUR, yük atma planını uygula.
- Yedek ünite arıza verirse DUR ve işi geri al.

## Geri dönüş (rollback)
- Bakım öncesi ayarları yedekten geri yükle.
- Üniteyi eski konfigürasyonla devreye al.
- Olay kaydına geri dönüş nedenini yaz.

## Doğrulama
- 30 dakika boyunca sıcaklık trendini izle.
- Alarm panelinde yeni alarm olmadığını doğrula.
"""

DEMO_BAD = """# MOP — UPS bakımı

## Adımlar
1. UPS'i bypass'a al
2. Batarya grubunu ayır
3. Bakımı yap
4. UPS'i devreye al

## Doğrulama
Kontrol edilecek.
"""


def _load(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        return json.loads(text)
    return yamllite.loads(text)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="cxkit", description="Devreye alma kanıt araçları")
    sub = ap.add_subparsers(dest="cmd", required=True)

    i = sub.add_parser("itp", help="Proje dosyasından ITP üret")
    i.add_argument("project")
    i.add_argument("--out", default="out")

    e = sub.add_parser("evidence", help="Kanıt sicili (CSV) üret")
    e.add_argument("project")
    e.add_argument("--out", default="out")

    l = sub.add_parser("lint", help="MOP/SOP metnini denetle")
    l.add_argument("file")

    d = sub.add_parser("demo", help="Örnek dosyaları yaz")
    d.add_argument("--dir", default="examples")

    a = ap.parse_args(argv)

    if a.cmd == "demo":
        out = Path(a.dir)
        out.mkdir(parents=True, exist_ok=True)
        (out / "demo_project.yaml").write_text(DEMO_PROJECT, encoding="utf-8")
        (out / "good_mop.md").write_text(DEMO_GOOD, encoding="utf-8")
        (out / "bad_mop.md").write_text(DEMO_BAD, encoding="utf-8")
        print(f"örnekler yazıldı: {out}")
        return 0

    if a.cmd == "lint":
        p = Path(a.file)
        try:
            text = p.read_text(encoding="utf-8")
        except OSError as exc:
            print(f"hata: {exc}", file=sys.stderr)
            return 2
        findings = lint(text)
        print(render(findings, str(p)))
        return 1 if any(f.severity == "high" for f in findings) else 0

    try:
        project = _load(Path(a.project))
    except (OSError, ValueError) as exc:
        print(f"hata: {exc}", file=sys.stderr)
        return 2
    try:
        if a.cmd == "itp":
            md, html_path = write_itp(project, a.out)
            print(f"ITP: {md}\nHTML: {html_path}")
            return 0
        if a.cmd == "evidence":
            csv_path = write_evidence(project, a.out)
            print(f"kanıt sicili: {csv_path}")
            return 0
    except ValueError as exc:
        print(f"hata: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
