"""python seed_i18n.py — kurslar, filiallar va grammatika mavzularini 4 tilda QAYTA yuklaydi."""
from psycopg.types.json import Jsonb as J
from database import get_conn

L = ("uz", "qq", "ru", "en")
m = lambda *v: J(dict(zip(L, v)))
same = lambda x: m(x, x, x, x)

COURSES = [
    (
        m("Ingliz tili (General English)", "Inglis tili (General English)", "Английский язык (General English)", "General English"),
        m(
            "Noldan boshlab ravon so'zlashish, grammatika, tinglab tushunish va lug'at boyligini oshirish dasturi.",
            "Nólden baslap erkin sóylesiw, grammatika, tińlap túsiniw hám sózlik baylıǵın asırıw baǵdarlaması.",
            "Программа с нуля: свободная речь, грамматика, аудирование и расширение словарного запаса.",
            "A program from zero: fluent speaking, grammar, listening and vocabulary growth.",
        ),
        m("Xorijiy tillar", "Shet tiller", "Иностранные языки", "Foreign languages"),
        same("Beginner – Advanced"),
        m("6–9 oy", "6–9 ay", "6–9 мес.", "6–9 months"),
    ),
    (
        m("IELTS & CEFR Intensive", "IELTS & CEFR Intensive", "IELTS и CEFR интенсив", "IELTS & CEFR Intensive"),
        m(
            "IELTS (7.0–8.5) va CEFR (B2/C1) sertifikatlari uchun maxsus intensiv tayyorgarlik.",
            "IELTS (7.0–8.5) hám CEFR (B2/C1) sertifikatları ushın arnawlı intensiv tayarlıq.",
            "Интенсивная подготовка к сертификатам IELTS (7.0–8.5) и CEFR (B2/C1).",
            "Intensive preparation for IELTS (7.0–8.5) and CEFR (B2/C1) certificates.",
        ),
        m("Imtihonlar", "Imtihanlar", "Экзамены", "Exams"),
        same("B2 / C1 • IELTS 7.5+"),
        m("3–6 oy", "3–6 ay", "3–6 мес.", "3–6 months"),
    ),
    (
        m("Rus tili (Amaliy muloqot)", "Rus tili (Ámeliy sáwbet)", "Русский язык (практическое общение)", "Russian (Practical Communication)"),
        m(
            "Rus tilida erkin fikrlash, to'g'ri talaffuz va grammatik qoidalarni oson o'zlashtirish.",
            "Rus tilinde erkin pikirlew, durıs aytılıw hám grammatikalıq qaǵıydalardı ańsat ózlestiriw.",
            "Свободное мышление на русском, правильное произношение и лёгкое освоение грамматики.",
            "Think freely in Russian, speak with correct pronunciation and learn grammar easily.",
        ),
        m("Xorijiy tillar", "Shet tiller", "Иностранные языки", "Foreign languages"),
        m("So'zlashuv & Grammatika", "Sóylew & Grammatika", "Разговор и грамматика", "Speaking & Grammar"),
        m("4–6 oy", "4–6 ay", "4–6 мес.", "4–6 months"),
    ),
    (
        m("Matematika va Mantiq", "Matematika hám Logika", "Математика и логика", "Mathematics & Logic"),
        m(
            "Prezident maktablari va OTM kirish imtihonlariga chuqurlashtirilgan tayyorlov hamda mantiqiy fikrlash darslari.",
            "Prezident mektepleri hám OTM kiriw imtihanlarına tereńlestirilgen tayarlıq hám logikalıq pikirlew sabaqları.",
            "Углублённая подготовка к президентским школам и вузам, уроки логического мышления.",
            "In-depth preparation for presidential schools and university entrance exams, plus logical thinking.",
        ),
        m("Abituriyentlar", "Abiturientler", "Абитуриентам", "Applicants"),
        m("Prezident maktablari & OTM", "Prezident mektepleri & OTM", "Президентские школы и вузы", "Presidential schools & universities"),
        m("6–9 oy", "6–9 ay", "6–9 мес.", "6–9 months"),
    ),
    (
        m("Koreys va Nemis tillari", "Koreys hám nemis tilleri", "Корейский и немецкий языки", "Korean & German"),
        m(
            "Janubiy Koreya va Germaniyada o'qish va ishlash istagida bo'lganlar uchun maxsus tayyorlov kurslari.",
            "Qubla Koreya hám Germaniyada oqıw hám islew niyetindegiler ushın arnawlı tayarlıq kursları.",
            "Подготовительные курсы для тех, кто хочет учиться и работать в Южной Корее и Германии.",
            "Preparation courses for those who want to study and work in South Korea and Germany.",
        ),
        m("Imtihonlar", "Imtihanlar", "Экзамены", "Exams"),
        same("TOPIK / Goethe"),
        m("6–8 oy", "6–8 ay", "6–8 мес.", "6–8 months"),
    ),
    (
        m("Kids English (Bolalar uchun)", "Kids English (Balalar ushın)", "Kids English (для детей)", "Kids English"),
        m(
            "Maktab o'quvchilari uchun interaktiv o'yinlar va vizual materiallar orqali ingliz tilini tabiiy o'rgatish.",
            "Mektep oqıwshıları ushın interaktiv oyınlar hám vizual materiallar arqalı inglis tilin tábiyiy úyretiw.",
            "Естественное обучение английскому школьников через интерактивные игры и наглядные материалы.",
            "Natural English learning for schoolchildren through interactive games and visual materials.",
        ),
        m("Xorijiy tillar", "Shet tiller", "Иностранные языки", "Foreign languages"),
        m("7–13 yosh", "7–13 jas", "7–13 лет", "Ages 7–13"),
        m("6 oy", "6 ay", "6 мес.", "6 months"),
    ),
]

BRANCHES = [
    (m("Asosiy filial", "Tiykarǵı filial", "Главный филиал", "Main branch"), "Qumbiz ovul bosh binosi", "Nukus sh., Qumbiz ovul MFY, Pirjan Seytov ko'chasi, 75A", "+998 (91) 307-49-64", True),
    (m("22-kichik tuman", "22-kishi rayon", "22-й микрорайон", "Micro-district 22"), "22-kichik tuman filiali", "Nukus sh., 22-kichik tuman, I. Yusupov nomidagi maktab yonida", "+998 (90) 706-33-66", False),
    (m("23-kichik tuman", "23-kishi rayon", "23-й микрорайон", "Micro-district 23"), "23-kichik tuman \"Progress\" filiali", "Nukus sh., 23-kichik tuman, \"Progress\" o'quv binosi", "+998 (90) 702-33-66", False),
    (m("26-kichik tuman", "26-kishi rayon", "26-й микрорайон", "Micro-district 26"), "26-kichik tuman filiali", "Nukus sh., 26-kichik tuman hududi", "+998 (90) 708-33-66", False),
    (m("Talabalar hududi", "Studentler rayonı", "Студенческий район", "Student area"), "QMU Litsey filiali", "Nukus sh., Qoraqalpoq davlat universiteti akademik litseyi yonida", "+998 (90) 705-33-66", False),
    (m("2-filial (Markaz)", "2-filial (Orayı)", "2-й филиал (центр)", "2nd branch (Center)"), "Bilimlilar shoh ko'chasi filiali", "Nukus sh., Bilimlilar shoh ko'chasi, 6-uy (2-filial)", "+998 (91) 307-49-64", False),
    (m("Tuman filiali", "Rayon filialı", "Районный филиал", "District branch"), "Qanliko'l tumani filiali", "Qoraqalpog'iston Resp., Qanliko'l tumani markazi", "+998 (91) 307-49-64", False),
]

GRAMMAR = [
    (
        same("Present Simple vs Present Continuous"),
        "Beginner (A1)",
        "Simple: S + V1(s/es)  |  Continuous: S + am/is/are + V-ing",
        m(
            "Present Simple doimiy takrorlanadigan harakatlar va odatlar uchun (every day, usually), Present Continuous esa ayni hozir sodir bo'layotgan harakatlar uchun (now, at the moment) ishlatiladi.",
            "Present Simple turaqlı tákirarlanatuǵın háreketler hám ádetler ushın (every day, usually), Present Continuous bolsa házir bolıp atırǵan háreketler ushın (now, at the moment) qollanıladı.",
            "Present Simple используется для регулярных действий и привычек (every day, usually), а Present Continuous — для действий, происходящих прямо сейчас (now, at the moment).",
            "Use Present Simple for habits and routines (every day, usually), and Present Continuous for actions happening right now (now, at the moment).",
        ),
        J([
            {"en": "She studies English every day.", "uz": "U har kuni ingliz tilini o'rganadi."},
            {"en": "Look! She is studying English right now.", "uz": "Qarang! U ayni damda ingliz tilini o'rganyapti."},
        ]),
        J([
            {"q": "Listen! Someone ___ at the door.", "opts": ["knocks", "is knocking", "knocked"], "ans": 1},
            {"q": "My brother usually ___ to work by bus.", "opts": ["goes", "is going", "go"], "ans": 0},
        ]),
    ),
    (
        same("To Be: am / is / are"),
        "Beginner (A1)",
        "I am  |  He / She / It is  |  You / We / They are",
        m(
            "Ingliz tilida ot-kesimli gaplarda (kasb, yosh, holat, joylashuvni aytishda) 'to be' fe'li shaxs va songa qarab am, is yoki are shakliga o'zgaradi.",
            "Inglis tilinde atawısh bayanlawıshlı gáplerde (kásip, jas, jaǵday, jaylasıwdı aytqanda) 'to be' feyili shaxs hám sanǵa qarap am, is yamasa are túrine ózgeredi.",
            "В английском языке глагол 'to be' (быть) изменяется по лицам: I am, he/she/it is, you/we/they are — используется для описания профессии, возраста, состояния и места.",
            "The verb 'to be' changes to am, is, or are depending on the subject to describe identity, age, state, or location.",
        ),
        J([
            {"en": "I am a student from Nukus.", "uz": "Men Nukuslik talabaman."},
            {"en": "They are ready for the lesson.", "uz": "Ular darsga tayyor."},
        ]),
        J([
            {"q": "Where ___ your parents from?", "opts": ["is", "am", "are"], "ans": 2},
            {"q": "My sister ___ 19 years old.", "opts": ["are", "is", "am"], "ans": 1},
        ]),
    ),
    (
        same("Past Simple (O'tgan oddiy zamon)"),
        "Elementary (A2)",
        "S + V2 (V-ed)  |  Did + S + V1?",
        m(
            "O'tgan zamonda aniq bir vaqtda tugallangan ish-harakatlar (yesterday, last week, in 2023) uchun ishlatiladi. To'g'ri fe'llarga -ed qo'shiladi, noto'g'ri fe'llar 2-ustundan olinadi.",
            "Ótken máhálde anıq bir waqıtta tamamlanǵan is-háreketler (yesterday, last week, in 2023) ushın qollanıladı. Durıs feyillerge -ed qosıladı, nadurıs feyiller 2-baǵanadan alınadı.",
            "Используется для завершённых действий в прошлом (yesterday, last week, in 2023). К правильным глаголам добавляется -ed, неправильные берутся из 2-й формы.",
            "Used for completed actions at a specific time in the past (yesterday, last week, in 2023). Regular verbs take -ed; irregular verbs use the 2nd form.",
        ),
        J([
            {"en": "We visited the museum yesterday.", "uz": "Biz kecha muzeyga bordik."},
            {"en": "Did you buy a ticket?", "uz": "Chipta sotib oldingizmi?"},
        ]),
        J([
            {"q": "They ___ to Tashkent last month.", "opts": ["go", "went", "gone"], "ans": 1},
            {"q": "___ she finish her homework yesterday?", "opts": ["Did", "Does", "Was"], "ans": 0},
        ]),
    ),
    (
        same("Countable & Uncountable Nouns (Much / Many)"),
        "Elementary (A2)",
        "How many + plural (books)  |  How much + uncountable (water, money)",
        m(
            "Sanaladigan ko'plikdagi otlar bilan 'many' (nechta), sanalmaydigan otlar (suv, vaqt, pul, shakar) bilan esa 'much' (qancha) ishlatiladi.",
            "Sanalatuǵın kópliktegi atlıqlar menen 'many' (neshe), sanalmaytuǵın atlıqlar (suw, waqıt, pul, qumsheker) menen bolsa 'much' (qansha) qollanıladı.",
            "С исчисляемыми существительными во множественном числе используется 'many', а с неисчисляемыми (вода, время, деньги, сахар) — 'much'.",
            "Use 'many' with plural countable nouns and 'much' with uncountable nouns like water, time, money, or sugar.",
        ),
        J([
            {"en": "How many apples do you need?", "uz": "Sizga nechta olma kerak?"},
            {"en": "We don't have much time.", "uz": "Bizda ko'p vaqt yo'q."},
        ]),
        J([
            {"q": "How ___ sugar do you take in your tea?", "opts": ["many", "much", "few"], "ans": 1},
            {"q": "There are ___ students in our class.", "opts": ["much", "a little", "many"], "ans": 2},
        ]),
    ),
]


def main():
    with get_conn() as conn:
        conn.execute("DELETE FROM courses")
        for i, (title, desc, badge, level, dur) in enumerate(COURSES):
            conn.execute(
                """INSERT INTO courses (title, description, badge, level, duration, sort_order, is_active)
                   VALUES (%s, %s, %s, %s, %s, %s, TRUE)""",
                (title, desc, badge, level, dur, i + 1),
            )

        conn.execute("DELETE FROM branches")
        for i, (tag, name, addr, phone, primary) in enumerate(BRANCHES):
            conn.execute(
                """INSERT INTO branches (tag, name, address, phone, is_primary, sort_order, is_active)
                   VALUES (%s, %s, %s, %s, %s, %s, TRUE)""",
                (tag, name, addr, phone, primary, i + 1),
            )

        conn.execute("DELETE FROM grammar_topics")
        for i, (title, level, formula, expl, ex, qz) in enumerate(GRAMMAR):
            conn.execute(
                """INSERT INTO grammar_topics (title, level, formula, explanation, examples, quiz, sort_order, is_active)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, TRUE)""",
                (title, level, formula, expl, ex, qz, i + 1),
            )
    print(f"Yuklandi: {len(COURSES)} kurs, {len(BRANCHES)} filial, {len(GRAMMAR)} grammatika mavzusi (4 tilda).")


if __name__ == "__main__":
    main()
