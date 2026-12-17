# Veri Sızıntısız, Çok Tohumlu Protokol Altında 12 Derivasyonlu EKG Sınıflandırması için Referans Düğüm Yöntemleri: Sıfır Sonuçlar ve Model Ortalamasından Elde Edilen Doğrulanmış Kazanç

**Elaman Nazarkulov**
Bilgisayar Mühendisliği Bölümü, Kırgızistan–Türkiye Manas Üniversitesi, Bişkek, Kırgızistan
elaman.job@gmail.com

> **Durum (2026-11-13).** Bu metin, "12 Derivasyonlu EKG Sınıflandırmasında Belirleyici Adım Olarak Anti-Aliasing'li Altörnekleme: %88.43'ten %97.34'e …" başlıklı önceki sürümün yerini almaktadır. Söz konusu sürüm geri çekilmiştir: öne çıkan sayıları veri sızıntısı bulunan bir işlem hattıyla üretilmiştir ve geçersizdir; ayrıca kaynaklarından ikisi mevcut değildir. Aşağıdaki tüm sayılar düzeltilmiş işlem hattından gelmektedir ve sonuç dosyaları §9'da listelenmiştir.

## Özet

**Arka plan.** Bu çalışmanın önceki bir sürümünde, sade bir 1D-CNN'in Chapman–Shaoxing 12 derivasyonlu EKG derlemi üzerinde %97.34 doğruluğa ulaştığı bildirilmiştir. Bir denetimde, bu sayının arkasındaki işlem hattının geçersiz olduğu bulunmuştur: kayıtların artırılmış kopyaları eğitim/test ayrımından önce oluşturulmuş, dolayısıyla eğitim kayıtlarının yakın kopyaları test kümesinde yer almıştır. Tez yöntemi olan "referans düğüm yöntemi" ise doğru bir işlem hattında hiç değerlendirilmemiştir.

**Yöntemler.**
- *İşlem hattı.* İşlem hattını, ayrım ilk adım olacak, veri artırma yalnızca eğitim ayrımına anlık olarak uygulanacak, etiketler resmî SNOMED CT eşlemesini izleyecek ve yinelenen kayıtlar çıkarılacak biçimde yeniden kurduk.
- *Veri ve model.* Chapman–Shaoxing/Ningbo (43,630 kayıt, PTB-XL ile ortak 11 tanı, 12 derivasyon, 100 Hz) ve artık bağlantılı bir 1D-CNN (3.72 M parametre). Değerlendirme, ayrılmış bir Chapman ayrımında ve ince ayar yapılmadan PTB-XL üzerinde yapılmıştır.
- *İstatistik.* Her karşılaştırma beş tohum, her tohum için eşleştirilmiş bir bootstrap ve önceden belirlenmiş bir karar kuralı kullanır: bir etki, ancak 5 tohumdan en az 4'ünde anlamlıysa sayılır.
- *Neyin test edildiği.*
  1. "Referans düğüm" teriminin üç okuması: veri artırma olarak kullanılan bir fiducial nokta zaman bükmesi; danışmanların açgözlü eğri sadeleştirmesi (öznitelik olarak, sıradan bağımsız bir özet olarak ve bir veri artırma olarak kullanılmıştır); ve tez önerisindeki destek vektör makinesi okuması.
  2. Altı eğitim değişikliğinin yalnızca doğrulama verisi üzerinde seçildiği ve kazanan yöntemin görülmemiş tohumlar üzerinde bir kez doğrulandığı ayrı bir deney.

**Bulgular.**
- *Temel model.* Alan içi macro-AUROC 0.950. PTB-XL üzerinde sıfır atış (ek eğitim olmadan) değeri 0.888'e düşer; Chapman ön eğitimi ve ardından ince ayar bu değeri 0.959'a çıkarır.
- *Referans düğüm okumaları.* Hiçbir okuma sınıflandırıcıyı genel olarak iyileştirmemiştir.
  - Fiducial bükme tespit edilebilir bir etki göstermemiştir (Δ ≤ 0.002; yaklaşık ±0.02'yi aşan etkiler dışlanmıştır).
  - Yalnızca eğri sadeleştirme öznitelikleri macro-F1 0.123'e ulaşmış, CNN ise 0.720'ye ulaşmıştır. Bunların sıradan bağımsız özeti, düzgün aralıklı örnekler üzerine kurulan aynı özetten daha düşük puan almıştır.
  - Bu özetin CNN'e eklenmesi alan içi macro-F1'i artırmıştır (+0.0145), ancak düzgün örnekler aynı kazancı vermiştir ve sıfır atış kısmı yeni tohumlarda doğrulanmamıştır.
  - Veri artırma olarak kullanılan eğri sadeleştirme yeniden kurulumlarının tespit edilebilir bir etkisi olmamıştır.
  - Bir SVM başlığı macro-AUROC'u düşürmüştür. Macro-F1'i, aynı gömme (embedding) üzerindeki lojistik bir başlıktan daha iyi olmamıştır.
- *Model ortalaması.* Her iki aşamayı da geçen tek değişiklik beş CNN'den oluşan bir topluluk (ensemble) olmuştur. Kendi ilk üyesine kıyasla Chapman macro-F1'i +0.014, PTB-XL macro-AUROC'u +0.019 artırmıştır (her biri 5 gruptan 4'ünde anlamlı); hiçbir metrik kötüleşmemiştir.

**Sonuç.** Doğru bir işlem hattında, test edilen referans düğüm okumalarının hiçbiri sınıflandırıcıyı genel olarak iyileştirmemektedir. Önceki sayılar geçersizdir. Doğrulanan tek iyileştirme, beş kat işlem maliyetiyle standart bir derin topluluktur (ensemble).

**Anahtar sözcükler:** elektrokardiyogram, 12 derivasyonlu EKG, derin öğrenme, veri sızıntısı, veri kümeleri arası aktarım, veri artırma, eğri sadeleştirme, derin topluluklar (ensemble), ön kayıt (pre-registration).

## 1. Giriş

Derin 1D evrişimli ağlar, tek derivasyonlu ritim sınıflandırmasında kardiyolog düzeyinde doğruluğa ulaşmaktadır [1] ve PTB-XL [2] ile Chapman–Shaoxing [10] gibi açık derlemler 12 derivasyonlu kıyaslamaları olağan hâle getirmiştir [3]–[5]. EKG'ye özgü veri artırma, bu tür modelleri iyileştirmeye çalışmanın yaygın bir yoludur [13].

Bu tez, 12 derivasyonlu EKG sınıflandırması için bir "referans düğüm yöntemi"ni değerlendirmeyi amaçlamıştır. Bu çalışmanın önceki sürümleri sade bir CNN ile %88.43 → %97.34 doğruluk bildirmiş, bir konferans bildirisi [6] ise aynı işlem hattından elde edilen sonuçları bildirmiştir. Bu sayılar, eğitim işlem hattının denetiminden çıkamamıştır:
- artırılmış kopyalar eğitim/test ayrımından önce üretilmiş, dolayısıyla test kümesi eğitim kayıtlarının yakın kopyalarını içermiştir;
- elle yazılmış bir SNOMED CT eşlemesi birkaç koda yanlış tanı vermiştir;
- çok etiketli kayıtlar tek bir softmax etiketine zorlanmıştır.

Bu tür sızıntı, uygulamalı makine öğrenmesinde şişirilmiş sonuçların bilinen bir kaynağıdır [7]. Önceki sonuçlar geri çekilmiştir.

"Referans düğüm yöntemi" ifadesi ayrıca üç farklı şeyi kapsadığı ortaya çıkmıştır:
- **R1, fiducial bükme.** Her atımın P, QRS ve T sınırlarını kaydıran ve sinyali yeniden örnekleyen bir veri artırma. Proje kodunda var olan uygulama budur.
- **R2, eğri sadeleştirme.** Danışmanların algoritması. Kaldırılması çoklu doğruyu (polyline) en az değiştiren örnek noktasını açgözlü biçimde siler, derivasyon başına 5,000 noktadan 500'ünü ("referans düğümler") tutar ve her derivasyonu ortaya çıkan parçaların uzunluklarıyla tanımlar.
- **R3, SVM.** Onaylanmış tez önerisi yöntemi "referans düğüm yöntemi (SVM)" olarak listelemektedir.

Bu makale, tez başlığının bunlardan hangisini kastettiğine karar vermez. Üçünü de test eder.

**Katkılar.**
1. Veri sızıntısından arındırılmış, etiketleri düzeltilmiş bir işlem hattı ve temel model; veri kümesi kayması ve derivasyon azaltma etkilerinin büyüklüğü beş tohum üzerinde ölçülmüştür (§3–§4).
2. Üç referans düğüm okumasının tek bir sabit karar kuralı altında kontrollü değerlendirmesi (§5). Her okuma ya sıfır ya da zararlıdır.
3. R2'nin *neden* başarısız olduğunun bir analizi: konuma göre dizilmiş öznitelikler kayıtlar arasında karşılaştırılamaz ve sadeleştirme düzgün örneklemeden daha kötü noktalar seçer (§5.2).
4. Doğrulama verisi üzerinde seçim yapan ve görülmemiş tohumlar üzerinde bir kez doğrulayan iki aşamalı bir protokol. Bu protokol, altı aday arasında genel olarak tek iyileştirme olarak beş CNN'lik bir topluluğu (ensemble) doğrular (§6).

## 2. İlgili çalışmalar

**Derin EKG sınıflandırması.**
- Hannun ve ark. [1], tek derivasyonlu ayaktan EKG'ler üzerinde 34 katmanlı bir CNN eğitmiştir.
- Strodthoff ve ark. [3], 100 Hz girdiler kullanarak CNN'leri, tekrarlayan ağları ve diğer modelleri PTB-XL [2] üzerinde kıyaslamıştır.
- 2020 ve 2021 PhysioNet/CinC Yarışmaları [4], [5] birkaç 12 derivasyonlu derlemi birleştirmiş ve burada kullanılan SNOMED CT eşlemelerini yayımlamıştır.

**Sızıntı.** Kapoor ve Narayanan [7], eğitim ve test verisi arasındaki sızıntıyı, yeniden üretilemeyen makine öğrenmesi sonuçlarının en yaygın nedenleri arasında sayar. Ayrımdan önce uygulanan veri artırma bunun bir örneğidir.

**Veri artırma ve eğitim değişiklikleri.**
- Iwana ve Uchida [13] zaman serileri için veri artırma yöntemlerini derlemiştir.
- Mixup [17], girdi çiftlerinin dışbükey birleşimleri ve etiketleri üzerinde eğitim yapar.
- Yinelemelerin ortalamasını alma [18] ve onun üstel hareketli ortalama türü, optimizasyon yörüngesini düzleştirir.
- Zaman ve frekans maskeleme [19], konuşma tanımada standart bir veri artırmadır.

**Topluluklar (ensemble) ve kalibrasyon.**
- Derin topluluklar (ensemble) [16], bağımsız olarak eğitilmiş birkaç ağın ortalamasını alır. Veri kümesi kayması altında en dayanıklı tahmin ediciler arasında oldukları bilinir [20].
- Sıcaklık ölçekleme [15], yanlış kalibre edilmiş olasılıklar için olağan sonradan (post hoc) düzeltmedir.

## 3. Veri, işlem hattı ve protokol

### 3.1 Veri

**Eğitim derlemi.**
- PhysioNet 12 derivasyonlu veri tabanı [9], [11], Chapman–Shaoxing [10] ve Ningbo koleksiyonlarını birleştirir: 500 Hz'de 10 s'lik kayıtlar.
- Bayt düzeyinde özdeş kayıtlar, ayrımdan önce çıkarılır.
- Tanılar, CinC 2021 tabloları [5] ile SNOMED CT'den eşlenir.

**Görev.** On bir tanının SNOMED CT ↔ SCP-ECG karşılığı bire birdir:

| Kod | Tanı |
|---|---|
| SR | sinüs ritmi |
| SBRAD | sinüs bradikardisi |
| STACH | sinüs taşikardisi |
| SARRH | sinüs aritmisi |
| AFIB | atriyal fibrilasyon |
| AFLT | atriyal flutter |
| PAC | erken atriyal kasılma |
| 1AVB | birinci derece AV blok |
| RBBB | sağ dal bloğu |
| LBBB | sol dal bloğu |
| LVH | sol ventrikül hipertrofisi |

- Birden çok tanısı olan bir kayıt, sabit bir öncelik sırasındaki ilk tanıyı alır.
- 43,630 kayıt; eğitim (29,668), doğrulama (5,236) ve test (8,726) olarak ayrılır. Eğitim ayrımı daha sonra sınıf başına 5,000 kayıtla sınırlandırılır (26,064). Doğrulama ve test, doğal yaygınlıklarını korur.

**Dış derlem.** Aynı etiket kuralıyla PTB-XL 1.0.3 [2]:
- katman 10 (n = 2,085) sıfır atış test kümesidir;
- katman 9 (n = 2,083) ve katmanlar 1–8 (n = 16,618) belirtilen yerlerde kullanılır.

### 3.2 Sızıntı denetimi

| Önceki işlem hattındaki sorun | Düzeltme |
|---|---|
| Artırılmış kopyalar eğitim/test ayrımından önce oluşturulmuş | Önce gerçek kayıtları ayır; veri artırmayı anlık olarak, yalnızca eğitim ayrımına uygula (bir assertion ile denetlenir) |
| Sınıf sınırı ayrımdan önce uygulanmış (yapay olarak dengelenmiş test kümesi) | Sınırı yalnızca eğitim ayrımına uygula |
| Yanlış adlara sahip elle yazılmış SNOMED CT eşlemesi (ör. PVC "PAC" olarak etiketlenmiş) | Resmî CinC 2021 eşlemesi [5] |
| Çok etiketli kayıtlar tek bir softmax etiketine zorlanmış | 11 sınıflı görev için sabit öncelik kuralı; ayrıntılı 67 bulgulu görev için çok etiketli çıktı |
| 87 bayt düzeyinde özdeş kayıt | Ayrımdan önce çıkarıldı |
| ×10 altörnekleme (etkin bant genişliği yaklaşık 20 Hz) | ×5 altörnekleme, 100 Hz'e |
| Kontrol noktası doğruluğa göre seçilmiş; eğitim ve doğrulama kayıpları farklı | İkisi için tek kayıp; kontrol noktası doğrulama macro-F1'ine (tek etiketli) veya macro-AUROC'una (çok etiketli) göre seçilir |

Sızıntı giderildiğinde, hafif veri artırma artık macro-F1'i değiştirmemektedir (§5.1). Veri artırma ile elde edilen önceki "0.07 → 0.97" sıçraması [6] tamamen sızıntıydı.

### 3.3 Ön işleme ve model

**Ön işleme**, her iki derlem için aynıdır:
1. ortadaki 10 s'yi al (5,000 örnek);
2. ortalamayı çıkar;
3. sıfır fazlı, 4. dereceden bir Butterworth band geçiren filtre uygula, 0.5–40 Hz;
4. SciPy'nin anti-aliasing `decimate` işleviyle [12] ×5 altörnekleyerek 100 Hz'e indir (1,000 örnek);
5. her derivasyonu z-skoruna dönüştür.

**Model.** 3.72 M parametreli artık bağlantılı bir 1D-CNN:
- 64 kanallı ve çekirdek boyutu 7 olan bir giriş (stem) evrişimi;
- 128, 256, 512 ve 512 kanallı dört artık blok;
- global ortalama havuzlama;
- 512 → 256 → 128 → 11 tam bağlantılı katmanlar; 0.5 ve 0.3 dropout.

Son katmandan önceki 128 boyutlu vektör, §5'te kullanılan **gömmedir (embedding)**.

**Eğitim.**
- Sınıf ağırlıklı çapraz entropi (ağırlıklar [0.2, 5] aralığına kırpılmış) ve 0.1 etiket yumuşatma.
- AdamW [14], öğrenme oranı 10⁻³, ağırlık sönümü 10⁻².
- Doğrulamada plato olduğunda öğrenme oranı yarıya iner; yığın boyutu 128.
- Doğrulama macro-F1'i üzerinde sabır değeri 10 ile erken durdurma.

### 3.4 İstatistiksel protokol

**Protokoller.**
- *§5–§6.* Her deneyin, çalıştırılmadan önce sabitlenmiş yazılı bir protokolü vardır ve ayarlar sonuçlar görüldükten sonra değiştirilmemiştir. Üç madde sonuçlardan sonra eklenmiştir ve göründükleri yerlerde işaretlenmiştir:
  - yalnızca ortalamanın işaretini taşıyan tohumların sayıldığına dair açıklama (deney 1; hiçbir birincil sonucu değiştirmez);
  - G2-B'nin düzgün örnek kontrolü;
  - tohumlar arası t-aralıkları.
- *§4.* Veri kümesi kayması ve derivasyon azaltma hipotezlerinin sayısal eşikleri tez araştırma planındadır. Burada önceden sabitlenmiş testler olarak değil, ölçümler olarak bildirilmektedir.

**Uç noktalar ve tekrar.**
- Eş birincil uç noktalar, Chapman test macro-F1'i ve PTB-XL katman 10 macro-AUROC'udur.
- Her kol beş tohumla eğitilir. §4–§5'te bir tohum, ayrımı, ilklendirmeyi ve veri artırma çekimlerini belirler.

**Eşleştirilmiş bootstrap.** Aynı tohumla eğitilen iki kol, aynı kayıtlar üzerinde, 1,000 yeniden örnekleme ile ve tohum başına iki yönlü bir p değeri ile karşılaştırılır.

**Karar kuralı.**
- "İyileştirir": ortalama fark pozitiftir ve yalnızca farkı ortalamanın işaretini taşıyan tohumlar sayılarak, 5 tohumdan en az 4'ünde p < 0.05'tir.
- "Zarar verir": ayna görüntüsüdür.
- Aksi hâlde: "tespit edilebilir etki yok".

**Güven aralıkları.** Tohumlar arası %95 t-aralıkları betimleyici değerler olarak verilir. Hiçbir hükmü değiştirmezler.

## 4. Veri kümesi ve derivasyon kayması altında temel model

**Veri kümesi kayması** (11 sınıf, 12 derivasyon, tohumlar 42–46). Bu sonuçlar tam olarak eşlik eden bir el yazmasında [8] bildirilmiştir. Alan içi ve sıfır atış satırları `mild` eğitim koludur; yani §5.1'deki `mild` satırıyla aynı koşulardır.

| Kol | Eğitildiği veri | Macro-F1 | Macro-AUROC |
|---|---|---:|---:|
| Alan içi (Chapman test) | Chapman | 0.723 ± 0.006 | 0.950 ± 0.004 |
| Sıfır atış (PTB-XL katman 10) | Chapman | 0.508 ± 0.018 | 0.888 ± 0.011 |
| Sıfırdan (PTB-XL katman 10) | PTB-XL katmanlar 1–8 | 0.603 ± 0.029 | 0.943 ± 0.006 |
| Ön eğitimli + ince ayarlı (PTB-XL katman 10) | Chapman → PTB-XL katmanlar 1–8 | **0.673 ± 0.014** | **0.959 ± 0.003** |

- **Kaymanın maliyeti.** Alan içinden sıfır atışa geçiş, 0.062 macro-AUROC ve 0.215 macro-F1'e mal olur.
- **Ön eğitim ile sıfırdan eğitim.** Chapman ön eğitimi, sıfırdan eğitimi +0.017 ± 0.008 AUROC ve +0.070 ± 0.039 F1 ile geçer; her iki metrik için 5 tohumdan 4'ünde anlamlıdır.
- **Beş tohum neden önemlidir.** Yalnızca 42 numaralı tohum AUROC etkisi göstermez (+0.003, p = 0.46).

**Derivasyon azaltma** (ayrıntılı görev, 67 bulgu, çok etiketli, tohumlar 42–46).

| Derivasyon | Macro-AUROC | Sıcaklık ölçeklemeden önce → sonra ECE |
|---:|---:|---|
| 12 | 0.951 ± 0.004 | 0.034 → 0.032 |
| 6 (I, II, V1, V2, V3, V5) | 0.950 ± 0.001 | 0.035 → 0.033 |
| 3 (I, II, V2) | 0.946 ± 0.002 | 0.038 → 0.036 |
| 1 (I) | 0.906 ± 0.005 | 0.054 → 0.040 |

12 derivasyondan bire geçmek, sınıf grubuna göre çok farklı bedeller öder:

| Sınıf grubu | Δ AUROC (12 → 1 derivasyon) |
|---|---:|
| NORM | −0.002 |
| ritim | −0.013 |
| iletim | −0.025 |
| hipertrofi | −0.035 |
| ST/T | −0.054 |
| infarktüs | −0.093 |
| morfoloji | −0.126 |

- **Kaybın yaşandığı yer.** Kaybın neredeyse tamamı üç derivasyon ile bir derivasyon arasında gerçekleşir.
- **Kalibrasyon.** Bir derivasyon ile on iki derivasyon arasındaki ECE oranı, sıcaklık ölçeklemeden [15] önce 1.60 ± 0.22, sonra 1.26 ± 0.10'dur.

## 5. "Referans düğüm"ün üç okuması

### 5.1 R1: veri artırma olarak fiducial nokta bükmesi

**Uygulama.** Mevcut kod, her derivasyonda P, Q, R, S ve T noktalarını bulur (Pan–Tompkins tarzı bir algılayıcı), her parçaya kübik enterpolasyonlu düğümler ekler ve sinyali özgün uzunluğuna yeniden örnekler.

**Kusurlar** (200 Chapman kaydı üzerinde denetlenmiştir):
- belirleyicidir (deterministik), dolayısıyla her zaman aynı kopyayı üretir;
- her derivasyon ayrı ayrı bükülür, bu nedenle I ve II derivasyonları arasındaki R tepesi kaymaları kayıtların %20.5'inde 10 ms'den fazla değişir;
- yalnızca parçaları uzatır: ortanca QRS +%7.6, PR +%3.8;
- kayıtların %3'ünde yanlış uzunlukta bir sinyal döndürür.

**Düzeltilmiş değişken.**
- Fiducial noktalar bir kez, II. derivasyonda bulunur ve 12 derivasyonun tümüne tek bir zaman bükmesi uygulanır.
- Her parça, her çekimde rastgele uzatılır veya kısaltılır (QRS ±%8 içinde, diğer parçalar ±%4 içinde).
- Sinyal, Catmull–Rom enterpolasyonuyla yeniden örneklenir.

**Kollar** (tohumlar 42–46, 25 koşu):
- `none`;
- `mild` (ölçek, gürültü, kaydırma);
- `extras`: ±50 ms kaydırma, genlik ölçeği, 0.5 Hz taban çizgisi dalgalanması ve 20 dB gürültü, bükme olmadan;
- `refnode_orig`: özgün bükme, ardından `extras` adımları;
- `refnode_corr`: düzeltilmiş bükme, ardından `extras` adımları.

| Kol | Chapman F1 | Chapman AUROC | PTB-XL F1 | PTB-XL AUROC |
|---|---:|---:|---:|---:|
| `none` | 0.720 | 0.946 | 0.506 | 0.878 |
| `mild` | 0.723 | 0.950 | 0.508 | 0.888 |
| `extras` | 0.712 | 0.958 | 0.510 | 0.897 |
| `refnode_orig` | 0.714 | 0.956 | 0.526 | 0.898 |
| `refnode_corr` | 0.711 | 0.959 | 0.528 | 0.899 |

**`extras` ile karşılaştırılan birincil karşılaştırmalar:**

| Karşılaştırma | Chapman F1 | PTB-XL AUROC | Hüküm |
|---|---|---|---|
| `refnode_orig` − `extras` | +0.002 (1/5) | +0.001 (0/5) | tespit edilebilir etki yok |
| `refnode_corr` − `extras` | −0.001 (2/5) | +0.002 (2/5) | tespit edilebilir etki yok |

- **Dışlanan etki büyüklüğü.** t-aralıkları, her iki uç noktada yaklaşık ±0.02'den büyük etkileri dışlar.
- **`none`'a göre AUROC kazancının kaynağı.** Veri artırma, AUROC'u alan içinde yaklaşık +0.01, sıfır atışta +0.02 artırır. Bu kazanç bükmeden değil, ortak `extras` adımlarından gelir.
- **Veri artırmadan F1 kazancı yok.** Hiçbir veri artırma macro-F1'i artırmaz.
- **Katmanlar 1–9 (A0).** Bu deneyin eğitilmiş modellerini PTB-XL katmanları 1–9 üzerinde yeniden puanlamak da etki bulmaz. Bükme eksi `extras` için F1 değişimi +0.006 (özgün) ve +0.018 (düzeltilmiş) olup Holm düzeltmeli p = 0.55 ve 0.49'dur.

### 5.2 R2: danışmanların eğri sadeleştirmesi

**Algoritma.**
- 5,000 noktalı bir çoklu doğru (polyline) olarak her derivasyon açgözlü biçimde sadeleştirilir. Her adım, komşuları A ve C arasında kalan iç B noktasını, en küçük d(B) = |AB| + |BC| − |AC| ≥ 0 değeriyle siler. Bu, 500 nokta kalana kadar sürer.
- Bunu bir yığın (heap) ile yeniden uyguladık. 24 test derivasyonunda özgün uygulamayla tam olarak örtüşür.
- **Özgün uygulamadaki hata:** ham int16 değerlerinin karesini alır; bu değerler 181 µV'u aşan genliklerde taşar.

**Öznitelikler.** Her derivasyonun 499 kenarının ve 498 kirişinin normalleştirilmiş uzunlukları: derivasyon başına 997 değer, kayıt başına 11,964.

| Deney (tohumlar) | Neyin test edildiği | Sonuç |
|---|---|---|
| **G1** (42–46) | Başlangıçta önerildiği gibi, 11,964 özniteliğin doğrusal bir SVM'ye ve yoğun bir ağa verilmesi | Macro-F1 **0.123** (SVM) ve 0.213 (yoğun), CNN için 0.720'ye karşılık. AUROC alan içinde 0.563 ve sıfır atışta 0.521. **Zarar verir**, 5/5 tohum |
| **G2-A** (47–51) | 500 düğüm üzerine kurulan sıradan bağımsız özet (derivasyon başına kenarların ve kirişlerin 11 nicelği, 264 değer), 500 düzgün aralıklı örnek üzerindeki aynı özetle karşılaştırılmıştır | −0.018 F1 (4/5), −0.056 sıfır atış AUROC (5/5): **zarar verir**. Düğümler düzgün örneklerden *daha kötü* noktalardır |
| **G2-B** (47–51) | CNN gömmesi (embedding) artı düğüm özeti, yalnızca gömme ile karşılaştırılmıştır (lojistik başlıklar) | +0.0145 test F1 (5/5), 0.718'den 0.733'e; sıfır atış etkisi yok. Düzgün özet üzerine kurulmuş sonradan (post hoc) bir kontrol +0.016 verir ve düğüm eksi düzgün −0.001'dir (0/5): **kazanç düğüme özgü değildir** |
| **G3** (52–56) | Veri artırma: 0.5 olasılıkla bir eğitim kaydı, k ∈ {250, …, 1,250} düğümden yeniden kurulmuş hâliyle değiştirilir | Düğüm − none: +0.001 F1 [−0.009, +0.011], +0.003 AUROC [−0.018, +0.023]. Düğüm − hata açısından eşleştirilmiş düzgün yeniden kurulum: +0.004 / −0.005. **Tespit edilebilir etki yok** |
| **G4** (52–56) | G2-B'nin düzgün özetli hibritinin, onunla hiç kullanılmamış CNN'ler üzerinde doğrulanması | Test F1 +0.016 (5/5) tekrarlanır. Katman 10 AUROC +0.001 (1/5) tekrarlanmaz. CNN'in kendi başlığına karşı, katmanlar 1–8 F1'ine zarar verir (−0.008, 4/5). **Doğrulanmadı** |

**R2 neden başarısız olur?**
1. *Dizilim.* j. öznitelik "j. kenar"dır, ancak düğümler farklı kayıtlarda farklı zamanlara düşer; bu nedenle j. öznitelik her kayıtta farklı bir anlam taşır. Aynı uzunluklar, sıradan bağımsız nicelikler olarak 0.440 macro-F1'e ulaşırken (G2, tohumlar 47–51), konuma göre dizildiğinde 0.123'e ulaşır (G1, tohumlar 42–46). İkisi farklı tohum kümelerinden geldiği için bu karşılaştırma eşleştirilmemiştir.
2. *Nokta seçimi.* Ön işlemeden sonra ölçüldüğünde, düğümlerden yapılan bir yeniden kurulum, düzgün örneklerden yapılan bir yeniden kuruluma göre sinyale yalnızca yaklaşık 480 noktanın altında daha yakındır. 1,250 noktada hatası dört kat daha büyüktür (0.055'e karşı 0.21 SD birimi). Burada test edilmemiş olası bir neden, açgözlü maliyetin noktaları 40 Hz filtresinin kaldırdığı yüksek frekanslı ayrıntıya da harcamasıdır.

### 5.3 R3: destek vektör makinesi okuması

**S1** (tohumlar 42–46, `none` kolu): CNN gömmesi (embedding) üzerinde doğrusal bir SVM; aynı gömme üzerindeki lojistik bir başlıkla ve CNN'in kendi softmax başlığıyla karşılaştırılmıştır.

| Karşılaştırma | Uç nokta | Δ | Tohumlar | Hüküm |
|---|---|---:|---:|---|
| SVM − lojistik başlık | Chapman macro-F1 | +0.005 | 1/5 | tespit edilebilir etki yok |
| SVM − lojistik başlık | Chapman macro-AUROC | −0.030 | 5/5 | **zarar verir** |
| SVM − lojistik başlık | PTB-XL katman 10 macro-AUROC | −0.033 | 4/5 | **zarar verir** |
| SVM − CNN'in kendi başlığı | Chapman macro-F1 | +0.013 | 4/5 | iyileştirir |
| SVM − CNN'in kendi başlığı | Chapman macro-AUROC | −0.024 | 4/5 | **zarar verir** |

- CNN'in kendi başlığına göre F1 kazancı, gömme üzerinde doğrusal bir başlığın yeniden uydurulmasından gelir. Lojistik bir başlık da aynısını yapar; dolayısıyla SVM'nin kendisi hiçbir şey katmaz.
- SVM, her karşılaştırmada AUROC'u düşürür.

G1'in referans düğüm öznitelikleri üzerindeki SVM'si (0.123 macro-F1, §5.2), bu okumanın ikinci testidir.

## 6. Neyi iyileştirir: doğrulama verisi üzerinde seçim, görülmemiş tohumlar üzerinde doğrulama

### 6.1 Tasarım (G5)

**Seçim ve doğrulama ayrıdır.**
- *Eleme* (tohumlar 57–61) **kördür**: eğitici, Chapman test ayrımını veya PTB-XL katman 10'u ne puanlar ne de kaydeder.
- Adaylar `extras` ile Chapman doğrulama macro-F1'i ve PTB-XL katman 9 macro-AUROC'u üzerinden karşılaştırılır.
- *Doğrulama* yalnızca kazananı, 62–66 numaralı tohumlarda yeniden eğitir ve test uç noktalarını bir kez puanlar.

**Adaylar**, hepsi `extras` üzerine kurulu ve ayarları önceden sabitlenmiş:
1. λ ~ Beta(0.2, 0.2) ile mixup [17];
2. ağırlıkların 0.999 sönümlü üstel hareketli ortalaması (bkz. [18]);
3. maskeleme: p = 0.5 ile tüm derivasyonlarda rastgele 1 s'lik bir pencere, artı p = 0.1 ile sıfırlanan her derivasyon ([19]'daki gibi);
4. üçü birlikte;
5. beş `extras` CNN'inden oluşan bir derin topluluk (ensemble) [16];
6. üç değişiklikle eğitilmiş beş CNN'den oluşan bir derin topluluk (ensemble).

**Eleme sırasında topluluklar (ensemble).** Farklı ayrımlarda eğitilen modellerin ortalaması Chapman doğrulama verisi üzerinde alınamaz. Bu nedenle topluluklar yalnızca katman 9 üzerinde, birini dışarıda bırak (leave-one-out) biçiminde elenmiştir: diğer dört tohumun modelleri, her tohumun `extras` modeline karşı.

**Uygunluk.** Bir aday, ancak ortalama farkları şöyle ise uygundur:
- tek ağlar: doğrulama F1'inde ve katman 9 AUROC'unda pozitif, katman 9 F1'inde ve doğrulama AUROC'unda negatif olmayan;
- topluluklar (ensemble): katman 9 F1'inde ve katman 9 AUROC'unda pozitif.

**Seçim puanı.**
- puan = min(ΔF1 / 0.015, ΔAUROC / 0.02). ΔF1, tek ağlar için doğrulama F1'i, topluluklar (ensemble) için katman 9 F1'idir. Eşikler, gözlenen tohumlar arası yayılım göz önüne alındığında 5 tohumdan 4'ü kuralını geçebilecek yaklaşık etkilerdir.
- Doğrulama yalnızca en iyi puan en az 0.5 ise çalıştırılır.

**Topluluk (ensemble) üyeleri tek bir ayrımı paylaşır.** Aksi hâlde bir üyenin eğitim kayıtları, bir başkasının test kümesinde yer alırdı.
- Bu nedenle ayrım tohumu, ilklendirme tohumundan ayrılmıştır: g grubu, g ayrımını ve m = 0 … 4 için 100g + m ilklendirmelerini kullanır.
- Karşılaştırıcı, herhangi bir koşudan önce adlandırılmış olan m = 0 üyesidir.

**"Genel olarak iyileştirir"** her ikisini de gerektirir:
- her iki eş birincil uç noktada "iyileştirir";
- hiçbir kümede (Chapman test; PTB-XL katmanları 10, 9 ve 1–8) ve hiçbir metrikte "zarar verir" olmaması.

### 6.2 Sonuçlar

**Eleme** (`extras`'a göre ortalama Δ, yalnızca doğrulama verisi):

| Aday | Δ doğrulama F1 | Δ katman 9 F1 | Δ katman 9 AUROC | Puan |
|---|---:|---:|---:|---|
| mixup | +0.003 | −0.003 | −0.007 | uygun değil |
| ağırlık ortalaması | +0.004 | +0.025 | −0.009 | uygun değil |
| maskeleme | −0.003 | +0.022 | −0.001 | uygun değil |
| üçü birlikte | +0.006 | +0.015 | −0.005 | uygun değil |
| **`extras` topluluğu (ensemble)** | – | +0.019 | +0.014 | **0.70, seçildi** |
| üçü birlikte topluluğu (ensemble) | – | +0.020 | +0.006 | 0.32 |

Tek ağlı her değişiklik, katman 9 AUROC'unu düşürmüştür.

**Doğrulama** (5 grup × 5 üye; topluluk eksi üye 0; ortalama, gruplar arası %95 t-aralığı, ortalamanın işaretinde anlamlı gruplar):

| Küme | Metrik | Δ | %95 GA | Gruplar | Hüküm |
|---|---|---:|---|---:|---|
| Chapman test * | macro-F1 | **+0.014** | [+0.007, +0.021] | 4/5 | iyileştirir |
| Chapman test | macro-AUROC | +0.012 | [+0.005, +0.018] | 5/5 | iyileştirir |
| PTB-XL katman 10 | macro-F1 | +0.007 | [−0.008, +0.021] | 1/5 | tespit edilebilir etki yok |
| PTB-XL katman 10 * | macro-AUROC | **+0.019** | [+0.006, +0.032] | 4/5 | iyileştirir |
| PTB-XL katman 9 † | macro-F1 | +0.016 | [+0.012, +0.021] | 3/5 | tespit edilebilir etki yok |
| PTB-XL katman 9 † | macro-AUROC | +0.021 | [+0.008, +0.034] | 4/5 | iyileştirir |
| PTB-XL katmanlar 1–8 | macro-F1 | +0.010 | [+0.002, +0.017] | 4/5 | iyileştirir |
| PTB-XL katmanlar 1–8 | macro-AUROC | +0.020 | [+0.011, +0.028] | 5/5 | iyileştirir |

\* eş birincil uç nokta. † Katman 9 eleme kümesiydi; bu nedenle bu iki satır doğrulamaya değil, yalnızca zarar denetimine hizmet eder.

**Hüküm: genel olarak iyileştirir.**
- Chapman macro-F1 0.713'ten 0.727'ye; PTB-XL katman 10 macro-AUROC 0.892'den 0.910'a yükselir.
- Her eş birincil uç noktada bir grup anlamlılığı kaçırır: F1'de 62 numaralı grup (+0.006, p = 0.096) ve AUROC'ta 66 numaralı grup (+0.002, p = 0.59).
- Chapman testinde beklenen kalibrasyon hatası, topluluk (ensemble) için daha yüksektir (0.145'e karşı 0.167; betimleyici, test edilmemiştir).

## 7. Tartışma

**Referans düğüm okumaları.**
- *R1 (fiducial bükme).* Kusurları giderilmiştir ve iki değişken de hiçbir şeyi değiştirmez. Burada test edilmemiş makul bir neden büyüklüktür: 100 Hz'de 80–100 ms'lik bir QRS'nin ±%8 değişimi bir örnekten azdır, oysa ortak kaydırma ve gürültü sinyali çok daha fazla değiştirir.
- *R2 (eğri sadeleştirme).* İki belirlenebilir nedenle başarısız olur: konumsal bir dizilim ve düzgün örneklemeden daha kötü nokta seçimi.
- *R3 (SVM).* Bir SVM başlığı AUROC'u düşürür ve F1'i, aynı gömme (embedding) üzerindeki lojistik bir başlıktan daha iyi değildir.
- *Sıfır sonucun kapsamı.* Test edilen değişkenler ve ayarlar için geçerlidir: danışmanların düğüm sayısı, protokolün bükme genlikleri, 100 Hz girdi ve 11 sınıf. Diğer ayarlar ayrı deneylerdir.

**Neyin işe yaradığı ve neden güvenilir olduğu.**
- Beş CNN'lik topluluk (ensemble), test verisine kör yapılan bir seçimi, ardından görülmemiş tohumlar üzerinde tek bir doğrulamayı geçen tek değişikliktir.
- G2-B'nin sonradan (post hoc) hibriti ilk tohumlarında aynı derecede iyi görünmüştür (+0.007 sıfır atış AUROC, 4/5). Aynı türden doğrulamada başarısız olmuştur (G4: +0.001, 1/5).
- Topluluğun (ensemble) çalışmasının olası bir nedeni, burada test edilmemiştir: ortalama alma, aynı kol çifti için aksi hâlde zıt işaretli anlamlı farklar üreten tohumlar arası varyansı azaltır (§5.1).
- Sıfır atış AUROC kazancı (+0.019), alan içi kazancından (+0.012) daha büyüktür. Bu betimleyici bir karşılaştırmadır ve toplulukların (ensemble) veri kümesi kayması altında dayanıklı olduğuna dair bildirimlerle tutarlıdır [20].

**Dersler.**
1. Veri artırmadan önce ayır ve önce sızıntı denetimi yap.
2. Tek bir tohum her yanıtı verebilir. Burada, yalnızca 42 numaralı tohum ön eğitimden hiçbir fayda göstermemiştir (+0.003 AUROC, p = 0.46); beş tohum ise faydayı doğrulamıştır (+0.017, 4/5). Tek tohumlu bir kalibrasyon oranı (1.18) da, beş tohumlu değerin (1.26) aksine bir yanlışlama gibi görünmüştür.
3. Daima eşleştirilmiş bir kontrol çalıştır. Düzgün örnekleme, G2-A, G2-B ve G3'te referans düğümlere eşit olmuş veya onları geçmiştir.
4. Doğrulama verisi üzerinde seç ve görülmemiş veri üzerinde doğrula. Sonradan (post hoc) elde edilen bir kazanç, doğrulanana kadar bildirilmemelidir.

**Sınırlılıklar.**
- **Model ve veri.** Ana deneyler için tek mimari, 100 Hz girdi ve 11 sınıf.
- **Topluluk (ensemble) karşılaştırması.** Topluluk (ensemble), bağımsız olarak eğitilmiş bir ağla değil, kendi üyesiyle karşılaştırılır. Beş kat işlem maliyeti vardır ve olasılıkları daha az iyi kalibre edilmiştir.
- **Çoklu karşılaştırma.** İkincil karşılaştırmalarda çoklu karşılaştırma düzeltmesi yoktur.
- **Altörnekleme.** Önceki sürümler kazançlarını anti-aliasing'li altörneklemeye atfetmiştir. Düzeltilmiş işlem hattında girdi uzunluğu karşılaştırması yapılmamıştır; bu nedenle altörneklemenin kendi etkisi çürütülmemiş, test edilmemiştir.
- **Tez başlığı.** Onaylanmış öneri, başlığın hangi referans düğüm okumasını kastettiğini belirtmez. Yanıt, bu sonuçların nasıl çerçevelendiğini değiştirebilir, ancak sonuçların kendisini değiştirmez.

**Tezin burada ele alınmayan diğer bölümleri.** Aynı işlem hattı, kâğıt görüntülerinden sayısallaştırılmış EKG'leri ve bunların düzenini okuyan bir görü-dil modelini incelemek için kullanılmıştır. Standart 3×4 çıktılarda, 10 s'lik ritim şeridi, 2.5 s'lik I. derivasyon bölümünden çok daha iyi bir sınıflandırıcı girdisidir (macro-AUROC 0.801'e karşı 0.914). Modelin düzen okumaları sayısallaştırmayı 3 dB'den fazla iyileştirir, ancak tanıları yararlı bir ikinci görüş değildir. Bu sonuçlar ayrıca bildirilmektedir.

## 8. Sonuç

1. Daha önce bildirilen %88.43 → %97.34 sayıları veri sızıntısı bulunan bir işlem hattından gelmiştir ve geçersizdir. Düzeltilmiş bir işlem hattında CNN, alan içinde 0.950 macro-AUROC'a, PTB-XL üzerinde sıfır atışta 0.888'e ulaşır; Chapman ön eğitimi artı ince ayar ise 0.959'a ulaşır.
2. **R1 (fiducial bükme).** Tespit edilebilir etki yok (yaklaşık ±0.02'yi aşan etkiler dışlanmıştır).
3. **R2 (eğri sadeleştirme).**
   - Öznitelikleri, başlangıçta dizildikleri gibi, şansa yakın sınıflandırır (macro-F1 0.123).
   - Düzgün örneklemeden daha kötü noktalar seçer.
   - Veri artırma olarak tespit edilebilir bir etkisi yoktur.
   - Verdiği görünen tek kazanç (G2-B) düğümlere özgü değildir ve sıfır atış kısmı doğrulanmamıştır (G4).
4. **R3 (SVM).** Bir SVM başlığı AUROC'u düşürür ve F1'i, aynı gömme (embedding) üzerindeki lojistik bir başlıktan daha iyi değildir.
5. Doğrulama verisi üzerinde seçilen ve görülmemiş tohumlar üzerinde bir kez doğrulanan altı eğitim değişikliği arasında, genel olarak yalnızca beş CNN'lik bir topluluk (ensemble) iyileştirir: alan içinde +0.014 macro-F1 ve sıfır atışta +0.019 macro-AUROC; hiçbir metrik kötüleşmemiştir.

## 9. Veri, kod ve sonuç dosyaları

Her iki derlem de PhysioNet üzerinde açıkça erişilebilir durumdadır [2], [9]. Kod, protokoller ve sonuç dosyaları proje deposundadır *(bağlantı yayımlandığında verilecektir)*.

| Bölüm | Sonuç dosyası |
|---|---|
| §4 | `results/h1_*.json`, `results/e3_lead_calibration_5seeds.json` |
| §5.1 | `results/refnode_ablation_summary.json` (A0: `results/followup_s1_a0_g1_summary.json`) |
| §5.2 | `results/followup_s1_a0_g1_summary.json`, `results/g2_summary.json`, `results/g2_hybrid_uniform_summary.json`, `results/g3_summary.json`, `results/g4_summary.json` |
| §5.3 | `results/followup_s1_a0_g1_summary.json` |
| §6 | `results/g5_screen_summary.json`, `results/g5_confirm_summary.json` |

Her deneyin protokolü ve tam tabloları `RefNode_Experiment_Protocol.md`, `S1_A0_G1_Experiment_Protocol.md`, `G2_OrderFree_RefNode_Protocol.md`, `G3_NodeRebuild_Augmentation_Protocol.md`, `G4_Hybrid_Head_Confirmation_Protocol.md` ve `G5_Recipe_Screen_Confirm_Protocol.md` dosyalarındadır.

## Kaynaklar

1. Hannun, A. Y., Rajpurkar, P., Haghpanahi, M., et al. (2019). Cardiologist-level arrhythmia detection and classification in ambulatory electrocardiograms using a deep neural network. *Nature Medicine, 25*(1), 65–69. https://doi.org/10.1038/s41591-018-0268-3
2. Wagner, P., Strodthoff, N., Bousseljot, R.-D., et al. (2020). PTB-XL, a large publicly available electrocardiography dataset. *Scientific Data, 7*(1), 154. https://doi.org/10.1038/s41597-020-0495-6
3. Strodthoff, N., Wagner, P., Schaeffter, T., & Samek, W. (2021). Deep learning for ECG analysis: Benchmarks and insights from PTB-XL. *IEEE Journal of Biomedical and Health Informatics, 25*(5), 1519–1528. https://doi.org/10.1109/JBHI.2020.3022989
4. Perez Alday, E. A., et al. (2020). Classification of 12-lead ECGs: the PhysioNet/Computing in Cardiology Challenge 2020. *Physiological Measurement, 41*(12), 124003. https://doi.org/10.1088/1361-6579/abc960
5. Reyna, M. A., Sadr, N., Perez Alday, E. A., et al. (2021). Will two do? Varying dimensions in electrocardiography: The PhysioNet/Computing in Cardiology Challenge 2021. In *Computing in Cardiology* (pp. 1–4). https://doi.org/10.23919/CinC53138.2021.9662687
6. Nazarkulov, E. (2026). Re-examining 12-lead ECG benchmarks: Anti-aliased decimation, label granularity, and cross-dataset transfer. In *Proceedings of the 1st International Turkic World Congress on Artificial Intelligence and Digital Transformation (TURKWAI 2026)* (pp. 313–317). Bishkek. *(Results withdrawn; see §1.)*
7. Kapoor, S., & Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based science. *Patterns, 4*(9), 100804. https://doi.org/10.1016/j.patter.2023.100804
8. Nazarkulov, E., & Sultanov, R. Dataset shift and lead reduction in a compact 12-lead ECG classifier: A leakage-audited, multi-seed study. Manuscript in preparation (IISEC 2027).
9. Zheng, J., Guo, H., & Chu, H. (2022). A large scale 12-lead electrocardiogram database for arrhythmia study (version 1.0.0). *PhysioNet*. https://doi.org/10.13026/wgex-er52
10. Zheng, J., Zhang, J., Danioko, S., et al. (2020). A 12-lead electrocardiogram database for arrhythmia research covering more than 10,000 patients. *Scientific Data, 7*(1), 48. https://doi.org/10.1038/s41597-020-0386-x
11. Goldberger, A. L., Amaral, L. A. N., Glass, L., et al. (2000). PhysioBank, PhysioToolkit, and PhysioNet: Components of a new research resource for complex physiologic signals. *Circulation, 101*(23), e215–e220. https://doi.org/10.1161/01.CIR.101.23.e215
12. Virtanen, P., Gommers, R., Oliphant, T. E., et al. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods, 17*(3), 261–272. https://doi.org/10.1038/s41592-019-0686-2
13. Iwana, B. K., & Uchida, S. (2021). An empirical survey of data augmentation for time series classification with neural networks. *PLoS ONE, 16*(7), e0254841. https://doi.org/10.1371/journal.pone.0254841
14. Loshchilov, I., & Hutter, F. (2019). Decoupled weight decay regularization. In *Proceedings of ICLR*.
15. Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017). On calibration of modern neural networks. In *Proceedings of ICML*, PMLR 70, 1321–1330.
16. Lakshminarayanan, B., Pritzel, A., & Blundell, C. (2017). Simple and scalable predictive uncertainty estimation using deep ensembles. In *Advances in Neural Information Processing Systems 30*. https://doi.org/10.48550/arXiv.1612.01474
17. Zhang, H., Cisse, M., Dauphin, Y. N., & Lopez-Paz, D. (2018). mixup: Beyond empirical risk minimization. In *International Conference on Learning Representations (ICLR)*. https://doi.org/10.48550/arXiv.1710.09412
18. Polyak, B. T., & Juditsky, A. B. (1992). Acceleration of stochastic approximation by averaging. *SIAM Journal on Control and Optimization, 30*(4), 838–855. https://doi.org/10.1137/0330046
19. Park, D. S., Chan, W., Zhang, Y., et al. (2019). SpecAugment: A simple data augmentation method for automatic speech recognition. In *Proc. Interspeech 2019* (pp. 2613–2617). https://doi.org/10.21437/Interspeech.2019-2680
20. Ovadia, Y., Fertig, E., Ren, J., et al. (2019). Can you trust your model's uncertainty? Evaluating predictive uncertainty under dataset shift. In *Advances in Neural Information Processing Systems 32*. https://doi.org/10.48550/arXiv.1906.02530
