"""Front matter of the Kyrgyz master's thesis (KTMU format): covers, decision page, declaration,
preface and the four abstracts (Turkish extended summary, Kyrgyz, Russian, English).

Numbers come from the corrected pipeline only (ML/ekg/results/*.json, tabulated in
ML/ekg/training/MSC_RESEARCH_PLAN.md and EKG_Dissertation_Paper_KG.md).
"""

TITLE_KG = (
    "12 каналдуу электрокардиографияны (ЭКГ) колдонуп таяныч түйүн ыкмасынын жардамы менен "
    "сигналды аугментациялоого негизделген жүрөк ооруларын диагностикалоо үчүн нейрондук тармак"
)
TITLE_TR = (
    "Referans düğüm yöntemiyle sinyal büyütmeye dayalı 12 kanallı elektrokardiyografi (EKG) "
    "kullanarak kalp hastalıklarını teşhis etmek için sinir ağı"
)
TITLE_RU = (
    "Нейронная сеть для диагностики заболеваний сердца с использованием 12-канальной ЭКГ "
    "на основе аугментации сигнала методом опорного узла"
)
TITLE_EN = (
    "A neural network for diagnosing heart disease from 12-lead electrocardiography (ECG) "
    "based on signal augmentation with the reference-node method"
)

INSTITUTION = [
    "КЫРГЫЗ – ТҮРК “МАНАС” УНИВЕРСИТЕТИ",
    "ЖОЖДОН КИЙИНКИ БИЛИМ БЕРҮҮ ИНСТИТУТУ",
    "КОМПЬЮТЕРДИК ИНЖЕНЕРИЯ БАГЫТЫ",
]
DEGREE = "МАГИСТРДИК ДИССЕРТАЦИЯ"
AUTHOR = "Эламан Назаркулов"
PREPARED_LABEL = "ДАЯРДАГАН"
SUPERVISOR_LABEL = "ИЛИМИЙ ЖЕТЕКЧИСИ"
SUPERVISOR = "Доц. Бакыт ШАРШЕНБАЕВ"
DATE_LINE = "ДЕКАБРЬ – 2026"

DECISION = {
    "heading": "КАБЫЛ АЛУУ ЖАНА ЧЕЧИМ",
    "body": (
        "Доцент Бакыт Шаршенбаевдин жетекчилигинде Эламан Назаркулов тарабынан даярдалган “"
        + TITLE_KG + "” аттуу бул диссертация комиссия тарабынан Кыргыз-Түрк “Манас” университетинин "
        "ЖОЖдон кийинки билим берүү институту Компьютердик инженерия багытында магистрдик диссертация "
        "катары БИР ДОБУШТАН / КӨПЧҮЛҮК ДОБУШ менен кабыл алынды."
    ),
    "date": "......./......./.......",
    "committee_label": "КОМИССИЯ",
    "committee": ["Төрага", "Илимий жетекчи", "Мүчө", "Мүчө", "Мүчө", "Мүчө"],
    "decision_label": "ЧЕЧИМ",
    "decision_body": (
        "Бул диссертация институттун башкаруу кеңешинин.............................. датасындагы жана "
        "............ номерлүү чечими менен кабыл алынды."
    ),
    "director": "Проф. Др. Кадир Ардыч",
}

DECLARATION = {
    "heading": "ЭТИКАЛЫК БИЛДИРҮҮ",
    "body": [
        "Диссертациядагы бардык маалыматтар академиялык эрежелердин алкагында алынган, бардык "
        "визуалдык жана жазуу жүзүндөгү маалыматтар жана натыйжалар академиялык жана этикалык "
        "эрежелерге ылайык берилген, колдонулган маалыматтарда эч кандай бурмалоо жасалган эмес, "
        "пайдаланылган иштерге толук шилтемелер жасалган, диссертациядагы маалыматтар эч бир "
        "университетте эч бир диссертацияда колдонулган эмес, диссертация жазуу эрежелерине ылайык "
        "даярдалган деп билдирем.",
        "Изилдөөдө PhysioNet аркылуу CC-BY 4.0 лицензиясы менен ачык жарыяланган PTB-XL жана "
        "Chapman–Shaoxing/Ningbo маалымат топтомдору гана колдонулду; бейтаптардан жаңы маалымат "
        "чогултулган жок. Мурунку отчеттордогу жана TURKWAI 2026 баяндамасындагы сандык натыйжалар "
        "мен өзүм жүргүзгөн аудиттен кийин кайтарылып алынды.",
    ],
    "sign": ["(Колу)", "(Эламан Назаркулов)"],
}

PREFACE = {
    "heading": "КИРИШ СӨЗ",
    "body": [
        "Бул иштин пайда болушуна жана өнүгүшүнө илимий билими жана идеялары менен жетекчилик кылган "
        "урматтуу жетекчим доцент Бакыт Шаршенбаевге терең ыраазычылык билдиргим келет. Изилдөөнүн "
        "методикасын талкуулоодо жана макалаларды даярдоодо баалуу кеңештерин берген доцент Райымбек "
        "Султановго да ыраазымын.",
        "Изилдөөнүн жүрүшүндө окутуу конвейеринин аудити мурунку жогорку көрсөткүчтөр маалымат "
        "агуусунан келгенин көрсөттү, жана бардык эксперименттер кайрадан жүргүзүлдү. Бул тажрыйба "
        "илимий иште натыйжаларды текшерүү алардын өзүнөн кем эмес маанилүү экенин үйрөттү. "
        "Кыргыз-Түрк “Манас” университетинин Компьютердик инженерия бөлүмүнүн окутуучуларына, ачык "
        "маалымат топтомдорун жарыялаган PhysioNet коомчулугуна жана мени дайыма колдогон үй-бүлөмө, "
        "айрыкча ата-энеме, чын жүрөктөн ыраазычылык билдирем.",
    ],
    "author": "Эламан Назаркулов",
    "place_date": "Бишкек, декабрь 2026",
}

ABSTRACTS = [
    {
        "heading": "GENİŞ ÖZET",
        "title": TITLE_TR,
        "body": [
            "Kalp-damar hastalıkları dünyada ölümlerin başlıca nedenidir ve 12 kanallı EKG bu hastalıkların "
            "tanısında en yaygın araçtır. Bu tezin amacı, 12 kanallı EKG sinyallerinden kalp hastalıklarını "
            "teşhis eden bir sinir ağı geliştirmek ve başlıktaki referans düğüm yöntemini kontrollü olarak "
            "değerlendirmektir.",
            "Erken aşamada bildirilen %97.34 doğruluğun arkasındaki işlem hattı denetlenmiş; artırılmış "
            "kopyaların eğitim/test ayrımından önce üretildiği (veri sızıntısı), SNOMED CT eşlemesinin hatalı "
            "olduğu ve çok etiketli kayıtların tek etikete zorlandığı belirlenmiştir. Önceki sonuçlar geri "
            "çekilmiş, işlem hattı yeniden kurulmuştur.",
            "Chapman–Shaoxing/Ningbo derlemi (43,630 kayıt, PTB-XL ile ortak 11 tanı, 12 derivasyon, 100 Hz) ve "
            "3.72 milyon parametreli artık bağlantılı bir 1D-CNN kullanılmıştır. Her karşılaştırma beş tohum, "
            "eşleştirilmiş bootstrap ve önceden belirlenmiş bir karar kuralıyla yapılmıştır. Düzeltilmiş model "
            "alan içinde 0.950, PTB-XL üzerinde ek eğitimsiz 0.888, Chapman ön eğitimi ve ince ayarla 0.959 "
            "macro-AUROC değerine ulaşmıştır. Tek derivasyona geçiş ritim bulgularını az (−0.013), infarktüs ve "
            "morfoloji bulgularını çok (−0.093 ve −0.126) etkilemektedir.",
            "Referans düğüm yönteminin üç okuması (fiducial nokta zaman bükmesi, danışmanların eğri "
            "sadeleştirme algoritması ve destek vektör makinesi) sınıflandırıcıyı genel olarak "
            "iyileştirmemiştir. Test verisine kör bir elemeyle seçilen ve yeni tohumlarda doğrulanan tek "
            "iyileştirme beş CNN'lik bir topluluktur (macro-F1 +0.014, macro-AUROC +0.019). Model bir "
            "araştırma web uygulamasına eklenmiştir.",
        ],
        "kw_label": "Anahtar kelimeler:",
        "keywords": "elektrokardiyogram, 12 kanallı EKG, derin öğrenme, veri sızıntısı, veri kümeleri arası "
                    "aktarım, referans düğüm yöntemi, eğri sadeleştirme, derin topluluklar.",
    },
    {
        "heading": "КЫСКАЧА МАЗМУНУ",
        "title": TITLE_KG,
        "body": [
            "Диссертациянын максаты — 12 каналдуу ЭКГ "
            "сигналдарынан жүрөк ооруларын диагностикалаган нейрондук тармакты иштеп чыгуу жана "
            "аталыштагы таяныч түйүн ыкмасын көзөмөлдөнгөн түрдө баалоо.",
            "Мурунку жогорку тактыктын (97.34 %) артындагы окутуу конвейерине аудит жүргүзүлдү: "
            "аугментацияланган көчүрмөлөр train/test бөлүштүрүүдөн мурун түзүлгөнү (маалымат агуусу), "
            "SNOMED CT дал келтирүүсү туура эмес болгону жана көп энбелгилүү жазуулар бир энбелгиге "
            "мажбурланганы аныкталып, мурунку натыйжалар кайтарылып алынды.",
            "Chapman–Shaoxing/Ningbo корпусу (43,630 жазуу, PTB-XL менен жалпы 11 диагноз, 12 канал, "
            "100 Hz) жана 3.72 миллион параметрлүү residual 1D-CNN колдонулду; ар бир салыштыруу беш "
            "баштапкы маани жана жуп бутстреп менен жүргүзүлдү. "
            "Оңдолгон модель домен ичинде 0.950 macro-AUROCго, PTB-XLде кошумча окутуусуз 0.888ге, "
            "Chapman боюнча алдын ала окутуу жана тууралоо менен 0.959га жетти.",
            "Таяныч түйүн ыкмасынын үч түшүнүгү (фидуциалдык бурмалоо, жетекчилердин ийри сызыкты "
            "жөнөкөйлөтүү алгоритми, SVM) сыналды; бири да классификаторду жалпысынан жакшырткан жок. "
            "Сокур тандалып, жаңы баштапкы маанилерде тастыкталган жалгыз жакшыруу — беш CNNден турган "
            "ансамбль (+0.014 macro-F1, +0.019 macro-AUROC). Модель веб-тиркемеге кошулду.",
        ],
        "kw_label": "Негизги сөздөр:",
        "keywords": "электрокардиограмма, 12 каналдуу ЭКГ, терең окутуу, маалымат агуусу, корпустар аралык "
                    "өткөрүү, таяныч түйүн ыкмасы, ийри сызыкты жөнөкөйлөтүү, терең ансамблдер.",
    },
    {
        "heading": "АННОТАЦИЯ",
        "title": TITLE_RU,
        "body": [
            "Цель диссертации — разработать "
            "нейронную сеть для диагностики заболеваний сердца по 12-канальной ЭКГ и контролируемо "
            "оценить метод опорных узлов, указанный в названии работы.",
            "Проведён аудит конвейера обучения, на котором ранее была получена точность 97.34 %. "
            "Установлено, что аугментированные копии создавались до разбиения на обучающую и тестовую "
            "выборки (утечка данных), ручное сопоставление SNOMED CT содержало ошибки, а многометочные "
            "записи сводились к одной метке; прежние результаты отозваны, конвейер перестроен.",
            "Использованы корпус Chapman–Shaoxing/Ningbo (43 630 записей, 11 общих с PTB-XL диагнозов, "
            "12 отведений, 100 Гц) и остаточная одномерная свёрточная сеть (3.72 млн параметров); каждое "
            "сравнение проводилось на пяти начальных значениях с парным бутстрепом. Исправленная модель достигает macro-AUROC 0.950 внутри домена, "
            "0.888 на PTB-XL без дообучения и 0.959 после предобучения на Chapman и дообучения.",
            "Проверены три трактовки метода опорных узлов: фидуциальное временное искажение, алгоритм "
            "упрощения кривой научных руководителей и метод опорных векторов (SVM). Ни одна из них не "
            "улучшила классификатор в целом. Единственное улучшение, выбранное вслепую и подтверждённое на "
            "новых начальных значениях, — ансамбль из пяти свёрточных сетей (+0.014 macro-F1, +0.019 "
            "macro-AUROC). Модель встроена в веб-приложение.",
        ],
        "kw_label": "Ключевые слова:",
        "keywords": "электрокардиограмма, 12-канальная ЭКГ, глубокое обучение, утечка данных, межкорпусный "
                    "перенос, метод опорных узлов, упрощение кривой, глубокие ансамбли.",
    },
    {
        "heading": "SUMMARY",
        "title": TITLE_EN,
        "body": [
            "Cardiovascular disease is the leading cause of death worldwide, and the 12-lead ECG is the most "
            "widely used tool for detecting it. This thesis develops a neural network that diagnoses heart "
            "disease from 12-lead ECG signals and evaluates, under controlled conditions, the reference-node "
            "method named in its title.",
            "An audit of the training pipeline behind the earlier 97.34 % accuracy found that augmented "
            "copies were created before the train/test split (data leakage), that the hand-written SNOMED CT "
            "map was wrong for several codes, and that multi-label records were forced into one label. The "
            "earlier results were withdrawn and the pipeline was rebuilt.",
            "The study uses the Chapman–Shaoxing/Ningbo corpus (43,630 records, 11 diagnoses shared with "
            "PTB-XL, 12 leads, 100 Hz) and a residual 1D-CNN with 3.72 million parameters. Every comparison "
            "uses five seeds, a per-seed paired bootstrap and a fixed decision rule. The corrected model "
            "reaches an in-domain macro-AUROC of 0.950, 0.888 on PTB-XL without further training, and 0.959 "
            "after Chapman pre-training and fine-tuning. Reducing 12 leads to one costs little for rhythm "
            "classes (−0.013) and much for infarction and morphology (−0.093 and −0.126).",
            "Three readings of the reference-node method were tested: fiducial time warping, the "
            "supervisors' curve-simplification algorithm, and a support vector machine. None improved the "
            "classifier overall. The only change that passed a selection blind to the test data and a "
            "confirmation on unseen seeds is an ensemble of five CNNs (+0.014 macro-F1, +0.019 macro-AUROC). "
            "The model is deployed in a research web application.",
        ],
        "kw_label": "Keywords:",
        "keywords": "electrocardiogram, 12-lead ECG, deep learning, data leakage, cross-dataset transfer, "
                    "reference-node method, curve simplification, deep ensembles.",
    },
]

ABBREVIATIONS = [
    ("1AVB", "I даражадагы атриовентрикулярдык блокада"),
    ("AFIB", "жүрөкчөлөрдүн фибрилляциясы"),
    ("AFLT", "жүрөкчөлөрдүн дирилдөөсү (трепетание)"),
    ("AUROC", "ROC ийри сызыгынын астындагы аянт (Area Under the ROC Curve)"),
    ("CinC", "Computing in Cardiology конференциясы жана сынагы"),
    ("CNN", "конволюциялык нейрондук тармак (Convolutional Neural Network)"),
    ("ECE", "күтүлгөн калибрлөө катасы (Expected Calibration Error)"),
    ("EMA", "экспоненциалдык жылма орточо (Exponential Moving Average)"),
    ("LBBB", "Гистин сол бутагынын блокадасы"),
    ("LVH", "сол карынчанын гипертрофиясы"),
    ("ONNX", "нейрондук тармактарды алмашуунун ачык форматы (Open Neural Network Exchange)"),
    ("PAC", "жүрөкчөлөрдүн мезгилсиз жыйрылышы"),
    ("PTB-XL", "Physikalisch-Technische Bundesanstalt тарабынан жарыяланган ЭКГ маалымат топтому"),
    ("RBBB", "Гистин оң бутагынын блокадасы"),
    ("SBRAD", "синустук брадикардия"),
    ("SARRH", "синустук аритмия"),
    ("SNOMED CT", "медициналык терминдердин систематикалык номенклатурасы"),
    ("SNR", "сигнал/ызы-чуу катышы (Signal-to-Noise Ratio)"),
    ("SR", "синустук ритм"),
    ("STACH", "синустук тахикардия"),
    ("SVM", "тирөөч векторлор машинасы (Support Vector Machine)"),
    ("VLM", "көрүү-тил модели (Vision-Language Model)"),
    ("ИИ", "ишеним интервалы"),
    ("СО", "стандарттык четтөө"),
    ("ЭКГ", "электрокардиограмма"),
]
