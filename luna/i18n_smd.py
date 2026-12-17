"""SMD resistor markings, ordered by i18n.ORDER (en, ar, zh, ja, hi, es, fr, pt, ru)."""

STRINGS = {
    "Sıfır veya pozitif bir sayı girin.": (
        "Enter zero or a positive number.", "أدخل صفرًا أو عددًا موجبًا.", "请输入零或正数。",
        "0または正の数を入力してください。", "शून्य या कोई धनात्मक संख्या दर्ज करें।",
        "Introduce cero o un número positivo.", "Saisissez zéro ou un nombre positif.",
        "Digite zero ou um número positivo.", "Введите ноль или положительное число.",
    ),
    "Bu kodun çarpanı üreticiye göre değişebilir.": (
        "The multiplier for this code can vary by manufacturer.",
        "قد يختلف معامل الضرب لهذا الرمز حسب الشركة المصنّعة.", "该编码的倍率可能因制造商而异。",
        "このコードの倍率はメーカーによって異なる場合があります。",
        "इस कोड का गुणक निर्माता के अनुसार बदल सकता है।",
        "El multiplicador de este código puede variar según el fabricante.",
        "Le multiplicateur de ce code peut varier selon le fabricant.",
        "O multiplicador deste código pode variar conforme o fabricante.",
        "Множитель этого кода зависит от производителя.",
    ),
    "SMD direnç": (
        "SMD resistor", "مقاومة SMD", "贴片电阻", "チップ抵抗", "SMD प्रतिरोधक",
        "Resistencia SMD", "Résistance SMD", "Resistor SMD", "SMD-резистор",
    ),
    "SMD direnç kodu": (
        "SMD resistor code", "رمز مقاومة SMD", "贴片电阻编码", "チップ抵抗の表示コード", "SMD प्रतिरोधक का कोड",
        "Código de resistencia SMD", "Code de résistance SMD", "Código do resistor SMD", "Маркировка SMD-резистора",
    ),
    "Koddan değere": (
        "Code to value", "من رمز إلى قيمة", "编码转阻值", "コードから抵抗値へ", "कोड से मान",
        "Código → valor", "Code → Ω", "Código → valor", "Код → Ом",
    ),
    "Değerden koda": (
        "Value to code", "من قيمة إلى رمز", "阻值转编码", "抵抗値からコードへ", "मान से कोड",
        "Valor → código", "Ω → code", "Valor → código", "Ом → код",
    ),
    "SMD kodu": (
        "SMD code", "رمز SMD", "贴片编码", "表示コード", "SMD कोड",
        "Código SMD", "Code SMD", "Código SMD", "Код SMD",
    ),
    "Kod biçimi": (
        "Code format", "صيغة الرمز", "编码格式", "コード形式", "कोड का प्रारूप",
        "Formato del código", "Format du code", "Formato do código", "Формат кода",
    ),
    "3 haneli": (
        "3-digit", "3 أرقام", "3 位数字", "3 桁", "3 अंक",
        "3 dígitos", "3 chiffres", "3 dígitos", "3 цифры",
    ),
    "4 haneli": (
        "4-digit", "4 أرقام", "4 位数字", "4 桁", "4 अंक",
        "4 dígitos", "4 chiffres", "4 dígitos", "4 цифры",
    ),
    "Sıfır ohm": (
        "Zero ohms", "صفر أوم", "零欧姆", "ゼロオーム", "शून्य ओम",
        "Cero ohmios", "Zéro ohm", "Zero ohm", "Ноль ом",
    ),
    "Ondalık işareti": (
        "Decimal marker", "الفاصل العشري", "小数点", "小数点", "दशमलव चिह्न",
        "Separador decimal", "Séparateur décimal", "Separador decimal", "Десятичная запятая",
    ),
    "Kodu kopyala": (
        "Copy code", "نسخ الرمز", "复制编码", "コードをコピー", "कोड कॉपी करें",
        "Copiar código", "Copier le code", "Copiar código", "Копировать код",
    ),
    "Eşdeğer kodlar": (
        "Equivalent codes", "رموز مكافئة", "等效编码", "同じ抵抗値のコード", "समान मान के कोड",
        "Códigos equivalentes", "Codes équivalents", "Códigos equivalentes", "Эквивалентные коды",
    ),
    "SMD kodunu girin.": (
        "Enter an SMD code.", "أدخل رمز SMD.", "请输入贴片电阻编码。", "表示コードを入力してください。",
        "SMD कोड दर्ज करें।", "Introduce un código SMD.", "Saisissez un code SMD.",
        "Digite um código SMD.", "Введите код SMD.",
    ),
    "Geçersiz SMD kodu.": (
        "Invalid SMD code.", "رمز SMD غير صالح.", "贴片电阻编码无效。", "表示コードが無効です。",
        "SMD कोड अमान्य है।", "Código SMD no válido.", "Code SMD invalide.",
        "Código SMD inválido.", "Недопустимый код SMD.",
    ),
    "Bu değer için tam bir SMD kodu yok.": (
        "No SMD code matches this value exactly.", "لا يوجد رمز SMD يطابق هذه القيمة بدقة.",
        "没有与此阻值完全匹配的贴片编码。", "この抵抗値に正確に一致する表示コードはありません。",
        "इस मान से पूरी तरह मेल खाने वाला कोई SMD कोड नहीं है।",
        "Ningún código SMD coincide exactamente con este valor.",
        "Aucun code SMD ne correspond exactement à cette valeur.",
        "Nenhum código SMD corresponde exatamente a este valor.",
        "Для этого номинала нет точного кода SMD.",
    ),
    "Seçilen biçim bu değeri tam olarak gösteremiyor.": (
        "The selected format cannot represent this value exactly.",
        "لا يمكن تمثيل هذه القيمة بدقة بالصيغة المختارة.", "所选格式无法准确表示此阻值。",
        "選択した形式ではこの抵抗値を正確に表せません。", "चुने गए प्रारूप में यह मान ठीक-ठीक नहीं दिखाया जा सकता।",
        "El formato elegido no puede representar este valor con exactitud.",
        "Le format choisi ne permet pas de représenter exactement cette valeur.",
        "O formato escolhido não permite representar este valor com exatidão.",
        "В выбранном формате нельзя точно указать этот номинал.",
    ),
    "Örnek kodlar": (
        "Example codes", "أمثلة على الرموز", "编码示例", "コード例", "कोड के उदाहरण",
        "Ejemplos de códigos", "Exemples de codes", "Exemplos de códigos", "Примеры кодов",
    ),
    "Kodu kullan": (
        "Use code", "استخدام الرمز", "使用此编码", "コードを使用", "कोड इस्तेमाल करें",
        "Usar código", "Utiliser le code", "Usar código", "Применить код",
    ),
}
