#!/usr/bin/env python3
"""Generate the standalone content pages (meist, hakatonid, osale, toeta) in ET and EN.
Run: python3 tools/build_pages.py   (then python3 tools/build_i18n.py is NOT needed for these)"""
import re, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
js = open(os.path.join(ROOT, 'script.js'), encoding='utf-8').read()
COOKIE_BANNER = {
    'et': '<div class="cookie-consent" id="cookieConsent" role="dialog" aria-live="polite" aria-label="Küpsiste nõusolek" hidden>\n  <p>Vali, mida lubad. Valiku saad igal ajal muuta jaluse lingist Küpsiste seaded. <a href="/privaatsus/">Privaatsuspoliitika</a></p>\n  <label class="cookie-opt"><input type="checkbox" id="cookieAnalytics"><span class="cookie-opt-text"><strong>Analüütika</strong><span>Google Analytics: külastuste statistika.</span></span></label>\n  <label class="cookie-opt"><input type="checkbox" id="cookieMarketing"><span class="cookie-opt-text"><strong>Turundus</strong><span>Meta piksel: reklaamide tulemuste mõõtmine. Nime ega kontakte Metale ei saadeta.</span></span></label>\n  <div class="cookie-consent-actions">\n    <button type="button" class="btn btn-ghost-blue" id="cookieDecline">Keeldun kõigest</button>\n    <button type="button" class="btn btn-ghost-blue" id="cookieSave">Salvesta valik</button>\n    <button type="button" class="btn btn-primary" id="cookieAccept">Nõustun kõigega</button>\n  </div>\n</div>\n',
    'en': '<div class="cookie-consent" id="cookieConsent" role="dialog" aria-live="polite" aria-label="Cookie consent" hidden>\n  <p>Choose what you allow. You can change it any time via Cookie settings in the footer. <a href="/en/privaatsus/">Privacy policy</a></p>\n  <label class="cookie-opt"><input type="checkbox" id="cookieAnalytics"><span class="cookie-opt-text"><strong>Analytics</strong><span>Google Analytics: visit statistics.</span></span></label>\n  <label class="cookie-opt"><input type="checkbox" id="cookieMarketing"><span class="cookie-opt-text"><strong>Marketing</strong><span>Meta pixel: ad performance measurement. No name or contact details are sent to Meta.</span></span></label>\n  <div class="cookie-consent-actions">\n    <button type="button" class="btn btn-ghost-blue" id="cookieDecline">Decline all</button>\n    <button type="button" class="btn btn-ghost-blue" id="cookieSave">Save choice</button>\n    <button type="button" class="btn btn-primary" id="cookieAccept">Accept all</button>\n  </div>\n</div>\n',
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
def body_privaatsus(l):
    if l == 'et':
        items = [
          ('Toetused (Stripe)', 'Nimi, e-posti aadress (kui sisestad), toetuse summa ja kuupäev, makse tehniline tunnus. Kaardiandmeid me ei näe.', 'Toetuse vastuvõtmine ja kinnitamine, raamatupidamine, tänamine.', 'Leping (art 6 lg 1 p b) ja õiguslik kohustus (p c, raamatupidamise seadus).', '7 aastat.'),
          ('Toetused pangaülekandega', 'Ülekandja nimi, konto number, summa, selgitus.', 'Toetuse vastuvõtmine ja raamatupidamine.', 'Õiguslik kohustus (art 6 lg 1 p c).', '7 aastat.'),
          ('Kampaania statistika', 'Toetuste arv ja summa ning maksete tehnilised tunnused (ilma nime ja kontaktideta).', 'Kogutud summa ja toetajate arvu näitamine veebilehel.', 'Õigustatud huvi (art 6 lg 1 p f): läbipaistvus toetajate ees.', 'Kampaania lõpuni ja kuni 7 päeva tehnilised tunnused.'),
          ('Häkatonile registreerumine', 'Osaleja nimi, vanus, kontaktandmed, kooli nimi, alaealise puhul vanema või hooldaja kontakt ja nõusolek, toitumispiirangud ja terviseandmed ainult siis, kui need on ürituse korralduseks vajalikud (vormil märgitud).', 'Osaleja registreerimine, ürituse korraldamine ja osalejatega suhtlemine.', 'Leping või lepingu eelnev samm (art 6 lg 1 p b), alaealise puhul vanema või hooldaja nõusolek (p a). Terviseandmed: selge nõusolek (art 9 lg 2 p a).', 'Kuni 12 kuud pärast üritust, välja arvatud kohustuslikud raamatupidamisandmed.'),
          ('Ürituse fotod ja videod', 'Üritusel tehtud pildid ja videod, millel osalejad on nähtavad.', 'Hüppelaua tutvustamine veebilehel ja sotsiaalmeedias.', 'Õigustatud huvi (art 6 lg 1 p f) ning alaealise puhul vanema või hooldaja nõusolek. Soovi korral eemaldame foto.', 'Kuni sa palud selle eemaldada.'),
          ('E-kirjad ja päringud', 'Nimi, e-posti aadress, sõnumi sisu.', 'Sinu päringule vastamine.', 'Õigustatud huvi (art 6 lg 1 p f) ja lepingu eelne samm.', 'Kuni 2 aastat pärast viimast kirja.'),
          ('Analüütika (Google Analytics)', 'Küpsise tunnus, lehtede vaatamine, seadme ja brauseri andmed, ligikaudne asukoht (IP anonüümistatakse).', 'Veebilehe kasutamise statistika.', 'Nõusolek (art 6 lg 1 p a ja elektroonilise side seaduse § 102).', 'Küpsised kuni 2 aastat, andmed Google Analyticus kuni 14 kuud.'),
          ('Turundus (Meta piksel)', 'Küpsise tunnus (_fbp), lehe vaatamine, toetusvormi vaatamine, Stripe\'i makselehele liikumine ja lõpetatud toetuse summa eurodes. Nime ja kontakte me Metale ei saada.', 'Reklaamide tulemuslikkuse mõõtmine ja reklaami näitamine sobivatele inimestele.', 'Nõusolek (art 6 lg 1 p a ja elektroonilise side seaduse § 102).', 'Küpsis 90 päeva, andmeid Metas hoitakse Meta tingimuste järgi.'),
        ]
        head = ('Andmekategooria', 'Millised andmed', 'Eesmärk', 'Õiguslik alus', 'Säilitamine')
        intro = '<p>Viimati uuendatud: 23. detsember 2026.</p>'
        sec = [
         ('Vastutav töötleja', '<p><strong>Hüppelaud MTÜ</strong>, registrikood 80651415, Narva mnt 26, Tallinn, Eesti. Kontakt: <a href="mailto:tere@huppelaud.eu">tere@huppelaud.eu</a>. Töötleme isikuandmeid isikuandmete kaitse üldmääruse (GDPR) ja Eesti isikuandmete kaitse seaduse järgi.</p>'),
         ('Milliseid andmeid, miks ja kui kaua me töötleme', '<p>Allpool on iga andmekategooria eesmärk, õiguslik alus ja säilitamisaeg.</p>%s'),
         ('Alaealised', '<p>Hüppelaual osalevad 14-19-aastased noored. Alla 18-aastase osaleja registreerimiseks küsime vanema või hooldaja nõusolekut ja kontaktandmeid. Vanem või hooldaja saab oma lapse andmed igal ajal vaadata, parandada ja kustutada, kirjutades aadressil <a href="mailto:tere@huppelaud.eu">tere@huppelaud.eu</a>.</p>'),
         ('Kellele me andmeid edastame', '<p>Andmetöötlejad, kes töötlevad andmeid meie nimel:</p><ul class="page-list"><li><strong>Stripe Payments Europe Ltd (Iirimaa)</strong>: kaardi- ja pangalingi maksed.</li><li><strong>Cloudflare, Inc.</strong>: veebilehe majutus ja kampaania statistika.</li><li><strong>Google Ireland Ltd</strong>: Google Analytics, ainult sinu nõusolekul.</li><li><strong>Meta Platforms Ireland Ltd</strong>: Meta piksel, ainult sinu nõusolekul.</li></ul><p>Lisaks edastame andmeid raamatupidajale ja ametiasutustele, kui seadus seda nõuab. Andmeid ei müü me kellelegi.</p>'),
         ('Edastamine väljapoole Euroopa Majanduspiirkonda', '<p>Stripe, Cloudflare, Google ja Meta kuuluvad USA ettevõtete gruppi ning andmeid võidakse töödelda USAs. Edastamise aluseks on Euroopa Komisjoni 2023. aasta kohane piisavusotsus ELi ja USA andmekaitseraamistiku (Data Privacy Framework) kohta ning vajaduse korral Euroopa Komisjoni standardlepingu klauslid. Soovi korral saadame vastava teabe.</p>'),
         ('Küpsised', '<p>Analüütika- ja turundusküpsised on vabatahtlikud ja neid ei seata enne sinu nõusolekut. Saad valida kummagi eraldi ja oma valiku igal ajal muuta või tagasi võtta jaluse lingist <strong>Küpsiste seaded</strong>. Tagasivõtmisel kustutame vastavad küpsised. Nõusoleku tagasivõtmine ei mõjuta varasema töötlemise seaduslikkust.</p><p>Instagrami postitused laetakse alles siis, kui vajutad vastavale nupule, ja siis ühendub sinu brauser Instagramiga.</p>'),
         ('Sinu õigused', '<p>Sul on õigus: tutvuda oma andmetega, neid parandada, kustutada, töötlemist piirata, andmeid üle kanda, esitada töötlemisele vastuväide ja nõusolek igal ajal tagasi võtta. Kirjuta meile <a href="mailto:tere@huppelaud.eu">tere@huppelaud.eu</a>, vastame ühe kuu jooksul. Kui sa ei ole meie vastusega rahul, saad kaebuse esitada Andmekaitse Inspektsioonile (<a href="https://www.aki.ee" rel="noopener">aki.ee</a>, info@aki.ee).</p>'),
         ('Muudatused', '<p>Uuendame seda poliitikat vajaduse korral. Kehtiv versioon on alati sellel lehel.</p>'),
        ]
        back = '<p><a href="/">Tagasi avalehele</a></p>'
    else:
        items = [
          ('Donations (Stripe)', 'Name, email address (if entered), donation amount and date, technical payment ID. We never see card details.', 'Receiving and confirming the donation, accounting, thanking you.', 'Contract (Art. 6(1)(b)) and legal obligation (Art. 6(1)(c), Accounting Act).', '7 years.'),
          ('Donations by bank transfer', 'Sender name, account number, amount, payment reference.', 'Receiving the donation and accounting.', 'Legal obligation (Art. 6(1)(c)).', '7 years.'),
          ('Campaign statistics', 'Number and amount of donations and technical payment IDs (no name or contact details).', 'Showing the amount raised and number of donors on the website.', 'Legitimate interest (Art. 6(1)(f)): transparency towards donors.', 'Until the campaign ends; technical IDs for up to 7 days.'),
          ('Hackathon registration', 'Participant name, age, contact details, school, for minors the parent or guardian\'s contact and consent, dietary needs and health information only where needed to run the event (marked on the form).', 'Registering participants, organising the event and communicating with participants.', 'Contract or pre-contractual steps (Art. 6(1)(b)); for minors, parent or guardian consent (Art. 6(1)(a)). Health data: explicit consent (Art. 9(2)(a)).', 'Up to 12 months after the event, except mandatory accounting records.'),
          ('Event photos and videos', 'Pictures and videos from events in which participants are visible.', 'Presenting Hüppelaud on the website and social media.', 'Legitimate interest (Art. 6(1)(f)) and, for minors, parent or guardian consent. We remove a photo on request.', 'Until you ask us to remove it.'),
          ('Emails and enquiries', 'Name, email address, message content.', 'Replying to your enquiry.', 'Legitimate interest (Art. 6(1)(f)) and pre-contractual steps.', 'Up to 2 years after the last message.'),
          ('Analytics (Google Analytics)', 'Cookie ID, pages viewed, device and browser data, approximate location (IP is anonymised).', 'Website usage statistics.', 'Consent (Art. 6(1)(a) and Estonian Electronic Communications Act § 102).', 'Cookies up to 2 years, data in Google Analytics up to 14 months.'),
          ('Marketing (Meta pixel)', 'Cookie ID (_fbp), page views, donation form views, going to Stripe\'s payment page and the amount (in euros) of a completed donation. We do not send your name or contact details to Meta.', 'Measuring ad performance and showing ads to suitable people.', 'Consent (Art. 6(1)(a) and Estonian Electronic Communications Act § 102).', 'Cookie 90 days; data at Meta is kept under Meta\'s terms.'),
        ]
        head = ('Data category', 'Data', 'Purpose', 'Legal basis', 'Retention')
        intro = '<p>Last updated: 23 December 2026.</p>'
        sec = [
         ('Data controller', '<p><strong>Hüppelaud MTÜ</strong>, registry code 80651415, Narva mnt 26, Tallinn, Estonia. Contact: <a href="mailto:tere@huppelaud.eu">tere@huppelaud.eu</a>. We process personal data under the General Data Protection Regulation (GDPR) and the Estonian Personal Data Protection Act.</p>'),
         ('What data we process, why and for how long', '<p>Below are the purpose, legal basis and retention period for each category of data.</p>%s'),
         ('Minors', '<p>Hüppelaud participants are 14-19 years old. To register a participant under 18, we ask for a parent or guardian\'s consent and contact details. A parent or guardian can view, correct and delete their child\'s data at any time by writing to <a href="mailto:tere@huppelaud.eu">tere@huppelaud.eu</a>.</p>'),
         ('Who we share data with', '<p>Processors acting on our behalf:</p><ul class="page-list"><li><strong>Stripe Payments Europe Ltd (Ireland)</strong>: card and bank-link payments.</li><li><strong>Cloudflare, Inc.</strong>: website hosting and campaign statistics.</li><li><strong>Google Ireland Ltd</strong>: Google Analytics, only with your consent.</li><li><strong>Meta Platforms Ireland Ltd</strong>: Meta pixel, only with your consent.</li></ul><p>We also share data with our accountant and public authorities where the law requires. We do not sell data.</p>'),
         ('Transfers outside the European Economic Area', '<p>Stripe, Cloudflare, Google and Meta belong to groups of US companies, and data may be processed in the USA. Transfers rely on the European Commission\'s 2023 adequacy decision for the EU-US Data Privacy Framework and, where needed, the Commission\'s standard contractual clauses. We can send you the relevant details on request.</p>'),
         ('Cookies', '<p>Analytics and marketing cookies are optional and are not set before you consent. You can choose each separately and change or withdraw your choice at any time with the <strong>Cookie settings</strong> link in the footer. When you withdraw, we delete the matching cookies. Withdrawing consent does not affect the lawfulness of earlier processing.</p><p>Instagram posts load only after you press the button, and your browser then connects to Instagram.</p>'),
         ('Your rights', '<p>You have the right to access your data, have it corrected or deleted, restrict processing, data portability, object to processing and withdraw consent at any time. Write to <a href="mailto:tere@huppelaud.eu">tere@huppelaud.eu</a>; we reply within one month. If you are not satisfied with our reply, you can lodge a complaint with the Estonian Data Protection Inspectorate (<a href="https://www.aki.ee" rel="noopener">aki.ee</a>, info@aki.ee).</p>'),
         ('Changes', '<p>We update this policy when needed. The current version is always on this page.</p>'),
        ]
        back = '<p><a href="/en/">Back to home</a></p>'
    cards = ''.join('<li><strong>%s</strong><br>%s<br><em>%s:</em> %s<br><em>%s:</em> %s<br><em>%s:</em> %s</li>' % (i[0], i[1], head[2], i[2], head[3], i[3], head[4], i[4]) for i in items)
    table = '<ul class="page-list">%s</ul>' % cards
    out = intro
    for h, t in sec:
        out += '\n    <h2>%s</h2>%s' % (h, (t % table) if '%s' in t else t)
    return out + '\n    ' + back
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
 'privaatsus': dict(body=body_privaatsus, img='/assets/images/fundraiser-card.jpg',
   et=('Privaatsuspoliitika: Hüppelaud', 'Privaatsuspoliitika', 'Kuidas Hüppelaud MTÜ töötleb isikuandmeid ja küpsiseid: toetused, Stripe, Google Analytics ja Meta piksel. Sinu õigused ja kontakt.'),
   en=('Privacy policy: Hüppelaud', 'Privacy policy', 'How Hüppelaud MTÜ handles personal data and cookies: donations, Stripe, Google Analytics and the Meta pixel. Your rights and contact.')),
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
    privacy_href = '/privaatsus/' if l == 'et' else '/en/privaatsus/'
    privacy_label = 'Privaatsuspoliitika' if l == 'et' else 'Privacy policy'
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
  <nav class="site-links" aria-label="Hüppelaud">{nav} <a href="{privacy_href}">{privacy_label}</a> <button type="button" class="link-btn" data-cookie-settings>{cookie_settings}</button></nav>
  <p class="footer-copy">{footer_copy}</p>
</footer>

{cookie_html}
<script src="/analytics.js?v=20270222"></script>
</body>
</html>
'''
for slug in PAGES:
    for l in ('et', 'en'):
        d = os.path.join(ROOT, *(['en'] if l == 'en' else []), slug)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(build(slug, l))
        print('wrote', os.path.relpath(d, ROOT))
