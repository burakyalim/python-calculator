"""Unit converter translations, ordered en, ar, zh, ja, hi, es, fr, pt, ru.

Conversion factors, dropdown data and the keys here share the Turkish names.
The symbols in parentheses are common to every language.
"""

STRINGS = {
    "Kategori": ("Category", "الفئة", "类别", "カテゴリー", "श्रेणी", "Categoría", "Catégorie", "Categoria", "Категория"),
    "Birim kategorisi": ("Unit category", "فئة الوحدات", "单位类别", "単位のカテゴリー", "इकाई की श्रेणी", "Categoría de unidades", "Catégorie d’unités", "Categoria de unidades", "Категория единиц"),
    "{count} birim": ("{count} units", "عدد الوحدات {count}", "{count} 个单位", "{count} 単位", "{count} इकाइयाँ", "{count} unidades", "{count} unités", "{count} unidades", "Единиц — {count}"),
    "Birimleri değiştir": ("Swap units", "تبديل الوحدتين", "交换单位", "単位を入れ替える", "इकाइयाँ आपस में बदलें", "Intercambiar unidades", "Inverser les unités", "Inverter unidades", "Поменять единицы местами"),
    "Kaynak": ("From", "من", "原单位", "変換元", "मूल मान", "De", "De", "De", "Из"),
    "Hedef": ("To", "إلى", "目标单位", "変換先", "परिवर्तित मान", "A", "Vers", "Para", "В"),
    "Kaynak değerini kopyala": ("Copy source value", "نسخ القيمة الأصلية", "复制原始值", "変換元の値をコピー", "मूल मान कॉपी करें", "Copiar valor de origen", "Copier la valeur initiale", "Copiar valor de origem", "Копировать исходное значение"),
    "Hedef değerini kopyala": ("Copy converted value", "نسخ القيمة المحوّلة", "复制转换结果", "変換後の値をコピー", "परिवर्तित मान कॉपी करें", "Copiar valor convertido", "Copier la valeur convertie", "Copiar valor convertido", "Копировать результат"),
    "Kaynak birimi": ("Source unit", "وحدة المصدر", "原单位", "変換元の単位", "मूल इकाई", "Unidad de origen", "Unité de départ", "Unidade de origem", "Исходная единица"),
    "Hedef birimi": ("Target unit", "الوحدة المطلوبة", "目标单位", "変換先の単位", "लक्ष्य इकाई", "Unidad de destino", "Unité d’arrivée", "Unidade de destino", "Конечная единица"),
    "Kaynak değeri": ("Source value", "القيمة الأصلية", "原始值", "変換元の値", "मूल मान", "Valor de origen", "Valeur initiale", "Valor de origem", "Исходное значение"),
    "Hedef değeri": ("Converted value", "القيمة المحوّلة", "转换结果", "変換後の値", "परिवर्तित मान", "Valor convertido", "Valeur convertie", "Valor convertido", "Результат перевода"),
    "Diğer birimler": ("Other units", "وحدات أخرى", "其他单位", "その他の単位", "अन्य इकाइयाँ", "Otras unidades", "Autres unités", "Outras unidades", "Другие единицы"),
    "Hedef birimi seçmek için bir değere tıklayın.": (
        "Click a value to select the target unit.", "انقر على قيمة لاختيار الوحدة المطلوبة.",
        "点击数值即可选择目标单位。", "値をクリックして変換先の単位を選択します。",
        "लक्ष्य इकाई चुनने के लिए किसी मान पर क्लिक करें।", "Haz clic en un valor para elegir la unidad de destino.",
        "Cliquez sur une valeur pour choisir l’unité d’arrivée.", "Clique em um valor para escolher a unidade de destino.",
        "Нажмите на значение, чтобы выбрать конечную единицу.",
    ),
    "Değer kopyalandı": ("Value copied", "تم نسخ القيمة", "已复制数值", "値をコピーしました", "मान कॉपी हो गया", "Valor copiado", "Valeur copiée", "Valor copiado", "Значение скопировано"),
    "Aynı kategoriden iki geçerli birim seçin.": (
        "Select two valid units in the same category.", "اختر وحدتين صالحتين من الفئة نفسها.",
        "请选择同一类别中的两个有效单位。", "同じカテゴリーから有効な単位を2つ選択してください。",
        "एक ही श्रेणी की दो मान्य इकाइयाँ चुनें।", "Selecciona dos unidades válidas de la misma categoría.",
        "Sélectionnez deux unités valides de la même catégorie.", "Selecione duas unidades válidas da mesma categoria.",
        "Выберите две допустимые единицы одной категории.",
    ),
    "Geçerli bir sayı girin.": (
        "Enter a valid number.", "أدخل رقمًا صحيح الصيغة.", "请输入有效数字。", "有効な数値を入力してください。",
        "मान्य संख्या दर्ज करें।", "Introduce un número válido.", "Saisissez un nombre valide.",
        "Digite um número válido.", "Введите корректное число.",
    ),
    "Sonlu bir sayı girin.": (
        "Enter a finite number.", "أدخل عددًا منتهيًا.", "请输入有限数值。", "有限の数値を入力してください。",
        "परिमित संख्या दर्ज करें।", "Introduce un número finito.", "Saisissez un nombre fini.",
        "Digite um número finito.", "Введите конечное число.",
    ),
    "Sıcaklık mutlak sıfırın altında olamaz.": (
        "Temperature cannot be below absolute zero.", "لا يمكن أن تقل درجة الحرارة عن الصفر المطلق.",
        "温度不能低于绝对零度。", "温度は絶対零度を下回ることはできません。",
        "तापमान परम शून्य से कम नहीं हो सकता।", "La temperatura no puede ser inferior al cero absoluto.",
        "La température ne peut pas être inférieure au zéro absolu.", "A temperatura não pode ser inferior ao zero absoluto.",
        "Температура не может быть ниже абсолютного нуля.",
    ),
    "Yakıt tüketimi için pozitif bir değer girin.": (
        "Enter a positive value for fuel consumption.", "أدخل قيمة موجبة لاستهلاك الوقود.",
        "请输入大于零的油耗值。", "燃料消費量には正の値を入力してください。",
        "ईंधन की खपत के लिए धनात्मक मान दर्ज करें।", "Introduce un valor positivo para el consumo de combustible.",
        "Saisissez une valeur positive pour la consommation de carburant.", "Digite um valor positivo para o consumo de combustível.",
        "Введите положительное значение расхода топлива.",
    ),
    "Sonuç gösterilemeyecek kadar büyük.": (
        "The result is too large to display.", "النتيجة كبيرة جدًا بحيث يتعذر عرضها.", "结果过大，无法显示。",
        "結果が大きすぎて表示できません。", "परिणाम इतना बड़ा है कि उसे दिखाया नहीं जा सकता।",
        "El resultado es demasiado grande para mostrarlo.", "Le résultat est trop grand pour être affiché.",
        "O resultado é grande demais para ser exibido.", "Результат слишком велик для отображения.",
    ),
    "Sonuç gösterilemeyecek kadar küçük.": (
        "The result is too small to display.", "النتيجة صغيرة جدًا بحيث يتعذر عرضها.", "结果过小，无法显示。",
        "結果が小さすぎて表示できません。", "परिणाम इतना छोटा है कि उसे दिखाया नहीं जा सकता।",
        "El resultado es demasiado pequeño para mostrarlo.", "Le résultat est trop petit pour être affiché.",
        "O resultado é pequeno demais para ser exibido.", "Результат слишком мал для отображения.",
    ),

    # Categories
    "Uzunluk": ("Length", "الطول", "长度", "長さ", "लंबाई", "Longitud", "Longueur", "Comprimento", "Длина"),
    "Kütle": ("Mass", "الكتلة", "质量", "質量", "द्रव्यमान", "Masa", "Masse", "Massa", "Масса"),
    "Sıcaklık": ("Temperature", "درجة الحرارة", "温度", "温度", "तापमान", "Temperatura", "Température", "Temperatura", "Температура"),
    "Alan": ("Area", "المساحة", "面积", "面積", "क्षेत्रफल", "Superficie", "Superficie", "Área", "Площадь"),
    "Hacim": ("Volume", "الحجم", "体积", "体積", "आयतन", "Volumen", "Volume", "Volume", "Объём"),
    "Hız": ("Speed", "السرعة", "速度", "速さ", "चाल", "Velocidad", "Vitesse", "Velocidade", "Скорость"),
    "Zaman": ("Time", "الزمن", "时间", "時間", "समय", "Tiempo", "Temps", "Tempo", "Время"),
    "Açı": ("Angle", "الزاوية", "角度", "角度", "कोण", "Ángulo", "Angle", "Ângulo", "Угол"),
    "Veri boyutu": ("Data size", "حجم البيانات", "数据大小", "データ容量", "डेटा का आकार", "Tamaño de datos", "Taille des données", "Tamanho dos dados", "Объём данных"),
    "Veri hızı": ("Data rate", "معدل نقل البيانات", "数据传输速率", "データ転送速度", "डेटा ट्रांसफ़र दर", "Tasa de transferencia", "Débit de données", "Taxa de transferência", "Скорость передачи данных"),
    "Basınç": ("Pressure", "الضغط", "压强", "圧力", "दाब", "Presión", "Pression", "Pressão", "Давление"),
    "Enerji": ("Energy", "الطاقة", "能量", "エネルギー", "ऊर्जा", "Energía", "Énergie", "Energia", "Энергия"),
    "Kuvvet": ("Force", "القوة", "力", "力", "बल", "Fuerza", "Force", "Força", "Сила"),
    "Tork": ("Torque", "عزم الدوران", "扭矩", "トルク", "बलाघूर्ण", "Par", "Couple", "Torque", "Крутящий момент"),
    "İvme": ("Acceleration", "التسارع", "加速度", "加速度", "त्वरण", "Aceleración", "Accélération", "Aceleração", "Ускорение"),
    "Yoğunluk": ("Density", "الكثافة", "密度", "密度", "घनत्व", "Densidad", "Masse volumique", "Densidade", "Плотность"),
    "Hacimsel debi": ("Volumetric flow rate", "معدل التدفق الحجمي", "体积流量", "体積流量", "आयतन प्रवाह दर", "Caudal volumétrico", "Débit volumique", "Vazão volumétrica", "Объёмный расход"),
    "Yakıt tüketimi": ("Fuel consumption", "استهلاك الوقود", "油耗", "燃費", "ईंधन की खपत", "Consumo de combustible", "Consommation de carburant", "Consumo de combustível", "Расход топлива"),
    "Frekans": ("Frequency", "التردد", "频率", "周波数", "आवृत्ति", "Frecuencia", "Fréquence", "Frequência", "Частота"),
    "Açısal hız": ("Angular velocity", "السرعة الزاوية", "角速度", "角速度", "कोणीय वेग", "Velocidad angular", "Vitesse angulaire", "Velocidade angular", "Угловая скорость"),
    "Endüktans": ("Inductance", "المحاثة", "电感", "インダクタンス", "प्रेरकत्व", "Inductancia", "Inductance", "Indutância", "Индуктивность"),
    "İletkenlik": ("Conductance", "المواصلة الكهربائية", "电导", "コンダクタンス", "विद्युत चालकता", "Conductancia", "Conductance", "Condutância", "Проводимость"),
    "Elektrik yükü": ("Electric charge", "الشحنة الكهربائية", "电荷量", "電荷", "विद्युत आवेश", "Carga eléctrica", "Charge électrique", "Carga elétrica", "Электрический заряд"),
    "Manyetik akı": ("Magnetic flux", "التدفق المغناطيسي", "磁通量", "磁束", "चुंबकीय फ्लक्स", "Flujo magnético", "Flux magnétique", "Fluxo magnético", "Магнитный поток"),
    "Manyetik akı yoğunluğu": ("Magnetic flux density", "كثافة التدفق المغناطيسي", "磁通密度", "磁束密度", "चुंबकीय फ्लक्स घनत्व", "Densidad de flujo magnético", "Densité de flux magnétique", "Densidade de fluxo magnético", "Магнитная индукция"),
    "Aydınlık düzeyi": ("Illuminance", "الاستضاءة", "照度", "照度", "प्रदीप्ति", "Iluminancia", "Éclairement", "Iluminância", "Освещённость"),

    # These parentheses contain local names or time spans, not symbols.
    "Kısa ton (ABD)": ("Short ton (US)", "طن قصير (أمريكي)", "短吨（美制）", "ショートトン（米）", "लघु टन (अमेरिकी)", "Tonelada corta (EE. UU.)", "Tonne courte (É.-U.)", "Tonelada curta (EUA)", "Короткая тонна (США)"),
    "Uzun ton (İngiliz)": ("Long ton (UK)", "طن طويل (بريطاني)", "长吨（英制）", "ロングトン（英）", "दीर्घ टन (ब्रिटिश)", "Tonelada larga (británica)", "Tonne longue (R.-U.)", "Tonelada longa (britânica)", "Длинная тонна (британская)"),
    "Yıl (365 gün)": ("Year (365 days)", "سنة (365 يومًا)", "年（365 天）", "年（365日）", "वर्ष (365 दिन)", "Año (365 días)", "Année (365 jours)", "Ano (365 dias)", "Год (365 дней)"),
    "Jülyen yılı (365,25 gün)": ("Julian year (365.25 days)", "سنة يوليانية (365٫25 يومًا)", "儒略年（365.25 天）", "ユリウス年（365.25日）", "जूलियन वर्ष (365.25 दिन)", "Año juliano (365,25 días)", "Année julienne (365,25 jours)", "Ano juliano (365,25 dias)", "Юлианский год (365,25 дня)"),
}


def _unit(key, *names):
    symbol = key[key.rindex(" ("):]
    STRINGS[key] = tuple(name + symbol for name in names)


# SI names whose prefix joins the noun directly in all nine translations.
_PREFIXES = {
    "p": ("Piko", "Pico", "بيكو", "皮", "ピコ", "पिको", "Pico", "Pico", "Pico", "Пико"),
    "n": ("Nano", "Nano", "نانو", "纳", "ナノ", "नैनो", "Nano", "Nano", "Nano", "Нано"),
    "µ": ("Mikro", "Micro", "ميكرو", "微", "マイクロ", "माइक्रो", "Micro", "Micro", "Micro", "Микро"),
    "m": ("Mili", "Milli", "ملي", "毫", "ミリ", "मिली", "Mili", "Milli", "Mili", "Милли"),
    "c": ("Santi", "Centi", "سنتي", "厘", "センチ", "सेंटी", "Centi", "Centi", "Centi", "Санти"),
    "d": ("Desi", "Deci", "ديسي", "分", "デシ", "डेसी", "Deci", "Déci", "Deci", "Деци"),
    "h": ("Hekto", "Hecto", "هكتو", "百", "ヘクト", "हेक्टो", "Hecto", "Hecto", "Hecto", "Гекто"),
    "k": ("Kilo", "Kilo", "كيلو", "千", "キロ", "किलो", "Kilo", "Kilo", "Quilo", "Кило"),
    "M": ("Mega", "Mega", "ميغا", "兆", "メガ", "मेगा", "Mega", "Méga", "Mega", "Мега"),
    "G": ("Giga", "Giga", "غيغا", "吉", "ギガ", "गीगा", "Giga", "Giga", "Giga", "Гига"),
    "T": ("Tera", "Tera", "تيرا", "太", "テラ", "टेरा", "Tera", "Téra", "Tera", "Тера"),
}


def _metric(key, prefixes, *names):
    _unit(key, *names)
    base, symbol = key.split(" (")
    for prefix in prefixes:
        turkish, *labels = _PREFIXES[prefix]
        prefixed = f"{turkish}{base.lower()} ({prefix}{symbol}"
        _unit(prefixed, *(label + name.lower() for label, name in zip(labels, names)))


# Length
_unit("Metre (m)", "Meter", "متر", "米", "メートル", "मीटर", "Metro", "Mètre", "Metro", "Метр")
_unit("Kilometre (km)", "Kilometer", "كيلومتر", "千米", "キロメートル", "किलोमीटर", "Kilómetro", "Kilomètre", "Quilômetro", "Километр")
_unit("Santimetre (cm)", "Centimeter", "سنتيمتر", "厘米", "センチメートル", "सेंटीमीटर", "Centímetro", "Centimètre", "Centímetro", "Сантиметр")
_unit("Milimetre (mm)", "Millimeter", "مليمتر", "毫米", "ミリメートル", "मिलीमीटर", "Milímetro", "Millimètre", "Milímetro", "Миллиметр")
_unit("Desimetre (dm)", "Decimeter", "ديسيمتر", "分米", "デシメートル", "डेसीमीटर", "Decímetro", "Décimètre", "Decímetro", "Дециметр")
_unit("Mikrometre (µm)", "Micrometer", "ميكرومتر", "微米", "マイクロメートル", "माइक्रोमीटर", "Micrómetro", "Micromètre", "Micrômetro", "Микрометр")
_unit("Nanometre (nm)", "Nanometer", "نانومتر", "纳米", "ナノメートル", "नैनोमीटर", "Nanómetro", "Nanomètre", "Nanômetro", "Нанометр")
_unit("İnç (in)", "Inch", "بوصة", "英寸", "インチ", "इंच", "Pulgada", "Pouce", "Polegada", "Дюйм")
_unit("Fit (ft)", "Foot", "قدم", "英尺", "フィート", "फ़ुट", "Pie", "Pied", "Pé", "Фут")
_unit("Yarda (yd)", "Yard", "ياردة", "码", "ヤード", "गज", "Yarda", "Yard", "Jarda", "Ярд")
_unit("Mil (mi)", "Mile", "ميل", "英里", "マイル", "मील", "Milla", "Mile", "Milha", "Миля")
_unit("Deniz mili (nmi)", "Nautical mile", "ميل بحري", "海里", "海里", "समुद्री मील", "Milla náutica", "Mille marin", "Milha náutica", "Морская миля")
_unit("Astronomik birim (au)", "Astronomical unit", "وحدة فلكية", "天文单位", "天文単位", "खगोलीय इकाई", "Unidad astronómica", "Unité astronomique", "Unidade astronômica", "Астрономическая единица")
_unit("Işık yılı (ly)", "Light-year", "سنة ضوئية", "光年", "光年", "प्रकाश वर्ष", "Año luz", "Année-lumière", "Ano-luz", "Световой год")

# Mass and temperature
_metric("Gram (g)", "kmµ", "Gram", "غرام", "克", "グラム", "ग्राम", "Gramo", "Gramme", "Grama", "Грамм")
_unit("Ton (t)", "Metric ton", "طن متري", "吨", "トン", "मीट्रिक टन", "Tonelada", "Tonne", "Tonelada", "Тонна")
_unit("Karat (ct)", "Carat", "قيراط", "克拉", "カラット", "कैरेट", "Quilate", "Carat", "Quilate", "Карат")
_unit("Libre (lb)", "Pound", "رطل", "磅", "ポンド", "पाउंड", "Libra", "Livre", "Libra", "Фунт")
_unit("Ons (oz)", "Ounce", "أونصة", "盎司", "オンス", "औंस", "Onza", "Once", "Onça", "Унция")
_unit("Troy onsu (oz t)", "Troy ounce", "أونصة تروي", "金衡盎司", "トロイオンス", "ट्रॉय औंस", "Onza troy", "Once troy", "Onça troy", "Тройская унция")
_unit("Stone (st)", "Stone", "ستون", "英石", "ストーン", "स्टोन", "Stone", "Stone", "Stone", "Стоун")
_unit("Celsius (°C)", "Celsius", "درجة مئوية", "摄氏度", "摂氏", "सेल्सियस", "Celsius", "Celsius", "Celsius", "Градус Цельсия")
_unit("Fahrenheit (°F)", "Fahrenheit", "فهرنهايت", "华氏度", "華氏", "फ़ारेनहाइट", "Fahrenheit", "Fahrenheit", "Fahrenheit", "Градус Фаренгейта")
_unit("Kelvin (K)", "Kelvin", "كلفن", "开尔文", "ケルビン", "केल्विन", "Kelvin", "Kelvin", "Kelvin", "Кельвин")
_unit("Rankine (°R)", "Rankine", "رانكين", "兰氏度", "ランキン度", "रैंकिन", "Rankine", "Rankine", "Rankine", "Градус Ранкина")

# Area and volume
_unit("Metrekare (m²)", "Square meter", "متر مربع", "平方米", "平方メートル", "वर्ग मीटर", "Metro cuadrado", "Mètre carré", "Metro quadrado", "Квадратный метр")
_unit("Kilometrekare (km²)", "Square kilometer", "كيلومتر مربع", "平方千米", "平方キロメートル", "वर्ग किलोमीटर", "Kilómetro cuadrado", "Kilomètre carré", "Quilômetro quadrado", "Квадратный километр")
_unit("Santimetrekare (cm²)", "Square centimeter", "سنتيمتر مربع", "平方厘米", "平方センチメートル", "वर्ग सेंटीमीटर", "Centímetro cuadrado", "Centimètre carré", "Centímetro quadrado", "Квадратный сантиметр")
_unit("Milimetrekare (mm²)", "Square millimeter", "مليمتر مربع", "平方毫米", "平方ミリメートル", "वर्ग मिलीमीटर", "Milímetro cuadrado", "Millimètre carré", "Milímetro quadrado", "Квадратный миллиметр")
_unit("Ar (a)", "Are", "آر", "公亩", "アール", "आर", "Área", "Are", "Are", "Ар")
_unit("Dönüm / dekar (da)", "Decare", "دونم متري", "十公亩", "デカール", "डेकार", "Decárea", "Décare", "Decare", "Декар")
_unit("Hektar (ha)", "Hectare", "هكتار", "公顷", "ヘクタール", "हेक्टेयर", "Hectárea", "Hectare", "Hectare", "Гектар")
_unit("İnç kare (in²)", "Square inch", "بوصة مربعة", "平方英寸", "平方インチ", "वर्ग इंच", "Pulgada cuadrada", "Pouce carré", "Polegada quadrada", "Квадратный дюйм")
_unit("Fit kare (ft²)", "Square foot", "قدم مربعة", "平方英尺", "平方フィート", "वर्ग फ़ुट", "Pie cuadrado", "Pied carré", "Pé quadrado", "Квадратный фут")
_unit("Yarda kare (yd²)", "Square yard", "ياردة مربعة", "平方码", "平方ヤード", "वर्ग गज", "Yarda cuadrada", "Yard carré", "Jarda quadrada", "Квадратный ярд")
_unit("Akre (ac)", "Acre", "أكر", "英亩", "エーカー", "एकड़", "Acre", "Acre", "Acre", "Акр")
_unit("Mil kare (mi²)", "Square mile", "ميل مربع", "平方英里", "平方マイル", "वर्ग मील", "Milla cuadrada", "Mile carré", "Milha quadrada", "Квадратная миля")
_metric("Litre (L)", "mcd", "Liter", "لتر", "升", "リットル", "लीटर", "Litro", "Litre", "Litro", "Литр")
_unit("Metreküp (m³)", "Cubic meter", "متر مكعب", "立方米", "立方メートル", "घन मीटर", "Metro cúbico", "Mètre cube", "Metro cúbico", "Кубический метр")
_unit("Desimetreküp (dm³)", "Cubic decimeter", "ديسيمتر مكعب", "立方分米", "立方デシメートル", "घन डेसीमीटर", "Decímetro cúbico", "Décimètre cube", "Decímetro cúbico", "Кубический дециметр")
_unit("Santimetreküp (cm³)", "Cubic centimeter", "سنتيمتر مكعب", "立方厘米", "立方センチメートル", "घन सेंटीमीटर", "Centímetro cúbico", "Centimètre cube", "Centímetro cúbico", "Кубический сантиметр")
_unit("Milimetreküp (mm³)", "Cubic millimeter", "مليمتر مكعب", "立方毫米", "立方ミリメートル", "घन मिलीमीटर", "Milímetro cúbico", "Millimètre cube", "Milímetro cúbico", "Кубический миллиметр")
_unit("İnç küp (in³)", "Cubic inch", "بوصة مكعبة", "立方英寸", "立方インチ", "घन इंच", "Pulgada cúbica", "Pouce cube", "Polegada cúbica", "Кубический дюйм")
_unit("Fit küp (ft³)", "Cubic foot", "قدم مكعبة", "立方英尺", "立方フィート", "घन फ़ुट", "Pie cúbico", "Pied cube", "Pé cúbico", "Кубический фут")
_unit("ABD galonu (US gal)", "US gallon", "غالون أمريكي", "美制加仑", "米ガロン", "अमेरिकी गैलन", "Galón estadounidense", "Gallon américain", "Galão americano", "Галлон США")
_unit("İngiliz galonu (imp gal)", "Imperial gallon", "غالون بريطاني", "英制加仑", "英ガロン", "इंपीरियल गैलन", "Galón imperial", "Gallon impérial", "Galão imperial", "Британский галлон")
_unit("ABD pinti (US pt)", "US pint", "باينت أمريكي", "美制品脱", "米パイント", "अमेरिकी पिंट", "Pinta estadounidense", "Pinte américaine", "Pinta americana", "Пинта США")
_unit("İngiliz pinti (imp pt)", "Imperial pint", "باينت بريطاني", "英制品脱", "英パイント", "इंपीरियल पिंट", "Pinta imperial", "Pinte impériale", "Pinta imperial", "Британская пинта")
_unit("ABD sıvı onsu (US fl oz)", "US fluid ounce", "أونصة سائلة أمريكية", "美制液量盎司", "米液量オンス", "अमेरिकी द्रव औंस", "Onza líquida de EE. UU.", "Once liquide américaine", "Onça fluida americana", "Жидкая унция США")
_unit("İngiliz sıvı onsu (imp fl oz)", "Imperial fluid ounce", "أونصة سائلة بريطانية", "英制液量盎司", "英液量オンス", "इंपीरियल द्रव औंस", "Onza líquida imperial", "Once liquide impériale", "Onça fluida imperial", "Британская жидкая унция")
_unit("ABD fincanı (US cup)", "US cup", "كوب أمريكي", "美制杯", "米カップ", "अमेरिकी कप", "Taza estadounidense", "Tasse américaine", "Xícara americana", "Чашка США")
_unit("Petrol varili (bbl)", "Oil barrel", "برميل نفط", "石油桶", "石油バレル", "तेल का बैरल", "Barril de petróleo", "Baril de pétrole", "Barril de petróleo", "Нефтяной баррель")

# Speed, time and angles
_unit("Kilometre/saat (km/h)", "Kilometer/hour", "كيلومتر/ساعة", "千米/小时", "キロメートル毎時", "किलोमीटर/घंटा", "Kilómetro/hora", "Kilomètre/heure", "Quilômetro/hora", "Километр в час")
_unit("Metre/saniye (m/s)", "Meter/second", "متر/ثانية", "米/秒", "メートル毎秒", "मीटर/सेकंड", "Metro/segundo", "Mètre/seconde", "Metro/segundo", "Метр в секунду")
_unit("Santimetre/saniye (cm/s)", "Centimeter/second", "سنتيمتر/ثانية", "厘米/秒", "センチメートル毎秒", "सेंटीमीटर/सेकंड", "Centímetro/segundo", "Centimètre/seconde", "Centímetro/segundo", "Сантиметр в секунду")
_unit("Mil/saat (mph)", "Mile/hour", "ميل/ساعة", "英里/小时", "マイル毎時", "मील/घंटा", "Milla/hora", "Mile/heure", "Milha/hora", "Миля в час")
_unit("Fit/saniye (ft/s)", "Foot/second", "قدم/ثانية", "英尺/秒", "フィート毎秒", "फ़ुट/सेकंड", "Pie/segundo", "Pied/seconde", "Pé/segundo", "Фут в секунду")
_unit("Knot (kn)", "Knot", "عقدة", "节", "ノット", "नॉट", "Nudo", "Nœud", "Nó", "Узел")
_unit("Işık hızı (c)", "Speed of light", "سرعة الضوء", "光速", "光速", "प्रकाश की चाल", "Velocidad de la luz", "Vitesse de la lumière", "Velocidade da luz", "Скорость света")
_unit("Saat (h)", "Hour", "ساعة", "小时", "時間", "घंटा", "Hora", "Heure", "Hora", "Час")
_unit("Dakika (min)", "Minute", "دقيقة", "分钟", "分", "मिनट", "Minuto", "Minute", "Minuto", "Минута")
_metric("Saniye (s)", "mµn", "Second", "ثانية", "秒", "秒", "सेकंड", "Segundo", "Seconde", "Segundo", "Секунда")
_unit("Gün (d)", "Day", "يوم", "天", "日", "दिन", "Día", "Jour", "Dia", "День")
_unit("Hafta (wk)", "Week", "أسبوع", "周", "週間", "सप्ताह", "Semana", "Semaine", "Semana", "Неделя")
_unit("Derece (°)", "Degree", "درجة", "度", "度", "डिग्री", "Grado", "Degré", "Grau", "Градус")
_unit("Radyan (rad)", "Radian", "راديان", "弧度", "ラジアン", "रेडियन", "Radián", "Radian", "Radiano", "Радиан")
_unit("Gradyan (gon)", "Gradian", "غراد", "百分度", "グラード", "ग्रेडियन", "Grado centesimal", "Grade", "Grado", "Град")
_unit("Tam tur (rev)", "Revolution", "دورة كاملة", "圈", "回転", "चक्कर", "Vuelta", "Tour", "Volta", "Оборот")
_unit("Yay dakikası (′)", "Arcminute", "دقيقة قوسية", "角分", "分角", "चाप मिनट", "Minuto de arco", "Minute d’arc", "Minuto de arco", "Угловая минута")
_unit("Yay saniyesi (″)", "Arcsecond", "ثانية قوسية", "角秒", "秒角", "चाप सेकंड", "Segundo de arco", "Seconde d’arc", "Segundo de arco", "Угловая секунда")

# Data size and data rate
_metric("Bit (bit)", "kMG", "Bit", "بت", "比特", "ビット", "बिट", "Bit", "Bit", "Bit", "Бит")
_metric("Bayt (B)", "kMGT", "Byte", "بايت", "字节", "バイト", "बाइट", "Byte", "Octet", "Byte", "Байт")
_unit("Petabayt (PB)", "Petabyte", "بيتابايت", "拍字节", "ペタバイト", "पेटाबाइट", "Petabyte", "Pétaoctet", "Petabyte", "Петабайт")
_unit("Eksabayt (EB)", "Exabyte", "إكسابايت", "艾字节", "エクサバイト", "एक्साबाइट", "Exabyte", "Exaoctet", "Exabyte", "Эксабайт")
_unit("Kibibayt (KiB)", "Kibibyte", "كيبيبايت", "二进制千字节", "キビバイト", "किबिबाइट", "Kibibyte", "Kibioctet", "Kibibyte", "Кибибайт")
_unit("Mebibayt (MiB)", "Mebibyte", "ميبيبايت", "二进制兆字节", "メビバイト", "मेबिबाइट", "Mebibyte", "Mébioctet", "Mebibyte", "Мебибайт")
_unit("Gibibayt (GiB)", "Gibibyte", "غيبيبايت", "二进制吉字节", "ギビバイト", "गिबिबाइट", "Gibibyte", "Gibioctet", "Gibibyte", "Гибибайт")
_unit("Tebibayt (TiB)", "Tebibyte", "تيبيبايت", "二进制太字节", "テビバイト", "टेबिबाइट", "Tebibyte", "Tébioctet", "Tebibyte", "Тебибайт")
_unit("Pebibayt (PiB)", "Pebibyte", "بيبيبايت", "二进制拍字节", "ペビバイト", "पेबिबाइट", "Pebibyte", "Pébioctet", "Pebibyte", "Пебибайт")
_unit("Eksbibayt (EiB)", "Exbibyte", "إكسبيبايت", "二进制艾字节", "エクスビバイト", "एक्सबिबाइट", "Exbibyte", "Exbioctet", "Exbibyte", "Эксбибайт")
_metric("Bit/s (bit/s)", "kMGT", "Bit/s", "بت/ثانية", "比特/秒", "ビット毎秒", "बिट/सेकंड", "Bit/s", "Bit/s", "Bit/s", "Бит/с")
_metric("Bayt/s (B/s)", "kMG", "Byte/s", "بايت/ثانية", "字节/秒", "バイト毎秒", "बाइट/सेकंड", "Byte/s", "Octet/s", "Byte/s", "Байт/с")
_unit("Kibibayt/s (KiB/s)", "Kibibyte/s", "كيبيبايت/ثانية", "二进制千字节/秒", "キビバイト毎秒", "किबिबाइट/सेकंड", "Kibibyte/s", "Kibioctet/s", "Kibibyte/s", "Кибибайт/с")
_unit("Mebibayt/s (MiB/s)", "Mebibyte/s", "ميبيبايت/ثانية", "二进制兆字节/秒", "メビバイト毎秒", "मेबिबाइट/सेकंड", "Mebibyte/s", "Mébioctet/s", "Mebibyte/s", "Мебибайт/с")
_unit("Gibibayt/s (GiB/s)", "Gibibyte/s", "غيبيبايت/ثانية", "二进制吉字节/秒", "ギビバイト毎秒", "गिबिबाइट/सेकंड", "Gibibyte/s", "Gibioctet/s", "Gibibyte/s", "Гибибайт/с")

# Pressure, energy and power
_metric("Bar (bar)", "m", "Bar", "بار", "巴", "バール", "बार", "Bar", "Bar", "Bar", "Бар")
_unit("Libre/inç kare (psi)", "Pound/square inch", "رطل/بوصة مربعة", "磅力/平方英寸", "重量ポンド毎平方インチ", "पाउंड/वर्ग इंच", "Libra/pulgada cuadrada", "Livre/pouce carré", "Libra/polegada quadrada", "Фунт/кв. дюйм")
_metric("Pascal (Pa)", "hkM", "Pascal", "باسكال", "帕斯卡", "パスカル", "पास्कल", "Pascal", "Pascal", "Pascal", "Паскаль")
_unit("Standart atmosfer (atm)", "Standard atmosphere", "ضغط جوي قياسي", "标准大气压", "標準気圧", "मानक वायुमंडल", "Atmósfera estándar", "Atmosphère normale", "Atmosfera padrão", "Стандартная атмосфера")
_unit("Torr (Torr)", "Torr", "تور", "托", "トル", "टॉर", "Torr", "Torr", "Torr", "Торр")
_unit("Milimetre cıva (mmHg)", "Millimeter of mercury", "مليمتر زئبق", "毫米汞柱", "水銀柱ミリメートル", "मिलीमीटर पारा", "Milímetro de mercurio", "Millimètre de mercure", "Milímetro de mercúrio", "Миллиметр ртутного столба")
_unit("Kilogram-kuvvet/cm² (kgf/cm²)", "Kilogram-force/cm²", "كيلوغرام قوة/سم²", "千克力/平方厘米", "重量キログラム毎平方センチ", "किलोग्राम-बल/सेमी²", "Kilogramo-fuerza/cm²", "Kilogramme-force/cm²", "Quilograma-força/cm²", "Килограмм-сила/см²")
_metric("Joule (J)", "kMG", "Joule", "جول", "焦耳", "ジュール", "जूल", "Julio", "Joule", "Joule", "Джоуль")
_metric("Watt-saat (Wh)", "kM", "Watt-hour", "واط ساعة", "瓦时", "ワット時", "वाट-घंटा", "Vatio-hora", "Wattheure", "Watt-hora", "Ватт-час")
_metric("Kalori (cal)", "k", "Calorie", "سعرة حرارية", "卡路里", "カロリー", "कैलोरी", "Caloría", "Calorie", "Caloria", "Калория")
_unit("Elektronvolt (eV)", "Electronvolt", "إلكترون فولت", "电子伏特", "電子ボルト", "इलेक्ट्रॉनवोल्ट", "Electronvoltio", "Électronvolt", "Elétron-volt", "Электронвольт")
_unit("İngiliz ısı birimi (BTU IT)", "British thermal unit", "وحدة حرارية بريطانية", "英热单位", "英熱量", "ब्रिटिश ऊष्मा इकाई", "Unidad térmica británica", "Unité thermique britannique", "Unidade térmica britânica", "Британская тепловая единица")
_unit("Fit-libre (ft·lbf)", "Foot-pound", "قدم رطل", "英尺磅力", "フィート重量ポンド", "फ़ुट-पाउंड", "Pie-libra", "Pied-livre", "Pé-libra", "Фут-фунт")
_metric("Watt (W)", "kmµMG", "Watt", "واط", "瓦", "ワット", "वाट", "Vatio", "Watt", "Watt", "Ватт")
_unit("Mekanik beygir gücü (hp)", "Mechanical horsepower", "حصان ميكانيكي", "机械马力", "英馬力", "यांत्रिक अश्वशक्ति", "Caballo de fuerza", "Cheval-vapeur impérial", "Cavalo de força", "Английская лошадиная сила")
_unit("Metrik beygir gücü (PS)", "Metric horsepower", "حصان متري", "公制马力", "仏馬力", "मीट्रिक अश्वशक्ति", "Caballo de vapor", "Cheval-vapeur métrique", "Cavalo-vapor", "Метрическая лошадиная сила")

# Force and torque
_metric("Newton (N)", "km", "Newton", "نيوتن", "牛顿", "ニュートン", "न्यूटन", "Newton", "Newton", "Newton", "Ньютон")
_metric("Gram-kuvvet (gf)", "k", "Gram-force", "غرام قوة", "克力", "グラム重", "ग्राम-बल", "Gramo-fuerza", "Gramme-force", "Grama-força", "Грамм-сила")
_unit("Libre-kuvvet (lbf)", "Pound-force", "رطل قوة", "磅力", "重量ポンド", "पाउंड-बल", "Libra-fuerza", "Livre-force", "Libra-força", "Фунт-сила")
_unit("Din (dyn)", "Dyne", "داين", "达因", "ダイン", "डाइन", "Dina", "Dyne", "Dina", "Дина")
_metric("Newton metre (N·m)", "k", "Newton-meter", "نيوتن متر", "牛顿米", "ニュートンメートル", "न्यूटन-मीटर", "Newton metro", "Newton-mètre", "Newton-metro", "Ньютон-метр")
_unit("Libre fit (lbf·ft)", "Pound-foot", "رطل قوة قدم", "磅力英尺", "重量ポンドフィート", "पाउंड-फ़ुट", "Libra-pie", "Livre-pied", "Libra-pé", "Фунт-сила-фут")
_unit("Libre inç (lbf·in)", "Pound-inch", "رطل قوة بوصة", "磅力英寸", "重量ポンドインチ", "पाउंड-इंच", "Libra-pulgada", "Livre-pouce", "Libra-polegada", "Фунт-сила-дюйм")
_unit("Newton santimetre (N·cm)", "Newton-centimeter", "نيوتن سنتيمتر", "牛顿厘米", "ニュートンセンチメートル", "न्यूटन-सेंटीमीटर", "Newton centímetro", "Newton-centimètre", "Newton-centímetro", "Ньютон-сантиметр")
_unit("Kilogram-kuvvet metre (kgf·m)", "Kilogram-force meter", "كيلوغرام قوة متر", "千克力米", "重量キログラムメートル", "किलोग्राम-बल मीटर", "Kilogramo-fuerza metro", "Kilogramme-force mètre", "Quilograma-força metro", "Килограмм-сила-метр")

# Acceleration and density
_unit("Metre/saniye² (m/s²)", "Meter/second²", "متر/ثانية²", "米/秒²", "メートル毎秒毎秒", "मीटर/सेकंड²", "Metro/segundo²", "Mètre/seconde²", "Metro/segundo²", "Метр в секунду²")
_unit("Standart yer çekimi (g₀)", "Standard gravity", "تسارع الجاذبية القياسي", "标准重力加速度", "標準重力加速度", "मानक गुरुत्वीय त्वरण", "Gravedad estándar", "Pesanteur normale", "Gravidade padrão", "Стандартное ускорение падения")
_unit("Santimetre/saniye² (cm/s²)", "Centimeter/second²", "سنتيمتر/ثانية²", "厘米/秒²", "センチメートル毎秒毎秒", "सेंटीमीटर/सेकंड²", "Centímetro/segundo²", "Centimètre/seconde²", "Centímetro/segundo²", "Сантиметр в секунду²")
_unit("Fit/saniye² (ft/s²)", "Foot/second²", "قدم/ثانية²", "英尺/秒²", "フィート毎秒毎秒", "फ़ुट/सेकंड²", "Pie/segundo²", "Pied/seconde²", "Pé/segundo²", "Фут в секунду²")
_unit("Kilometre/saat² (km/h²)", "Kilometer/hour²", "كيلومتر/ساعة²", "千米/小时²", "キロメートル毎時毎時", "किलोमीटर/घंटा²", "Kilómetro/hora²", "Kilomètre/heure²", "Quilômetro/hora²", "Километр в час²")
_unit("Kilogram/metreküp (kg/m³)", "Kilogram/cubic meter", "كيلوغرام/متر مكعب", "千克/立方米", "キログラム毎立方メートル", "किलोग्राम/घन मीटर", "Kilogramo/metro cúbico", "Kilogramme/mètre cube", "Quilograma/metro cúbico", "Килограмм/куб. метр")
_unit("Gram/santimetreküp (g/cm³)", "Gram/cubic centimeter", "غرام/سنتيمتر مكعب", "克/立方厘米", "グラム毎立方センチメートル", "ग्राम/घन सेंटीमीटर", "Gramo/centímetro cúbico", "Gramme/centimètre cube", "Grama/centímetro cúbico", "Грамм/куб. сантиметр")
_metric("Gram/litre (g/L)", "km", "Gram/liter", "غرام/لتر", "克/升", "グラム毎リットル", "ग्राम/लीटर", "Gramo/litro", "Gramme/litre", "Grama/litro", "Грамм/литр")
_unit("Libre/fit küp (lb/ft³)", "Pound/cubic foot", "رطل/قدم مكعبة", "磅/立方英尺", "ポンド毎立方フィート", "पाउंड/घन फ़ुट", "Libra/pie cúbico", "Livre/pied cube", "Libra/pé cúbico", "Фунт/куб. фут")
_unit("Libre/inç küp (lb/in³)", "Pound/cubic inch", "رطل/بوصة مكعبة", "磅/立方英寸", "ポンド毎立方インチ", "पाउंड/घन इंच", "Libra/pulgada cúbica", "Livre/pouce cube", "Libra/polegada cúbica", "Фунт/куб. дюйм")

# Volumetric flow and fuel consumption
_unit("Litre/dakika (L/min)", "Liter/minute", "لتر/دقيقة", "升/分钟", "リットル毎分", "लीटर/मिनट", "Litro/minuto", "Litre/minute", "Litro/minuto", "Литр в минуту")
_unit("Metreküp/saat (m³/h)", "Cubic meter/hour", "متر مكعب/ساعة", "立方米/小时", "立方メートル毎時", "घन मीटर/घंटा", "Metro cúbico/hora", "Mètre cube/heure", "Metro cúbico/hora", "Кубометр в час")
_unit("Litre/saniye (L/s)", "Liter/second", "لتر/ثانية", "升/秒", "リットル毎秒", "लीटर/सेकंड", "Litro/segundo", "Litre/seconde", "Litro/segundo", "Литр в секунду")
_unit("Litre/saat (L/h)", "Liter/hour", "لتر/ساعة", "升/小时", "リットル毎時", "लीटर/घंटा", "Litro/hora", "Litre/heure", "Litro/hora", "Литр в час")
_unit("Metreküp/saniye (m³/s)", "Cubic meter/second", "متر مكعب/ثانية", "立方米/秒", "立方メートル毎秒", "घन मीटर/सेकंड", "Metro cúbico/segundo", "Mètre cube/seconde", "Metro cúbico/segundo", "Кубометр в секунду")
_unit("ABD galonu/dakika (US gpm)", "US gallon/minute", "غالون أمريكي/دقيقة", "美制加仑/分钟", "米ガロン毎分", "अमेरिकी गैलन/मिनट", "Galón de EE. UU./min", "Gallon américain/min", "Galão americano/min", "Галлон США в минуту")
_unit("İngiliz galonu/dk (imp gpm)", "Imperial gallon/minute", "غالون بريطاني/دقيقة", "英制加仑/分钟", "英ガロン毎分", "इंपीरियल गैलन/मिनट", "Galón imperial/min", "Gallon impérial/min", "Galão imperial/min", "Брит. галлон в минуту")
_unit("Fit küp/dakika (cfm)", "Cubic foot/minute", "قدم مكعبة/دقيقة", "立方英尺/分钟", "立方フィート毎分", "घन फ़ुट/मिनट", "Pie cúbico/minuto", "Pied cube/minute", "Pé cúbico/minuto", "Куб. фут в минуту")
_unit("Litre / 100 km (L/100 km)", "Liters per 100 km", "لتر لكل 100 كم", "升/百公里", "100 kmあたりのリットル", "लीटर प्रति 100 किमी", "Litros por 100 km", "Litres aux 100 km", "Litros por 100 km", "Литры на 100 км")
_unit("Kilometre/litre (km/L)", "Kilometers per liter", "كيلومتر لكل لتر", "千米/升", "キロメートル毎リットル", "किलोमीटर प्रति लीटर", "Kilómetros por litro", "Kilomètres par litre", "Quilômetros por litro", "Километры на литр")
_unit("Mil/ABD galonu (US mpg)", "Miles per US gallon", "ميل لكل غالون أمريكي", "英里/美制加仑", "マイル毎米ガロン", "मील प्रति अमेरिकी गैलन", "Millas por galón de EE. UU.", "Miles par gallon américain", "Milhas por galão americano", "Мили на галлон США")
_unit("Mil/İngiliz galonu (imp mpg)", "Miles per imperial gallon", "ميل لكل غالون بريطاني", "英里/英制加仑", "マイル毎英ガロン", "मील प्रति इंपीरियल गैलन", "Millas por galón imperial", "Miles par gallon impérial", "Milhas por galão imperial", "Мили на брит. галлон")

# Frequency and angular velocity
_metric("Hertz (Hz)", "kMGTm", "Hertz", "هرتز", "赫兹", "ヘルツ", "हर्ट्ज़", "Hercio", "Hertz", "Hertz", "Герц")
_unit("Devir/dakika (rpm)", "Revolutions per minute", "دورة في الدقيقة", "转/分钟", "毎分回転数", "चक्कर प्रति मिनट", "Revoluciones por minuto", "Tours par minute", "Rotações por minuto", "Обороты в минуту")
_unit("Radyan/saniye (rad/s)", "Radians per second", "راديان في الثانية", "弧度/秒", "ラジアン毎秒", "रेडियन प्रति सेकंड", "Radianes por segundo", "Radians par seconde", "Radianos por segundo", "Радианы в секунду")
_unit("Derece/saniye (°/s)", "Degrees per second", "درجة في الثانية", "度/秒", "度毎秒", "डिग्री प्रति सेकंड", "Grados por segundo", "Degrés par seconde", "Graus por segundo", "Градусы в секунду")
_unit("Devir/saniye (rps)", "Revolutions per second", "دورة في الثانية", "转/秒", "毎秒回転数", "चक्कर प्रति सेकंड", "Revoluciones por segundo", "Tours par seconde", "Rotações por segundo", "Обороты в секунду")

# Electrical, magnetic and photometric units
_metric("Volt (V)", "mµnkM", "Volt", "فولت", "伏特", "ボルト", "वोल्ट", "Voltio", "Volt", "Volt", "Вольт")
_metric("Amper (A)", "mµnpk", "Ampere", "أمبير", "安培", "アンペア", "एम्पियर", "Amperio", "Ampère", "Ampere", "Ампер")
_unit("Ohm (Ω)", "Ohm", "أوم", "欧姆", "オーム", "ओम", "Ohmio", "Ohm", "Ohm", "Ом")
_unit("Kiloohm (kΩ)", "Kilohm", "كيلوأوم", "千欧姆", "キロオーム", "किलोओम", "Kiloohmio", "Kiloohm", "Quilo-ohm", "Килоом")
_unit("Megaohm (MΩ)", "Megohm", "ميغاأوم", "兆欧姆", "メガオーム", "मेगाओम", "Megaohmio", "Mégaohm", "Megaohm", "Мегаом")
_unit("Gigaohm (GΩ)", "Gigaohm", "غيغاأوم", "吉欧姆", "ギガオーム", "गीगाओम", "Gigaohmio", "Gigaohm", "Gigaohm", "Гигаом")
_unit("Miliohm (mΩ)", "Milliohm", "ملي أوم", "毫欧姆", "ミリオーム", "मिलीओम", "Miliohmio", "Milliohm", "Miliohm", "Миллиом")
_unit("Mikroohm (µΩ)", "Microohm", "ميكروأوم", "微欧姆", "マイクロオーム", "माइक्रोओम", "Microohmio", "Microohm", "Micro-ohm", "Микроом")
_metric("Farad (F)", "µmnp", "Farad", "فاراد", "法拉", "ファラド", "फ़ैरड", "Faradio", "Farad", "Farad", "Фарад")
_metric("Henry (H)", "mµnp", "Henry", "هنري", "亨利", "ヘンリー", "हेनरी", "Henrio", "Henry", "Henry", "Генри")
_metric("Siemens (S)", "mµnk", "Siemens", "سيمنز", "西门子", "ジーメンス", "सीमेंस", "Siemens", "Siemens", "Siemens", "Сименс")
_metric("Amper-saat (Ah)", "mµ", "Ampere-hour", "أمبير ساعة", "安时", "アンペア時", "एम्पियर-घंटा", "Amperio-hora", "Ampère-heure", "Ampere-hora", "Ампер-час")
_metric("Coulomb (C)", "mµnp", "Coulomb", "كولوم", "库仑", "クーロン", "कूलॉम", "Culombio", "Coulomb", "Coulomb", "Кулон")
_metric("Weber (Wb)", "mµn", "Weber", "ويبر", "韦伯", "ウェーバ", "वेबर", "Weber", "Weber", "Weber", "Вебер")
_unit("Maxwell (Mx)", "Maxwell", "ماكسويل", "麦克斯韦", "マクスウェル", "मैक्सवेल", "Maxwell", "Maxwell", "Maxwell", "Максвелл")
_metric("Tesla (T)", "mµn", "Tesla", "تسلا", "特斯拉", "テスラ", "टेस्ला", "Tesla", "Tesla", "Tesla", "Тесла")
_unit("Gauss (G)", "Gauss", "غاوس", "高斯", "ガウス", "गाउस", "Gauss", "Gauss", "Gauss", "Гаусс")
_metric("Lüks (lx)", "km", "Lux", "لوكس", "勒克斯", "ルクス", "लक्स", "Lux", "Lux", "Lux", "Люкс")
_unit("Foot-candle (fc)", "Foot-candle", "شمعة قدمية", "英尺烛光", "フートキャンドル", "फ़ुट-कैंडल", "Pie-candela", "Pied-bougie", "Pé-vela", "Фут-кандела")
_unit("Fot (ph)", "Phot", "فوت", "辐透", "フォト", "फ़ोट", "Fot", "Phot", "Fot", "Фот")
