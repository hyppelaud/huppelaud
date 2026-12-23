#!/usr/bin/env python3
"""Build the campaign pages /10/ and /10/aitah/ (ET + EN).

The fundraiser block is copied from index.html / en/index.html (between the
fund:start and fund:end markers), so it exists in one place only.
Run after tools/build_i18n.py:  python3 tools/build_campaign.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

L = {
    "et": dict(
        base="", home="/", other="/en/10/", other_name="In English", other_code="en",
        title="Hüppelaud 10: toeta, Skaala kahekordistab",
        desc="Aita järgmisel noorel teha oma suur hüpe. Kuni 31. jaanuarini kahekordistab Skaala iga sinu toetuse.",
        faq_title="Korduma kippuvad küsimused",
        faq=[
            ("Kuidas toetuse kahekordistamine käib?", "Kuni 31. jaanuarini 2027 paneb Skaala investeerimisfond sinu toetatud summale juurde sama palju."),
            ("Kui palju maksab ühe noore osalemine?", "Ühe noore osalemine Hüppelaual maksab 200 €. 100 € suurune toetus koos Skaala toega katab selle täielikult."),
            ("Kas saan toetada ka pangaülekandega?", "Jah. Konto andmed leiad toetusvormi alt lingilt „Eelistad pangaülekannet?“."),
            ("Kas toetus on tulumaksusoodustusega?", "Jah. Ülekande puhul lisa selgitusse oma isikukood. Küsimuste korral kirjuta tere@huppelaud.eu."),
            ("Mis on Hüppelaud?", "Alates 2017. aastast toimuv tehnoloogia- ja ettevõtlushäkaton 14-19-aastastele noortele."),
        ],
        about="Meist", cookies="Küpsiste seaded", priv="Privaatsuspoliitika",
        thanks_title="Aitäh!", thanks="Aitäh, et aitad järgmisel noorel teha oma suure sammu edasi. Küsimuste korral kirjuta tere@huppelaud.eu.",
        back="Tagasi Hüppelaua lehele",
        social_title="Püsi meiega ühenduses", social_lead="Jälgi meid, et näha, mida Hüppelaual ehitatakse ja kuidas sinu toetus noorteni jõuab.",
        ig_btn="Näita Instagrami postitusi", ig_note="Eelvaate laadimisel ühendub sinu brauser Instagramiga.", ig_title="Hüppelaua Instagrami postitused",
    ),
    "en": dict(
        base="/en", home="/en/", other="/10/", other_name="Eesti keeles", other_code="et",
        title="Hüppelaud 10: donate and Skaala matches it",
        desc="Help the next young person take their big leap. Until 31 January, Skaala doubles every donation you make.",
        faq_title="Frequently asked questions",
        faq=[
            ("How does the matching work?", "Until 31 January 2027, the Skaala investment fund adds the same amount as you donate."),
            ("What does one participant’s place cost?", "One young person’s place at Hüppelaud costs €200. A €100 donation with Skaala’s match covers it fully."),
            ("Can I donate by bank transfer?", "Yes. The account details are under “Prefer a bank transfer?” below the donation form."),
            ("Is the donation tax-deductible?", "Yes. For a transfer, add your Estonian personal ID code to the reference. Questions: tere@huppelaud.eu."),
            ("What is Hüppelaud?", "A technology and entrepreneurship hackathon for 14-19-year-olds, running since 2017."),
        ],
        about="About us", cookies="Cookie settings", priv="Privacy policy",
        thanks_title="Thank you!", thanks="Thank you for helping the next young person take a step forward. Questions: tere@huppelaud.eu.",
        back="Back to Hüppelaud",
        social_title="Stay in touch", social_lead="Follow us to see what is being built at Hüppelaud and how your support reaches young people.",
        ig_btn="Show Instagram posts", ig_note="Loading the preview connects your browser to Instagram.", ig_title="Hüppelaud on Instagram",
    ),
}

STYLE = """<style>
  .c-head { display: flex; align-items: center; justify-content: space-between; max-width: var(--container); margin: 0 auto; padding: 4px 16px; }
  .c-head a { display: flex; align-items: center; min-height: 44px; font-size: 14px; font-weight: 600; }
  .c-head img { width: 108px; height: auto; }
  .fr { margin-top: 0; }
  .c-faq { max-width: 720px; margin: 36px auto 0; padding: 0 16px; }
  .c-faq h2 { font-size: 22px; margin-bottom: 8px; }
  .c-faq details { border-bottom: 1px solid rgba(var(--ink), 0.12); }
  .c-faq summary { min-height: 52px; display: flex; align-items: center; font-weight: 700; cursor: pointer; }
  .c-foot { max-width: 720px; margin: 40px auto 0; padding: 0 16px 90px; text-align: center; font-size: 13px; color: var(--text-soft); }
  .c-foot a, .c-foot button { display: inline-block; min-height: 44px; padding: 12px 10px; border: 0; background: none; color: inherit; font: 600 13px "Open Sauce Sans", sans-serif; text-decoration: underline; cursor: pointer; }
  .c-thanks { max-width: 560px; margin: 0 auto; padding: 60px 20px; text-align: center; }
  .c-thanks h1 { margin-bottom: 18px; }
  .c-social { max-width: 560px; margin: 0 auto; padding: 0 20px 60px; text-align: center; }
  .c-social h2 { margin-bottom: 10px; }
  .c-social-links { display: flex; flex-wrap: wrap; justify-content: center; gap: 10px; margin: 18px 0 22px; }
  .c-social-links a { display: inline-flex; align-items: center; gap: 10px; min-height: 48px; padding: 10px 22px; border-radius: 100px; background: var(--blue-fill); color: #fff; font-weight: 700; text-decoration: none; }
  .c-ig { border-radius: var(--radius-md); background: var(--hero-bg); padding: 24px 18px; }
  .c-ig small { display: block; margin-top: 10px; font-size: 13px; color: var(--text-soft); }
  .c-ig iframe { display: block; width: 100%; height: 470px; border: 0; border-radius: 14px; background: #fff; }
  @media (max-width: 899px) { .theme-toggle { display: none; } }
  html[data-theme="dark"] .c-head img { filter: brightness(1.6); }
</style>"""


def page(lang, path, title, main, extra="", scripts="", robots="index, follow"):
    t = L[lang]
    src = (ROOT / ("en/index.html" if lang == "en" else "index.html")).read_text(encoding="utf-8")
    version = re.search(r"styles\.css\?v=(\d+)", src).group(1)
    cookie = re.search(r'<div class="cookie-consent".*?\n</div>\n', src, re.S).group(0)
    url = f"https://huppelaud.eu{t['base']}/{path}"
    return f"""<!DOCTYPE html>
<!-- Generated by tools/build_campaign.py. Do not edit. -->
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{t['desc']}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">
<link rel="icon" type="image/png" href="/assets/images/favicon.png">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{t['desc']}">
<meta property="og:image" content="https://huppelaud.eu/assets/images/huppelaud-noortehakaton-fpv-prillid-og.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/styles.css?v={version}">
<link rel="stylesheet" href="/fundraiser.css?v={version}">
{STYLE}
<script>try{{var t=localStorage.getItem("theme");if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}</script>
<script src="/theme.js" defer></script>
</head>
<body>

<header class="c-head">
  <a href="{t['home']}"><img src="/assets/images/logo.svg" alt="Hüppelaud" width="108" height="30"></a>
  <a href="{t['other']}{path[3:]}" hreflang="{t['other_code']}" lang="{t['other_code']}">{t['other_name']}</a>
</header>

<main>
{main}{extra}</main>

<footer class="c-foot">
  <p>Hüppelaud MTÜ · Reg nr. 80651415 · Narva mnt 26, Tallinn<br><a href="mailto:tere@huppelaud.eu">tere@huppelaud.eu</a></p>
  <a href="{t['base']}/meist/">{t['about']}</a>
  <a href="{t['base']}/privaatsus/">{t['priv']}</a>
  <button type="button" data-cookie-settings>{t['cookies']}</button>
</footer>

{cookie}
<script src="/analytics.js?v={version}"></script>
{scripts.replace('VERSION', version)}
</body>
</html>
"""


def main():
    for lang, t in L.items():
        src = (ROOT / ("en/index.html" if lang == "en" else "index.html")).read_text(encoding="utf-8")
        block = re.search(r"[ \t]*<!-- fund:start.*?<!-- fund:end -->\n", src, re.S).group(0)
        block = block.replace('<h2 class="fr-title"', '<h1 class="fr-title"').replace("</h2>\n      </div>\n      <div class=\"fr-about\"", "</h1>\n      </div>\n      <div class=\"fr-about\"")
        sticky = re.search(r'<a class="fr-sticky".*?</a>\n', src).group(0)
        faq = "".join(f"    <details><summary>{q}</summary><p>{a}</p></details>\n" for q, a in t["faq"])
        extra = f'\n  <section class="c-faq">\n    <h2>{t["faq_title"]}</h2>\n{faq}  </section>\n'
        out = ROOT / t["base"].strip("/") / "10"
        (out / "aitah").mkdir(parents=True, exist_ok=True)
        (out / "index.html").write_text(
            page(lang, "10/", t["title"], block, extra + sticky, '<script src="/fundraiser.js?v=VERSION"></script>'),
            encoding="utf-8")
        ig_svg = re.search(r'<a href="https://www\.instagram\.com/huppelaud/"[^>]*>\s*(<svg.*?</svg>)', src, re.S).group(1)
        fb_svg = re.search(r'<a href="https://www\.facebook\.com/huppelaud/"[^>]*>\s*(<svg.*?</svg>)', src, re.S).group(1)
        social = (f'  <section class="c-social">\n    <h2>{t["social_title"]}</h2>\n    <p>{t["social_lead"]}</p>\n'
                  f'    <div class="c-social-links">\n      <a href="https://www.instagram.com/huppelaud/" target="_blank" rel="noopener noreferrer">{ig_svg} @huppelaud</a>\n'
                  f'      <a href="https://www.facebook.com/huppelaud/" target="_blank" rel="noopener noreferrer">{fb_svg} Facebook</a>\n    </div>\n'
                  f'    <div class="c-ig" id="igPreview" data-title="{t["ig_title"]}">\n      <button type="button" class="btn btn-primary" id="igLoad">{t["ig_btn"]}</button>\n      <small>{t["ig_note"]}</small>\n    </div>\n  </section>\n')
        thanks = f'  <section class="c-thanks">\n    <h1>{t["thanks_title"]}</h1>\n    <p>{t["thanks"]}</p>\n    <p><a class="btn btn-primary" href="{t["home"]}">{t["back"]}</a></p>\n  </section>\n' + social
        (out / "aitah" / "index.html").write_text(
            page(lang, "10/aitah/", t["thanks_title"] + " | Hüppelaud", thanks,
                 scripts='<script src="/thanks.js?v=VERSION"></script><script src="/social-feed.js?v=VERSION"></script>', robots="noindex"),
            encoding="utf-8")
        print("wrote", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
