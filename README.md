# Akaryakıt / LPG istasyonunda ağır gaz dağılımı (OpenFOAM denemesi)

Adsız, tipik ölçülü bir örnek istasyon üzerinde iki aşamalı deneme:

1. **Dağılım:** havadan ağır yakıt buharının zemine çöküşü ve LFL sınırı (`buoyantReactingFoam`, kimyasal tepkime kapalı).
2. **Yanma ve aşırı basınç:** birinci aşamanın bulutu başlangıç koşulu alınarak (`XiFoam`). Henüz kurulmadı.

Bu depo bir **yöntem denemesidir**. Sonuçlar deney verisiyle doğrulanmamıştır; tehlikeli bölge sınıflandırması ya da tasarım kararı için kullanılamaz.
Gerçek bir tesise ait ad, konum ya da çizim içermez.

Hesap GitHub Actions üzerinde çalışır; sonuç dosyaları işin çıktısı olarak indirilir.
