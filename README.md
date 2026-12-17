# dc-commissioning-kit

> **Adlandırma:** [`<alan>-<konu>-<tip>`](https://github.com/huseyin-karaoglu/gen-idea-atlas/blob/main/standards/repo-naming.md) standardına uyar.

Devreye alma ve kritik tesis operasyonunda **kanıt üreten** küçük araç seti: ITP üretir, MOP/SOP
metnini denetler, kabul kanıt sicilini çıkarır. Bağımlılık yok, Python 3.10+.

> Kapsam: bu araç, "cx-pack + runbook-lint" fikrinin tek CLI'da birleşmiş hâlidir.
> Kural: **kanıt alanı olmayan test kalemi yayımlanmaz.**

## Ne yapar

```bash
python3 -m cxkit demo --dir examples          # örnek proje + iyi/kötü MOP
python3 -m cxkit itp examples/demo_project.yaml --out out
python3 -m cxkit evidence examples/demo_project.yaml --out out
python3 -m cxkit lint examples/bad_mop.md     # eksikleri satır numarasıyla söyler
```

- **ITP**: proje YAML'ından disiplin bazlı denetim planı (Markdown + yazdırılabilir HTML).
- **Kanıt sicili**: her kalem için ID, kabul kriteri, kanıt türü, tarih/imza alanı olan CSV.
- **Lint**: geri dönüş bölümü, adım sahibi, durma noktası ve doğrulama bölümü var mı; TBD/TODO var mı.

`lint` yüksek önemde bulgu varsa **çıkış kodu 1** verir; CI'ya veya değişiklik onayına bağlanabilir.

## Proje dosyası

```yaml
project: "ADO Genişleme — AKM/FKM"
client: "Örnek İşveren A.Ş."
revision: "R1"
date: "2026-12-16"
disciplines:
  - name: "Elektrik"
    items:
      - id: "E-01"
        activity: "Trafo devreye alma"
        method: "Görsel + ölçüm"
        acceptance: "İzolasyon direnci > 1 MΩ"
        point: "hold"          # hold | witness | review
        evidence: "Ölçüm formu + imza"
```

## Lint kuralları

| Kural | Önem | Ne arar |
|---|---|---|
| rollback | yüksek | Geri dönüş bölümü ve en az 3 satır |
| dogrulama | yüksek | Kabul/doğrulama bölümü |
| adim-sahibi | yüksek | Adımların en az %80'inde sorumlu (`@rol`, `Sorumlu:`) |
| durma-noktasi | orta | Durma/checkpoint tanımı |
| bosluk | yüksek | TBD / TODO / ??? kalıntısı |
| adim | yüksek | Adım bölümü var mı, en az bir adım |
| adim-uzunlugu | orta | Tek adım 400 karakteri aşıyor mu |

## Sınırlar

- HTML çıktısı yazdırmaya hazırdır; **PDF** tarayıcıdan "Yazdır → PDF" ile alınır (doğrudan PDF üretimi yol haritasında).
- Lint bir **kalite kapısıdır**, uyumluluk garantisi değildir; şartname ve yerel mevzuat önceliklidir.
- `.docx` MOP desteği yol haritasında (kurulun mutlaka-olması-gereken maddesi); bugün Markdown denetlenir.

## Testler

```bash
python3 -m unittest discover -s tests -t . -v   # 7 test
```

## Lisans

MIT. Yazan: **Hüseyin Karaoğlu** — Kritik Altyapı ve Veri Merkezi Yöneticisi · 20+ yıl BT altyapı; 2018'den beri test ve devreye alma.
