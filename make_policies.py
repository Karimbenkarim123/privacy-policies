#!/usr/bin/env python3
"""Privacy policy generator. Edit accounts.json / apps.json, then run:
    python3 make_policies.py            # builds docs/ (website) and txt/ (copy-paste text)
    python3 make_policies.py --publish  # also commits and pushes docs/ to GitHub Pages
Every link is printed at the end. Site address is in site.json."""
import json, sys, html, subprocess, datetime, pathlib
ROOT = pathlib.Path(__file__).resolve().parent
accounts = {k: v for k, v in json.load(open(ROOT / "accounts.json")).items() if not k.startswith("_")}
apps = json.load(open(ROOT / "apps.json"))["apps"]
site = json.load(open(ROOT / "site.json"))["base_url"].rstrip("/")
today = datetime.date.today().strftime("%B %-d, %Y")

def en_sections(app, acc):
    a, d, s, e = app["name"], acc["developer"], acc["store"], acc["email"]
    out = [("Overview", [f'This Privacy Policy explains how the mobile application "{a}" (the "App"), published on {s} by {d} ("we", "us"), handles information. It applies only to this App.']),
           ("No data collection", [f"The App does not collect, store, transmit, sell or share any personal data. We have no servers that receive information from the App, and {d} cannot see who uses it or how.",
                                   "The App contains no advertising, no analytics, no tracking and no third-party SDKs that collect data. No account or sign-in is needed."]),
           ("Data kept on your device", [app.get("device_data", "Your study progress, scores, bookmarks, notes, and any flashcards you create or edit are saved only on your device. They are never uploaded to us. Deleting the App deletes this data.")])]
    if app.get("photos", True):
        out.append(("Photos", ["If you choose to add a photo (for example to your profile, a certificate or a flashcard), the App reads only the picture you pick and keeps it on your device. The App has no access to the rest of your photo library."]))
    if app.get("reminders", True):
        out.append(("Notifications", ["Study reminders are optional local notifications scheduled on your device. No push service or server is involved, and you can turn them off at any time in the App or in your device settings."]))
    if app.get("purchases", True):
        out.append(("Purchases", [f"Any optional in-app purchase is processed entirely by {s}. We never receive your name, payment card or billing details; we only receive from {s} the confirmation that content is unlocked on your device."]))
    out += [("Children", ["The App does not collect personal data from anyone, including children under 13."]),
            ("Changes", ["If this policy changes, the new version will be published at this same address with a new date."]),
            ("Contact", [f"Questions about this policy: {d}, email {e}."])]
    out[-1:-1] = [(t, [p]) for t, p in app.get("extra", [])]
    return out

def ar_sections(app, acc):
    a, d, s, e = app["name"], acc["developer"], acc["store"], acc["email"]
    out = [("نظرة عامة", [f"توضح سياسة الخصوصية هذه كيفية تعامل تطبيق «{a}» (التطبيق) المنشور على {s} من قبل {d} مع المعلومات، وهي تخص هذا التطبيق وحده."]),
           ("لا نجمع أي بيانات", [f"لا يجمع التطبيق أي بيانات شخصية ولا يخزنها لدينا ولا يرسلها ولا يبيعها ولا يشاركها. لا توجد لدى {d} خوادم تستقبل معلومات من التطبيق.",
                                  "لا يحتوي التطبيق على إعلانات أو أدوات تحليل أو تتبع أو مكتبات خارجية تجمع البيانات، ولا يحتاج إلى حساب أو تسجيل دخول."]),
           ("البيانات المحفوظة على جهازك", ["يُحفظ تقدمك في الدراسة ونتائجك وملاحظاتك والبطاقات التي تنشئها أو تعدلها على جهازك فقط، ولا تُرفع إلينا أبدًا. حذف التطبيق يحذف هذه البيانات."])]
    if app.get("photos", True):
        out.append(("الصور", ["إذا اخترت إضافة صورة (للملف الشخصي أو الشهادة أو بطاقة)، يقرأ التطبيق الصورة التي تختارها فقط ويحفظها على جهازك."]))
    if app.get("reminders", True):
        out.append(("الإشعارات", ["تذكيرات الدراسة اختيارية ومحلية على جهازك، دون أي خادم، ويمكنك إيقافها في أي وقت."]))
    if app.get("purchases", True):
        out.append(("المشتريات", [f"أي شراء داخل التطبيق تتم معالجته بالكامل عبر {s}، ولا نتلقى اسمك أو بيانات الدفع الخاصة بك."]))
    out += [("الأطفال", ["لا يجمع التطبيق بيانات شخصية من أي شخص، بما في ذلك الأطفال دون 13 عامًا."]),
            ("التواصل", [f"للاستفسار: {d}، البريد الإلكتروني {e}."])]
    return out

CSS = """body{margin:0;font:16px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Noto Kufi Arabic",sans-serif;color:#1d2433;background:#f4f6fb}
.wrap{max-width:760px;margin:0 auto;padding:40px 22px 60px}.card{background:#fff;border-radius:18px;padding:34px 32px;box-shadow:0 8px 30px rgba(20,30,60,.08);margin-bottom:22px}
h1{font-size:26px;margin:0 0 6px}.meta{color:#667085;font-size:14px;margin-bottom:18px}h2{font-size:18px;margin:26px 0 6px;color:#24324f}
p{margin:6px 0}a{color:#2b59c3}.badge{display:inline-block;background:#e9f7ef;color:#167a43;border-radius:999px;padding:4px 12px;font-size:13px;font-weight:600}
li{margin:8px 0}footer{text-align:center;color:#98a2b3;font-size:13px}"""

def page(title, body, rtl=False):
    return f'<!DOCTYPE html><html lang="{"ar" if rtl else "en"}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><style>{CSS}</style></head><body><div class="wrap">{body}<footer>Last updated {today}</footer></div></body></html>'

def card(title, sections, acc, rtl=False):
    h = f'<div class="card" dir="{"rtl" if rtl else "ltr"}"><span class="badge">{"لا نجمع أي بيانات" if rtl else "No data collected"}</span><h1>{html.escape(title)}</h1><div class="meta">{html.escape(acc["developer"])} · {html.escape(acc["store"])}</div>'
    for t, ps in sections:
        h += f"<h2>{html.escape(t)}</h2>" + "".join(f"<p>{html.escape(p)}</p>" for p in ps)
    return h + "</div>"

def txt(title, sections):
    return title + "\n" + "=" * 40 + "\n\n" + "\n\n".join(t + "\n" + "\n".join(ps) for t, ps in sections) + f"\n\nLast updated {today}\n"

docs, txtdir = ROOT / "docs", ROOT / "txt"
links = []
index = {}
for app in apps:
    for slug in app["accounts"]:
        acc = accounts[slug]
        en = en_sections(app, acc)
        body = ""; text = ""
        if app["lang"] == "ar":
            ar = ar_sections(app, acc)
            body += card(f"سياسة الخصوصية — {app['name']}", ar, acc, rtl=True); text += txt(f"سياسة الخصوصية — {app['name']}", ar) + "\n\n"
        body += card(f"Privacy Policy — {app['name']}", en, acc); text += txt(f"Privacy Policy — {app['name']}", en)
        out = docs / slug / app["slug"]; out.mkdir(parents=True, exist_ok=True)
        (out / "index.html").write_text(page(f"Privacy Policy — {app['name']}", body, app["lang"] == "ar"), encoding="utf-8")
        t = txtdir / slug; t.mkdir(parents=True, exist_ok=True)
        (t / f"{app['slug']}.txt").write_text(text, encoding="utf-8")
        url = f"{site}/{slug}/{app['slug']}/"
        links.append((acc["store"], app["name"], url)); index.setdefault(slug, []).append((app["name"], url))
for slug, items in index.items():
    acc = accounts[slug]
    body = f'<div class="card"><h1>{html.escape(acc["developer"])}</h1><div class="meta">Privacy policies · {html.escape(acc["store"])}</div><ul>' + "".join(f'<li><a href="{u}">{html.escape(n)}</a></li>' for n, u in items) + "</ul></div>"
    (docs / slug / "index.html").write_text(page(f"{acc['developer']} — Privacy Policies", body), encoding="utf-8")
(docs / "index.html").write_text(page("Privacy Policies", '<div class="card"><h1>Privacy Policies</h1><ul>' + "".join(f'<li><a href="{site}/{s}/">{html.escape(accounts[s]["developer"])}</a></li>' for s in index) + "</ul></div>"), encoding="utf-8")
(docs / ".nojekyll").write_text("")
for s, n, u in links: print(f"{s:12} {n}\n             {u}")
if "--publish" in sys.argv:
    run = lambda *c: subprocess.run(c, cwd=ROOT, check=False)
    run("git", "add", "-A"); run("git", "commit", "-qm", f"Update privacy policies {today}"); run("git", "push", "-q")
    print("Published. Pages update within about a minute.")
