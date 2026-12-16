# MOP — B2 chiller bakımı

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
