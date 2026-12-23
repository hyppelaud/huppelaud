#!/usr/bin/env python3
"""Generate the standalone content pages (meist, hakatonid, osale, toeta) in ET and EN.
Run: python3 tools/build_pages.py   (then python3 tools/build_i18n.py is NOT needed for these)"""
import re, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
js = open(os.path.join(ROOT, 'script.js'), encoding='utf-8').read()
COOKIE_BANNER = {
    'et': '<div class="cookie-consent" id="cookieConsent" role="dialog" aria-live="polite" aria-label="Küpsiste nõusolek" hidden>\n  <p>Küpsised aitavad meil saiti parandada ja kampaaniat tulemuslikumalt korraldada. Vali ise, mida lubad. Valiku saad igal ajal muuta jaluse lingist Küpsiste seaded.</p>\n  <label class="cookie-opt"><input type="checkbox" id="cookieAnalytics"><span class="cookie-opt-text"><strong>Analüütika</strong><span>Google Analytics näitab meile, kui palju külastajaid meil käib ja mis neid huvitab.</span></span></label>\n  <label class="cookie-opt"><input type="checkbox" id="cookieMarketing"><span class="cookie-opt-text"><strong>Turundus</strong><span>Meta (Facebook ja Instagram) piksel mõõdab, kui hästi meie reklaamid toimivad, ja aitab neid õigetele inimestele näidata. Meta saab andmeid sinu külastuse ja toetussumma kohta, aga mitte nime ega muid isikuandmeid.</span></span></label>\n  <div class="cookie-consent-actions">\n    <button type="button" class="btn btn-ghost-blue" id="cookieDecline">Keeldun kõigest</button>\n    <button type="button" class="btn btn-ghost-blue" id="cookieSave">Salvesta valik</button>\n    <button type="button" class="btn btn-primary" id="cookieAccept">Nõustun kõigega</button>\n  </div>\n</div>\n',
    'en': '<div class="cookie-consent" id="cookieConsent" role="dialog" aria-live="polite" aria-label="Cookie consent" hidden>\n  <p>Cookies help us improve the site and run the campaign more effectively. Choose what you allow. You can change your choice any time with the Cookie settings link in the footer.</p>\n  <label class="cookie-opt"><input type="checkbox" id="cookieAnalytics"><span class="cookie-opt-text"><strong>Analytics</strong><span>Google Analytics shows us how many visitors we get and what interests them.</span></span></label>\n  <label class="cookie-opt"><input type="checkbox" id="cookieMarketing"><span class="cookie-opt-text"><strong>Marketing</strong><span>The Meta (Facebook and Instagram) pixel measures how well our ads work and helps show them to the right people. Meta receives data about your visit and donation amount, but not your name or other personal details.</span></span></label>\n  <div class="cookie-consent-actions">\n    <button type="button" class="btn btn-ghost-blue" id="cookieDecline">Decline all</button>\n    <button type="button" class="btn btn-ghost-blue" id="cookieSave">Save choice</button>\n    <button type="button" class="btn btn-primary" id="cookieAccept">Accept all</button>\n  </div>\n</div>\n',
}


def tr(key, lang):
    m = re.search(r'"%s": \{\s*et: "((?:[^"\\]|\\.)*)",\s*en: "((?:[^"\\]|\\.)*)"' % re.escape(key), js)
    return json.loads('"%s"' % m.group(1 if lang == 'et' else 2))
CSS_V = re.search(r'styles\.css\?v=(\d+)', open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()).group(1)
STRIPE = {'10': 'https://donate.stripe.com/cNi7sLb5tf2216i1AO7Zu03', '25': 'https://donate.stripe.com/eVqbJ15L9g66bKWa7k7Zu04', '100': 'https://donate.stripe.com/9B67sLflJaLMbKWfrE7Zu05'}
NAV = {'et': [('/meist/', 'Meist'), ('/hakatonid/', 'Häkatonid'), ('/osale/', 'Osale'), ('/toeta/', 'Toeta')],
       'en': [('/en/meist/', 'About us'), ('/en/hakatonid/', 'Hackathons'), ('/en/osale/', 'Take part'), ('/en/toeta/', 'Donate')]}
EVENTS = [
 ('Talvine Hüppelaud 2027', 'Winter Hüppelaud 2027', '25.-27. veebruar 2027', '25-27 February 2027', 'Estonian Business School, Tallinn', 'Estonian Business School, Tallinn'),
 ('Hüppelaud 2026 (10. kord)', 'Hüppelaud 2026 (10th edition)', '22.-25. juuli 2026', '22-25 July 2026', 'Sepikoja galerii, Tallinn', 'Sepikoja gallery, Tallinn'),
 ('Lumelaud 2026', 'Lumelaud 2026', '26.-28. veebruar 2026', '26-28 February 2026', 'Tallinn', 'Tallinn'),
 ('Hüppelaud 2025', 'Hüppelaud 2025', '3.-8. august 2025', '3-8 August 2025', 'Kuressaare Ametikool', 'Kuressaare Vocational School'),
 ('Lumelaud 2025', 'Lumelaud 2025', '26.-28. veebruar 2025', '26-28 February 2025', 'Vabamu, Tallinn', 'Vabamu, Tallinn'),
 ('Hüppelaud 2024', 'Hüppelaud 2024', '5.-9. august 2024', '5-9 August 2024', 'Viljandi Kutseõppekeskus', 'Viljandi Vocational Education Centre'),
 ('Hüppelaud 2023', 'Hüppelaud 2023', '30. juuli - 4. august 2023', '30 July - 4 August 2023', 'kood/Jõhvi', 'kood/Jõhvi'),
 ('Hüppelaud 2022', 'Hüppelaud 2022', '2022', '2022', 'PROTO Avastustehas, Tallinn', 'PROTO Discovery Factory, Tallinn'),
 ('Hüppelaud 2021', 'Hüppelaud 2021', '2021', '2021', 'Virtuaalne', 'Virtual'),
 ('Hüppelaud 2020', 'Hüppelaud 2020', '2020', '2020', 'Virtuaalne', 'Virtual'),
 ('Hüppelaud 2019', 'Hüppelaud 2019', '2019', '2019', 'Tehnopol, Tallinn', 'Tehnopol, Tallinn'),
 ('Hüppelaud 2018', 'Hüppelaud 2018', '2018', '2018', 'Lift99, Tallinn', 'Lift99, Tallinn'),
 ('Hüppelaud 2017', 'Hüppelaud 2017', '2017', '2017', 'Spark Makerlab, Tartu', 'Spark Makerlab, Tartu'),
]
def body_meist(l):
    ps = ''.join('<p>%s</p>\n    ' % tr('about.p%d' % i, l) for i in range(1, 7))
    more = ('<p><a href="/hakatonid/">Vaata kõiki häkatone</a> · <a href="/osale/">Kuidas osaleda</a> · <a href="/toeta/">Toeta Hüppelauda</a></p>' if l == 'et' else
            '<p><a href="/en/hakatonid/">See all hackathons</a> · <a href="/en/osale/">How to take part</a> · <a href="/en/toeta/">Support Hüppelaud</a></p>')
    contact = ('<h2>Võta ühendust</h2><p>Hüppelaud MTÜ, Narva mnt 26, Tallinn. Peakorraldaja Mihkel Annus: <a href="mailto:tere@huppelaud.eu">tere@huppelaud.eu</a></p>' if l == 'et' else
               '<h2>Get in touch</h2><p>Hüppelaud MTÜ, Narva mnt 26, Tallinn. Head organizer Mihkel Annus: <a href="mailto:tere@huppelaud.eu">tere@huppelaud.eu</a></p>')
    return ps + more + '\n    ' + contact
def body_hakatonid(l):
    i = 0 if l == 'et' else 1
    intro = ('<p>Hüppelaud on alates 2017. aastast toimuv noorte tehnoloogia- ja ettevõtlushäkaton. Suvine Hüppelaud kestab mitu päeva, talvine Lumelaud on lühem häkatoni-formaat. Allpool on kõik senised ja tulevased häkatonid.</p>' if l == 'et' else
             '<p>Hüppelaud has been Estonia\'s youth technology and entrepreneurship hackathon since 2017. The summer Hüppelaud runs for several days, while the winter Lumelaud is a shorter hackathon format. Below are all past and upcoming hackathons.</p>')
    rows = ''.join('<li><strong>%s</strong><br>%s · %s</li>\n      ' % (e[0 + i], e[2 + i], e[4 + i]) for e in EVENTS)
    nxt = ('<p>Registreerimine Talvisele Hüppelaud 2027-le algab varsti. <a href="/osale/">Loe, kuidas osaleda.</a></p>' if l == 'et' else
           '<p>Registration for Winter Hüppelaud 2027 opens soon. <a href="/en/osale/">Read how to take part.</a></p>')
    h = 'Tulevased ja varasemad häkatonid' if l == 'et' else 'Upcoming and past hackathons'
    return intro + '\n    <h2>%s</h2>\n    %s\n    <ul class="page-list">\n      %s</ul>' % (h, nxt, rows)
def body_osale(l):
    if l == 'et':
        return ('<p>Hüppelaual osalemiseks ei ole vaja varasemat tehnoloogia- ega ettevõtluskogemust, oma meeskonda või valmis ideed. Piisab uudishimust, pealehakkamisest ja soovist midagi ise ära teha.</p>'
                '\n    <h2>Kes saab osaleda?</h2><p>Hüppelaual osalevad 14-19-aastased noored üle Eesti.</p>'
                '\n    <h2>Mis toimub?</h2><p>Mõne päeva jooksul moodustavad noored meeskonnad, mõtlevad välja uusi tooteid ja ehitavad mentorite toel oma ideedest esimesed töötavad prototüübid.</p>'
                '\n    <h2>Järgmine häkaton</h2><p><strong>Talvine Hüppelaud 2027</strong>, 25.-27. veebruar 2027, Estonian Business School, Tallinn. Registreerimine algab varsti — jälgi meid <a href="https://www.instagram.com/huppelaud/" rel="noopener">Instagramis</a> või kirjuta <a href="mailto:tere@huppelaud.eu">tere@huppelaud.eu</a>.</p>'
                '\n    <p><a href="/hakatonid/">Kõik häkatonid</a> · <a href="/meist/">Mis on Hüppelaud?</a></p>')
    return ('<p>No previous technology or business experience, team or ready-made idea is needed to take part in Hüppelaud. Curiosity, initiative and the wish to make something yourself are enough.</p>'
            '\n    <h2>Who can take part?</h2><p>Hüppelaud is for 14-19-year-olds from all over Estonia.</p>'
            '\n    <h2>What happens?</h2><p>Over a few days, young people form teams, come up with new products and, with the help of mentors, build the first working prototypes of their ideas.</p>'
            '\n    <h2>Next hackathon</h2><p><strong>Winter Hüppelaud 2027</strong>, 25-27 February 2027, Estonian Business School, Tallinn. Registration opens soon — follow us on <a href="https://www.instagram.com/huppelaud/" rel="noopener">Instagram</a> or write to <a href="mailto:tere@huppelaud.eu">tere@huppelaud.eu</a>.</p>'
            '\n    <p><a href="/en/hakatonid/">All hackathons</a> · <a href="/en/meist/">What is Hüppelaud?</a></p>')
def body_toeta(l):
    if l == 'et':
        t = ['Kuni 31. jaanuarini 2027 kahekordistab Skaala investeerimisfond iga toetuse.', 'Ühe noore osalemine Hüppelaual maksab 200 €.', 'Sinu toetus on tulumaksusoodustusega — saad selle oma tuludeklaratsioonis maha arvata.']
        h2 = 'Vali summa'; per = 'Skaala toel'; cta = 'Toeta'
        more = '<p>Soovid anda muu summa või teha makse käsitsi? <a href="/#toeta">Ava toetuse kaart</a>. Küsimuste korral kirjuta <a href="mailto:tere@huppelaud.eu">tere@huppelaud.eu</a>.</p>'
        why = '<h2>Mida sinu toetus võimaldab?</h2>' + '<p>%s</p>' % tr('support.p2', 'et')
    else:
        t = ['Until 31 January 2027, the Skaala investment fund doubles every donation.', 'One participant\'s spot at Hüppelaud costs €200.', 'Your donation is tax-deductible — you can deduct it in your income tax return.']
        h2 = 'Choose an amount'; per = 'with Skaala\'s match'; cta = 'Donate'
        more = '<p>Want to give a different amount or pay manually? <a href="/en/#toeta">Open the donation card</a>. Questions: <a href="mailto:tere@huppelaud.eu">tere@huppelaud.eu</a>.</p>'
        why = '<h2>What your donation makes possible</h2>' + '<p>%s</p>' % tr('support.p2', 'en')
    tiers = ''.join('<a class="page-tier" href="%s" target="_blank" rel="noopener noreferrer"><strong>%s €</strong><span>= %d € %s</span><em>%s</em></a>\n      ' % (STRIPE[a], a, int(a) * 2, per, cta) for a in ('10', '25', '100'))
    return '<p>%s</p><p>%s</p><p>%s</p>\n    <h2>%s</h2>\n    <div class="page-tiers">\n      %s</div>\n    %s\n    %s' % (t[0], t[1], t[2], h2, tiers, more, why)
PAGES = {
 'meist': dict(body=body_meist, img='/assets/images/huppelaud-droonihakaton-fpv-prillid.jpg',
   et=('Meist: Mis on Hüppelaud? | Hüppelaud noortehäkaton', 'Mis on Hüppelaud?', 'Hüppelaud on alates 2017 toimuv noorte tehnoloogia- ja ettevõtlushäkaton: 14-19-aastased, mentorid, prototüübid. Loe meie loo ja eesmärkide kohta.'),
   en=('About us: What is Hüppelaud? | Youth hackathon in Estonia', 'What is Hüppelaud?', 'Hüppelaud is Estonia\'s youth technology and entrepreneurship hackathon since 2017: 14-19-year-olds, mentors, working prototypes. Read our story and goals.')),
 'hakatonid': dict(body=body_hakatonid, img='/assets/images/lumelaud-2027-mark.png',
   et=('Häkatonid: Hüppelaud ja Lumelaud 2017-2027', 'Häkatonid', 'Hüppelaua ja Lumelaua häkatonid 2017-2027: kuupäevad, asukohad ja järgmine Talvine Hüppelaud 25.-27. veebruaril 2027 Estonian Business Schoolis.'),
   en=('Hackathons: Hüppelaud and Lumelaud 2017-2027', 'Hackathons', 'Hüppelaud and Lumelaud hackathons 2017-2027: dates, locations and the next Winter Hüppelaud on 25-27 February 2027 at Estonian Business School.')),
 'osale': dict(body=body_osale, img='/assets/images/huppelaud-noortehakaton-meeskonnatoo-sulearvutid.jpg',
   et=('Osale Hüppelaual: noorte tehnoloogia- ja ettevõtlushäkaton', 'Osale Hüppelaual', 'Kuidas osaleda Hüppelaual? 14-19-aastastele noortele, varasem kogemus pole vajalik. Järgmine häkaton: Talvine Hüppelaud 25.-27.02.2027.'),
   en=('Take part in Hüppelaud: youth technology & entrepreneurship hackathon', 'Take part in Hüppelaud', 'How to take part in Hüppelaud? For 14-19-year-olds, no previous experience needed. Next hackathon: Winter Hüppelaud, 25-27 February 2027.')),
 'toeta': dict(body=body_toeta, img='/assets/images/fundraiser-card.jpg',
   et=('Toeta Hüppelauda: Skaala kahekordistab iga toetuse', 'Toeta Hüppelauda', 'Toeta Hüppelauda 31.01.2027 -ni: Skaala investeerimisfond kahekordistab iga toetuse. Ühe noore osalemine maksab 200 €. Toetus on tulumaksusoodustusega.'),
   en=('Support Hüppelaud: Skaala matches every donation', 'Support Hüppelaud', 'Support Hüppelaud until 31 January 2027: the Skaala investment fund doubles every donation. One participant\'s spot costs €200. Donations are tax-deductible.')),
}
STYLE = '''<style>
  .news-section { max-width: 720px; margin: 0 auto; padding: 90px 20px 60px; }
  .news-section h2 { font-size: 22px; line-height: 1.3; color: var(--blue); margin: 36px 0 14px; }
  .news-section p { font-size: 16px; line-height: 1.65; color: var(--text, rgba(0,0,0,0.8)); margin-bottom: 18px; }
  .news-section a { color: var(--blue); font-weight: 600; }
  .page-list { list-style: none; padding: 0; margin: 0; display: grid; gap: 12px; }
  .page-list li { background: var(--surface, #fff); border: 1px solid rgba(var(--ink, 0, 0, 0), 0.1); border-radius: 16px; padding: 14px 18px; font-size: 15px; line-height: 1.5; }
  .page-tiers { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; margin: 0 0 24px; }
  .page-tier { display: flex; flex-direction: column; align-items: center; gap: 4px; text-align: center; background: var(--blue-fill, #2F5ADE); color: #fff !important; border-radius: 20px; padding: 20px 8px; font-weight: 400 !important; }
  .page-tier strong { font-size: 24px; }
  .page-tier span { font-size: 12px; opacity: .9; }
  .page-tier em { font-style: normal; font-weight: 700; font-size: 13px; margin-top: 4px; }
  .site-links { display: flex; flex-wrap: wrap; gap: 8px 18px; justify-content: center; margin: 18px 0 8px; }
  .site-links a { color: inherit; font-weight: 600; font-size: 14px; }
  @media (max-width: 480px) { .page-tiers { grid-template-columns: minmax(0, 1fr); } }
</style>'''
def build(slug, l):
    p = PAGES[slug]; title, h1, desc = p[l]
    base = 'https://huppelaud.eu' + ('/en' if l == 'en' else '') + '/%s/' % slug
    et_u, en_u = 'https://huppelaud.eu/%s/' % slug, 'https://huppelaud.eu/en/%s/' % slug
    img = 'https://huppelaud.eu' + p['img']
    nav = ' '.join('<a href="%s">%s</a>' % (h, t) for h, t in NAV[l])
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc, "url": base, "inLanguage": l,
          "isPartOf": {"@id": "https://huppelaud.eu/#website"}, "primaryImageOfPage": {"@type": "ImageObject", "url": img}}
    lang_href, lang_name, lang_code = (('/en/%s/' % slug), 'In English', 'en') if l == 'et' else (('/%s/' % slug), 'Eesti keeles', 'et')
    home = '/' if l == 'et' else '/en/'
    footer_copy = '© 2026 Hüppelaud'
    cookie_html = COOKIE_BANNER[l]
    cookie_settings = 'Küpsiste seaded' if l == 'et' else 'Cookie settings'
    return f'''<!DOCTYPE html>
<html lang="{l}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{base}">
<link rel="alternate" hreflang="et" href="{et_u}">
<link rel="alternate" hreflang="en" href="{en_u}">
<link rel="alternate" hreflang="x-default" href="{en_u}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="icon" type="image/png" href="/assets/images/favicon.png">
<link rel="apple-touch-icon" href="/assets/images/apple-touch-icon.png">
<link rel="stylesheet" href="/styles.css?v={CSS_V}">
<script>try{{var t=localStorage.getItem("theme");if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}</script>
<script src="/theme.js" defer></script>
<meta property="og:type" content="website">
<meta property="og:site_name" content="Hüppelaud">
<meta property="og:locale" content="{'et_EE' if l == 'et' else 'en_GB'}">
<meta property="og:url" content="{base}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{img}">
<meta name="twitter:card" content="summary_large_image">
{STYLE}
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
</script>
</head>
<body>

<header class="hero" id="top">
  <nav class="navbar">
    <a href="{home}" class="logo" aria-label="Hüppelaud">
      <img src="/assets/images/logo.svg" alt="Hüppelaud">
    </a>
    <a class="lang-select" href="{lang_href}" hreflang="{lang_code}" lang="{lang_code}">{lang_name}</a>
  </nav>
  <div class="hero-content">
    <span class="badge badge-olive">Hüppelaud</span>
    <h1>{h1}</h1>
  </div>
</header>

<main>
  <section class="news-section">
    {p['body'](l)}
  </section>
</main>

<footer class="site-footer">
  <div class="footer-top">
    <img src="/assets/images/logo.svg" alt="Hüppelaud" class="footer-logo">
    <div class="footer-address">
      <p>Hüppelaud MTÜ</p>
      <p>Narva mnt 26, Tallinn, Eesti</p>
      <p>Reg nr. 80651415</p>
      <p><a href="mailto:tere@huppelaud.eu">tere@huppelaud.eu</a></p>
    </div>
  </div>
  <nav class="site-links" aria-label="Hüppelaud">{nav} <button type="button" class="link-btn" data-cookie-settings>{cookie_settings}</button></nav>
  <p class="footer-copy">{footer_copy}</p>
</footer>

{cookie_html}
<script src="/analytics.js?v=20270217"></script>
</body>
</html>
'''
for slug in PAGES:
    for l in ('et', 'en'):
        d = os.path.join(ROOT, *(['en'] if l == 'en' else []), slug)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(build(slug, l))
        print('wrote', os.path.relpath(d, ROOT))
