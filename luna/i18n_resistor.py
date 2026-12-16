"""Resistor color codes, ordered by i18n.ORDER (en, ar, zh, ja, hi, es, fr, pt, ru)."""

STRINGS = {
    "Direnç renkleri": (
        "Resistor bands", "ألوان المقاومة", "电阻色环", "抵抗の色帯", "रंग कोड",
        "Bandas de color", "Code couleur", "Código de cores", "Цветовой код",
    ),
    "Direnç renk kodu": (
        "Resistor color code", "ترميز ألوان المقاومة", "电阻色环", "抵抗のカラーコード", "प्रतिरोधक का रंग कोड",
        "Código de colores de resistencias", "Code couleur des résistances",
        "Código de cores de resistores", "Цветовой код резистора",
    ),
    "Renkten değere": (
        "Colors to value", "من ألوان إلى قيمة", "色环转阻值", "色から抵抗値へ", "रंग से मान",
        "Colores → valor", "Couleurs → Ω", "Cores → valor", "Цвета → Ом",
    ),
    "Değerden renge": (
        "Value to colors", "من قيمة إلى ألوان", "阻值转色环", "抵抗値から色へ", "मान से रंग",
        "Valor → colores", "Ω → couleurs", "Valor → cores", "Ом → цвета",
    ),
    "Otomatik": (
        "Auto", "تلقائي", "自动", "自動", "स्वतः", "Auto", "Auto", "Auto", "Авто",
    ),
    "Direnç değeri": (
        "Resistance value", "قيمة المقاومة", "阻值", "抵抗値", "प्रतिरोध का मान",
        "Valor de resistencia", "Valeur de résistance", "Valor da resistência", "Номинал резистора",
    ),
    "Direnç birimi": (
        "Resistance unit", "وحدة المقاومة", "电阻单位", "抵抗の単位", "प्रतिरोध की इकाई",
        "Unidad de resistencia", "Unité de résistance", "Unidade de resistência", "Единица сопротивления",
    ),
    "Renk sırası": (
        "Color order", "ترتيب الألوان", "色环顺序", "色の順番", "रंगों का क्रम",
        "Orden de colores", "Ordre des couleurs", "Ordem das cores", "Порядок цветов",
    ),
    "Renkleri kopyala": (
        "Copy colors", "نسخ الألوان", "复制颜色", "色をコピー", "रंग कॉपी करें",
        "Copiar colores", "Copier les couleurs", "Copiar cores", "Копировать цвета",
    ),
    "Renkleri düzenle": (
        "Edit colors", "تعديل الألوان", "编辑颜色", "色を編集", "रंग बदलें",
        "Editar colores", "Modifier les couleurs", "Editar cores", "Изменить цвета",
    ),
    "Direnç değerini girin.": (
        "Enter a resistance value.", "أدخل قيمة المقاومة.", "请输入阻值。", "抵抗値を入力してください。",
        "प्रतिरोध का मान दर्ज करें।", "Introduce el valor de la resistencia.",
        "Saisissez la valeur de la résistance.", "Digite o valor da resistência.", "Введите номинал резистора.",
    ),
    "Sıfırdan büyük bir sayı girin.": (
        "Enter a number greater than zero.", "أدخل عددًا أكبر من صفر.", "请输入大于零的数。",
        "0 より大きい数を入力してください。", "शून्य से बड़ी संख्या दर्ज करें।",
        "Introduce un número mayor que cero.", "Saisissez un nombre supérieur à zéro.",
        "Digite um número maior que zero.", "Введите число больше нуля.",
    ),
    "Bu değer ve tolerans tam olarak kodlanamıyor.": (
        "The bands cannot represent this value and tolerance exactly.",
        "لا يمكن تمثيل هذه القيمة ونسبة السماح بدقة بحلقات الألوان.", "色环无法准确表示此阻值和容差。",
        "この抵抗値と許容差は色帯で正確に表せません。", "रंगीन पट्टियों से यह मान और सहनशीलता ठीक-ठीक नहीं दर्शाए जा सकते।",
        "Las bandas no pueden representar este valor y esta tolerancia con exactitud.",
        "Les anneaux ne peuvent pas représenter exactement cette valeur et cette tolérance.",
        "As faixas não representam com exatidão este valor e esta tolerância.",
        "Эту комбинацию номинала и допуска нельзя точно передать цветовым кодом.",
    ),
    "Bu değer için {count} bant seçin.": (
        "Select {count} bands for this value.", "اختر عدد الحلقات المناسب لهذه القيمة ({count}).",
        "请为此阻值选择 {count} 环。", "この抵抗値には {count} 本の色帯を選択してください。",
        "इस मान के लिए {count} पट्टियाँ चुनें।", "Elige {count} bandas para este valor.",
        "Sélectionnez {count} anneaux pour cette valeur.", "Selecione {count} faixas para este valor.",
        "Нужное число полос для этого номинала — {count}.",
    ),
    "Farklı bir değer deneyin.": (
        "Try a different value.", "جرّب قيمة أخرى.", "请尝试其他阻值。", "別の抵抗値を試してください。",
        "कोई दूसरा मान आज़माएँ।", "Prueba con otro valor.", "Essayez une autre valeur.",
        "Tente outro valor.", "Попробуйте другой номинал.",
    ),
    "Bant sayısını değiştirin.": (
        "Change the band count.", "غيّر عدد الحلقات.", "请更改色环数。", "帯の数を変更してください。",
        "पट्टियों की संख्या बदलें।", "Cambia el número de bandas.", "Modifiez le nombre d’anneaux.",
        "Altere o número de faixas.", "Измените число полос.",
    ),
    "Geçerli bant kodu yok": (
        "No valid band code", "لا يوجد رمز ألوان صالح", "无有效色环编码", "有効なカラーコードなし",
        "कोई मान्य रंग कोड नहीं", "Sin código de colores válido", "Aucun code couleur valide",
        "Nenhum código de cores válido", "Нет подходящего цветового кода",
    ),
    "Bant sayısı": (
        "Band count", "عدد الحلقات", "色环数", "帯の数", "पट्टियों की संख्या",
        "Número de bandas", "Nombre d’anneaux", "Número de faixas", "Число полос",
    ),
    "Rakam {index}": (
        "Digit {index}", "الرقم {index}", "第 {index} 位", "{index} 桁目", "अंक {index}",
        "Dígito {index}", "Chiffre {index}", "Dígito {index}", "Цифра {index}",
    ),
    "Çarpan": (
        "Multiplier", "المضاعف", "倍率", "倍率", "गुणक",
        "Multiplicador", "Multiplicateur", "Multiplicador", "Множитель",
    ),
    "Tolerans": (
        "Tolerance", "نسبة السماح", "容差", "許容差", "सहनशीलता",
        "Tolerancia", "Tolérance", "Tolerância", "Допуск",
    ),
    "Sıcaklık katsayısı": (
        "Temperature coefficient", "معامل الحرارة", "温度系数", "温度係数", "ताप गुणांक",
        "Coeficiente de temperatura", "Coefficient de température",
        "Coeficiente de temperatura", "Температурный коэффициент",
    ),
    "Direnç aralığı": (
        "Resistance range", "نطاق المقاومة", "阻值范围", "抵抗値の範囲", "प्रतिरोध की सीमा",
        "Rango de resistencia", "Plage de résistance", "Faixa de resistência", "Диапазон сопротивления",
    ),
    "Bant yok": (
        "No band", "بلا حلقة", "无色环", "帯なし", "कोई पट्टी नहीं",
        "Sin banda", "Sans anneau", "Sem faixa", "Без полосы",
    ),
    "Bant {index}": (
        "Band {index}", "الحلقة {index}", "第 {index} 环", "{index} 本目", "पट्टी {index}",
        "Banda {index}", "Anneau {index}", "Faixa {index}", "Полоса {index}",
    ),
    "Soldan sağa okuyun": (
        "Read from left to right", "اقرأ من اليسار إلى اليمين", "从左向右读", "左から右へ読みます",
        "बाएँ से दाएँ पढ़ें", "Lee de izquierda a derecha", "Lire de gauche à droite",
        "Leia da esquerda para a direita", "Читайте слева направо",
    ),
    "Örneğe dön": (
        "Restore example", "استعادة المثال", "恢复示例", "例に戻す", "उदाहरण पर लौटें",
        "Restaurar ejemplo", "Rétablir l’exemple", "Restaurar exemplo", "Вернуть пример",
    ),
    "Siyah": (
        "Black", "أسود", "黑色", "黒", "काला", "Negro", "Noir", "Preto", "Чёрный",
    ),
    "Kahverengi": (
        "Brown", "بني", "棕色", "茶", "भूरा", "Marrón", "Marron", "Marrom", "Коричневый",
    ),
    "Kırmızı": (
        "Red", "أحمر", "红色", "赤", "लाल", "Rojo", "Rouge", "Vermelho", "Красный",
    ),
    "Turuncu": (
        "Orange", "برتقالي", "橙色", "橙", "नारंगी", "Naranja", "Orange", "Laranja", "Оранжевый",
    ),
    "Sarı": (
        "Yellow", "أصفر", "黄色", "黄", "पीला", "Amarillo", "Jaune", "Amarelo", "Жёлтый",
    ),
    "Yeşil": (
        "Green", "أخضر", "绿色", "緑", "हरा", "Verde", "Vert", "Verde", "Зелёный",
    ),
    "Mavi": (
        "Blue", "أزرق", "蓝色", "青", "नीला", "Azul", "Bleu", "Azul", "Синий",
    ),
    "Mor": (
        "Violet", "بنفسجي", "紫色", "紫", "बैंगनी", "Violeta", "Violet", "Violeta", "Фиолетовый",
    ),
    "Gri": (
        "Gray", "رمادي", "灰色", "灰", "धूसर", "Gris", "Gris", "Cinza", "Серый",
    ),
    "Beyaz": (
        "White", "أبيض", "白色", "白", "सफ़ेद", "Blanco", "Blanc", "Branco", "Белый",
    ),
    "Altın": (
        "Gold", "ذهبي", "金色", "金", "सुनहरा", "Dorado", "Or", "Dourado", "Золотой",
    ),
    "Gümüş": (
        "Silver", "فضي", "银色", "銀", "चाँदी", "Plateado", "Argent", "Prateado", "Серебряный",
    ),
    "Pembe": (
        "Pink", "وردي", "粉色", "ピンク", "गुलाबी", "Rosa", "Rose", "Rosa", "Розовый",
    ),
}
