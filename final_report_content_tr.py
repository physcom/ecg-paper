"""Turkish text of the final (Güz 2026) thesis reports.

Every number comes from the corrected pipeline (ML/ekg/results/*.json, tabulated in
ML/ekg/training/MSC_RESEARCH_PLAN.md and EKG_Dissertation_Paper_TR.md).
"""

TITLE = (
    "Referans düğüm yöntemiyle sinyal büyütmeye dayalı 12 kanallı elektrokardiyografi (EKG) "
    "kullanarak kalp hastalıklarını teşhis etmek için sinir ağı"
)

FIG = "Şekil"
TAB = "Tablo"

FIGURES = {
    "h1": ("final_tr_1_dataset_shift.png",
           "Veri kümesi kayması: dört eğitim kolunun macro-F1 ve macro-AUROC değerleri (5 tohum, ortalama ± SS)"),
    "leads": ("final_tr_2_lead_reduction.png",
              "12 derivasyondan tek derivasyona (I) geçişte sınıf grubuna göre AUROC kaybı"),
    "nodes": ("final_tr_3_reference_nodes.png",
              "Danışmanların eğri sadeleştirme algoritmasının seçtiği 500 referans düğüm ile 500 düzgün örneğin karşılaştırması"),
    "forest": ("final_tr_4_forest.png",
               "Referans düğüm ve topluluk deneylerinin iki eş birincil uç noktadaki eşleştirilmiş farkları"),
}

TABLES = {
    "h1": ("Veri kümesi kayması sonuçları (11 sınıf, 12 derivasyon, tohumlar 42–46, ortalama ± SS)",
           ["Kol", "Eğitim verisi", "Macro-F1", "Macro-AUROC"],
           [["Alan içi (Chapman testi)", "Chapman", "0.723 ± 0.006", "0.950 ± 0.004"],
            ["Sıfır atış (PTB-XL katman 10)", "Chapman", "0.508 ± 0.018", "0.888 ± 0.011"],
            ["Sıfırdan (PTB-XL katman 10)", "PTB-XL katman 1–8", "0.603 ± 0.029", "0.943 ± 0.006"],
            ["Ön eğitim + ince ayar (PTB-XL katman 10)", "Chapman → PTB-XL 1–8", "0.673 ± 0.014", "0.959 ± 0.003"]]),
    "leads": ("Derivasyon azaltma sonuçları (67 bulgu, çok etiketli, tohumlar 42–46)",
              ["Derivasyon", "Macro-AUROC", "ECE (sıcaklık ölçeklemeden önce → sonra)"],
              [["12", "0.951 ± 0.004", "0.034 → 0.032"],
               ["6 (I, II, V1, V2, V3, V5)", "0.950 ± 0.001", "0.035 → 0.033"],
               ["3 (I, II, V2)", "0.946 ± 0.002", "0.038 → 0.036"],
               ["1 (I)", "0.906 ± 0.005", "0.054 → 0.040"]]),
    "r1": ("Fiducial bükme deneyi: kol ortalamaları (tohumlar 42–46, 25 koşu)",
           ["Kol", "Chapman F1", "Chapman AUROC", "PTB-XL F1", "PTB-XL AUROC"],
           [["none", "0.720", "0.946", "0.506", "0.878"],
            ["mild", "0.723", "0.950", "0.508", "0.888"],
            ["extras", "0.712", "0.958", "0.510", "0.897"],
            ["refnode_orig", "0.714", "0.956", "0.526", "0.898"],
            ["refnode_corr", "0.711", "0.959", "0.528", "0.899"]]),
    "refnode": ("Referans düğüm yönteminin üç okumasının özeti",
                ["Okuma / deney", "Ne test edildi", "Sonuç", "Hüküm"],
                [["R1, fiducial bükme (tohumlar 42–46)", "Bükme + extras, extras'a karşı",
                  "Chapman F1 +0.002 / −0.001; PTB-XL AUROC +0.001 / +0.002", "Etki yok"],
                 ["R2-G1 (42–46)", "11,964 düğüm özniteliği → SVM / yoğun ağ",
                  "Macro-F1 0.123 / 0.213 (CNN 0.720)", "Zarar verir (5/5)"],
                 ["R2-G2-A (47–51)", "Düğüm özeti, düzgün özete karşı",
                  "F1 −0.018 (4/5), AUROC −0.056 (5/5)", "Zarar verir"],
                 ["R2-G2-B (47–51)", "CNN + düğüm özeti, yalnız CNN'e karşı",
                  "F1 +0.0145 (5/5); düzgün özet aynı kazancı verir", "Düğüme özgü değil"],
                 ["R2-G3 (52–56)", "Düğümlerden yeniden kurulumla veri artırma",
                  "F1 +0.001, AUROC +0.003", "Etki yok"],
                 ["R2-G4 (52–56)", "G2-B hibritinin yeni tohumlarda doğrulanması",
                  "Katman 10 AUROC +0.001 (1/5)", "Doğrulanmadı"],
                 ["R3-S1 (42–46)", "CNN gömmesi üzerinde SVM, lojistik başlığa karşı",
                  "F1 +0.005 (1/5); AUROC −0.030 (5/5)", "AUROC'a zarar verir"]]),
    "g5": ("Topluluk doğrulaması (5 grup × 5 üye; topluluk eksi üye 0)",
           ["Küme", "Metrik", "Δ", "%95 GA", "Gruplar", "Hüküm"],
           [["Chapman testi *", "macro-F1", "+0.014", "[+0.007, +0.021]", "4/5", "iyileştirir"],
            ["Chapman testi", "macro-AUROC", "+0.012", "[+0.005, +0.018]", "5/5", "iyileştirir"],
            ["PTB-XL katman 10", "macro-F1", "+0.007", "[−0.008, +0.021]", "1/5", "etki yok"],
            ["PTB-XL katman 10 *", "macro-AUROC", "+0.019", "[+0.006, +0.032]", "4/5", "iyileştirir"],
            ["PTB-XL katman 1–8", "macro-F1", "+0.010", "[+0.002, +0.017]", "4/5", "iyileştirir"],
            ["PTB-XL katman 1–8", "macro-AUROC", "+0.020", "[+0.011, +0.028]", "5/5", "iyileştirir"]]),
}
TABLE_NOTE_G5 = "* eş birincil uç nokta."

# ---------------------------------------------------------------------------
# Extended 16-week report
# ---------------------------------------------------------------------------

EXT = {
    "header": [
        "KIRGIZİSTAN-TÜRKİYE MANAS ÜNİVERSİTESİ",
        "LİSANSÜSTÜ EĞİTİM ENSTİTÜSÜ",
        "BİLGİSAYAR MÜHENDİSLİĞİ ANABİLİM DALI",
    ],
    "doc_title": "16 HAFTALIK ARAŞTIRMA STAJI UYGULAMA RAPORU (GÜZ 2026, SON RAPOR)",
    "info": [
        ("Tez konusu", TITLE),
        ("Öğrenci", "Elaman NAZARKULOV (2351y01005)"),
        ("Danışman", "Doç. Dr. Bakıt ŞARŞAMBAYEV"),
        ("Rapor dönemi", "31 Ağustos – 18 Aralık 2026 (Güz dönemi, 16 hafta)"),
    ],
    "intro_heading": "GİRİŞ",
    "intro": [
        "Bu rapor, tez çalışmasının son dönemine ait haftalık çalışma raporudur. Önceki rapor "
        "(24 Nisan 2026) ile bu dönemin başı arasında 1. Uluslararası Türk Dünyası Yapay Zekâ ve "
        "Dijital Dönüşüm Kongresi'nde (TURKWAI 2026, Bişkek, 18–19 Mayıs 2026) bildiri sunulmuş, PTB-XL "
        "veri kümesi üzerinde dış doğrulama betikleri ve kâğıt EKG görüntülerini sinyale çeviren bir "
        "sayısallaştırıcı geliştirilmiştir.",
        "Önemli not: Bu dönemin ilk haftalarında yapılan işlem hattı denetiminde, önceki ara raporlarda "
        "(Güz 2025 ve Bahar 2026) ve TURKWAI 2026 bildirisinde verilen sayısal sonuçların veri "
        "sızıntısı ve hatalı etiket eşlemesi nedeniyle geçersiz olduğu belirlenmiştir. Bu sonuçlar geri "
        "çekilmiştir. Tezin geçerli sonuçları yalnızca bu raporda ve bu dönemin değerlendirme formunda "
        "verilen düzeltilmiş sonuçlardır.",
    ],
    "week_label": "{n}. Hafta/Апта",
    "weeks": [
        # 1
        ["Dönem, önceki dönem sonuçlarının yeniden üretilebilirlik incelemesiyle başlamıştır. Bahar "
         "döneminde 78 sınıflı Chapman–Shaoxing görevinde bildirilen %97.34 doğruluk, PTB-XL üzerindeki "
         "yayımlanmış kıyaslama değerleriyle (Strodthoff vd., 2021) karşılaştırılmış ve beklenenden çok "
         "yüksek bulunmuştur. Makine öğrenmesinde veri sızıntısının türlerini sınıflandıran çalışma "
         "(Kapoor ve Narayanan, 2023) incelenmiş ve eğitim kodunun satır satır denetlenmesine karar "
         "verilmiştir. Denetim için bir kontrol listesi hazırlanmıştır: ayrım sırası, veri artırmanın "
         "uygulandığı yer, sınıf sınırının uygulandığı yer, yinelenen kayıtlar, etiket eşlemesi ve "
         "kontrol noktası seçimi."],
        # 2
        ["Sızıntı denetimi yapılmıştır. Artırılmış kopyaların eğitim/test ayrımından önce üretildiği, "
         "dolayısıyla test kümesinde eğitim kayıtlarının yakın kopyalarının bulunduğu belirlenmiştir. Sınıf "
         "başına sınır da ayrımdan önce uygulandığı için test kümesi yapay olarak dengelenmişti. Ayrıca "
         "87 bayt düzeyinde özdeş kayıt bulunmuştur. Düzeltme: önce gerçek kayıtlar ayrılmakta, veri "
         "artırma yalnızca eğitim ayrımına ve eğitim sırasında anlık olarak uygulanmakta, sınıf sınırı "
         "yalnızca eğitim ayrımında kullanılmakta ve yinelenen kayıtlar ayrımdan önce çıkarılmaktadır. "
         "Ayrımın doğruluğu kod içinde bir assertion ile denetlenmektedir."],
        # 3
        ["Etiket ve görev tanımı denetimi yapılmıştır. Elle yazılmış SNOMED CT eşlemesinin birkaç koda "
         "yanlış tanı adı verdiği bulunmuştur (ör. PVC \"PAC\", ST depresyonu \"AV blok\", IRBBB \"VF\" "
         "olarak adlandırılmıştı). Bunun yerine resmî PhysioNet/CinC 2021 eşlemesi kullanılmıştır "
         "(Reyna vd., 2021). Kayıtların %51'i çok etiketli olduğu hâlde tek bir softmax etiketine "
         "zorlandığı için ayrıntılı görev çok etiketli (sigmoid + BCE) olarak yeniden tanımlanmıştır. "
         "×10 altörnekleme etkin bant genişliğini yaklaşık 20 Hz'e düşürdüğü için ×5 altörneklemeyle "
         "100 Hz'e geçilmiştir. Kontrol noktası artık doğruluğa göre değil, doğrulama macro-AUROC'u veya "
         "macro-F1'ine göre seçilmektedir. Tüm metrikler %95 bootstrap güven aralıklarıyla "
         "raporlanmaktadır. Önceki raporların ve TURKWAI 2026 bildirisinin sayısal sonuçları geri "
         "çekilmiştir."],
        # 4
        ["Düzeltilmiş işlem hattıyla dürüst temel model eğitilmiştir: Chapman/Ningbo, I. derivasyon, "
         "67 bulgu, çok etiketli; 45,065 benzersiz kayıt; eğitim/doğrulama/test 30,625 / 5,405 / 9,008. "
         "Sonuç (3 tohum): macro-AUROC 0.909 ± 0.004, macro-F1 0.297 ± 0.006. Ritim bulguları tek "
         "derivasyondan neredeyse tam ayırt edilmektedir (sinüs bradikardisi AUROC 0.999, sinüs "
         "taşikardisi 0.997); infarktüs gibi morfoloji bulguları zayıftır (F1 0.13). Veri artırmanın "
         "ölçülebilir bir etkisi yoktur (0.912'ye karşı 0.908). Önceki \"0.07 → 0.97\" sıçraması tamamen "
         "sızıntıdan kaynaklanmıştır. Araştırma planı tek bir araştırma sorusu ve sayısal yanlışlama "
         "eşikleri olan dört hipotez (H1 veri kümesi kayması, H2 derivasyon azaltma, H3 kâğıt görüntü, "
         "H4 görü-dil modeli) etrafında yeniden yazılmıştır."],
        # 5
        ["H1 (veri kümesi kayması) deneyi yapılmıştır. PTB-XL ile SNOMED CT ↔ SCP-ECG karşılığı bire bir "
         "olan 11 tanı seçilmiş; 12 derivasyon, 100 Hz ve 5 tohum (42–46) kullanılmıştır. Alan içinden "
         "sıfır atışa geçiş 0.062 macro-AUROC ve 0.215 macro-F1 kaybettirmektedir. Chapman ön eğitimi "
         "ve PTB-XL katman 1–8 üzerinde ince ayar, sıfırdan eğitimi +0.017 ± 0.008 AUROC ve +0.070 ± "
         "0.039 F1 ile geçmektedir; fark eşleştirilmiş bootstrap ile 5 tohumun 4'ünde anlamlıdır. Tek "
         "başına 42 numaralı tohum hiçbir etki göstermemiştir (+0.003, p = 0.46); bu, çok tohumlu "
         "protokolün gerekliliğini göstermektedir. Etiket düzeltmesi tek başına sıfır atış macro-F1'ini "
         "0.283'ten yaklaşık 0.51'e çıkarmıştır.",
         ("table", "h1"), ("figure", "h1")],
        # 6
        ["H2 (derivasyon azaltma) deneyi yapılmıştır: 67 bulgulu çok etiketli model, 12, 6 (I, II, V1, "
         "V2, V3, V5), 3 (I, II, V2) ve 1 (I) derivasyonla, 5 tohumda eğitilmiştir. 12 → 3 derivasyon "
         "hipertrofi ve morfoloji dışındaki her grupta 0.02'den az kaybettirmektedir; kaybın büyük kısmı "
         "3 → 1 derivasyon arasında oluşmaktadır. Ritim yalnızca 0.013, infarktüs 0.093, morfoloji 0.126 "
         "AUROC kaybetmektedir. Bir ve on iki derivasyon arasındaki ECE oranı sıcaklık ölçeklemeden "
         "(Guo vd., 2017) önce 1.60 ± 0.22, sonra 1.26 ± 0.10'dur; kalibrasyon hipotezi ne desteklenmiş "
         "ne de yanlışlanmıştır.",
         ("table", "leads"), ("figure", "leads")],
        # 7
        ["H3 (kâğıt görüntü) deneyi yapılmıştır. PTB-XL katman 10'un 2,085 kaydı kalibre kâğıda "
         "(25 mm/s, 10 mm/mV) şerit ve standart 3×4 düzeninde, temiz / hafif / ağır bozulma düzeyleriyle "
         "çizilmiş ve web uygulamasının sayısallaştırıcısıyla geri okunmuştur. Sayısallaştırma hatası "
         "küçüktür (temiz şeritte 0.952 → 0.932 AUROC); asıl kayıp kısa bölümden (2.5 s pencere) ve "
         "zamanlama hatalarından gelmektedir (ağır bulanık şerit 0.566). SNR ile olasılık düşüşü arasındaki "
         "korelasyon −0.5 eşiğine hiç ulaşmadığı için H3 yanlışlanmıştır. Yönlendirme: 3×4 çıktılarda "
         "10 s'lik ritim şeridi doğru girdidir (0.914'e karşı 2.5 s'lik I. derivasyon 0.801). "
         "Sayısallaştırıcıda üç hata düzeltilmiştir (kenar kırpma %6 → %1, 1 mm ızgara tepe seçimi, "
         "süre ile ızgara çelişkisinde süreye öncelik)."],
        # 8
        ["H4 (görü-dil modeli) deneyi yapılmıştır: Qwen3-VL-32B modeli 105 kayıt × 4 koşulda düzen, "
         "kâğıt hızı ve segment süresi okumuştur. Düzen okumasıyla yönlendirilen sayısallaştırma SNR'yi "
         "3×4 düzende +11.5 ve +12.2 dB, bulanık şeritte +7.3 dB artırmış; bulanık şeritte AUROC'u 0.607'den "
         "0.932'ye çıkarmıştır (H4a desteklenmiştir). Modelin kendi tanı okuması ise yararlı değildir: "
         "macro-F1 0.06, CNN ile uyum κ ≈ 0.07; güvenli VLM'in CNN kararını geçersiz kılması doğruluğu "
         "yaklaşık 0.70'ten 0.59'a düşürmüştür (H4b yanlışlanmıştır). Web uygulamasında bu geçersiz kılma "
         "kapatılmış, VLM okuması yalnızca bilgi olarak gösterilmektedir. Sızıntısız model web "
         "uygulamasına yüklenmiş ve uygulama küçük bir sunucuya kurulmuştur."],
        # 9
        ["Tez başlığındaki \"referans düğüm yöntemi\"nin ne anlama geldiği incelenmiştir. Üç farklı okuma "
         "bulunmuştur: R1, proje kodundaki fiducial nokta zaman bükmesi; R2, danışmanların algoritması "
         "(her derivasyonda 5,000 noktadan, kaldırılması çoklu doğruyu en az değiştiren noktayı açgözlü "
         "biçimde silerek 500 \"referans düğüm\" bırakan eğri sadeleştirme ve düğümler arası kenar/kiriş "
         "uzunluklarından 11,964 öznitelik); R3, onaylanmış tez önerisindeki \"referans düğüm yöntemi "
         "(SVM)\" ifadesi. Danışmanların algoritması yığın (heap) yapısıyla hızlı biçimde yeniden yazılmış "
         "ve 24 test derivasyonunda özgün çıktıyla tam olarak örtüştüğü gösterilmiştir. Özgün kodda int16 "
         "değerlerin karesi alınırken 181 µV üzerindeki genliklerde taşma hatası bulunmuştur. Önceki "
         "raporlarda bu yöntemin kaynağı olarak gösterilen iki çalışmanın (Chen vd., 2021; Xu vd., 2022) "
         "kaydına Crossref'te ulaşılamamış, bu kaynaklar kaynakçadan çıkarılmıştır.",
         ("figure", "nodes")],
        # 10
        ["R1 deneyi, sonuçlar görülmeden önce yazılmış bir protokolle yürütülmüştür. Özgün bükmenin "
         "kusurları 200 kayıt üzerinde ölçülmüştür: belirleyicidir, her derivasyonu ayrı büker (kayıtların "
         "%20.5'inde derivasyonlar arası R tepe kayması 10 ms'yi aşar), yalnızca uzatır (QRS +%7.6) ve "
         "kayıtların %3'ünde yanlış uzunluk döndürür. Düzeltilmiş değişkende noktalar II. derivasyonda bir "
         "kez bulunmakta, 12 derivasyona tek bükme rastgele (QRS ±%8, diğer parçalar ±%4) "
         "uygulanmaktadır. Beş kol × beş tohum = 25 koşu yapılmıştır. Her iki bükme de `extras` koluna göre "
         "tespit edilebilir bir etki göstermemiştir; t-aralıkları yaklaşık ±0.02'den büyük etkileri "
         "dışlamaktadır. Veri artırmanın AUROC kazancı bükmeden değil, ortak kaydırma/gürültü adımlarından "
         "gelmektedir.",
         ("table", "r1")],
        # 11
        ["R2 ve R3'ün ilk testleri yapılmıştır. G1: 11,964 düğüm özniteliği, başlangıçta önerildiği gibi "
         "doğrusal SVM'ye ve yoğun ağa verilmiştir. Macro-F1 0.123 (SVM) ve 0.213 (yoğun ağ), CNN'in "
         "0.720 değerine karşı; AUROC alan içinde 0.563, sıfır atışta 0.521'dir (5/5 tohumda zarar verir). "
         "S1: CNN gömmesi üzerinde doğrusal SVM, aynı gömme üzerindeki lojistik başlıktan F1'de farklı "
         "değildir (+0.005, 1/5), AUROC'u ise düşürmektedir (−0.030, 5/5). A0: R1 modellerinin PTB-XL "
         "katman 1–9 üzerinde yeniden puanlanması da etki bulmamıştır (Holm düzeltmeli p = 0.55 ve 0.49)."],
        # 12
        ["G2 deneyi yapılmıştır: düğüm uzunluklarının sıradan bağımsız özeti (derivasyon başına 11 nicelik, "
         "264 değer). G2-A: düğüm özeti, 500 düzgün aralıklı örnekten kurulan aynı özetten kötüdür "
         "(F1 −0.018, 4/5; sıfır atış AUROC −0.056, 5/5). G2-B: CNN gömmesine düğüm özetini eklemek "
         "test macro-F1'ini 0.718'den 0.733'e çıkarmıştır (+0.0145, 5/5), ancak sonradan yapılan kontrolde "
         "düzgün özet aynı kazancı vermiştir (düğüm − düzgün −0.001, 0/5); kazanç düğüme özgü değildir. "
         "R2'nin başarısızlığının iki nedeni belirlenmiştir: konuma göre dizilmiş öznitelikler kayıtlar "
         "arasında karşılaştırılamaz (sıradan bağımsız 0.440'a karşı 0.123) ve sadeleştirme, yaklaşık "
         "480 noktanın üzerinde düzgün örneklemeden daha kötü noktalar seçer."],
        # 13
        ["G3 ve G4 deneyleri yapılmıştır. G3: eğitim kayıtları 0.5 olasılıkla k ∈ {250, …, 1,250} "
         "düğümden yeniden kurulmuş hâlleriyle değiştirilmiştir (tez başlığının harfiyen okunuşu: referans "
         "düğümle sinyal artırma). Etki tespit edilmemiştir: F1 +0.001 [−0.009, +0.011], AUROC +0.003 "
         "[−0.018, +0.023]; hatası eşleştirilmiş düzgün yeniden kurulumla da fark yoktur. G4: G2-B'nin "
         "düzgün özetli hibriti, onunla hiç kullanılmamış CNN'ler üzerinde doğrulanmaya çalışılmıştır. "
         "Test F1 kazancı tekrarlanmış (+0.016, 5/5), ancak katman 10 AUROC kazancı tekrarlanmamış "
         "(+0.001, 1/5) ve katman 1–8 F1'ine zarar vermiştir (−0.008, 4/5). Hibrit doğrulanmamıştır."],
        # 14
        ["G5 deneyi yapılmıştır: referans düğümden bağımsız altı eğitim değişikliği (mixup, ağırlıkların "
         "üstel hareketli ortalaması, maskeleme, üçü birlikte, beş CNN'lik iki topluluk) test verisine kör "
         "bir elemeyle (tohumlar 57–61, yalnızca doğrulama verisi) karşılaştırılmıştır. Tek ağlı her "
         "değişiklik PTB-XL katman 9 AUROC'unu düşürmüş; seçim puanı 0.70 olan beş `extras` CNN'inden "
         "oluşan topluluk seçilmiştir. Doğrulama 62–66 numaralı yeni tohumlarda bir kez yapılmıştır: "
         "Chapman macro-F1 0.713 → 0.727 (+0.014, 4/5), PTB-XL katman 10 macro-AUROC 0.892 → 0.910 "
         "(+0.019, 4/5); hiçbir kümede ve metrikte zarar görülmemiştir. Topluluğun kalibrasyon hatası "
         "daha yüksektir (ECE 0.145 → 0.167) ve işlem maliyeti beş kattır.",
         ("table", "g5"), ("figure", "forest")],
        # 15
        ["Doğrulanan topluluk modeli web uygulamasına ayrı bir \"12 derivasyon\" modu olarak eklenmiştir: "
         "beş üye ONNX biçimine aktarılmış, uygulama yolu ile PyTorch çıktılarının eşliği otomatik bir "
         "testle denetlenmiş, yükleme ekranına model seçici eklenmiş ve sistem yalıtılmış bir Docker "
         "ortamında doğrulanmıştır. Yayın çalışmaları: IISEC 2027 konferansı için bildiri yalnızca "
         "düzeltilmiş sonuçlardan yeniden yazılmış, Rusça ve Kırgızca dergi makalesi taslakları referans "
         "düğüm deneyleri ve topluluk sonucuyla güncellenmiştir. Sonuçları anlatan açıklayıcı "
         "materyaller hazırlanmıştır."],
        # 16
        ["Tez metni, bu raporda verilen düzeltilmiş sonuçlar esas alınarak son hâline getirilmektedir: "
         "giriş, sızıntı denetimi, veri kümesi ve derivasyon kayması, referans düğüm yönteminin üç okuması, "
         "topluluk deneyi, tartışma ve sonuç bölümleri. Sınırlılıklar açıkça yazılmıştır: ana deneylerde "
         "tek mimari, 100 Hz girdi ve 11 sınıf kullanılmıştır; topluluk kendi üyesiyle "
         "karşılaştırılmıştır; bu tezde klinik doğrulama yapılmamıştır. Gelecek çalışma olarak farklı "
         "mimariler, ek derlemler ve gerçek kâğıt EKG fotoğraflarıyla etik onaylı bir doğrulama "
         "önerilmiştir. Tez, 18 Aralık 2026 tarihinde Lisansüstü Eğitim Enstitüsü'ne teslim edilecektir."],
    ],
    "summary_heading": "SONUÇ",
    "summary": [
        "Düzeltilmiş işlem hattında CNN alan içinde 0.950 macro-AUROC'a, PTB-XL üzerinde sıfır atışta "
        "0.888'e, Chapman ön eğitimi ve ince ayarla 0.959'a ulaşmaktadır. Referans düğüm yönteminin test "
        "edilen üç okumasının hiçbiri sınıflandırıcıyı genel olarak iyileştirmemiştir. Test verisine kör "
        "seçilen ve yeni tohumlarda doğrulanan tek iyileştirme beş CNN'lik topluluktur (+0.014 macro-F1, "
        "+0.019 macro-AUROC).",
    ],
}

# ---------------------------------------------------------------------------
# Short evaluation form (official template); only text that changes is listed
# ---------------------------------------------------------------------------

FORM = {
    "translate_template": False,
    "semester_cover": "GÜZ DÖNEMİ",
    "letter": [
        ("BİLGİSAYAR MÜHENDİSLİĞİ ANABİLİM DALI BAŞKANLIĞINA", True, "left"),
        ("18/12/2026", False, "left"),
        ("", False, "left"),
        ("Bilgisayar Mühendisliği Anabilim Dalı Yüksek Lisans öğrencisinin tez çalışması ile ilgili "
         "sunduğu rapor hakkındaki değerlendirme aşağıda sunulmuştur. Bilgilerinizi saygılarımla arz "
         "ederim.", False, "justify"),
        ("", False, "left"),
        ("İmza", False, "right"),
        ("Danışman", False, "right"),
        ("Doç. Dr. Bakıt ŞARŞAMBAYEV", False, "right"),
        ("", False, "left"),
        ("EK: Dönemlik Tez Ara Raporu", False, "left"),
    ],
    "period": "Güz Dönemi (31 Ağustos – 18 Aralık 2026)",
    "due": "18 Aralık 2026",
    "given": "18 Aralık 2026",
    "abstract_heading": "ÖZET",
    "abstract": [
        "Bu tez çalışması, 12 kanallı EKG sinyallerinden kalp hastalıklarının otomatik teşhisi için bir "
        "sinir ağı geliştirmeyi ve tez başlığındaki referans düğüm yöntemini değerlendirmeyi amaçlamaktadır.",
        "Güz 2026 döneminde eğitim işlem hattı denetlenmiştir. Artırılmış kopyaların eğitim/test ayrımından "
        "önce üretilmesi (veri sızıntısı) ve hatalı SNOMED CT etiket eşlemesi nedeniyle önceki ara "
        "raporlarda ve TURKWAI 2026 bildirisinde verilen sonuçların (ör. %97.34 doğruluk) geçersiz olduğu "
        "belirlenmiş ve bu sonuçlar geri çekilmiştir. İşlem hattı yeniden kurulmuş; her karşılaştırma beş "
        "tohum, eşleştirilmiş bootstrap ve önceden belirlenmiş bir karar kuralıyla yapılmıştır.",
        "Düzeltilmiş işlem hattında artık bağlantılı 1D-CNN (3.72 M parametre, 12 derivasyon, 100 Hz, "
        "11 tanı) Chapman–Shaoxing/Ningbo üzerinde alan içi 0.950 macro-AUROC'a, PTB-XL üzerinde ek "
        "eğitim olmadan 0.888'e, Chapman ön eğitimi ve ince ayarla 0.959'a ulaşmıştır. Tek derivasyona "
        "geçiş ritim bulgularını az (−0.013), infarktüs ve morfoloji bulgularını çok (−0.093, −0.126) "
        "etkilemektedir. Kâğıt EKG görüntülerinde 10 s'lik ritim şeridi en iyi girdi olmuş; görü-dil "
        "modelinin düzen okuması sayısallaştırmayı 3 dB'den fazla iyileştirmiş, tanı okuması ise yararlı "
        "bulunmamıştır.",
        "Referans düğüm yönteminin üç okuması (fiducial nokta bükmesi, danışmanların eğri sadeleştirme "
        "algoritması, SVM) önceden yazılmış protokollerle test edilmiş; hiçbiri sınıflandırıcıyı genel "
        "olarak iyileştirmemiştir. Test verisine kör seçilen ve yeni tohumlarda doğrulanan tek "
        "iyileştirme beş CNN'lik topluluktur (+0.014 macro-F1, +0.019 macro-AUROC). Model web "
        "uygulamasına eklenmiştir. Sınırlılıklar: tek mimari, 100 Hz, 11 sınıf; klinik doğrulama "
        "yapılmamıştır. Tez 18 Aralık 2026'da enstitüye teslim edilecektir.",
    ],
    "keywords": ("Anahtar Kelimeler: elektrokardiyogram, 12 kanallı EKG, derin öğrenme, veri sızıntısı, "
                 "veri kümeleri arası aktarım, derivasyon azaltma, referans düğüm yöntemi, eğri "
                 "sadeleştirme, derin topluluklar"),
    "sec2": [
        ("2.1 İşlem hattı denetimi ve önceki sonuçların geri çekilmesi", [
            "Denetimde şu sorunlar bulunmuş ve düzeltilmiştir: (i) artırılmış kopyalar eğitim/test "
            "ayrımından önce üretilmişti (sızıntı); (ii) sınıf sınırı ayrımdan önce uygulanmıştı; (iii) elle "
            "yazılmış SNOMED CT eşlemesi birkaç koda yanlış tanı veriyordu; (iv) kayıtların %51'i çok etiketli "
            "olduğu hâlde tek softmax etiketine zorlanıyordu; (v) 87 özdeş kayıt vardı; (vi) ×10 altörnekleme "
            "bant genişliğini yaklaşık 20 Hz'e düşürüyordu; (vii) kontrol noktası doğruluğa göre seçiliyordu.",
            "Düzeltmeden sonra önceki ara raporların ve TURKWAI 2026 bildirisinin sayısal sonuçları geri "
            "çekilmiştir. Hafif veri artırmanın macro-F1'e etkisi kalmamıştır; önceki \"0.07 → 0.97\" "
            "sıçraması tamamen sızıntıydı.",
        ], []),
        ("2.2 Veri kümesi kayması (Chapman → PTB-XL)", [
            "Alan içinden sıfır atışa geçiş 0.062 macro-AUROC ve 0.215 macro-F1 kaybettirmektedir. Chapman "
            "ön eğitimi, sıfırdan eğitimi +0.017 ± 0.008 AUROC ve +0.070 ± 0.039 F1 ile geçmektedir "
            "(5 tohumun 4'ünde anlamlı). Tek başına 42 numaralı tohum etki göstermemiştir (+0.003, p = 0.46).",
        ], [("table", "h1"), ("figure", "h1")]),
        ("2.3 Derivasyon azaltma ve kalibrasyon", [
            "12 → 3 derivasyon, hipertrofi ve morfoloji dışında her grupta 0.02'den az kaybettirmektedir; "
            "kayıp 3 → 1 derivasyon arasında yoğunlaşmaktadır. ECE oranı (1/12 derivasyon) sıcaklık "
            "ölçeklemeden önce 1.60 ± 0.22, sonra 1.26 ± 0.10'dur.",
        ], [("table", "leads"), ("figure", "leads")]),
        ("2.4 Kâğıt EKG görüntüleri ve görü-dil modeli", [
            "Sayısallaştırma hatası küçüktür (temiz şeritte 0.952 → 0.932 AUROC); kayıp esas olarak kısa "
            "bölüm (2.5 s) ve zamanlama hatalarından gelmektedir. 3×4 çıktılarda 10 s'lik ritim şeridi "
            "(0.914) 2.5 s'lik I. derivasyondan (0.801) çok daha iyidir. Qwen3-VL-32B modelinin düzen ve süre "
            "okuması SNR'yi 3×4 düzende +11.5/+12.2 dB, bulanık şeritte +7.3 dB artırmış ve bulanık şeritte "
            "AUROC'u 0.607'den 0.932'ye çıkarmıştır. Modelin tanı okuması ise yararlı değildir (macro-F1 "
            "0.06, CNN ile κ ≈ 0.07); bu nedenle web uygulamasında yalnızca bilgi olarak gösterilmektedir.",
        ], []),
        ("2.5 Referans düğüm yönteminin üç okuması", [
            "Tez başlığındaki yöntem için üç okuma test edilmiştir: R1, fiducial nokta zaman bükmesi; R2, "
            "danışmanların eğri sadeleştirme algoritması (her derivasyonda 5,000 noktadan 500 referans düğüm); "
            "R3, tez önerisindeki SVM okuması. Her deneyin protokolü sonuçlardan önce yazılmıştır. Bir etki "
            "ancak 5 tohumun en az 4'ünde anlamlıysa sayılmıştır.",
            "Hiçbir okuma sınıflandırıcıyı genel olarak iyileştirmemiştir. R2'nin başarısızlığının iki nedeni "
            "belirlenmiştir: konuma göre dizilmiş öznitelikler kayıtlar arasında karşılaştırılamaz ve "
            "sadeleştirme, yaklaşık 480 noktanın üzerinde düzgün örneklemeden daha kötü noktalar seçer.",
        ], [("table", "refnode"), ("figure", "nodes")]),
        ("2.6 Doğrulanmış iyileştirme: beş CNN'lik topluluk", [
            "Altı eğitim değişikliği test verisine kör olarak elenmiş, kazanan beş `extras` CNN'inden oluşan "
            "topluluk yeni tohumlarda (62–66) bir kez doğrulanmıştır. Chapman macro-F1 0.713 → 0.727, "
            "PTB-XL katman 10 macro-AUROC 0.892 → 0.910 olmuştur; hiçbir kümede zarar görülmemiştir. "
            "Kalibrasyon hatası artmıştır (ECE 0.145 → 0.167).",
        ], [("table", "g5"), ("figure", "forest")]),
        ("2.7 Web sistemi", [
            "Sızıntısız tek derivasyon modeli ve doğrulanan 12 derivasyonlu topluluk, FastAPI + ONNX + React "
            "tabanlı web uygulamasına eklenmiştir. Kâğıt EKG görüntüsü yüklendiğinde görü-dil modeli düzeni "
            "ve süreleri okumakta, sayısallaştırıcı sinyali çıkarmaktadır. Uygulama bir araştırma "
            "prototipidir, tıbbi cihaz değildir.",
        ], []),
    ],
    "sec3": [
        "Tez önerisindeki temel amaç, 12 kanallı EKG sinyallerinden kalp hastalıklarını teşhis eden ve "
        "referans düğüm yöntemiyle sinyal artırmaya dayanan bir sinir ağı geliştirmektir. Bu amaç "
        "korunmuştur; ancak bu dönemde üç değişiklik yapılmıştır.",
        "1) Başarı ölçütü: Öneride ve önceki raporlarda hedef \"en az %90 doğruluk\" olarak verilmişti. "
        "Dengesiz, çok sınıflı bir görevde doğruluk yanıltıcı olduğu ve önceki yüksek doğruluk değerleri "
        "sızıntıdan kaynaklandığı için ölçüt, %95 güven aralıklı macro-F1 ve macro-AUROC olarak "
        "değiştirilmiştir. Sonuçlar beş tohum ve önceden belirlenmiş bir karar kuralıyla verilmektedir.",
        "2) Yöntemin tanımı: Onaylanmış öneri yöntemi \"referans düğüm yöntemi (SVM)\" olarak "
        "tanımlamaktadır; danışmanların kodu bir eğri sadeleştirme algoritmasıdır; proje kodunda ise "
        "fiducial bükme vardı. Başlığın hangi okumayı kastettiği öneride belirtilmediği için amaç, üç "
        "okumanın da kontrollü olarak test edilmesi biçiminde somutlaştırılmıştır.",
        "3) Genelleme amaçları: Pratik kullanım için modelin başka bir derlemde (PTB-XL), daha az "
        "derivasyonla ve kâğıt EKG görüntülerinde ne kadar başarılı olduğu da amaçlara eklenmiştir.",
        "Tez başlığı değiştirilmemiştir. Referans düğüm okumalarının sonuçları sıfır veya olumsuzdur; bu "
        "sonuçlar tezde olumsuz bulgular olarak açıkça raporlanmaktadır.",
    ],
    "sec4": [
        "Çalışmanın kapsamı öneriyle uyumludur: 12 kanallı EKG, derin sinir ağı ile sınıflandırma ve "
        "referans düğüm yöntemiyle sinyal artırma. Kapsam, dış derlemde doğrulama, derivasyon azaltma ve "
        "kâğıt görüntü analiziyle genişletilmiştir.",
        "Bu dönem itibarıyla tamamlananlar: sızıntı ve etiket denetimi; düzeltilmiş temel model; veri "
        "kümesi kayması (H1), derivasyon azaltma (H2), kâğıt görüntü (H3) ve görü-dil modeli (H4) "
        "deneyleri; referans düğüm yönteminin üç okumasına ait deneyler (R1, S1, A0, G1–G4); kör "
        "eleme ve doğrulamalı topluluk deneyi (G5); web uygulaması; tez metni.",
        "Kapsam dışı kalanlar: önceki planlarda yer alan LSTM ve dikkat (attention) mimarileri düzeltilmiş "
        "işlem hattında yeniden eğitilmemiştir; ana deneylerde tek bir CNN mimarisi kullanılmıştır. "
        "Klinik doğrulama yapılmamıştır. Bu kapsam, araştırma sorusunu yanıtlamak için yeterlidir; "
        "sınırlılıklar tezde belirtilmiştir.",
    ],
    "sec5": [
        "Derin 1D evrişimli ağlar tek derivasyonlu ritim sınıflandırmasında kardiyolog düzeyine ulaşmıştır "
        "(Hannun vd., 2019). PTB-XL (Wagner vd., 2020) ve Chapman–Shaoxing (Zheng vd., 2020; Zheng vd., "
        "2022) gibi açık derlemler 12 derivasyonlu kıyaslamaları olağan hâle getirmiştir (Strodthoff vd., "
        "2021); PhysioNet/CinC 2020 ve 2021 yarışmaları derlemleri birleştirmiş ve SNOMED CT eşlemelerini "
        "yayımlamıştır (Perez Alday vd., 2020; Reyna vd., 2021). Veriler PhysioNet altyapısıyla "
        "erişilebilir durumdadır (Goldberger vd., 2000).",
        "Eğitim ve test verisi arasındaki sızıntı, yeniden üretilemeyen makine öğrenmesi sonuçlarının en "
        "yaygın nedenlerinden biridir (Kapoor ve Narayanan, 2023); ayrımdan önce uygulanan veri artırma "
        "bunun bir örneğidir. Zaman serisi veri artırma yöntemleri Iwana ve Uchida (2021) tarafından "
        "derlenmiştir. Mixup (Zhang vd., 2018), ağırlık ortalaması (Polyak ve Juditsky, 1992) ve maskeleme "
        "(Park vd., 2019) bu tezde aday eğitim değişiklikleri olarak test edilmiştir. Derin topluluklar "
        "(Lakshminarayanan vd., 2017) veri kümesi kayması altında dayanıklı tahminciler arasındadır "
        "(Ovadia vd., 2019); sıcaklık ölçekleme (Guo vd., 2017) kalibrasyon düzeltmesi olarak "
        "kullanılmıştır. Optimizasyonda AdamW (Loshchilov ve Hutter, 2019), ön işlemede SciPy (Virtanen "
        "vd., 2020) kullanılmıştır.",
        "Bu tezin literatürdeki boşluğa katkısı: (1) sızıntıdan arındırılmış, etiketleri düzeltilmiş bir "
        "Chapman → PTB-XL kıyaslaması ve veri kümesi/derivasyon kaymasının beş tohumla ölçülmesi; (2) "
        "\"referans düğüm\" yönteminin üç okumasının, eşleştirilmiş kontrollerle (düzgün örnekleme) ve "
        "sabit bir karar kuralıyla değerlendirilmesi; (3) seçimin doğrulama verisinde, onayın görülmemiş "
        "tohumlarda yapıldığı iki aşamalı bir protokol. Önceki çalışmamız (Nazarkulov, 2026) bu tez "
        "kapsamında geri çekilmiş, düzeltilmiş sonuçlar ayrı bir bildiride sunulmuştur (Nazarkulov ve "
        "Sultanov, 2026).",
    ],
    "sec6": [
        "6.1 Veri. Eğitim derlemi: PhysioNet 12 derivasyonlu veri tabanı (Chapman–Shaoxing + Ningbo), "
        "500 Hz, 10 s. Yinelenenler çıkarıldıktan sonra 11 sınıflı görevde 43,630 kayıt: eğitim 29,668, "
        "doğrulama 5,236, test 8,726 (eğitim sınıf başına 5,000 ile sınırlanır; doğrulama ve test doğal "
        "yaygınlığı korur). Dış derlem: PTB-XL 1.0.3; katman 10 (n = 2,085) sıfır atış testi, katman 9 "
        "doğrulama, katman 1–8 ince ayar. Ayrıntılı görev: 67 bulgu, çok etiketli.",
        "6.2 Ön işleme. Ortadaki 10 s; ortalama çıkarma; 0.5–40 Hz sıfır fazlı 4. derece Butterworth "
        "filtre; ×5 anti-aliasing altörnekleme ile 100 Hz (1,000 örnek); derivasyon başına z-skoru.",
        "6.3 Model ve eğitim. Artık bağlantılı 1D-CNN, 3.72 M parametre (giriş evrişimi 64 kanal; 128, "
        "256, 512, 512 kanallı dört artık blok; global ortalama havuzlama; 512 → 256 → 128 → sınıf). "
        "Sınıf ağırlıklı çapraz entropi ve 0.1 etiket yumuşatma; AdamW, öğrenme oranı 10⁻³; yığın 128; "
        "doğrulama macro-F1'ine göre erken durdurma.",
        "6.4 İstatistik. Eş birincil uç noktalar: Chapman test macro-F1 ve PTB-XL katman 10 macro-AUROC. "
        "Her kol 5 tohumla eğitilir; kollar aynı kayıtlar üzerinde 1,000 yeniden örneklemeli eşleştirilmiş "
        "bootstrap ile karşılaştırılır. Karar kuralı: \"iyileştirir\" için ortalama fark pozitif ve 5 "
        "tohumun en az 4'ünde p < 0.05; \"zarar verir\" ayna görüntüsü; aksi hâlde \"etki yok\". Her "
        "deneyin protokolü çalıştırılmadan önce yazılmıştır. Kalibrasyon için ECE (15 kutu) kullanılır.",
        "6.5 Deneyler. H1–H4 (kayma ve görüntü deneyleri); R1 (fiducial bükme, 5 kol × 5 tohum); S1 ve "
        "G1 (SVM ve düğüm öznitelikleri); G2 (sıradan bağımsız düğüm özeti ve hibrit); G3 (düğümden "
        "yeniden kurulumla veri artırma); G4 (hibrit doğrulaması); G5 (kör eleme ve topluluk doğrulaması).",
    ],
    "sec7": [
        "Tez önerisinde çalışma 32 hafta (iki dönem) olarak planlanmıştı. Çalışma, bu dönemde yapılan "
        "işlem hattı denetimi ve tüm deneylerin düzeltilmiş işlem hattında yeniden yapılması nedeniyle bir "
        "dönem uzamıştır.",
        "Güz 2025 (Hafta 1–16): literatür taraması, veri toplama, ilk işlem hattı ve modeller — tamamlandı.",
        "Bahar 2026 (Hafta 17–32): ilk deneyler, girdi uzunluğu deneyleri, TURKWAI 2026 bildirisi — "
        "tamamlandı (sayısal sonuçlar bu dönemde geri çekilmiştir).",
        "Yaz 2026: PTB-XL dış doğrulama betikleri, kâğıt EKG sayısallaştırıcısı — tamamlandı.",
        "Güz 2026 (Hafta 33–48): denetim ve düzeltme (Hafta 1–4), H1–H4 (Hafta 5–8), referans düğüm "
        "deneyleri (Hafta 9–13), topluluk deneyi ve web uygulaması (Hafta 14–15), tez yazımı (Hafta 16) — "
        "tamamlandı.",
        "Tez teslimi: 18 Aralık 2026 (Yüksek Lisans tezlerinin enstitüye teslimi için son gün).",
    ],
    "pub_question": "Tez çalışması ara gelişme raporu döneminde yayın yapılmış mı?   ☒ Evet   ☐ Hayır",
    "pub_hint": "(Evet ise yayına ait bilgiler verilmelidir.)",
    "pub_labels": ("Makale :", "Bildiri :", "Proje :"),
    "pub_articles": [
        "Назаркулов Э., Султанов Р. «Аугментация 12-канальной ЭКГ методом опорных узлов: контролируемая "
        "оценка на конвейере без утечки данных и при межкорпусном переносе» (Rusça ve Kırgızca sürümler). "
        "Hazırlık aşamasında; danışman görüşünden sonra gönderilecektir.",
    ],
    "pub_papers": [
        "Nazarkulov, E. (2026). Re-examining 12-lead ECG benchmarks: Anti-aliased decimation, label "
        "granularity, and cross-dataset transfer. TURKWAI 2026 Bildiriler Kitabı, s. 313–317, Bişkek, "
        "18–19 Mayıs 2026. (Sunuldu; sayısal sonuçları yazar tarafından geri çekilmiştir.)",
        "Nazarkulov, E., Sultanov, R. Dataset shift and lead reduction in a compact 12-lead ECG classifier: "
        "A leakage-audited, multi-seed study. IISEC 2027 (Ankara) için hazırlanmıştır.",
    ],
    "pub_projects": ["Yok."],
}

REFERENCES = [
    "Goldberger, A. L., Amaral, L. A. N., Glass, L., vd. (2000). PhysioBank, PhysioToolkit, and PhysioNet: "
    "Components of a new research resource for complex physiologic signals. Circulation, 101(23), e215–e220. "
    "https://doi.org/10.1161/01.CIR.101.23.e215",
    "Guo, C., Pleiss, G., Sun, Y., Weinberger, K. Q. (2017). On calibration of modern neural networks. "
    "Proceedings of ICML, PMLR 70, 1321–1330.",
    "Hannun, A. Y., Rajpurkar, P., Haghpanahi, M., vd. (2019). Cardiologist-level arrhythmia detection and "
    "classification in ambulatory electrocardiograms using a deep neural network. Nature Medicine, 25(1), "
    "65–69. https://doi.org/10.1038/s41591-018-0268-3",
    "Iwana, B. K., Uchida, S. (2021). An empirical survey of data augmentation for time series "
    "classification with neural networks. PLoS ONE, 16(7), e0254841. https://doi.org/10.1371/journal.pone.0254841",
    "Kapoor, S., Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based "
    "science. Patterns, 4(9), 100804. https://doi.org/10.1016/j.patter.2023.100804",
    "Lakshminarayanan, B., Pritzel, A., Blundell, C. (2017). Simple and scalable predictive uncertainty "
    "estimation using deep ensembles. Advances in Neural Information Processing Systems 30. "
    "https://doi.org/10.48550/arXiv.1612.01474",
    "Loshchilov, I., Hutter, F. (2019). Decoupled weight decay regularization. Proceedings of ICLR.",
    "Nazarkulov, E. (2026). Re-examining 12-lead ECG benchmarks: Anti-aliased decimation, label granularity, "
    "and cross-dataset transfer. Proceedings of the 1st International Turkic World Congress on Artificial "
    "Intelligence and Digital Transformation (TURKWAI 2026), 313–317, Bishkek. (Sonuçlar geri çekilmiştir.)",
    "Nazarkulov, E., Sultanov, R. (2026). Dataset shift and lead reduction in a compact 12-lead ECG "
    "classifier: A leakage-audited, multi-seed study. IISEC 2027 için hazırlanan bildiri.",
    "Ovadia, Y., Fertig, E., Ren, J., vd. (2019). Can you trust your model's uncertainty? Evaluating "
    "predictive uncertainty under dataset shift. Advances in Neural Information Processing Systems 32. "
    "https://doi.org/10.48550/arXiv.1906.02530",
    "Park, D. S., Chan, W., Zhang, Y., vd. (2019). SpecAugment: A simple data augmentation method for "
    "automatic speech recognition. Proc. Interspeech 2019, 2613–2617. https://doi.org/10.21437/Interspeech.2019-2680",
    "Perez Alday, E. A., vd. (2020). Classification of 12-lead ECGs: the PhysioNet/Computing in Cardiology "
    "Challenge 2020. Physiological Measurement, 41(12), 124003. https://doi.org/10.1088/1361-6579/abc960",
    "Polyak, B. T., Juditsky, A. B. (1992). Acceleration of stochastic approximation by averaging. SIAM "
    "Journal on Control and Optimization, 30(4), 838–855. https://doi.org/10.1137/0330046",
    "Reyna, M. A., Sadr, N., Perez Alday, E. A., vd. (2021). Will two do? Varying dimensions in "
    "electrocardiography: The PhysioNet/Computing in Cardiology Challenge 2021. Computing in Cardiology, "
    "1–4. https://doi.org/10.23919/CinC53138.2021.9662687",
    "Strodthoff, N., Wagner, P., Schaeffter, T., Samek, W. (2021). Deep learning for ECG analysis: "
    "Benchmarks and insights from PTB-XL. IEEE Journal of Biomedical and Health Informatics, 25(5), "
    "1519–1528. https://doi.org/10.1109/JBHI.2020.3022989",
    "Virtanen, P., Gommers, R., Oliphant, T. E., vd. (2020). SciPy 1.0: Fundamental algorithms for "
    "scientific computing in Python. Nature Methods, 17(3), 261–272. https://doi.org/10.1038/s41592-019-0686-2",
    "Wagner, P., Strodthoff, N., Bousseljot, R.-D., vd. (2020). PTB-XL, a large publicly available "
    "electrocardiography dataset. Scientific Data, 7(1), 154. https://doi.org/10.1038/s41597-020-0495-6",
    "Zhang, H., Cisse, M., Dauphin, Y. N., Lopez-Paz, D. (2018). mixup: Beyond empirical risk minimization. "
    "International Conference on Learning Representations (ICLR). https://doi.org/10.48550/arXiv.1710.09412",
    "Zheng, J., Guo, H., Chu, H. (2022). A large scale 12-lead electrocardiogram database for arrhythmia "
    "study (version 1.0.0). PhysioNet. https://doi.org/10.13026/wgex-er52",
    "Zheng, J., Zhang, J., Danioko, S., vd. (2020). A 12-lead electrocardiogram database for arrhythmia "
    "research covering more than 10,000 patients. Scientific Data, 7(1), 48. "
    "https://doi.org/10.1038/s41597-020-0386-x",
]
