"""
arabic.py - the Arabic half of the five tools in this pack.

Not a command. hookscore.py, beats.py, caption.py, swipe.py, humanize.py and
detect.py import it. Text with no Arabic letters in it never reaches this file,
so English output is what it always was.

Why Arabic needs its own code and not just a wider regex:

  * Words carry their neighbours. "wa-bi-l-ghalat" is one word on the page, so
    every lookup goes through forms(), which peels the attached particles off.
  * Spelling floats. The same word turns up with and without hamza, tashkeel or
    the dots on a final ya, so everything is compared after normalise().
  * There are no capitals, so a name cannot be spotted by its shape. Latin
    words inside Arabic text count as names, and so does the NAMES list below.
    Add your own city, brand or course names to it.
  * "You" and "I" are usually an ending, not a word.

The word lists cover Modern Standard Arabic plus common Levantine, Gulf and
Egyptian. They are lists, not a parser: a word that is not in them is missed.
"""

import re

# Words per minute, spoken. Arabic packs more into each word than English, so
# the English default of 165 is far too fast. Syrian adults reading aloud
# average about 103 (Marie et al., Journal of Language Teaching and Research)
# and voice-over studios quote 100 to 110. This is the brisk end of that.
WPM = 110

LETTERS = "\u0621-\u063A\u0641-\u064A\u0671-\u06D3"
MARKS = "\u0610-\u061A\u0640\u064B-\u065F\u0670\u06D6-\u06DC\u06DF-\u06E8\u06EA-\u06ED"
DIGITS = "\u0660-\u0669\u06F0-\u06F9"
WORD_CHARS = LETTERS + MARKS + DIGITS + "\u066A-\u066C"

# Direction marks and Arabic number signs. Invisible, but in right-to-left text
# they do a job: deleting one can flip a phone number or a price on screen.
FUNCTIONAL = {0x061C, 0x200E, 0x200F, 0x06DD, 0x08E2,
              *range(0x0600, 0x0606), *range(0x202A, 0x202F), *range(0x2066, 0x206A)}

_LETTER_RE = re.compile(f"[{LETTERS}]")
_LATIN_RE = re.compile(r"[A-Za-z]")
_STRIP_RE = re.compile("[" + MARKS + "".join(map(chr, sorted(FUNCTIONAL))) + "]")
_FOLD = str.maketrans("أإآٱىة٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹٪٫٬",
                      "ااااي" + "ه" + "0123456789" * 2 + "%.,")


def has_arabic(text):
    return bool(_LETTER_RE.search(text))


def is_arabic(text):
    """Mostly Arabic. A brand name or two in Latin letters does not change that."""
    ar, latin = len(_LETTER_RE.findall(text)), len(_LATIN_RE.findall(text))
    return ar > 0 and ar >= 0.3 * (ar + latin)


def normalise(text):
    """One spelling per word. Used for comparing, never for output."""
    return _STRIP_RE.sub("", text).translate(_FOLD)


def _set(block):
    return set(normalise(block).split())


def tokens(text):
    """Normalised words. "18,000" is one word, as it is in the English tools."""
    text = re.sub(r"(?<=\d),(?=\d)", "", normalise(text))
    return re.findall(f"[A-Za-z0-9$%'’{LETTERS}-]+", text)


# ---------------------------------------------------------------- morphology

SHORT = _set("لا لم لن ما مش مو هل لو")
SUFFIXES = ["ها", "هم", "كم", "نا", "ني", "وا", "ات", "ين", "ون", "ه", "ك", "ي", "ت", "ا"]


def bare(tok):
    """The word, and the word without its attached particles."""
    out = {tok}
    if tok[:1] in "وف" and (len(tok) >= 4 or tok[1:] in SHORT):
        out.add(tok[1:])
    for b in list(out):
        for p in ("هال", "بال", "كال", "لل", "ال", "ب", "ل"):
            if b.startswith(p) and len(b) - len(p) >= 3:
                out.add(b[len(p):])
    return out


def forms(tok):
    """bare(), then without verb prefixes and attached pronouns or endings."""
    out = bare(tok)
    for b in list(out):
        if b[0] in "يتن" and len(b) >= 4:
            out.add(b[1:])
    for b in list(out):
        for s in SUFFIXES:
            if b.endswith(s) and len(b) - len(s) >= 3:
                out.add(b[:-len(s)])
    return out


# ------------------------------------------------------------------- lexicon

NUMBERS = _set("""
    صفر اثنين اثنان اتنين تنين ثلاث ثلاثة تلات تلاتة اربع اربعة خمس خمسة ست ستة سبع سبعة
    ثمان ثماني ثمانية تمن تمان تمانية تسع تسعة عشر عشرة عشرين عشرون ثلاثين ثلاثون تلاتين
    اربعين اربعون خمسين خمسون ستين ستون سبعين سبعون ثمانين ثمانون تمانين تسعين تسعون
    مئة مائة مية مئتين مائتين ميتين مئات الف الفا الفين الاف مليون مليونا مليونين ملايين مليار
    نصف ضعف ضعفين اضعاف مرتين دقيقتين ساعتين يومين اسبوعين شهرين سنتين عامين
    مرتان دقيقتان ساعتان يومان اسبوعان شهران سنتان عامان
""")
HUNDREDS_RE = re.compile("^(?:ثلاث|تلت|اربع|خمس|ست|سبع|ثمان|ثماني|تمن|تسع)(?:مئه|مائه|ميه)$")
CURRENCY = _set("""
    دولار دولارا دولارات ريال ريالا ريالات درهم درهما دراهم دينار دينارا دنانير جنيه جنيها
    جنيهات ليرة ليرات شيكل يورو قرش سنت بالمئة بالمائة بالمية
""")
MONEY = CURRENCY | _set("""
    ارباح ربح راتب رواتب ايجار مبيعات ايرادات مليونير ملياردير
""")
UNITS = _set("""
    ثانية ثواني ثوان دقيقة دقائق دقايق ساعة ساعات يوم يوما ايام اسبوع اسبوعا اسابيع شهر شهرا
    اشهر شهور سنة سنين سنوات عام عاما اعوام
""")
# No capitals in Arabic, so names have to be listed. Extend this freely.
NAMES = _set("""
    انستغرام انستقرام انستجرام انستا يوتيوب تيكتوك فيسبوك فيس واتساب واتس تلغرام تليجرام تويتر
    سناب لينكدان جوجل غوغل نتفلكس امازون كانفا ايلتس ايلتز توفل توفيل يوس تومر
    تركيا اسطنبول انقرة المانيا برلين امريكا كندا بريطانيا لندن فرنسا باريس هولندا السويد
    السعودية الرياض جدة دبي الامارات قطر الدوحة الكويت البحرين مسقط مصر القاهرة سوريا دمشق
    حلب ادلب اعزاز عفرين لبنان بيروت الاردن العراق بغداد اربيل المغرب الجزائر تونس ليبيا
    السودان اليمن فلسطين غزة القدس
    انجليزي انجليزية انكليزي انكليزية الماني المانية تركي تركية فرنسي فرنسية اسباني اسبانية
    كردي كردية
    يناير فبراير مارس ابريل مايو يونيو يوليو اغسطس سبتمبر اكتوبر نوفمبر ديسمبر
    الاحد الاثنين الثلاثاء الاربعاء الخميس الجمعة السبت
    شباط اذار نيسان ايار حزيران تموز ايلول رمضان
""")

# Something on the line. Matched with attached particles only.
STAKES_EXACT = _set("""
    لا لم لن ليس ليست لست مش مو موب مب مافي مفيش ماحدا محدا محدش محد بلا بدون دون
    سر السر فخ الفخ بس الا فقط لكن قبل بدل بدلا اول مقابل اصلا فعلا ابدا
    لازم يجب لسه لسا لسة مازال ياريت ليت وفر وفرت وفرنا بلاش ببلاش مجاني مجانا مجانية
    كفى توقف وقف اوقف احذر انتبه تحذير الوهم اسوأ ضد
""")
# Matched with verb prefixes, pronouns and endings as well.
STAKES_LEMMA = _set("""
    غلط غلطة اغلاط خطأ اخطاء خاطئ خسر خسارة خسائر كلف تكلفة تكاليف فشل فاشل ضاع ضيع ضياع
    ندم حذف طرد سرق سرقة نصاب احتيال كذب كذبة خدع خدعة اسرار مخفي حقيقة اكره هدر دفع مدفوع
    استبدل مشكلة مشاكل خطر خطير تحذير مستحيل رفض رسب رسوب متأخر محظور حظر ممنوع
""")

NOT_STAKES = _set("فندم افندم")          # "ya fandim" is "sir", not regret

IMPERATIVES = _set("""
    توقف توقفي توقفوا وقف وقفي وقفوا اوقف بطل بطلي بطلوا اسرق اسرقي انسخ انسخي احذف احذفي
    جرب جربي جربوا شاهد شاهدي شوف شوفي شوفوا اقرأ اقرئي احفظ احفظي استخدم استخدمي استعمل
    اكتب اكتبي ارسل ارسلي ابعت ابدأ ابدئي ابدأوا خذ خذي خد خدي حط حطي شغل شغلي تأكد تأكدي
    اعمل اعملي سوي ركز ركزي انتبه انتبهي اسمع اسمعي تعلم تعلمي انشر انشري سجل سجلي سجلوا
    احجز احجزي غير غيري اترك اتركي احذر اسأل اسألي ادرس ادرسي
""")

YOU = _set("""
    انت انتي انتم انتو انتوا انتما انك انكم لك لكم لكي ليك الك الكم عليك عليكم عندك عندكم معك
    معكم معاك معاكم فيك فيكم منك منكم بك بكم اليك اليكم عنك عنكم اياك نفسك بدك بدكم بدكن
    ودك تبي تبغى تريد تريدين تريدون عندكن حضرتك
""")
# Words that end in kaf without it meaning "your".
NOT_YOUR = _set("""
    هناك هنالك ذلك كذلك لذلك بذلك تلك اولئك بنك شيك فيسبوك كليك اشتراك ادراك تحريك محرك
    مشترك شريك ترك اترك يترك نترك امتلك يمتلك تمتلك نمتلك يملك تملك نملك ملك مالك ضحك يضحك
    تضحك سمك شارك يشارك تشارك نشارك اشارك مبارك تبارك معارك ادرك يدرك تدرك استهلاك يستهلك
    مستهلك تفكيك تشكيك بلاستيك كلاسيك هديك هاديك وشيك يوشك توشك ديناميك تكتيك بلوك فيزبوك
    حكم تحكم يحكم يتحكم نتحكم محاكم تراكم متراكم اضحك مبروك ملاك ملوك اتراك ماسك لبيك
    باراك نيويورك سبوتنيك نوفاك بانك تيكتوك
""")
I = _set("""
    انا اني انني نحن احنا نحنا لنا معي معاي معنا عندي عندنا بدي بدنا ابغى ودي فيني مني علينا
    كنت صرت جربت خسرت دفعت تعلمت اكتشفت عملت سويت بديت بدأت نشرت حذفت كتبت اشتغلت قررت ندمت
    ربحت ضيعت صرفت بعت اشتريت سألت شفت عرفت درست سافرت فشلت نجحت وصلت قضيت سمعت قرأت غيرت
    جربنا خسرنا دفعنا عملنا بدأنا غيرنا
    لي كلفني كلفتني خلاني خلتني علمني علمتني ساعدني عجبني سألني وصلني فاجأني صدمني اقنعني
    حسابي مشروعي عميلي عملائي شغلي وقتي فلوسي طلابي صديقي صاحبي راتبي مشاريعي
""")
NOT_OUR = _set("احيانا مجانا علنا حسنا ضمنا قانونا بيانا انسانا مكانا زمانا عدنا لبنانا اثنا")
NOT_MY = _set("ياتي تاتي سياتي ستاتي ذاتي دلوقتي كويتي بلنتي يعني تعني يعاني تعاني يتمنى تتمنى يبني تبني يمني")

STOPWORDS = _set("""
    من في على الى عن مع هذا هذه هاد هادا هاي هذي هيدا ذلك تلك التي الذي اللي انا انت هو هي هم نحن
    كان كانت يكون او ثم ان انه انها اذا لو ما لا لم لن قد كل بس هل يا بعد قبل عند بين حتى كيف ليش
    شو وش ايش لان لانه واحد واحدة شي شيء الان اليوم رح راح عم يعني ايضا فقط به بها فيه فيها له لها
""")

# "hay" is also Levantine for "this", and "halla" for "now".
GREETING = (r"(?:السلام عليكم|مرحبا|اهلا|هلو|سلام|صباح الخير|مساء الخير|يا جماعه|يا شباب|"
            r"كيفكم|كيف حالكم|(?:هاي|هلا)(?=\s*(?:[،,!.]|يا |شباب|جماعه|والله|$)))")
WEAK_OPENER_RE = re.compile(
    r"^\W*(" + GREETING + r"|طيب|اوك|اوكي|جماعه|شباب|اصدقائي|متابعيني|اليوم|بصراحه|صراحه|"
    r"في الحقيقه|الحقيقه ان|اسمع|اسمعوا|يلا|خلينا|خلونا|دعونا|هل|كنت حابب|حابب|حابه|حبيت|"
    r"بدي احكي\w*|اردت|اود ان|اريد ان|في هذا|هناك|يوجد|في كثير|في كتير|كثير من|الكثير من|"
    r"العديد من|هذا هو|هذه هي|عندما|كما تعلم\w*|يعني|واحد من|واحده من|من اهم)(?!\w)")

DEALBREAKERS = [
    (re.compile(r"^\W*(?:توقف\w* عن التمرير|(?:وقف|اوقف)\w* (?:التمرير|السكرول|سكرول)|"
                r"لا (?:تمرر|تتجاوز|تسكرول)|ما (?:تمرر|تسكرول))"),
     "Opens with \"stop scrolling\". Asking for attention proves you have not earned it."),
    (re.compile(r"(?:في|ب)\s?(?:هذا|هاد|هال|هذه|ها)\s?(?:ال)?(?:فيديو|ريل|ريلز|مقطع)|"
                r"في (?:فيديو|مقطع) اليوم|"
                r"(?:اليوم|رح|راح)\s+(?:رح |راح |سوف )?(?:س|ح)?[انب]\w{0,2}"
                r"(?:حكي|حدث|فرجي|وري|علم|شرح|شارك)\w*|"
                r"(?<!\w)سا(?:خبر|شرح|علم|شارك|ريك|تحدث)\w*"),
     "Video preamble. Delete it and open on the payoff."),
    (re.compile(r"^\W*" + GREETING + r"(?!\w)"),
     "Greeting. Say the hook first, the greeting can come after it."),
]


# ------------------------------------------------------------------- signals

def is_number(tok):
    return any(b in NUMBERS or HUNDREDS_RE.match(b) for b in bare(tok))


def is_stake(tok):
    return tok not in NOT_STAKES and bool(
        bare(tok) & STAKES_EXACT or forms(tok) & STAKES_LEMMA)


def _negating_ma(toks, i):
    """"ma" is "not" and it is also "what". Only the first one is a stake."""
    if toks[i] not in ("ما", "وما", "فما") or i + 1 >= len(toks):
        return False
    if i and toks[i - 1] in ("كل", "مثل", "متل", "بعد", "بدل", "هذا", "اليك", "وقت"):
        return False
    return toks[i + 1] not in ("هو", "هي", "هذا", "هذه", "الذي", "اسم", "معني", "راي", "رايك")


def stakes(text):
    """Every word that puts something at risk, plus "a price"."""
    toks = tokens(text)
    out = [t for i, t in enumerate(toks) if is_stake(t) or _negating_ma(toks, i)]
    if any(bare(t) & CURRENCY and (re.search(r"\d", toks[i - 1]) or is_number(toks[i - 1]))
           for i, t in enumerate(toks) if i):
        out.append("a price")
    return sorted(set(out))


def concrete(text):
    """Numbers, prices and names. "18,000 dollars" is one marker, not two."""
    text = re.sub(r"https?://\S+|www\.\S+|[#@]\w+", " ", normalise(text))
    text = re.sub(f"(?<=[{LETTERS}])(?=\\d)", " ", text)
    out, names, run = [], [], []
    for tok in re.findall(f"\\$?\\d[\\d,.]*%?|[A-Za-z][A-Za-z0-9'-]*|[{LETTERS}]+|[.!?؟،؛\n]",
                          text) + ["."]:
        b = bare(tok)
        numeric = tok[0] in "$" or tok[0].isdigit() or is_number(tok)
        if numeric or b & MONEY or (run and b & UNITS):
            run.append(tok.strip(".,"))
            continue
        if run:
            out.append(" ".join(run))
            run = []
        if b & NAMES or (tok[0].isascii() and tok[0].isalpha() and len(tok) > 1):
            names.append(tok)
    return out + sorted(set(names))


def payload_at(text):
    """Index of the first word that carries something. None if there is none."""
    toks = tokens(text)
    for i, t in enumerate(toks):
        if (re.search(r"[$\d]", t) or is_number(t) or is_stake(t) or _negating_ma(toks, i)
                or bare(t) & (MONEY | NAMES) or (t[0].isascii() and len(t) > 1)):
            return i
    return None


def weak_opener(text):
    m = WEAK_OPENER_RE.match(normalise(text))
    return m.group(1) if m else None


def _person(tok):
    conj = {tok, tok[1:]} if tok[:1] in "وف" and len(tok) >= 4 else {tok}
    if conj & YOU:
        return 2
    if conj & I:
        return 1
    definite = any(c.startswith(("ال", "بال", "لل")) for c in conj)
    if definite or len(tok) < 4:
        return None
    if tok.endswith(("ك", "كم")) and not bare(tok) & NOT_YOUR:
        return 2
    if tok.endswith("نا") and len(tok) >= 5 and not bare(tok) & NOT_OUR:
        return 1
    if (tok.endswith("تي") or tok[0] in "يت" and tok.endswith("ني")) and len(tok) >= 5:
        return None if bare(tok) & NOT_MY else 1
    return None


# "la tanshur", "hal tuhibb": the verb alone could mean "she", after these
# words it is nearly always "you".
_YOU_VERB_RE = re.compile(r"(?<!\w)(?:و|ف)?(?:لا|هل|لو|اذا|لن|لازم|كيف|ليش|ليه|لماذا)"
                          r"\s+(?:ب|ح|رح |راح )?ت\w{2,}")
# After these it could still be "she", so it earns less.
_MAYBE_YOU_RE = re.compile(r"(?<!\w)(?:(?:ان|وان|لكي|كي|حتى|التي|اللي|عندما|لما)\s+ت\w{2,}|لت\w{3,})"
                           .replace("ى", "ي"))
# The verb of a later sentence: "The price changes Sunday. Book first."
_SENTENCE_START_RE = re.compile(r"[.!؟?:،\n]\s*(\w+)")


def person_count(text):
    """How many words speak as "I / we" or to "you"."""
    return (sum(1 for t in tokens(text) if _person(t))
            + len(_YOU_VERB_RE.findall(normalise(text))))


def address(text):
    """(score, detail), on the same scale as the English check."""
    toks = tokens(text)
    people = {_person(t) for t in toks}
    if 2 in people or _YOU_VERB_RE.search(normalise(text)):
        return 100.0, "speaks to the viewer"
    if toks and toks[0] in IMPERATIVES:
        return 90.0, f"imperative opener (\"{toks[0]}\")"
    later = [w for w in _SENTENCE_START_RE.findall(normalise(text)) if w in IMPERATIVES]
    if later:
        return 90.0, f"tells the viewer what to do (\"{later[0]}\")"
    if 1 in people:
        return 70.0, "first person, no viewer named"
    if _MAYBE_YOU_RE.search(normalise(text)):
        return 70.0, "probably \"you\", but the verb alone could also mean \"she\""
    return 35.0, "third person, nobody in the room"


def dealbreakers(text):
    norm = normalise(text)
    return [msg for pattern, msg in DEALBREAKERS if pattern.search(norm)]


def content_words(text):
    """{form: word as written} for everything that is not a stopword."""
    out = {}
    for t in tokens(text):
        if bare(t) & STOPWORDS:
            continue
        for f in forms(t):
            out.setdefault(f, t)
    return out


# ------------------------------------------------------------------ patterns

def pattern(regex, flags=re.MULTILINE):
    """Compile a pattern written in ordinary spelling. Match it on normalise()d text."""
    return re.compile(normalise(regex), flags)


_VARIANTS = {"ا": "[اأإآٱ]", "ي": "[يى]", "ه": "[هة]"}


def phrase(find):
    """Match a phrase in raw text whatever its hamza, tashkeel or attached wa-.

    A comma between the words is allowed. Group 1 is the attached conjunction,
    so a replacement can keep it.
    """
    body = "".join(r"(?:\s+|\s*،\s*)" if c == " " else _VARIANTS.get(c, re.escape(c)) + f"[{MARKS}]*"
                   for c in normalise(find))
    return re.compile(f"(?<![\\w{MARKS}])([وف]?[{MARKS}]*){body}(?![\\w{MARKS}])")


def comma_at(text, pos):
    """The comma that belongs at this point: the script on its left decides."""
    for c in reversed(text[:pos]):
        if _LETTER_RE.match(c):
            return "، "
        if c.isalpha():
            return ", "
    return "، " if _LETTER_RE.search(text[pos:pos + 20]) else ", "
