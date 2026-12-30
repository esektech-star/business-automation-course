# -*- coding: utf-8 -*-
"""Builds the final-project documents (HTML + PDF). Run: python3 build.py"""
import pathlib, subprocess

OUT = pathlib.Path(__file__).resolve().parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CSS = """
@page { size: A4 %(orient)s; margin: 11mm }
* { box-sizing: border-box; margin: 0; padding: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact }
body { font-family: Heebo, "Arial Hebrew", Arial, sans-serif; color: #17263b; font-size: %(size)s; line-height: 1.45 }
h1 { font-size: 19pt; line-height: 1.2 } h2 { font-size: 13pt; margin: 0 0 2mm } h3 { font-size: 10.5pt; margin: 3mm 0 1mm }
.sub { color: #5b6a80; margin: 1mm 0 4mm }
.page { break-after: page } .page:last-child { break-after: auto }
table { width: 100%%; border-collapse: collapse } th, td { border: 1px solid #d5dde8; padding: 1.6mm 2mm; text-align: right; vertical-align: top }
th { background: #17263b; color: #fff; font-weight: 600 } tr { break-inside: avoid }
td.k { width: 30mm; font-weight: 700; background: #f2f5f9 }
ul { padding-right: 4.5mm } li { margin: .4mm 0 }
.flow { display: flex; align-items: stretch; gap: 1.2mm; margin: 2mm 0 }
.node { flex: 1; border: 1.4px solid #2b4a6f; border-radius: 2.5mm; padding: 2mm; background: #fff; text-align: center; min-width: 0 }
.node b { display: block; font-size: 1.04em } .node small { display: block; color: #5b6a80; margin-top: .6mm; line-height: 1.3 }
.node.ai { background: #efeafc; border-color: #6a4fb3 } .node.human { background: #fff3df; border-color: #b9791a }
.node.data { background: #e6f4ee; border-color: #1d7a55 } .node.pain { background: #fdecec; border-color: #b3403a }
.arrow { align-self: center; flex: 0 0 auto; text-align: center; color: #2b4a6f; font-size: 13pt; max-width: 27mm }
.arrow span { display: block; font-size: 7pt; color: #17263b; background: #fff7c9; border: 1px solid #d8c45a; border-radius: 1.5mm; padding: .5mm 1mm; line-height: 1.25 }
.eh { display: inline-block; margin-top: 1mm; font-size: 7pt; border-radius: 1.5mm; padding: 0 1.2mm; background: #e6f4ee; color: #12583d; border: 1px solid #9fd0bb }
.eh.no { background: #fdecec; color: #8d2b26; border-color: #e3aaa6 }
.route { border: 1px dashed #8a99ad; border-radius: 2.5mm; padding: 1.5mm 2mm; margin: 1.5mm 0; break-inside: avoid }
.route > p { font-weight: 700 } .route > p em { font-style: normal; font-weight: 400; background: #fff7c9; padding: 0 1mm }
.note { border: 1px solid #b9791a; background: #fff8ec; border-radius: 2mm; padding: 2mm 3mm; margin-top: 3mm; break-inside: avoid }
bdi { unicode-bidi: isolate }
"""

def doc(name, title, body, orient="portrait", size="9.5pt"):
    html = ('<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8"><title>%s</title>'
            '<style>%s</style></head><body>%s</body></html>') % (title, CSS % {"orient": orient, "size": size}, body)
    src = OUT / (name + ".html")
    src.write_text(html, encoding="utf-8")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--print-to-pdf=%s" % (OUT / (name + ".pdf")), src.as_uri()],
                   check=True, capture_output=True)

def head(t, s):
    return '<h1>%s</h1><p class="sub">%s</p>' % (t, s)

def node(title, small="", kind="", eh=None):
    tag = "" if eh is None else '<span class="eh">שגיאה: Resume (ממשיך)</span>' if eh == "resume" else ('<span class="eh">שגיאה: Ignore</span>' if eh else '<span class="eh no">ללא מטפל שגיאות</span>')
    return '<div class="node %s"><b>%s</b><small>%s</small>%s</div>' % (kind, title, small, tag)

def arrow(label=""):
    return '<div class="arrow">%s&#8592;</div>' % ('<span>%s</span>' % label if label else "")

def flow(*items):
    """items: node html strings; a 1-tuple (label,) sets the filter label of the next arrow."""
    out, label = [], ""
    for it in items:
        if isinstance(it, tuple):
            label = it[0]; continue
        if out:
            out.append(arrow(label)); label = ""
        out.append(it)
    return '<div class="flow">%s</div>' % "".join(out)

def table(headers, rows, first_key=False):
    h = "" if not headers else "<tr>%s</tr>" % "".join("<th>%s</th>" % c for c in headers)
    b = "".join("<tr>%s</tr>" % "".join('<td class="%s">%s</td>' % ("k" if first_key and i == 0 else "", c) for i, c in enumerate(r)) for r in rows)
    return "<table>%s%s</table>" % (h, b)

def ul(*xs):
    return "<ul>%s</ul>" % "".join("<li>%s</li>" % x for x in xs)

# ---------- 1. Architecture ----------
asis = head("ארכיטקטורת המערכת · AS-IS (המצב המקורי)", "Atlas, הפצת מוצרי ניקיון KOALA לעסקים. כל שלב ידני, והמידע מפוזר בין שיחות ואנשים.")
asis += "<h2>הזמנה</h2>" + flow(
    node("לקוח עסקי", "חנות, רשת, מפיץ"),
    ("הודעה או שיחה",), node("איש מכירות", "מקבל בוואטסאפ ובטלפון", "human"),
    node("הקלדה מחדש", "מוצר, ריח, כמות", "pain"),
    node("בדיקת מחיר ומלאי", "ידנית מול המחסן", "pain"),
    node("אישור מנהל", "בעל פה, בלי תיעוד", "pain"),
    node("מחסן ומשלוח", "צילומי מסך והודעות", "pain"),
    node("גבייה", "מעקב בזיכרון של הסוכן", "pain"))
asis += "<h2>מתעניין חדש</h2>" + flow(
    node("פנייה", "טלפון או הודעה"), node("איש מכירות", "עונה כשהוא פנוי", "human"),
    node("רישום הפרטים", "אין מקום אחד ואין מעקב", "pain"))
asis += '<div class="note"><b>נקודות הכשל:</b> אותו נתון מוקלד כמה פעמים; אין מענה מחוץ לשעות העבודה; אין תיעוד להחלטות; פניות נופלות בין הכיסאות.</div>'

tobe = head("ארכיטקטורת המערכת · TO-BE (אחרי השינויים)", "צהוב: אדם מחליט. סגול: בינה מלאכותית. ירוק: נתונים. לבן: ערוץ או אוטומציה.")
tobe += "<h2>ערוץ 1 · בוט הטלגרם</h2>" + flow(
    node("לקוח או מתעניין", "טלגרם"), node("Make", "תרחיש הבוט"),
    node("Claude", "מסווג ועונה", "ai"), node("Atlas · order-intake", "בקשת HTTP עם מפתח"),
    node("AI חילוץ הזמנה", "לקוח, מוצר, כמות", "ai"), node("טיוטת הזמנה", "רק אם הלקוח זוהה", "data"),
    node("מנהל", "אישור מלא, חלקי או דחייה", "human"), node("מחסן, משלוח, גבייה", "במערכת Atlas", "data"))
tobe += "<p>נקראים בכל הודעה: קובץ הוראות וקובץ ידע (Google Docs), טבלת הלידים והיסטוריית השיחה (Airtable). כשצריך אדם, נשלחת התראה לנציג בטלגרם.</p>"
tobe += "<h2 style='margin-top:4mm'>ערוץ 2 · דף הנחיתה</h2>" + flow(
    node("מבקר", "דף נחיתה ב-Vercel"), node("טופס לידים", "Webhook"), node("Make", "בדיקת כפילות"),
    node("Airtable", "טבלת לידים", "data"), node("Gmail", "מייל לנציג"), node("נציג", "חוזר לליד", "human"))
tobe += "<h2 style='margin-top:4mm'>ערוץ 3 · צ'אט באתר · ערוץ 4 · טופס פתיחת לקוח</h2>" + flow(
    node("מבקר", "צ'אט Nexo"), node("Botpress", "עוזר AI", "ai"), node("Make", "Webhook"), node("התראה בטלגרם", ""), node("נציג", "", "human"))
tobe += flow(node("עסק", "טופס במערכת Atlas"), ("לא הושלם",), node("Make", "Webhook"), node("התראה בטלגרם", ""), node("נציג", "מתקשר ועוזר", "human"))
tobe += table(["מה השתנה", "לפני", "אחרי"], [
    ["מענה ללקוח", "כשאיש המכירות פנוי", "מיידי, 24/7, בטלגרם"],
    ["קליטת הזמנה", "הקלדה ידנית", "בוט ו-AI מכינים טיוטה"],
    ["החלטות", "בעל פה", "במערכת, עם סיבה ושעה. האדם מחליט"],
    ["לידים", "אין מקום אחד", "טבלה אחת ב-Airtable והתראה מיידית"]])
doc("01-ארכיטקטורה-AS-IS-TO-BE", "ארכיטקטורה", '<div class="page">%s</div><div class="page">%s</div>' % (asis, tobe), "landscape")

# ---------- 2. Automations ----------
p1 = head("תרחיש 1 · בוט הטלגרם", "Make: \"בוט למענה אוטומטי-פרוייקט גמר\". פעיל. טריגר: Webhook, מיידי. התוויות הצהובות הן תנאי המסננים.")
p1 += "<h3>המסלול המשותף</h3>" + flow(
    node("Webhook", "הודעה או לחיצה"), node("Telegram", "אישור לחיצה", "", "resume"), node("HTTP", "לחיצה הופכת להודעה", "", "resume"),
    ("צ'אט פרטי וגם (יש טקסט או שותף טלפון)",), node("Airtable", "חיפוש הפונה בלידים", "data", True),
    node("Airtable", "היסטוריית שיחה", "data", True), node("Airtable", "טלפון ששותף", "data", "resume"), node("Google Docs", "קובץ ידע", "data", True),
    node("Google Docs", "קובץ הוראות", "data", True), node("3 משתנים", "כפתורי המקלדת"),
    node("Claude", "האם זו הזמנה?", "ai", True), node("If / Else", "5 מסלולים"))
p1 += '<div class="route"><p>מסלול 1 · הזמנה <em>תוצאת הסיווג מתחילה ב"הזמנה:", יש בה קרטונים, וגם יש טקסט</em></p>' + flow(
    node("JSON", "גוף הבקשה", "", True), node("HTTP", "קליטה ב-Atlas", "", "resume"), node("Claude", "ניסוח תשובה", "ai", "resume"),
    node("Telegram", "שליחה", "", "resume"), node("Airtable", "שמירת השיחה", "data", "resume"),
    ("צריך נציג (א) או שהקליטה נכשלה (ב)",), node("Telegram", "התראה לנציג", "human", True)) + "</div>"
for title, cond in [("מסלול 2 · לקוח", 'סטטוס = "לקוח" וגם יש טקסט'),
                    ("מסלול 3 · ליד קיים", 'יש רשומה, הסטטוס אינו "לקוח", ויש טקסט'),
                    ("מסלול 4 · פונה חדש", "יש טקסט (מה שלא נתפס קודם)")]:
    p1 += '<div class="route"><p>%s <em>%s</em></p>' % (title, cond) + flow(
        node("Claude", "תשובה לפי סוג הפונה", "ai", True), node("Telegram", "שליחה", "", True),
        node("Airtable", "שמירת השיחה", "data", True), ("צריך נציג (א)",), node("Telegram", "התראה לנציג", "human", True)) + "</div>"
p1 += '<div class="route"><p>מסלול 5 · שיתוף טלפון <em>שאר ההודעות שעברו את המסנן</em></p>' + flow(
    node("Telegram", "התראה: פונה שיתף טלפון", "human", True), node("Telegram", "תודה לפונה", "", True),
    node("Airtable", "שמירה בלידים", "data", True)) + "</div>"
p1 += '<p><b>(א) צריך נציג:</b> ההודעה מכילה "לדבר עם נציג", או שתשובת הבוט מכילה "איש המכירות יח", או שלא נוצרה תשובה.</p>'
p1 += '<p><b>(ב) הקליטה נכשלה:</b> Atlas החזירה קוד שאינו 200, או שלא ענתה. ההתראה כוללת את שם הפונה, קישור לשיחה ואת ההזמנה. לקליטה נשלח הטלפון ששותף בבוט.</p>'
p1 += '<p><b>כשיש שגיאה:</b> Ignore עוצר את הטיפול בהודעה בלי להשבית את התרחיש, ובלי התראה. במסלול ההזמנה, Resume ממשיך לצעד הבא כדי שההתראה תגיע לנציג.</p>'

p2 = head("תרחיש 2 · לידים מדף הנחיתה ל-Airtable", "Make: \"Atlas – לידים מדף נחיתה → Airtable\". פעיל. טריגר: Webhook מטופס הדף.")
p2 += flow(node("Webhook", "שם, טלפון, אימייל, חברה, גודל"), node("Airtable", "חיפוש לפי אימייל", "data", True),
           node("Text aggregator", "מזהה הרשומה, אם יש"), node("Router", "2 מסלולים"))
p2 += '<div class="route"><p>מסלול 1 <em>קיים ב-Airtable: נמצא מזהה רשומה</em></p>' + flow(
    node("Airtable", "עדכון הרשומה", "data", True), node("Gmail", "מייל לנציג: ליד כפול", "human", True)) + "</div>"
p2 += '<div class="route"><p>מסלול 2 <em>לא קיים: אין מזהה רשומה</em></p>' + flow(
    node("Airtable", "יצירת ליד, סטטוס \"חדש\"", "data", True), node("Gmail", "מייל לנציג: ליד חדש", "human", True)) + "</div>"
p2 += "<p>לפני השליחה, הטופס עצמו בודק את תקינות השדות ומסנן בוטים בשדה מלכודת. אם השליחה נכשלת, המבקר רואה הודעה עם אפשרות להתקשר.</p>"
p2 += "<h2 style='margin-top:6mm'>תרחיש 3 · פנייה מהצ'אט באתר</h2><p class='sub'>Make: \"Nexo · התראה על פנייה חדשה מהצ'אט באתר\". פעיל.</p>"
p2 += flow(node("Webhook", "שם וטלפון מ-Botpress"), ("יש שם או יש טלפון",), node("Telegram", "התראה לנציג", "human", True))
p2 += "<h2 style='margin-top:6mm'>תרחיש 4 · טופס לקוח שלא הושלם</h2><p class='sub'>Make: \"Atlas · התראה על טופס לקוח שלא הושלם\". פעיל.</p>"
p2 += flow(node("Webhook", "איש קשר, עסק, טלפון"), ("יש טלפון וגם יש שם",), node("Telegram", "התראה לנציג", "human", True))
p2 += "<p><b>כשיש שגיאה (תרחישים 2–4):</b> בתרחיש 2 נשלחת לנציג התראה בטלגרם עם פרטי הליד, ובתרחישים 3 ו-4, שבהם טלגרם עצמו עלול להיכשל, נשלח מייל. אחר כך Ignore, כך שהתרחיש נשאר פעיל.</p>"
doc("02-תרשימי-אוטומציה", "תרשימי אוטומציה", '<style>.node{padding:1mm}.route{margin:1mm 0;padding:.8mm 2mm}.flow{margin:1mm 0}h1{font-size:15pt}.sub{margin:0 0 1mm}h3{margin:1mm 0 0}.eh{margin-top:.3mm}</style><div class="page">%s</div><div class="page">%s</div>' % (p1, p2), "landscape", "8pt")

# ---------- 3. Agents ----------
def agent(name, meta, **f):
    keys = [("role", "תפקיד"), ("inst", "הנחיות"), ("src", "מקורות ידע"), ("lim", "גבולות גזרה"), ("none", "כשאין תשובה"), ("esc", "הדרגה לאדם")]
    return '<h2 style="margin-top:4mm">%s</h2><p class="sub" style="margin-bottom:2mm">%s</p>' % (name, meta) + table(None, [[l, f[k]] for k, l in keys], True)

a = head("תיאור סוכני הבינה", "חמישה סוכנים. אף אחד מהם לא מאשר הזמנה, אשראי או ייצור.")
a += agent("1 · מסווג ההזמנות", "Claude Sonnet 5.5, בתוך תרחיש הטלגרם",
    role="מחליט אם ההודעה האחרונה סוגרת הזמנה, ואם כן מחזיר את הפריטים בשורה אחת.",
    inst=ul("קורא את כל השיחה ואת ההודעה האחרונה.", "מזהה שמות בעברית ובשגיאות כתיב, למשל \"פרש\" = Fresh.",
            "הזמנה נספרת רק כשהפונה סיים במפורש, ויש לפחות פריט אחד עם מוצר, ריח או סוג, וכמות בקרטונים.",
            "אם הבוט כבר שלח סיכום, לוקח רק את הפריטים שבסיכום האחרון."),
    src="רשימת המוצרים שבהנחיה, היסטוריית השיחה מ-Airtable.",
    lim="לא עונה לפונה. הפלט הוא \"הזמנה: …\" או \"אחר\" בלבד.",
    none="חסר פרט או יש ספק: מחזיר \"אחר\", והשיחה ממשיכה.",
    esc="אין. ההחלטה על נציג נעשית במסנן שבהמשך.")
a += agent("2 · העוזר של Atlas בטלגרם", "Claude Sonnet 5.5. ארבע גרסאות של אותה הנחיה: הזמנה, לקוח, ליד קיים, ליד חדש",
    role="עונה ללקוחות ולמתעניינים, אוסף הזמנה צעד אחר צעד ומפעיל את כפתורי הטלגרם.",
    inst=ul("עברית, או ערבית אם הפונה כותב בערבית. קצר: 2-3 שורות, חוץ מקטלוג.",
            "לא שואל שוב על מה שכבר נכתב. אוסף מוצר, ריח או סוג, וכמות.",
            "לא כותב שההזמנה נקלטה לפני לחיצה על \"לסיים הזמנה\". אחריה מדווח לפי תוצאת הקליטה.",
            "שולח קישור לטופס פתיחת לקוח רק כשביקשו אותו, כשהלקוח לא זוהה, או כשמי שאינו לקוח מסיים הזמנה.",
            "אם שואלים ישירות אם זה בוט, עונה בכנות."),
    src="קובץ הוראות וקובץ ידע (Google Docs), עדכונים עסקיים שנכתבו בהנחיה, סטטוס הפונה והיסטוריית השיחה (Airtable).",
    lim=ul("לא מוסר מחירים, לא מחשב סכומים ולא מבטיח הנחה.", "לא מאשר הזמנה, לא מבטיח מלאי או מועד אספקה מסוים.",
           "לא מוסר חוב, חשבוניות או מסגרת אשראי. לא מבטיח זיכוי.", "לא מדבר על מתחרים או לקוחות אחרים."),
    none="אומר שאיש המכירות יחזור עם תשובה. לא מנחש. אם המודל לא החזיר טקסט, בהיסטוריה נרשמת הודעת ברירת מחדל ונשלחת התראה לנציג.",
    esc="התראה בטלגרם לנציג, עם ההודעה והתשובה, כשקליטת ההזמנה במערכת נכשלה, כשהפונה ביקש נציג, כשהתשובה מפנה לאיש המכירות, או כשאין תשובה. שיתוף טלפון שולח התראה ונשמר בלידים.")
a += agent("3 · Nexo Assistant, הצ'אט בדף הנחיתה", "Botpress",
    role="מסביר איך Nexo עובדת, בודק אם היא מתאימה לעסק של הגולש ומוביל להשארת פרטים.",
    inst=ul("עברית, טון ידידותי וקצר. שאלה אחת בכל פעם: תחום, מספר לקוחות, איך מגיעות ההזמנות.",
            "מבקש שם, טלפון ושם חברה (אימייל רשות) ושומר אותם.", "לא לוחץ על מי שלא רוצה להשאיר פרטים."),
    src="חיפוש בידע על דף Nexo.",
    lim=ul("Nexo אינה ERP ואינה מחליפה מערכות קיימות.", "אין מחירון. לא ממציא לקוחות, מספרים, זמני הטמעה או יכולות.",
           "שאלות על מוצרי KOALA מופנות לאתר המוצרים."),
    none="לוקח פרטים כדי שיחזרו אל הגולש, או נותן את טלפון המשרד.",
    esc="פרטים שנמסרו מגיעים לנציג כהתראה בטלגרם (תרחיש 3). השיחות נשמרות ב-Botpress.")
a += agent("4 · חילוץ הזמנה במערכת Atlas", "מודל openai/gpt-6-astra דרך Lovable AI Gateway",
    role="הופך טקסט חופשי לשדות: לקוח, מוצרים, כמויות ורמת ביטחון לכל שדה.",
    inst=ul("מתאים לקוח ומוצר רק למזהים מהרשימות שקיבל. לא ממציא מזהים.", "כמות היא בקרטונים, אלא אם כתוב אחרת.", "כל דבר לא ברור נרשם ברשימה נפרדת."),
    src="רשימת הלקוחות הפעילים (שם, איש קשר, טלפון) והקטלוג הפעיל מבסיס הנתונים.",
    lim="לא מחזיר מחיר, הנחה, אשראי או אישור. את המחירים מחשב קוד רגיל. מזהה שלא קיים נמחק בבדיקת השרת.",
    none="משאיר את השדה ריק עם ביטחון 0. אם הלקוח לא זוהה, לא נוצרת טיוטה.",
    esc="טיוטה נשלחת להתראה לסוכן של הלקוח (או למנהלים). כל חילוץ, כולל כישלון, נרשם ביומן.")
a += agent("5 · מסביר תחזית הייצור", "מודל openai/gpt-6-astra דרך Lovable AI Gateway",
    role="כותב סיכום קצר בעברית של מגמות הביקוש והסיבות להמלצות הייצור.",
    inst="עד 8 שורות, רק על סמך המספרים שסופקו. כשיש פחות מ-12 שבועות היסטוריה, מציין שהתחזית ראשונית.",
    src="טבלת התחזית שחושבה בקוד.",
    lim="לא משנה, לא ממציא ולא מציע כמויות אחרות. לא יוצר הוראת ייצור.",
    none="אם יצירת ההסבר נכשלת, מוצגת הודעת שגיאה. המספרים והנוסחה לא תלויים בו.",
    esc="מנהל מאשר כל הוראת ייצור.")
doc("03-סוכני-הבינה", "סוכני הבינה", a)

# ---------- 4. Personal data mapping ----------
H = ["איזה מידע", "איפה הוא יושב", "למה נאסף", "מי ניגש", "מחיקה היום"]
m = head("מיפוי המידע האישי", "טבלה לכל תרחיש, עם כל המקומות שבהם המידע יושב.")
def sec(t, rows):
    return '<div style="break-inside:avoid"><h2 style="margin-top:4mm">%s</h2>' % t + table(H, rows) + "</div>"
m += sec("תרחיש 1 · בוט הטלגרם", [
    ["שם בטלגרם, מזהה צ'אט, תוכן ההודעות", "Telegram; Make (יומני ריצות); Airtable \"שיחות בוט\" (עד 2,500 תווים אחרונים)", "מענה וזיכרון שיחה", "בעל החשבון, נציג", "ידנית. ההיסטוריה נחתכת, לא נמחקת"],
    ["שם, סטטוס, היסטוריה וההודעה", "Anthropic (Claude), דרך Make", "סיווג וניסוח תשובה", "ספק המודל", "לפי תנאי הספק"],
    ["טלפון ושם ששותפו בכפתור", "Airtable \"לידים\"; התראה בטלגרם של הנציג; Make", "חזרה טלפונית", "נציג", "ידנית"],
    ["טקסט ההזמנה וטלפון ששותף בבוט (או מזהה צ׳אט)", "מערכת Atlas (יומן חילוצים והזמנות); Lovable AI Gateway ו-OpenAI", "יצירת טיוטה", "צוות Atlas לפי תפקיד", "ידנית"],
    ["שם, שם משתמש, הודעה ותשובה", "צ'אט הטלגרם של הנציג", "העברה לאדם", "נציג", "ידנית"]])
m += sec("תרחיש 2 · טופס דף הנחיתה", [
    ["שם, טלפון, אימייל, חברה, גודל העסק", "Make (Webhook ויומנים); Airtable \"לידים\"; תיבת Gmail של הנציג", "חזרה לליד", "נציג, בעל החשבון", "ידנית, בכל מקום בנפרד"]])
m += sec("תרחיש 3 · צ'אט באתר", [
    ["תוכן השיחה, שם, טלפון, אימייל, חברה", "Botpress (שיחות ואנשי קשר); ספק המודל של Botpress", "בירור התאמה וחזרה", "בעל החשבון", "אין כפתור מחיקה בממשק; דרך API או מחיקת הבוט"],
    ["שם וטלפון", "Make; צ'אט הטלגרם של הנציג", "התראה", "נציג", "ידנית"]])
m += sec("תרחיש 4 · טופס פתיחת לקוח", [
    ["איש קשר, עסק, טלפון", "Make; צ'אט הטלגרם של הנציג", "עזרה בהשלמת הטופס", "נציג", "ידנית"],
    ["פרטי חברה ובעלים, פרטי בנק, מסמכים, חתימה, ימי קבלת סחורה", "מערכת Atlas (בסיס הנתונים ב-Lovable Cloud)", "פתיחת כרטיס לקוח ואשראי", "צוות Atlas לפי תפקיד", "ידנית"]])
m += sec("מערכת Atlas · לקוחות והזמנות", [
    ["שם עסק, איש קשר, טלפון, וואטסאפ", "בסיס הנתונים; נשלחים ל-AI בזמן חילוץ הזמנה", "ניהול הזמנות וזיהוי לקוח", "צוות Atlas; ספק המודל", "ידנית"]])
m += '<div class="note"><b>פערים שזוהו:</b>' + ul("אין מחיקה אוטומטית ואין תקופת שמירה מוגדרת במערכות.",
    "הבוט לא מציג הודעת פרטיות בתחילת שיחה.", "אותו אדם יכול להופיע בכמה מקומות, ומחיקה דורשת לעבור על כולם.") + "</div>"
doc("04-מיפוי-מידע-אישי", "מיפוי מידע אישי", m, "landscape", "8.5pt")

# ---------- 5. Policy ----------
pol = head("מדיניות שימוש בבינה מלאכותית ובמידע אישי", "Atlas · מערכת Nexo. בתוקף מ-30.12.2026.")
for t, items in [
    ("1. מטרה ותחולה", ["המדיניות חלה על בוט הטלגרם, הצ'אט באתר, טפסי הדף ומערכת Atlas, ועל כל מי שעובד איתם.", "המערכת נועדה לקצר מענה וקליטת הזמנות, לא להחליף שיקול דעת."]),
    ("2. איזה מידע אוספים ולמה", ["רק מה שנדרש למענה, להזמנה, לפתיחת כרטיס ולחזרה לפונה.", "לא מוכרים מידע ולא משתמשים בו למטרה אחרת בלי הסכמה.", "פרטי בנק ומסמכים נמסרים רק בטופס פתיחת הלקוח, לא בצ'אט."]),
    ("3. שימוש בבינה מלאכותית", ["ה-AI מסווג, מנסח ומחלץ. מחירים ומלאי מחושבים בקוד.", "אשראי, אישור הזמנה, החזרה וייצור מאושרים רק בידי אדם.", "מי ששואל אם הוא מדבר עם בוט מקבל תשובה כנה, ובכל שלב אפשר לבקש נציג."]),
    ("4. אבטחה והרשאות", ["גישה למערכת לפי משתמש ותפקיד.", "מפתחות וכתובות Webhook לא מופיעים במסמכים או בצילומים.", "ספקים חיצוניים: Make, Airtable, Telegram, Google, Anthropic, Botpress, Lovable, OpenAI, Vercel."]),
    ("5. שמירה ומחיקה", ["שיחות ולידים שלא הפכו ללקוחות נמחקים אחרי 12 חודשים ללא קשר.", "נתוני לקוחות והזמנות נשמרים כל עוד נדרש לפי דין.", "המחיקה ידנית, בבדיקה פעם ברבעון, בכל המקומות שבמיפוי."]),
    ("6. זכויות, תקלות ואחריות", ["אפשר לבקש לראות, לתקן או למחוק מידע, בפנייה למשרד. מענה תוך 30 יום.", "חשד לדליפה או תשובה מטעה: מדווחים מיד לבעל המערכת, עוצרים את התרחיש ומתקנים.", "בעל המערכת אחראי לעדכן את המדיניות פעם בשנה ואחרי כל שינוי מהותי."])]:
    pol += '<h2 style="margin-top:4mm">%s</h2>' % t + ul(*items)
doc("05-מסמך-מדיניות", "מדיניות", pol, "portrait", "10pt")
# ---------- 6. FAQ ----------
def qa(title, items):
    return '<h2 style="margin-top:4mm">%s</h2>' % title + "".join('<div style="break-inside:avoid;margin-bottom:2.2mm"><h3 style="margin:0">%s</h3><p>%s</p></div>' % x for x in items)
f = head("שאלות נפוצות", "Atlas · מוצרי הניקיון של KOALA לעסקים")
f += qa("כללי", [("למי אתם מוכרים?", "לעסקים בלבד: מפיצים, רשתות וחנויות. אין מכירה ללקוחות פרטיים."),
    ("מתי אפשר לפנות?", "הבוט בטלגרם זמין בכל שעה. המשרד פעיל ראשון עד חמישי, 09:00 עד 16:00."),
    ("איפה אתם מחלקים?", "בכל הארץ.")])
f += qa("מוצרים", [("אילו מוצרים יש?", "נוזל כביסה KOALA, מבשם בד, GLOW לשטיפת רצפות, מבשם רצפות, Aquafix להסרת אבנית, Koala Vista לחלונות ומסכים, ו-Blkanco להסרת כתמים."),
    ("אילו ריחות יש?", "ל-KOALA: Fresh, Spring, Spa ו-Baby. למבשם בד, ל-GLOW ולמבשם רצפות: Fresh, Spring ו-Spa. לשאר יש סוג אחד."),
    ("אפשר לקנות יחידה בודדת?", "לא. המכירה בקרטונים של 12 יחידות."),
    ("מה ההבדל בין KOALA ל-Blkanco?", "KOALA הוא נוזל כביסה מרוכז. Blkanco הוא מסיר כתמים שמוסיפים לכביסה.")])
f += qa("הזמנה ואספקה", [("איך מזמינים?", "בבוט הטלגרם: בוחרים בכפתורים או כותבים מוצר, ריח וכמות, ובסוף לוחצים \"לסיים הזמנה\". אפשר גם דרך איש המכירות."),
    ("מה קורה אחרי ששלחתי?", "איש המכירות בודק ומשלים את ההזמנה, ומנהל מאשר אותה, את חלקה או דוחה. רק אחרי אישור המחסן מלקט והנהג מביא."),
    ("כמה זמן לוקחת אספקה?", "3 עד 7 ימים אחרי אישור ההזמנה."),
    ("יש מינימום הזמנה?", "כן, 2,000 ₪."),
    ("מה מצב ההזמנה שלי?", "הבוט לא רואה מצב הזמנות. איש המכירות מעדכן.")])
f += qa("מחירים ותשלום", [("כמה זה עולה?", "המחיר נקבע לפי המחירון של הלקוח וגודל ההזמנה. איש המכירות שולח אותו."),
    ("איך משלמים?", "העברה בנקאית, צ'ק, או מזומן עד 6,000 ₪. תנאי התשלום נקבעים לכל לקוח.")])
f += qa("לקוח חדש, תקלות ופרטיות", [("איך נהיים לקוחות?", "ממלאים טופס פתיחת לקוח: atlas-erp.lovable.app/join. אחרי בדיקה ואישור מקבלים כניסה לפורטל."),
    ("קיבלתי מוצר פגום או חסר", "מצלמים ושולחים בבוט. איש המכירות חוזר תוך יום עסקים."),
    ("אפשר להחזיר מוצרים?", "כל החזרה נבדקת ומאושרת על ידי מנהל."),
    ("אני מדבר עם אדם?", "הבוט הוא עוזר אוטומטי. בכל שלב אפשר ללחוץ \"לדבר עם נציג\"."),
    ("אפשר למחוק את המידע שלי?", "כן. פונים לאיש המכירות, והמחיקה נעשית ידנית.")])
doc("06-שאלות-נפוצות", "שאלות נפוצות", f, "portrait", "10pt")

# ---------- 7. Skill file (PDF view of skill/SKILL.md) ----------
def md(text):
    text = text.split("---", 2)[2]
    out, lst, rows = [], [], []
    def flush():
        if lst: out.append(ul(*lst)); lst.clear()
        if rows: out.append(table(rows[0], rows[1:])); rows.clear()
    for line in text.strip().splitlines():
        if line.startswith("|"):
            if not set(line) <= set("|- "): rows.append([c.strip() for c in line.strip("|").split("|")])
        elif line.startswith("- ") or line[:3] in ("1. ","2. ","3. ","4. ","5. ","6. "):
            lst.append(line[2:] if line.startswith("- ") else line[3:])
        else:
            flush()
            if line.startswith("## "): out.append('<h2 style="margin-top:3mm">%s</h2>' % line[3:])
            elif line.startswith("# "): out.append(head(line[2:], "קובץ המיומנות של הפרויקט · atlas-order-assistant"))
            elif line: out.append("<p>%s</p>" % line)
    flush()
    return "".join(out)
doc("07-קובץ-מיומנות", "קובץ מיומנות", md((OUT / "skill" / "SKILL.md").read_text(encoding="utf-8")))

# ---------- 10. What was done ----------
SHOTS = (OUT.parent / "atlas-landing" / "img" / "shots").resolve()
def shot(f, title, text):
    return ('<div style="break-inside:avoid;margin:0 0 6mm"><h3>%s</h3>'
            '<img src="%s" style="display:block;max-width:100%%;max-height:88mm;margin:0 auto 2mm;border:1px solid #ddd;border-radius:2mm"><p>%s</p></div>') % (title, (SHOTS / f).as_uri(), text)
w = head("מה נעשה בפרויקט", "Nexo, נבנתה עבור אטלאס (מותג KOALA). צילום מסך והסבר קצר לכל חלק.")
def mk(path, title, what, steps, h="100mm"):
    return ('<div style="break-inside:avoid;margin:0 0 7mm"><h3>%s</h3>'
            '<img src="%s" style="display:block;max-width:100%%;max-height:%s;margin:0 auto 2mm;border-radius:2mm">'
            '<p><b>מה התרחיש עושה:</b> %s</p>%s</div>') % (title, path.resolve().as_uri(), h, what, ul(*steps))
MK = OUT / "make"
w += "<h2>אוטומציה ב-Make: ארבעה תרחישים פעילים</h2>"
w += mk(MK / "make-bot.jpg", "1. בוט הטלגרם", "מקבל כל הודעה בטלגרם, מבין מי כתב ומה רוצה, ועונה לבד. כשצריך אדם, מתריע לנציג.", [
    "קבלת ההודעה או לחיצה על כפתור.",
    "חיפוש הפונה וההיסטוריה ב-Airtable, וקריאת קובץ הידע וההוראות.",
    "Claude בודק אם זו הזמנה. הזמנה נשלחת למערכת Atlas.",
    "אחרת התשובה מותאמת ללקוח, לליד קיים או לפונה חדש.",
    "שליחת התשובה ושמירת השיחה. אם ההזמנה לא נקלטה, הנציג מקבל התראה."], "95mm")
w += mk(SHOTS / "make.jpg", "2. לידים מדף הנחיתה", "מכניס פנייה מהטופס באתר לטבלת הלידים, בלי כפילויות, ומודיע לנציג.", [
    "הטופס שולח שם, טלפון, אימייל, חברה וגודל עסק.",
    "חיפוש לפי אימייל ב-Airtable.",
    "ליד קיים מתעדכן, ליד חדש נוצר בסטטוס \"חדש\".",
    "מייל לנציג: ליד חדש או ליד כפול.", "אם צעד נכשל, הנציג מקבל התראה בטלגרם."])
w += mk(MK / "make-chat-alert.jpg", "3. פנייה מהצ'אט באתר", "מעביר לנציג מי שהשאיר פרטים בצ'אט באתר.", [
    "הצ'אט (Botpress) שולח שם וטלפון.",
    "ממשיכים רק אם יש שם או טלפון.",
    "הנציג מקבל התראה בטלגרם.", "אם טלגרם נכשל, נשלח מייל."], "70mm")
w += mk(MK / "make-form-alert.jpg", "4. טופס לקוח שלא הושלם", "תופס עסק שהתחיל לפתוח כרטיס לקוח ולא סיים.", [
    "המערכת שולחת איש קשר, שם העסק וטלפון.",
    "ממשיכים רק אם יש גם שם וגם טלפון.",
    "הנציג מקבל התראה בטלגרם, מתקשר ועוזר.", "אם טלגרם נכשל, נשלח מייל."], "70mm")
w += "<h3>מה תוקן ושופר בבוט</h3>" + ul("כפתורים בתוך הצ'אט: מוצר, ריח, כמות וסיום", "זיהוי לקוח לפי הטלפון ששותף", "התראה לנציג כשהזמנה לא נקלטה", "הודעות קצרות ואנושיות", "מזהה הצ'אט נשלח ל-Atlas בפורמט תקין")
w += "<p>תרשימים מלאים של כל התרחישים, כולל מסננים ומטפלי שגיאות: מסמך 02.</p>"
w += "<h2 style='break-before:page'>המערכת (Atlas)</h2>"
w += shot("intake.jpg", "הזמנה מהודעה חופשית", "מדביקים הודעה, ה-AI מחלץ מוצרים וכמויות, ואדם בודק. שמות הלקוחות מטושטשים.")
w += shot("checks.jpg", "בדיקות לפני החלטה", "מסגרת אשראי, חוב, מלאי ומחיר במסך אחד.")
w += shot("approval.jpg", "אישור מנהל", "אישור מלא, אישור חלקי או דחייה. ההחלטה של אדם.")
w += shot("inventory.jpg", "מלאי", "פיזי, שמור וזמין. המלאי יורד רק אחרי ליקוט.")
w += shot("forecast.jpg", "תחזית ייצור", "חישוב קבוע לפי הזמנות, וה-AI רק מסביר. עדיין אין מספיק היסטוריה.")
w += "<h2>אתר, צ'אט ותוצרים</h2>"
w += shot("landing.jpg", "דף הנחיתה", "מציג את הבעיה והפתרון, עם טופס לידים.")
w += shot("chat.jpg", "צ'אט באתר (Botpress)", "עונה על שאלות על Nexo. מספר הטלפון מטושטש.")
w += shot("spec.jpg", "מסמך האפיון", "התכנון הראשוני. הוואטסאפ שמופיע בו הוחלף בטלגרם.")
w += shot("deck.jpg", "המצגת", "נוצרה ב-Gamma, ואחר כך שופרה ועוצבה מחדש ב-Claude.")
doc("10-מה-נעשה", "מה נעשה בפרויקט", w)

# ---------- 8. Links ----------
def a(u, label=None):
    return '<a href="%s"><bdi dir="ltr">%s</bdi></a>' % (u, label or u.replace("https://", ""))
k = head("מסמך קישורים", "פרויקט גמר · Atlas / Nexo")
k += table(["תוצר", "קישור", "הערה"], [
    ["בוט הטלגרם", a("https://t.me/ESEK_TECH_BOT"), "פתוח לכל משתמש טלגרם"],
    ["דף נחיתה וצ'אט", a("https://atlas-landing-neon-five.vercel.app/"), "ציבורי"],
    ["הצהרת נגישות", a("https://atlas-landing-neon-five.vercel.app/accessibility.html"), "ציבורי"],
    ["האפליקציה", a("https://atlas-erp.lovable.app"), "דורשת התחברות"],
    ["טופס פתיחת לקוח", a("https://atlas-erp.lovable.app/join"), "ציבורי"],
    ["תיק עבודות", a("https://flow-nexo.vercel.app/portfolio.html?v=2"), "ציבורי"],
    ["אפיון", a("https://flow-nexo.vercel.app/spec.html"), "ציבורי"],
    ["סרטון", a("https://drive.google.com/file/d/1aIKAND36M2F4NAsTYx0JKuUqTc7eIF72/view", "Nexo-Promo-16x9.mp4"), "בתיקיית ההגשה"],
    ["מחברת NotebookLM", a("https://notebook.google.com/notebook/f9ebf262-1c08-48cc-8e2c-d40938a53d1a", "פתיחת המחברת"), "דורשת חשבון Google"],
    ["Airtable", a("https://airtable.com/appqB9PiqBuUFw32T", "Atlas – לידים"), "דורש הרשאה"],
    ["מצגת הפרויקט", a("https://drive.google.com/file/d/1kKlW_DgSrc5Hxe6Zhf-jSZu9INHvYBQX/view", "09-מצגת-הפרויקט.pptx"), "נוצרה ב-Gamma ושופרה ב-Claude"],
    ["מצגת Gamma (לפני העיצוב מחדש)", a("https://drive.google.com/file/d/1Zv4iSM3FreTAiov0EvfPC6ibcvujUC1N/view", "מצגת-Gamma.pdf"), "בתיקייה הגשה סופית"],
    ["מה נעשה (צילומים והסבר)", a("https://drive.google.com/file/d/16x9S5FriKZw_mmfCh6Z8zyK1sIbkBTef/view", "10-מה-נעשה.pdf"), "בתיקייה הגשה סופית"],
    ["לוח מחוונים (Airtable)", a("https://airtable.com/appqB9PiqBuUFw32T/pagSBE4vFJHwONRiw", "ניהול לידים – Atlas"), "דורש הרשאה"],
    ["ארכיטקטורה AS-IS ו-TO-BE", a("https://drive.google.com/file/d/1u-vt5Seg-bDdGB5OvK1y-3EA-OnN2Fbg/view", "מסמך 01"), "בתיקייה הגשה סופית"],
    ["תרשימי אוטומציה", a("https://drive.google.com/file/d/10A7EcYGR7C1bbgLP1p0veR-zCtKGsJjK/view", "מסמך 02"), "בתיקייה הגשה סופית"],
    ["סוכני הבינה", a("https://drive.google.com/file/d/1yqMYb4d23nZ2qoDZI5CEB73xcqluyAsV/view", "מסמך 03"), "בתיקייה הגשה סופית"],
    ["מיפוי מידע אישי", a("https://drive.google.com/file/d/1yv7nZVjYhMzrbGfOrAj350CcyB6xz5lr/view", "מסמך 04"), "בתיקייה הגשה סופית"],
    ["מסמך מדיניות", a("https://drive.google.com/file/d/1nDY0lbNV68CXGWAdZs3Yah9kW9pxVtg3/view", "מסמך 05"), "בתיקייה הגשה סופית"],
    ["שאלות נפוצות", a("https://drive.google.com/file/d/1pFSRBXuPWUarbIEtsmMFfOEd6LnqsEmz/view", "מסמך 06"), "בתיקייה הגשה סופית"],
    ["קובץ מיומנות", a("https://drive.google.com/file/d/1VZ-IBySUT5omVlJ1RnNQ46CMewwtozHM/view", "מסמך 07"), "בתיקייה הגשה סופית"]])
doc("08-מסמך-קישורים", "מסמך קישורים", k, "portrait", "9.5pt")
print("ok")
