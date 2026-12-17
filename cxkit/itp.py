"""ITP (Inspection & Test Plan) üretimi: proje tanımından Markdown + yazdırılabilir HTML."""
from __future__ import annotations

import html
from datetime import datetime, timezone
from pathlib import Path

POINTS = {"hold": "HOLD", "witness": "WITNESS", "review": "REVIEW"}


def _point(raw) -> str:
    """Bilinmeyen point değeri sessizce WITNESS'a düşmesin (yazım hatası HOLD'u gizler)."""
    key = str(raw or "witness").strip().lower()
    if key not in POINTS:
        raise ValueError(f"geçersiz point: {raw!r} (geçerli: {', '.join(sorted(POINTS))})")
    return POINTS[key]


def _items(project: dict) -> list[dict]:
    rows = []
    for d in project.get("disciplines") or []:
        name = d.get("name") or "Disiplin"
        for it in d.get("items") or []:
            rows.append({
                "discipline": name,
                "id": str(it.get("id") or ""),
                "activity": str(it.get("activity") or ""),
                "method": str(it.get("method") or "görsel"),
                "acceptance": str(it.get("acceptance") or ""),
                "point": _point(it.get("point")),
                "evidence": str(it.get("evidence") or "test formu"),
            })
    if not rows:
        raise ValueError("projede hiç test kalemi yok (disciplines[].items[])")
    missing = [r["id"] for r in rows if not r["id"] or not r["acceptance"]]
    if missing:
        raise ValueError(f"id veya kabul kriteri eksik: {', '.join(missing)}")
    return rows


def render_md(project: dict, rows: list[dict]) -> str:
    title = project.get("project") or "Proje"
    out = [f"# ITP — {title}", ""]
    for k, label in (("client", "İşveren"), ("contractor", "Yüklenici"), ("revision", "Revizyon"), ("date", "Tarih")):
        if project.get(k):
            out.append(f"- {label}: {project[k]}")
    out += ["", f"Toplam **{len(rows)}** kalem · "
            f"{sum(1 for r in rows if r['point'] == 'HOLD')} HOLD · "
            f"{sum(1 for r in rows if r['point'] == 'WITNESS')} WITNESS", ""]
    current = None
    for r in rows:
        if r["discipline"] != current:
            current = r["discipline"]
            out += ["", f"## {current}", "",
                    "| ID | Aktivite | Yöntem | Kabul kriteri | Nokta | Kanıt |",
                    "|---|---|---|---|---|---|"]
        out.append(f"| {r['id']} | {r['activity']} | {r['method']} | {r['acceptance']} | {r['point']} | {r['evidence']} |")
    out += ["", "## Onay", "", "| Rol | Ad | İmza | Tarih |", "|---|---|---|---|",
            "| İşveren |  |  |  |", "| Yüklenici |  |  |  |", "| Devreye alma |  |  |  |", ""]
    return "\n".join(out)


def render_html(project: dict, rows: list[dict]) -> str:
    esc = html.escape
    title = esc(project.get("project") or "Proje")
    body = []
    current = None
    for r in rows:
        if r["discipline"] != current:
            if current is not None:
                body.append("</tbody></table>")
            current = r["discipline"]
            body.append(f"<h2>{esc(current)}</h2><table><thead><tr><th>ID</th><th>Aktivite</th>"
                        f"<th>Yöntem</th><th>Kabul kriteri</th><th>Nokta</th><th>Kanıt</th></tr></thead><tbody>")
        body.append(f"<tr><td>{esc(r['id'])}</td><td>{esc(r['activity'])}</td><td>{esc(r['method'])}</td>"
                    f"<td>{esc(r['acceptance'])}</td><td>{esc(r['point'])}</td><td>{esc(r['evidence'])}</td></tr>")
    body.append("</tbody></table>")
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return f"""<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8">
<title>ITP — {title}</title>
<style>
@page{{size:A4 landscape;margin:12mm}}
body{{font:12px/1.45 ui-sans-serif,-apple-system,"Segoe UI",Roboto,sans-serif;color:#111;margin:0 auto;max-width:1000px;padding:16px}}
h1{{font-size:20px;margin:0 0 4px}} h2{{font-size:13px;margin:18px 0 6px;border-bottom:1px solid #ccc;padding-bottom:3px}}
.meta{{color:#555;font-size:11px;margin-bottom:8px}}
table{{width:100%;border-collapse:collapse;margin:0 0 10px}}
th,td{{border:1px solid #bbb;padding:4px 6px;text-align:left;vertical-align:top}}
th{{background:#eee;font-size:10px;text-transform:uppercase;letter-spacing:.4px}}
footer{{margin-top:14px;color:#666;font-size:10px}}
</style></head><body>
<h1>Inspection &amp; Test Plan — {title}</h1>
<p class="meta">{esc(str(project.get('client','')))} · {esc(str(project.get('contractor','')))} ·
Rev {esc(str(project.get('revision','')))} · {esc(str(project.get('date','')))} · {len(rows)} kalem</p>
{''.join(body)}
<footer>dc-commissioning-kit ile üretildi · {ts} · Bu şablon proje şartnamesine göre uyarlanır.</footer>
</body></html>"""


def write_itp(project: dict, out_dir: str | Path) -> tuple[Path, Path]:
    rows = _items(project)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    md = out / "itp.md"
    html_path = out / "itp.html"
    md.write_text(render_md(project, rows), encoding="utf-8")
    html_path.write_text(render_html(project, rows), encoding="utf-8")
    return md, html_path


def write_evidence(project: dict, out_dir: str | Path) -> Path:
    import csv

    rows = _items(project)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    path = out / "evidence.csv"
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "disiplin", "aktivite", "kabul_kriteri", "kanit", "tarih", "imza", "durum"])
        for r in rows:
            w.writerow([r["id"], r["discipline"], r["activity"], r["acceptance"], r["evidence"], "", "", "bekliyor"])
    return path
