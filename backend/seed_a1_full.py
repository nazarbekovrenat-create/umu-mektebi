"""
Ishlatish (backend papkasida):
  python seed_a1_full.py "NA Wordlist A1 RUSS KK (UPDATED 17.10.2023) (2).pdf" --check   # faqat tekshiruv, bazaga YOZMAYDI
  python seed_a1_full.py "NA Wordlist A1 RUSS KK (UPDATED 17.10.2023) (2).pdf"           # bazaga yuklash
  --keep-old  : eski 255 so'zdan dublikatlarni O'CHIRMASLIK
Qayta ishga tushirsangiz: A1 so'zlari (source='a1_wordlist') toza yangilanadi (adminda qo'lda tahrirlanganlari ham qayta yoziladi).
"""
import re, sys
import pdfplumber
from a1_uz import UZ

SOURCE = "a1_wordlist"
FIRST_PAGE, LAST_PAGE = 2, 22            # 1-bet (muqova) olinmaydi; 23-24-betlar ham olinmaydi
CYR = re.compile(r"[А-Яа-яЁё]")
ROW = re.compile(r"^(\d{1,4})\s+(.+)$")
PUNCT = re.compile(r"^[…\.\?\!\-–—]+$")
EXCLUDE = {383}                          # 382-qatorning bo'laksi (so'z emas)

# PDF dagi qatorlarni avtomatik bo'lib bo'lmaydigan joylari uchun qo'lda tuzatishlar: raqam -> (en, ru, qq)
OVERRIDES = {
    246: ("I like…", "Мне нравится", "men jaqtiraman"),
    258: ("ID card", "ID карта", "ID karta"),
    327: ("a.m. (00:00–12:00)", "время 0/12", "waqit"),
    336: ("p.m. (12:00–00:00)", "время 12/24", "waqit"),
    1089: ("Oh, no! That’s terrible!", "O, нет!!! это ужасно!!!", "O, yaq, qanday qorqinishli!!!!"),
    1230: ("Cruise", "круиз", "ten'iz sayaxati"),
    1339: ("Whale / shark", "кит / акула", "kit / awlawshi akula"),
}

# (kod, modul, birinchi raqam, oxirgi raqam) — PDF dagi bo'limlar (Classroom language, Module 1–10, a–d)
SECTIONS = [("cl", 0, 1, 17),
 ("1a", 1, 18, 57), ("1b", 1, 58, 95), ("1c", 1, 96, 126), ("1d", 1, 127, 155),
 ("2a", 2, 156, 212), ("2b", 2, 213, 249), ("2c", 2, 250, 278), ("2d", 2, 279, 298),
 ("3a", 3, 299, 351), ("3b", 3, 352, 385), ("3c", 3, 386, 420), ("3d", 3, 421, 443),
 ("4a", 4, 444, 493), ("4b", 4, 494, 527), ("4c", 4, 528, 548), ("4d", 4, 549, 566),
 ("5a", 5, 567, 600), ("5b", 5, 601, 631), ("5c", 5, 632, 668), ("5d", 5, 669, 701),
 ("6a", 6, 702, 749), ("6b", 6, 750, 790), ("6c", 6, 791, 825), ("6d", 6, 826, 847),
 ("7a", 7, 848, 876), ("7b", 7, 877, 913), ("7c", 7, 914, 945), ("7d", 7, 946, 976),
 ("8a", 8, 977, 997), ("8b", 8, 998, 1026), ("8c", 8, 1027, 1053), ("8d", 8, 1054, 1093),
 ("9a", 9, 1094, 1133), ("9b", 9, 1134, 1158), ("9c", 9, 1159, 1202), ("9d", 9, 1203, 1224),
 ("10a", 10, 1225, 1259), ("10b", 10, 1260, 1287), ("10c", 10, 1288, 1320), ("10d", 10, 1321, 1340)]
MOD = {"uz": "Modul", "qq": "Modul", "ru": "Модуль", "en": "Module"}
CL = {"uz": "Sinfdagi iboralar", "qq": "Klasstaǵı ibaralar", "ru": "Фразы на уроке", "en": "Classroom language"}

def section_name(code, module):
    if module == 0:
        return {l: f"A1 · {CL[l]}" for l in CL}
    return {l: f"A1 · {MOD[l]} {module} · {code}" for l in MOD}

def section_of(no):
    for code, module, a, b in SECTIONS:
        if a <= no <= b:
            return code
    return None

def split_row(rest):
    """'English Russian Karakalpak' qatorini bo'ladi: ruscha qism — birinchi va oxirgi kirill so'z oralig'i."""
    tok = rest.split()
    cy = [i for i, t in enumerate(tok) if CYR.search(t)]
    if not cy:
        return None                                   # sarlavha qatori
    a, b = cy[0], cy[-1]
    en, ru, qq = tok[:a], tok[a:b + 1], tok[b + 1:]
    while qq and PUNCT.match(qq[0]):                  # "…" kabi belgilar ruscha qismga tegishli
        ru.append(qq.pop(0))
    j = lambda x: " ".join(x).strip()
    return j(en).rstrip(" -–"), j(ru), j(qq)

def read_rows(path):
    rows = {}
    with pdfplumber.open(path) as pdf:
        for p in range(FIRST_PAGE - 1, min(LAST_PAGE, len(pdf.pages))):
            for line in (pdf.pages[p].extract_text() or "").splitlines():
                m = ROW.match(line.strip())
                if m:
                    rows[int(m.group(1))] = m.group(2).strip()
    return rows

def build(path):
    rows = read_rows(path)
    words, headings, warn = [], [], []
    for no in sorted(rows):
        if no in EXCLUDE:
            continue
        parts = OVERRIDES.get(no) or split_row(rows[no])
        if parts is None:
            headings.append(no); continue
        en, ru, qq = parts
        if not en or en.lower() == "cover":
            headings.append(no); continue
        uz = UZ.get(no)
        if not uz:
            warn.append(f"#{no}: o'zbekcha tarjima yo'q -> {en!r}"); continue
        if CYR.search(en) or not ru:
            warn.append(f"#{no}: shubhali qator -> en={en!r} ru={ru!r} qq={qq!r}")
        code = section_of(no)
        if not code:
            warn.append(f"#{no}: bo'lim topilmadi"); continue
        words.append({"no": no, "code": code, "en": en, "ru": ru, "qq": qq or None, "uz": uz})
    return rows, words, headings, warn

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    check, keep_old = "--check" in sys.argv, "--keep-old" in sys.argv
    rows, words, headings, warn = build(args[0])
    print(f"PDF'dan o'qilgan raqamli qatorlar: {len(rows)} | so'z/ibora: {len(words)} | sarlavha/bo'sh: {len(headings)}")
    for code, module, a, b in SECTIONS:
        print(f"  {code:>3}: {sum(1 for w in words if w['code'] == code)}", end="")
    print()
    for w in warn:
        print("  !", w)
    if len(rows) < 1100:
        sys.exit("XATO: PDF'dan juda kam qator o'qildi. PDF to'g'ri fayl ekanini tekshiring.")
    if check:
        print("Tekshiruv tugadi (bazaga yozilmadi)."); return

    from psycopg.types.json import Jsonb
    from database import get_conn
    with get_conn() as conn:
        sec_id = {}
        for i, (code, module, a, b) in enumerate(SECTIONS):
            sec_id[code] = conn.execute(
                """INSERT INTO vocab_categories (name, sort_order, source, code, module) VALUES (%s,%s,%s,%s,%s)
                   ON CONFLICT (source, code) DO UPDATE SET name=EXCLUDED.name, sort_order=EXCLUDED.sort_order, module=EXCLUDED.module
                   RETURNING id""", (Jsonb(section_name(code, module)), 100 + i, SOURCE, code, module)).fetchone()["id"]
        for w in words:
            conn.execute(
                """INSERT INTO vocab_words (category_id, en, uz, ru, qq, sort_order, source, src_no)
                   VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
                   ON CONFLICT (source, src_no) DO UPDATE SET category_id=EXCLUDED.category_id, en=EXCLUDED.en,
                        uz=EXCLUDED.uz, ru=EXCLUDED.ru, qq=EXCLUDED.qq, sort_order=EXCLUDED.sort_order""",
                (sec_id[w["code"]], w["en"], w["uz"], w["ru"], w["qq"], w["no"], SOURCE, w["no"]))
        # Bu safar PDF'da topilmagan eski A1 yozuvlarini tozalaymiz
        conn.execute("DELETE FROM vocab_words WHERE source = %s AND NOT (src_no = ANY(%s))", (SOURCE, [w["no"] for w in words]))
        removed = 0
        if not keep_old:   # eski 255 so'zdan A1 bilan bir xil inglizcha so'zlarni o'chiramiz
            cur = conn.execute(
                """DELETE FROM vocab_words o USING vocab_words n
                   WHERE o.source IS NULL AND n.source = %s AND lower(btrim(o.en)) = lower(btrim(n.en))
                   RETURNING o.category_id""", (SOURCE,))
            cats = list({r["category_id"] for r in cur.fetchall()})
            removed = cur.rowcount
            conn.execute("""DELETE FROM vocab_categories c WHERE c.id = ANY(%s)
                            AND NOT EXISTS (SELECT 1 FROM vocab_words w WHERE w.category_id = c.id)""", (cats,))
            conn.execute("DELETE FROM user_progress WHERE kind='word' AND ref_id NOT IN (SELECT id FROM vocab_words)")
    print(f"Yuklandi: {len(words)} so'z/ibora. Eski dublikatlar o'chirildi: {removed}.")

if __name__ == "__main__":
    main()
