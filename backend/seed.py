"""Ishlatish:  python seed.py ../umu_mektebi_platforma.html"""
import re, sys
from psycopg.types.json import Jsonb
from database import get_conn

html = open(sys.argv[1], encoding="utf-8").read()
block = re.search(r"const SECTIONS=\[(.*?)\];\s*const WORDS", html, re.S).group(1)
sections = [(m.group(1), re.findall(r'\["(.*?)","(.*?)","(.*?)"\]', m.group(2)))
            for m in re.finditer(r'\{label:"(.*?)",rows:\[(.*?)\]\}', block, re.S)]

COURSES = [  # (sarlavha, tavsif, badge, daraja, davomiyligi)
 ("Ingliz tili (General English)", "Noldan boshlab ravon so'zlashish, grammatika, Listening va lug'at boyligini oshirish dasturi.", "Xorijiy tillar", "Beginner – Advanced", "6–9 oy"),
 ("IELTS & CEFR Intensive", "IELTS (7.0–8.5) va CEFR (B2/C1) sertifikatlari uchun intensiv tayyorgarlik.", "Imtihonlar", "B2 / C1 • IELTS 7.5+", "3–6 oy"),
 ("Rus tili (Amaliy muloqot)", "Rus tilida erkin fikrlash, to'g'ri talaffuz va grammatika.", "Xorijiy tillar", "So'zlashuv & Grammatika", "4–6 oy"),
 ("Matematika va Mantiq", "Prezident maktablari va OTM kirish imtihonlariga chuqurlashtirilgan tayyorlov.", "Abituriyentlar", "Prezident maktablari & OTM", "6–9 oy"),
 ("Koreys va Nemis tillari", "TOPIK va Goethe imtihonlariga tayyorlov kurslari.", "Imtihonlar", "TOPIK / Goethe", "6–8 oy"),
 ("Kids English (Bolalar uchun)", "Interaktiv o'yinlar va vizual materiallar orqali ingliz tili.", "Xorijiy tillar", "7–13 yosh", "6 oy"),
]
BRANCHES = [  # (tag, nomi, manzil, telefon, asosiy?)
 ("Asosiy filial", "Qumbiz ovul bosh binosi", "Nukus sh., Qumbiz ovul MFY, Pirjan Seytov ko'chasi, 75A", "+998 (91) 307-49-64", True),
 ("22-kichik tuman", "22-kichik tuman filiali", "Nukus sh., 22-kichik tuman, I. Yusupov nomidagi maktab yonida", "+998 (90) 706-33-66", False),
 ("23-kichik tuman", '23-kichik tuman "Progress" filiali', 'Nukus sh., 23-kichik tuman, "Progress" o\'quv binosi', "+998 (90) 702-33-66", False),
 ("26-kichik tuman", "26-kichik tuman filiali", "Nukus sh., 26-kichik tuman hududi", "+998 (90) 708-33-66", False),
 ("Talabalar hududi", "QMU Litsey filiali", "Nukus sh., Qoraqalpoq davlat universiteti akademik litseyi yonida", "+998 (90) 705-33-66", False),
 ("2-filial (Markaz)", "Bilimlilar shoh ko'chasi filiali", "Nukus sh., Bilimlilar shoh ko'chasi, 6-uy (2-filial)", "+998 (91) 307-49-64", False),
 ("Tuman filiali", "Qanliko'l tumani filiali", "Qoraqalpog'iston Resp., Qanliko'l tumani markazi", "+998 (91) 307-49-64", False),
]
GRAMMAR = [  # qolgan 3 mavzuni HTML dagi GRAMMAR_TOPICS dan shu formatda qo'shing yoki admin paneldan kiriting
 {"title": {"uz": "Present Simple vs Present Continuous"}, "level": "Beginner (A1)",
  "formula": "Simple: S + V1(s/es)  |  Continuous: S + am/is/are + V-ing",
  "explanation": {"uz": "Present Simple doimiy takrorlanadigan harakatlar va odatlar uchun, Present Continuous esa ayni hozir sodir bo'layotgan harakatlar uchun ishlatiladi."},
  "examples": ["I study at UMU Mektebi every Monday.", "She is memorizing new English words right now."],
  "quiz": [{"q": "Listen! Someone ___ at the door.", "opts": ["knocks", "is knocking", "knocked", "knock"], "ans": 1},
           {"q": "My brother usually ___ to Nukus by bus.", "opts": ["go", "is going", "goes", "going"], "ans": 2}]},
 {"title": {"uz": "Passive Voice (Majhul nisbat)"}, "level": "Intermediate (B1)",
  "formula": "Object + to be (am/is/are/was/were) + V3",
  "explanation": {"uz": "Harakatni kim bajarganidan ko'ra, harakatning o'zi yoki obyekti muhimroq bo'lganda ishlatiladi."},
  "examples": ["English is spoken all over the world.", "This platform was created for UMU Mektebi students."],
  "quiz": [{"q": "Many new schools ___ built in Karakalpakstan last year.", "opts": ["was", "were", "are", "is"], "ans": 1},
           {"q": "The homework must ___ done before the lesson.", "opts": ["be", "is", "was", "been"], "ans": 0}]},
]

with get_conn() as conn:
    if conn.execute("SELECT count(*) AS c FROM vocab_categories").fetchone()["c"]:
        sys.exit("Baza allaqachon to'ldirilgan")
    for i, (label, rows) in enumerate(sections):
        cid = conn.execute("INSERT INTO vocab_categories (name, sort_order) VALUES (%s,%s) RETURNING id",
                           (Jsonb({"uz": label}), i)).fetchone()["id"]
        for j, (en, ru, uz) in enumerate(rows):
            conn.execute("INSERT INTO vocab_words (category_id,en,uz,ru,sort_order) VALUES (%s,%s,%s,%s,%s)",
                         (cid, en, uz, ru, j))
    for i, (t, d, b, lv, du) in enumerate(COURSES):
        conn.execute("INSERT INTO courses (title,description,badge,level,duration,sort_order) VALUES (%s,%s,%s,%s,%s,%s)",
                     (Jsonb({"uz": t}), Jsonb({"uz": d}), b, lv, du, i))
    for i, (tag, name, addr, ph, prim) in enumerate(BRANCHES):
        conn.execute("INSERT INTO branches (tag,name,address,phone,is_primary,sort_order) VALUES (%s,%s,%s,%s,%s,%s)",
                     (tag, name, addr, ph, prim, i))
    for i, g in enumerate(GRAMMAR):
        conn.execute("""INSERT INTO grammar_topics (title,level,formula,explanation,examples,quiz,sort_order)
                        VALUES (%s,%s,%s,%s,%s,%s,%s)""",
                     (Jsonb(g["title"]), g["level"], g["formula"], Jsonb(g["explanation"]),
                      Jsonb(g["examples"]), Jsonb(g["quiz"]), i))
print(f"Yuklandi: {sum(len(r) for _, r in sections)} ta so'z")
