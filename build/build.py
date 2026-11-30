# -*- coding: utf-8 -*-
"""Convert the HT UP Election 2027 prototype to Live Hindustan (Khabar DS)."""
import re, sys, colorsys, tinycss2
sys.path.insert(0, '/sessions/dreamy-friendly-cannon/mnt/outputs/build')
from i18n import BOUNDED, RAW, NAMES, DISTRICTS, SEATS
import json as _json
PARTY_LOGOS=_json.load(open('/sessions/dreamy-friendly-cannon/mnt/outputs/build/party_logos.json'))

SRC = '/sessions/dreamy-friendly-cannon/mnt/uploads/up-election-2027.html'
SNIP = '/sessions/dreamy-friendly-cannon/mnt/.remote-plugins/plugin_01K4ohwyGxmYjTJhNJtzKrBL/skills/lh-khabar-design/snippets/'
OUT = '/sessions/dreamy-friendly-cannon/mnt/outputs/lh-up-election-2027.html'
html = open(SRC, encoding='utf-8').read()

# ---------- split ----------
css = html[html.index('<style>')+7: html.index('</style>')]
body = html[html.index('<body>')+6: html.index('<script>')]
js = html[html.index('<script>')+8: html.rindex('</script>')]

# ---------- Khabar tokens ----------
TOK = {
 'khabar-50':'#FFF5F5','khabar-100':'#FFCDD2','khabar-200':'#EF9A9A','khabar-300':'#E57373','khabar-400':'#D75050',
 'khabar-500':'#C63030','khabar-600':'#B71C1C','khabar-700':'#9E1414','khabar-800':'#851010','khabar-900':'#6B0C0C',
 'ink-900':'#0F1A2E','ink-700':'#374151','ink-500':'#6B7280','ink-300':'#9CA3AF','ink-100':'#E5E7EB',
 'card':'#FFFFFF','surface-raised':'#F3F4F2','line':'#E5E7EB','line-strong':'#D1D5DB',
 'success-600':'#2E7D32','success-100':'#E8F5E9','warning-600':'#F57F17','warning-100':'#FFFDE7',
 'info-600':'#0277BD','info-100':'#E1F5FE',
}

def hex_rgb(h):
    h = h.lstrip('#')
    if len(h) in (3, 4): h = ''.join(c*2 for c in h)
    a = int(h[6:8], 16)/255 if len(h) == 8 else 1
    return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4)), a

def token_for(h):
    (r, g, b), a = hex_rgb(h)
    hh, l, s = colorsys.rgb_to_hls(r, g, b); hue = hh*360
    if a < 1:
        return None  # translucent handled by caller
    cyan = 160 <= hue <= 215 and s > 0.35
    warm = 25 <= hue <= 60 and s > 0.5
    if l >= 0.995: return 'card'
    if warm:
        if l > 0.85: return 'warning-100'
        if l > 0.5: return 'warning-600'
        return 'ink-900'
    if hue < 12 or hue > 345:
        if s > 0.5 and l < 0.6: return 'khabar-600'
    if cyan and l < 0.7:
        if l < 0.32: return 'ink-900'   # HT used very dark teal as its ink
        if l < 0.5: return 'khabar-600'
        return 'khabar-400'
    if l >= 0.965: return 'surface-raised' if l < 0.985 else 'card'
    if l >= 0.9: return 'khabar-50' if (cyan and s > 0.6) else 'surface-raised'
    if l >= 0.84: return 'line'
    if l >= 0.75: return 'line-strong'
    if l >= 0.6: return 'ink-300'
    if l >= 0.4: return 'ink-500'
    if l >= 0.25: return 'ink-700'
    return 'ink-900'

def css_color(m):
    h = m.group(0)
    (r, g, b), a = hex_rgb(h)
    if a < 1:
        l = colorsys.rgb_to_hls(r, g, b)[1]
        if l < 0.3: return 'var(--scrim-28)' if a < 0.2 else 'var(--overlay-soft)'
        return 'var(--line)'
    return f'var(--{token_for(h)})'

HEX = re.compile(r'#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b')

# ---------- CSS: drop HT chrome + fonts, re-token ----------
sheet = tinycss2.parse_stylesheet(css, skip_comments=True, skip_whitespace=True)
DROP = re.compile(r'\.ht-|(^|[\s,])\.top\b|\.footer\b|^\s*:root\s*$')
def keep_rule(rule):
    if rule.type == 'at-rule' and rule.lower_at_keyword == 'font-face': return False
    if rule.type == 'qualified-rule':
        sel = tinycss2.serialize(rule.prelude).strip()
        parts = [p for p in sel.split(',') if not DROP.search(p)]
        if not parts: return False
        rule.prelude = tinycss2.parse_component_value_list(','.join(parts))
    return True
def walk(rules):
    out = []
    for r in rules:
        if r.type in ('whitespace', 'comment'): continue
        if r.type == 'at-rule' and r.content is not None and r.lower_at_keyword in ('media', 'supports'):
            inner = tinycss2.parse_rule_list(r.content, skip_comments=True, skip_whitespace=True)
            inner = walk(inner)
            if not inner: continue
            out.append('@' + r.at_keyword + tinycss2.serialize(r.prelude) + '{' + '\n'.join(inner) + '}')
            continue
        if not keep_rule(r): continue
        out.append(tinycss2.serialize([r]))
    return out
src_css = '\n'.join(walk(sheet))

src_css = src_css.replace('/**/', '').replace('"Noto Serif",', '')
src_css = src_css.replace('var(--paper)', 'var(--card)')
for old, new in [('--cyan', '--khabar-600'), ('--bright', '--khabar-500'), ('--pale', '--khabar-50'),
                 ('--wash', '--surface-raised'), ('--navy', '--ink-900'), ('--muted', '--ink-700')]:
    src_css = src_css.replace(f'var({old})', f'var({new})')
src_css = re.sub(r'var\(--ink\)', 'var(--ink-900)', src_css)
src_css = src_css.replace('rgba(3,14,19,.94)', 'var(--scrim-86)').replace('rgba(255,255,255,.94)', 'var(--card)')
src_css = re.sub(r'\b(white)\b(?=\s*[;}!])', 'var(--card)', src_css)
src_css = HEX.sub(css_color, src_css)
# typography
src_css = re.sub(r'"Noto Serif",\s*Georgia,\s*"Times New Roman",\s*serif|Georgia,\s*"Times New Roman",\s*serif|Georgia,\s*serif', 'var(--font-devanagari)', src_css)
src_css = re.sub(r'system-ui,\s*-apple-system,\s*BlinkMacSystemFont,\s*"Segoe UI",\s*sans-serif|system-ui,\s*sans-serif', 'var(--font-body)', src_css)
src_css = re.sub(r'font-weight:\s*(5[5-9]\d|6[0-4]\d)', 'font-weight:500', src_css)
src_css = re.sub(r'font-weight:\s*(6[5-9]\d|[7-9]\d\d)', 'font-weight:700', src_css)
src_css = re.sub(r'font:\s*(?:6[5-9]\d|[7-9]\d\d)\s', 'font:700 ', src_css)
src_css = re.sub(r'font:\s*(?:5[5-9]\d|6[0-4]\d)\s', 'font:500 ', src_css)
src_css = re.sub(r'letter-spacing:\s*-\s*\.?\d*\.?\d+em', 'letter-spacing:0', src_css)
src_css = re.sub(r'font-style:\s*italic', 'font-style:normal', src_css)
# radius
def rad(m):
    v = int(m.group(1))
    if v <= 5: return 'var(--radius-sm)'
    if v <= 10: return 'var(--radius-md)'
    return 'var(--radius-lg)'
src_css = re.sub(r'(?<=border-radius:)(\d+)px(?=\s*[;}])', rad, src_css)
src_css = src_css.replace('border-radius:50px', 'border-radius:var(--radius-full)')
# shadows -> tokens (cards flat; overlays keep depth)
src_css = re.sub(r'box-shadow:0 12px 50px [^;}]+', 'box-shadow:var(--shadow-xl)', src_css)
src_css = re.sub(r'box-shadow:0 10px 25px [^;}]+', 'box-shadow:var(--shadow-lg)', src_css)
src_css = re.sub(r'box-shadow:0 8px 18px [^;}]+', 'box-shadow:var(--shadow-md)', src_css)
src_css = re.sub(r'box-shadow:0 [1-3]px [38]px [^;}]+', 'box-shadow:var(--shadow-xs)', src_css)

# ---------- snippet chrome ----------
hdr = open(SNIP+'web-header.html', encoding='utf-8').read()
ftr = open(SNIP+'web-footer.html', encoding='utf-8').read()
hdr_css = hdr[hdr.index('<style>')+7: hdr.index('</style>')]
ftr_css = ftr[ftr.index('<style>')+7: ftr.index('</style>')]
hdr_html = hdr[hdr.index('<header class="site-header"'): hdr.index('</header>')+9]
ftr_html = ftr[ftr.index('<footer class="ftrMain"'): ftr.index('</footer>')+9]
# requested content swaps only: election highlight in category nav, active state on it
hdr_html = hdr_html.replace('<a class="category-link active" href="/" lang="hi">होम</a>', '<a class="category-link" href="/" lang="hi">होम</a>')
hdr_html = hdr_html.replace('<a class="category-link highlight" href="/sports/football/fifa-world-cup">FIFA 2026</a>',
                            '<a class="category-link highlight" href="#/elections/assembly/uttar-pradesh/2027/" lang="hi" aria-current="page">यूपी चुनाव 2027</a>')

# masthead logo: team-supplied file (lh-logo-desk.avif → trimmed 580px webp, embedded)
_lw,_lsrc = open('/sessions/dreamy-friendly-cannon/mnt/outputs/build/lh_logo.txt').read().split('|',1)
_lw,_lh = _lw.split('x')
hdr_html = hdr_html.replace('<img src="https://www.livehindustan.com/static-content/1y/lh/img/lh-logo-desk.webp" alt="लाइव हिन्दुस्तान" width="580" height="120">',
                            f'<img src="{_lsrc}" alt="लाइव हिन्दुस्तान" width="{_lw}" height="{_lh}">')
notice = '''<div class="ticker" aria-label="ब्रेकिंग न्यूज़">
    <div class="page-wrap">
      <div class="ticker-label"><span class="ticker-dot" aria-hidden="true"></span>BREAKING</div>
      <div class="ticker-items">
        <div class="ticker-track"><a href="https://www.livehindustan.com/uttar-pradesh/news" lang="hi"><span class="ticker-tag">#यूपी चुनाव 2027</span>उत्तर प्रदेश में मतदाता सूची का पुनरीक्षण शुरू, 16 दिसंबर तक दर्ज होंगी आपत्तियां</a><a href="https://www.livehindustan.com/uttar-pradesh/news" lang="hi"><span class="ticker-tag">#मतदाता सूची</span>पहली बार वोट देने वाले युवाओं के पंजीकरण के लिए पूरे प्रदेश में विशेष शिविर</a><a href="https://www.livehindustan.com/uttar-pradesh/news" lang="hi"><span class="ticker-tag">#चुनाव आयोग</span>मुख्य चुनाव आयुक्त ने कहा, यूपी विधानसभा चुनाव समय पर होंगे</a><a href="https://www.livehindustan.com/uttar-pradesh/news" lang="hi"><span class="ticker-tag">#राजनीति</span>कांग्रेस ने यूपी विधानसभा चुनाव के लिए 181 सीटें मांगीं</a><a href="https://www.livehindustan.com/uttar-pradesh/news" lang="hi"><span class="ticker-tag">#चुनाव आयोग</span>राजनीतिक दलों को मिलेगी खोजने योग्य मतदाता सूची</a></div>
        <div class="ticker-track" aria-hidden="true"><a tabindex="-1" href="https://www.livehindustan.com/uttar-pradesh/news" lang="hi"><span class="ticker-tag">#यूपी चुनाव 2027</span>उत्तर प्रदेश में मतदाता सूची का पुनरीक्षण शुरू, 16 दिसंबर तक दर्ज होंगी आपत्तियां</a><a tabindex="-1" href="https://www.livehindustan.com/uttar-pradesh/news" lang="hi"><span class="ticker-tag">#मतदाता सूची</span>पहली बार वोट देने वाले युवाओं के पंजीकरण के लिए पूरे प्रदेश में विशेष शिविर</a><a tabindex="-1" href="https://www.livehindustan.com/uttar-pradesh/news" lang="hi"><span class="ticker-tag">#चुनाव आयोग</span>मुख्य चुनाव आयुक्त ने कहा, यूपी विधानसभा चुनाव समय पर होंगे</a><a tabindex="-1" href="https://www.livehindustan.com/uttar-pradesh/news" lang="hi"><span class="ticker-tag">#राजनीति</span>कांग्रेस ने यूपी विधानसभा चुनाव के लिए 181 सीटें मांगीं</a><a tabindex="-1" href="https://www.livehindustan.com/uttar-pradesh/news" lang="hi"><span class="ticker-tag">#चुनाव आयोग</span>राजनीतिक दलों को मिलेगी खोजने योग्य मतदाता सूची</a></div>
      </div>
    </div>
  </div>'''

new_body = ('\n<a href="#main" class="skip-link skip" id="skip">मुख्य सामग्री पर जाएँ</a>\n' + hdr_html + '\n' + notice +
            '\n<main class="wrap" id="main" tabindex="-1"></main>\n' + ftr_html +
            '\n<dialog id="dialog" aria-labelledby="dialog-title"></dialog><div class="sr" aria-live="polite" id="announce"></div>\n')

# ---------- JS ----------
# remove HT header behaviour; keep htCalendar (used by schedule)
a = js.index("const htDate=document.getElementById('ht-nav-date');")
b = js.index("const announcementTime=")
js = js[:a] + "const htCalendar=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Kolkata',year:'numeric',month:'2-digit',day:'2-digit'});\n\n" + js[b:]

# places: Hindi display name, English kept as search alias; districts in Hindi
def place(m):
    en, dist, num, hi = m.group(1), m.group(2), m.group(3), m.group(4)
    return f"['{hi}','{DISTRICTS.get(dist, dist)}',{num},'{en}']"
js = re.sub(r"\['([^'\]]+)','([^'\]]+)',(\d+),'([^'\]]+)'\]", place, js)
# schedule seat names
blk_a = js.index('const stateScheduleSamples='); blk_b = js.index('const scheduleMapPhaseColors')
blk = js[blk_a:blk_b]
for en, hi in SEATS.items(): blk = blk.replace(f"'{en}'", f"'{hi}'")
js = js[:blk_a] + blk + js[blk_b:]
for en, hi in NAMES.items(): js = js.replace(f"'{en}'", f"'{hi}'")

# news + video data (Hindi, LH links, no third-party images)
LH_UP = 'https://www.livehindustan.com/uttar-pradesh/news'
LH_EL = 'https://www.livehindustan.com/elections/upcoming-elections-in-india'
news_hi = [
 ('मतदाता सूची','उत्तर प्रदेश में मतदाता सूची का पुनरीक्षण शुरू','बूथ स्तर की टीमों ने विधानसभा चुनाव से पहले मतदाता रिकॉर्ड की जांच शुरू की और मसौदा सूची जारी की गई।'),
 ('मतदाता पंजीकरण','उत्तर प्रदेश में मतदाता पंजीकरण के लिए विशेष शिविर','अभियान में पात्र निवासियों के पंजीकरण के लिए पूरे प्रदेश में तय दिन रखे गए हैं।'),
 ('चुनाव की तैयारी','मुख्य चुनाव आयुक्त ने कहा, यूपी विधानसभा चुनाव समय पर होंगे','ज्ञानेश कुमार ने चुनाव कार्यक्रम और जनगणना के साथ उसके तालमेल पर बात की।'),
 ('2022 आर्काइव','आंकड़ों में उत्तर प्रदेश चुनाव 2022','सीटों के आंकड़े और पिछले विधानसभा चुनाव से नतीजों की तुलना।'),
]
sn_a = js.index('const stateNews='); sn_b = js.index('\n', sn_a)
dates = re.findall(r'"date":"([\d-]+)"', js[sn_a:sn_b]); imgs = re.findall(r'"image":(\d)', js[sn_a:sn_b])
items = ','.join('{"url":"%s","date":"%s","tag":"%s","title":"%s","summary":"%s","image":%s}' % (LH_UP, d, t, ti, su, im)
                 for (t, ti, su), d, im in zip(news_hi, dates, imgs))
js = js[:sn_a] + 'const stateNews={"uttar-pradesh":[' + items + ']};' + js[sn_b:]

pb_a = js.index('const politicsBriefs=['); pb_b = js.index('const electionColumns=')
js = js[:pb_a] + '''const politicsBriefs=[
 {date:'2026-11-06',author:'लाइव हिन्दुस्तान टीम',image:1,
  title:'चुनाव आयोग ने छह राज्यों और केंद्र शासित प्रदेशों में मतदाता सूची पुनरीक्षण के निर्देश दिए',
  summary:'इस अभियान में चार राज्य और दो केंद्र शासित प्रदेश शामिल हैं। मसौदा सूची 30 नवंबर को जारी होनी थी।',url:'%s'},
 {date:'2026-11-05',author:'लाइव हिन्दुस्तान टीम',image:0,
  title:'उत्तर प्रदेश में युवा मतदाताओं के पंजीकरण के लिए अभियान की तैयारी',
  summary:'अधिकारी मौजूदा मतदाता सूचियों का मिलान करेंगे और पहली बार वोट देने वाले पात्र युवाओं तक पहुंचने के लिए शिक्षण संस्थानों के साथ काम करेंगे।',url:'%s'},
 {date:'2026-10-15',author:'लाइव हिन्दुस्तान टीम',image:2,
  title:'राजनीतिक दलों को मिलेगी खोजने योग्य मतदाता सूची',
  summary:'चुनाव अधिकारियों को मान्यता प्राप्त दलों के साथ खोजने योग्य मसौदा और अंतिम सूची साझा करने के निर्देश दिए गए। डिजिटल प्रतियों में मतदाताओं की तस्वीरें नहीं होंगी।',url:'%s'},
];
''' % (LH_EL, LH_UP, LH_EL) + js[pb_b:]

clips = ['मतदाता सूची में अपना नाम जांचें','वोटर आईडी कार्ड के लिए आवेदन कैसे करें','वोटर हेल्पलाइन ऐप की पूरी जानकारी',
         '1950 हेल्पलाइन से मतदाताओं को कैसे मदद मिलती है','पहली बार मतदाता के रूप में पंजीकरण','व्हाट्सऐप पर चुनाव आयोग के अपडेट कैसे पाएं']
for en, hi in zip(['Check your name on the electoral roll','How to apply for a voter ID card','A guide to the Voter Helpline app',
                   'How the 1950 helpline can help voters','Registering to vote for the first time','How to follow ECI updates on WhatsApp'], clips):
    js = js.replace(f"'{en}'", f"'{hi}'")
for en, hi in [('Akhilesh Yadav on the UP election and the Congress alliance','यूपी चुनाव और कांग्रेस गठबंधन पर अखिलेश यादव'),
               ('Akhilesh Yadav discusses seat-sharing in Uttar Pradesh','उत्तर प्रदेश में सीट बंटवारे पर अखिलेश यादव'),
               ('How to check the electoral roll and find your polling station','मतदाता सूची जांचें और अपना मतदान केंद्र खोजें'),
               ('From verifying your name on the voter roll to casting your ballot','मतदाता सूची में नाम जांचने से लेकर वोट डालने तक'),
               ('How the BJP won Uttar Pradesh in 2022','2022 में भाजपा ने उत्तर प्रदेश कैसे जीता'),
               ("tag:'HTLS 2026'","tag:'साक्षात्कार'"),("tag:'Voter guide · ECI'","tag:'मतदाता गाइड · चुनाव आयोग'"),("tag:'2022 results · HT'","tag:'2022 के नतीजे'"),
               ('How to check your name on the voter list','मतदाता सूची में अपना नाम कैसे देखें'),
               ('Congress seeks 181 seats for the Uttar Pradesh Assembly election','कांग्रेस ने यूपी विधानसभा चुनाव के लिए 181 सीटें मांगीं')]:
    js = js.replace(en, hi)

# third-party images out -> token placeholders (rule: livehindustan.com images only)
js = js.replace("const partyLogoSource='https://www.joinpolitics.in/assets/img/parties/';", "const partyLogoSource='';")
js = re.sub(r"const external=p\.asset\?`<img[^`]*`:'';", "const external='';", js)
js = re.sub(r"\$\{photo\?`<img[^`]*`:''\}", '', js)
js = re.sub(r'<img src="\$\{esc\(story\.portrait\)\}"[^>]*>', '', js)
js = re.sub(r'<img width="480" height="270"[^>]*>', '', js)
js = re.sub(r'<img src="\$\{esc\(editor\.portrait\)\}"[^>]*>', '', js)
js = re.sub(r"\n\s*<figcaption>File photo · Bhubaneswar, 2014 · <a [^\n]*</figcaption>", '', js)
js = re.sub(r"https://www\.hindustantimes\.com/[^'\"`\s]*", LH_UP, js)
js = js.replace("const officialNews='" + LH_UP + "';", "const officialNews='" + LH_EL + "';")
js = js.replace("href=\"${officialNews}/${s.id}-assembly-election\"", 'href="' + LH_UP + '"')
js = re.sub(r" <a href=\"https://www\.joinpolitics\.in/credits\.php\"[^>]*>Party logo credits</a>\.", '', js)
js = js.replace("<span class=\"election-video-youtube\">${playMark} Video on YouTube</span>", "<span class=\"election-video-youtube\">${playMark} यूट्यूब वीडियो</span>")
# HT-only sections out of the LH page: editors (HT desk) + HT columns; keep "In the news"
js = js.replace(" editorsSection()+spotlightSection(s)+videosSection(s);", " spotlightSection(s)+videosSection(s);")
cs_a = js.index('function columnsAndNewsSection(current){')
cs_b = js.index('const electionShortClips=')
js = js[:cs_a] + '''function columnsAndNewsSection(current){
 const headlines=stateNews[current.id];
 const headline=story=>`<a class="politics-headline" href="${esc(story.url)}" target="_blank" rel="noopener">${esc(story.title)}</a>`;
 return `<section class="section" id="in-the-news" aria-labelledby="in-the-news-title">
  <div class="sectionhead"><h2 class="section-title" id="in-the-news-title">${sectionTitle('In the news')}</h2></div>
  <div class="news-editorial">
   <div class="politics-headlines">${headlines.map(story=>`<div class="politics-headline-group">${headline(story)}</div>`).join('')}</div>
  </div>
 </section>`;
}

''' + js[cs_b:]
js = re.sub(r"\nconst electionColumns=\[.*?\n\];\n", '\n', js, flags=re.S)

# dates in Hindi (Latin digits)
js = js.replace("new Intl.DateTimeFormat('en-US',{month:'short',day:'numeric',year:'numeric',timeZone:'UTC'})",
                "new Intl.DateTimeFormat('hi-IN-u-nu-latn',{month:'long',day:'numeric',year:'numeric',timeZone:'UTC'})")
js = js.replace("new Intl.DateTimeFormat('en-US',{day:'numeric',month:'short',year:'numeric',timeZone:'UTC'})",
                "new Intl.DateTimeFormat('hi-IN-u-nu-latn',{day:'numeric',month:'long',year:'numeric',timeZone:'UTC'})")
js = js.replace("new Intl.DateTimeFormat('en-US',{weekday:'long',day:'numeric',month:'short',year:'numeric',timeZone:'UTC'})",
                "new Intl.DateTimeFormat('hi-IN-u-nu-latn',{weekday:'long',day:'numeric',month:'long',year:'numeric',timeZone:'UTC'})")
js = js.replace("' | HT Atlas'", "' | लाइव हिन्दुस्तान'")
js = js.replace("'Assembly Elections')+", "'विधानसभा चुनाव')+")
js = js.replace("label:'UP',", "label:'यूपी',")
js = js.replace("General:'#", "'सामान्य':'#")
# raw template fragments first, then bounded tokens (longest first)
missing = []
for en, hi in RAW:
    if en not in js: missing.append(en)
    js = js.replace(en, hi)
for en in sorted(BOUNDED, key=len, reverse=True):
    hi = BOUNDED[en]
    pat = re.compile(r"(?<=['\">`])" + re.escape(en) + r"(?=['\"<`])")
    js = pat.sub(hi, js)
POST = [
 ('<span>30 sec read <span', '<span>30 सेकंड में पढ़ें <span'),
 ('<span class="seat-side-cm">Chief Minister <a', '<span class="seat-side-cm">मुख्यमंत्री <a'),
 (". Chief Minister as of 22 November 2026.</p>", "। मुख्यमंत्री की जानकारी 22 नवंबर 2026 तक की है।</p>"),
 ("</strong> Dates, filing records and results are illustrative.</div>", "</strong> तारीखें, नामांकन रिकॉर्ड और नतीजे उदाहरण के लिए हैं।</div>"),
 ("<label>Issue <select", "<label>मुद्दा <select"),
 ("Official contesting list awaited. These illustrative profiles are for design review.", "उम्मीदवारों की आधिकारिक सूची का इंतजार है। ये उदाहरण प्रोफाइल डिजाइन समीक्षा के लिए हैं।"),
 ('<span class="maptag">Schematic map</span>', '<span class="maptag">योजनाबद्ध नक्शा</span>'),
 ('Seat groups use the <a', 'सीटों के समूह इन पर आधारित हैं: <a'),
 ('"snapshot-source">Source: <a', '"snapshot-source">स्रोत: <a'),
 ('"snapshot-source">Sources: <a', '"snapshot-source">स्रोत: <a'),
 ('</a> and <a', '</a> और <a'),
 ('`:\'\'}. मुख्यमंत्री', '`:\'\'}। मुख्यमंत्री'),
 ("Status reflects each filing. Final candidate status is shown separately.", "स्थिति हर नामांकन के हिसाब से है। उम्मीदवार की अंतिम स्थिति अलग से दिखाई गई है।"),
 ('>View sample</button>', '>नमूना देखें</button>'),
 ("'View seat'", "'सीट देखें'"),
 ("${newsVisual(index%4,{url:'https://i.ytimg.com/vi/'+id+'/hqdefault.jpg'})}", "${newsVisual(index%4,null)}"),
 ("> Yes</label>", "> हां</label>"), ("> No</label>", "> नहीं</label>"),
 ("'Category'", "'श्रेणी'"), ("'नाम A–Z'", "'नाम (अ–ज्ञ)'"),
 ("'The candidate list becomes available after publication.'", "'सूची जारी होने के बाद उम्मीदवार यहां दिखेंगे।'"),
 ("This sample demonstrates how filing records and revisions are presented.", "यह नमूना दिखाता है कि नामांकन रिकॉर्ड और संशोधन कैसे दिखाए जाते हैं।"),
 ('<label class="share-fallback">Copy comment<textarea', '<label class="share-fallback">टिप्पणी कॉपी करें<textarea'),
]
for en, hi in POST:
    if en not in js: missing.append('POST ' + en)
    js = js.replace(en, hi)
# ---- map widget: no default seat; state stats (from the voting-history data) until a seat is picked ----
MAP_PATCH = [
 ("return r.state.data.find(seat=>seat.id===r.query.get('seat'))||r.state.data[0];",
  "return r.state.data.find(seat=>seat.id===r.query.get('seat'))||null;"),
 ("document.querySelector('.side .constituency-preview').innerHTML=details(s,selected);",
  "document.querySelector('.side').outerHTML=sidePanel(s,selected);"),
 ("main.querySelector('.side .constituency-preview').innerHTML=details(s,selectedMapSeat(r));",
  "main.querySelector('.side').outerHTML=sidePanel(s,selectedMapSeat(r));"),
 (" if(item.dataset.follow){toggleFollow(r,item);return;}",
  " if(item.hasAttribute('data-state-summary')){\n   const q=Object.fromEntries(r.query);delete q.seat;\n   history.replaceState(null,'',href(r.state,'','',q));\n   repaintMap(route());\n   main.querySelector('.side')?.focus({preventScroll:true});\n   live.textContent=r.state.name+' के चुनावी आंकड़े दिखाए गए';\n   return;\n }\n if(item.dataset.follow){toggleFollow(r,item);return;}"),
]
for en, hi in MAP_PATCH:
    if en not in js: missing.append('MAP ' + en)
    js = js.replace(en, hi)
js, n = re.subn(r'<aside class="side"[^>]*><div class="constituency-preview">\$\{details\(s,selected\)\}</div></aside>', '${sidePanel(s,selected)}', js)
if not n: missing.append('MAP aside')
side_fn = r'''
function sidePanel(s,selected){
 if(selected)return `<aside class="side" aria-label="चुनी गई सीट" tabindex="-1">
  <button type="button" class="side-back" data-state-summary>← ${esc(s.name)} के आंकड़े</button>
  <div class="constituency-preview">${details(s,selected)}</div></aside>`;
 const year=selectedAssemblyYear(s);
 return `<aside class="side is-state" aria-label="${esc(s.name)} विधानसभा चुनाव ${year} के आंकड़े" tabindex="-1">${stateSummary(s,year)}</aside>`;
}
function stateSummary(s,year){
 const rows=assemblyResultRows(s,year);
 const majority=Math.floor(s.seats/2)+1;
 const gov=year===2022?governmentHistory[s.id]:null;
 const colorFor=p=>electionPartyColors[p.short]||'#9CA3AF';
 let ruling=[], opposition=[], rulingName='', rulingNote='', oppNote='';
 if(gov){
  for(const party of rows){
   const supported=gov.support[party.short]||0;
   if(supported)ruling.push({...party,seats:supported});
   if(party.seats>supported)opposition.push({...party,seats:party.seats-supported});
  }
  rulingName=gov.name; rulingNote=`मुख्यमंत्री ${esc(gov.cm)}`;
  const alliances=[...new Set(opposition.map(p=>p.alliance).filter(Boolean))];
  oppNote=alliances.length?alliances.join(', ')+' और अन्य':'';
 }else{
  const [lead,...rest]=rows;
  ruling=[lead];
  const others=s.seats-rows.reduce((t,p)=>t+p.seats,0);
  opposition=[...rest,...(others>0?[{short:'अन्य',seats:others}]:[])];
  rulingName=lead.name||lead.short; rulingNote=lead.seats>=majority?'पूर्ण बहुमत':'सबसे बड़ा दल';
 }
 const sum=list=>list.reduce((t,p)=>t+p.seats,0);
 const rulingSeats=sum(ruling), oppSeats=s.seats-rulingSeats;
 const history=electionHistory[s.id];
 const facts=year===2022?`<dl class="state-sum-facts">
   <div><dt>मतदाता</dt><dd>${(history.electors/1e7).toFixed(2)} करोड़</dd></div>
   <div><dt>मतदान केंद्र</dt><dd>${history.stations.toLocaleString('en-IN')}</dd></div>
   <div><dt>उम्मीदवार</dt><dd>${history.candidates.toLocaleString('en-IN')}</dd></div>
   <div><dt>मतदान के चरण</dt><dd>${history.phases}</dd></div></dl>`:'';
 const bar=`<div class="state-sum-bar" aria-hidden="true">${[...ruling,...opposition].map(p=>`<span style="width:${p.seats/s.seats*100}%;background:${colorFor(p)}"></span>`).join('')}<i style="left:${majority/s.seats*100}%"></i></div>`;
 return `<div class="state-summary">
  <div><div class="eyebrow">विधानसभा चुनाव ${year}</div><h3>${esc(s.name)}</h3><p class="state-sum-context">${s.seats} सीटें · बहुमत के लिए ${majority}</p></div>
  ${bar}
  <div class="state-sum-side is-ruling">
   <div class="state-sum-side-head"><div><span class="state-sum-label">सत्ता पक्ष</span><strong>${esc(rulingName)}</strong><span class="state-sum-side-note">${rulingNote}</span></div>
    <span class="state-sum-total"><strong>${rulingSeats}</strong>सीटें</span></div>
  </div>
  <div class="state-sum-side is-opposition">
   <div class="state-sum-side-head"><div><span class="state-sum-label">विपक्ष और अन्य</span>${oppNote?`<span class="state-sum-side-note">${esc(oppNote)}</span>`:''}</div>
    <span class="state-sum-total"><strong>${oppSeats}</strong>सीटें</span></div>
  </div>
  ${stateRatingRow(s)}
  ${facts}
  <p class="state-sum-hint">किसी सीट की जानकारी के लिए नक्शे पर उसे चुनें</p>
 </div>`;
}
'''
js = js.replace('\nfunction constituencyCardMap(', side_fn + 'function constituencyCardMap(', 1)

# ---- Janta ki rai: visual report card + state overall rating ----
or_a = js.index('function opinionRatings(state){'); or_b = js.index('function opinionSection(state){')
js = js[:or_a] + r'''const ratingBand=v=>v>=4?['बहुत अच्छा','good']:v>=3.5?['अच्छा','good']:v>=2.5?['औसत','avg']:['खराब','poor'];
function ratingRing(v){
 const c=2*Math.PI*26, f=Math.max(0,Math.min(1,v/5));
 return `<svg class="rating-ring" viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="26" class="ring-track"/><circle cx="32" cy="32" r="26" class="ring-value" stroke-dasharray="${(c*f).toFixed(1)} ${c.toFixed(1)}" transform="rotate(-90 32 32)"/></svg><span class="rating-ring-value" aria-hidden="true">${v.toFixed(1)}</span>`;
}
function ratingGauge(v){
 const len=Math.PI*80, f=Math.max(0,Math.min(1,v/5));
 return `<svg class="rating-gauge" viewBox="0 0 200 110" aria-hidden="true"><path d="M20 100 A80 80 0 0 1 180 100" class="gauge-track"/><path d="M20 100 A80 80 0 0 1 180 100" class="gauge-value" stroke-dasharray="${(len*f).toFixed(1)} ${len.toFixed(1)}"/></svg>`;
}
function stateRatingSummary(state){
 const ballots=[];
 for(let number=1;number<=state.seats;number++){
  const ballot=seatActivity(state,{id:String(number)}).ballot;
  if(validRatings(ballot))ballots.push(ballot);
 }
 const total=ballots.length, sample=!total;
 const issues=issueNames.map((name,index)=>{
  const value=sample?2.8+((state.seats+index*7)%15)/10
   :ballots.reduce((sum,ballot)=>sum+ballot.ratings[index],0)/total;
  const pct=sample?Math.round(Math.min(92,Math.max(8,(value-2)*40)))
   :Math.round(100*ballots.filter(ballot=>ballot.ratings[index]>=4).length/total);
  return {name,value,pct,index};
 });
 const overall=issues.reduce((sum,issue)=>sum+issue.value,0)/issues.length;
 return {overall,total,sample,issues};
}
function opinionRatings(state){
 const r=stateRatingSummary(state);
 const responseCount=r.total.toLocaleString('en-IN')+' जवाब';
 const [label,tone]=ratingBand(r.overall);
 const basis=r.sample?'नमूना डेटा पर आधारित':`<strong>${r.total.toLocaleString('en-IN')}</strong> लोगों की राय पर आधारित`;
 const cards=r.issues.map(issue=>{
  const [l,t]=ratingBand(issue.value);
  return `<li class="rating-card tone-${t}">
   <span class="rating-card-icon">${opinionIcon(issue.index)}</span>
   <div class="rating-card-body"><h4>${esc(issue.name)}</h4><span class="rating-badge">${l}</span></div>
   <div class="rating-ring-wrap" role="img" aria-label="${esc(issue.name)}: 5 में से ${issue.value.toFixed(1)}, ${l}">${ratingRing(issue.value)}</div>
  </li>`;
 }).join('');
 return {
  summary:`${state.name} · ${state.seats.toLocaleString('en-IN')} सीटें · ${r.sample?'नमूना डेटा':responseCount+' इस ब्राउज़र में'}`,
  panel:`<div class="rating-report" data-opinion-ratings>
   <div class="rating-report-grid">
    <div class="rating-overall tone-${tone}">
     <h4>कुल रेटिंग</h4>
     <div class="rating-gauge-wrap" role="img" aria-label="${esc(state.name)} की कुल रेटिंग 5 में से ${r.overall.toFixed(1)}, ${label}">${ratingGauge(r.overall)}
      <p class="rating-overall-value" aria-hidden="true"><strong>${r.overall.toFixed(1)}</strong><span>/5</span></p></div>
     <span class="rating-badge">${label}</span>
     <p class="rating-overall-note">${basis}</p>
    </div>
    <ul class="rating-cards">${cards}</ul>
   </div>
  </div>`
 };
}

''' + js[or_b:]
js = js.replace("main.querySelector('[data-opinion-ratings]').outerHTML=panel;",
                "main.querySelector('[data-opinion-ratings]').outerHTML=panel;\n    const stateSide=main.querySelector('.side.is-state');\n    if(stateSide)stateSide.outerHTML=sidePanel(state,null);")
# overall public rating inside the map's state widget
js = js.replace("  ${winner}\n  ${bar}", "  ${winner}\n  ${stateRatingRow(s)}\n  ${bar}")
js = js.replace("function stateSummary(s,year){", r'''function stateRatingRow(s){
 const r=stateRatingSummary(s), [label,tone]=ratingBand(r.overall);
 return `<a class="state-sum-rating tone-${tone}" href="${href(s,'','',{section:'janta-ki-rai'})}" data-jump="janta-ki-rai">
  <span class="state-sum-label">जनता की कुल रेटिंग</span>
  <span class="state-sum-rating-value"><strong>${r.overall.toFixed(1)}</strong>/5</span>
  <span class="rating-badge">${label}</span></a>`;
}
function stateSummary(s,year){''', 1)

# ---- Public Speaks: avatar + like/dislike on each card ----
pf_a = js.index('function publicFeedbackCards(state){'); pf_b = js.index('\n}\n', pf_a) + 3
js = js[:pf_a] + r'''const feedbackAvatarTones=['politics','business','entertainment','sports','technology','international'];
const feedbackSamplePortraits=[3,6,9,4,11];
function feedbackPortrait(entry,i){
 if(entry.id.startsWith('pf-sample-'))return feedbackSamplePortraits[Number(entry.id.slice(10))]??i%12;
 let h=0;for(const ch of String(entry.name||entry.id))h=(h*31+ch.codePointAt(0))>>>0;
 return h%12;
}
function feedbackMugshot(entry,i){
 const n=feedbackPortrait(entry,i), left=(n%4)*100/3, top=Math.floor(n/4)*50;
 return `<span class="candidate-portrait feedback-mugshot" style="background-position:${left}% ${top}%" aria-hidden="true"></span>`;
}
const feedbackReactionKey=state=>'ht-elections-2027-public-feedback-reactions-'+state.id;
function feedbackReactions(state){
 const key=feedbackReactionKey(state);
 if(publicFeedbackSession.has(key))return publicFeedbackSession.get(key);
 try{return JSON.parse(localStorage.getItem(key))||{};}catch{return {};}
}
function saveFeedbackReactions(state,reactions){
 const key=feedbackReactionKey(state);
 try{localStorage.setItem(key,JSON.stringify(reactions));}catch{publicFeedbackSession.set(key,reactions);}
}
function feedbackInitials(name){
 return String(name||'').trim().split(/\s+/).slice(0,2).map(word=>[...word][0]||'').join('');
}
const thumbUp='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 10v12"/><path d="M15 5.88 14 10h5.83a2 2 0 0 1 1.92 2.56l-2.33 8A2 2 0 0 1 17.5 22H4a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2h2.76a2 2 0 0 0 1.79-1.11L12 2a3.13 3.13 0 0 1 3 3.88Z"/></svg>';
const thumbDown='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M17 14V2"/><path d="M9 18.12 10 14H4.17a2 2 0 0 1-1.92-2.56l2.33-8A2 2 0 0 1 6.5 2H20a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-2.76a2 2 0 0 0-1.79 1.11L12 22a3.13 3.13 0 0 1-3-3.88Z"/></svg>';
function publicFeedbackCards(state){
 const entries=publicFeedbackEntries(state).map((entry,i)=>({likes:0,dislikes:0,...entry,id:entry.id||'pf-local-'+i}));
 const samples=publicFeedbackSamples.map(([name,feedback],i)=>({
  id:'pf-sample-'+i,name,feedback,location:state.data[i]?.name||state.name,
  likes:[48,31,27,19,36][i]||12,dislikes:[3,5,2,4,1][i]||1
 }));
 const reactions=feedbackReactions(state);
 return [...entries,...samples].slice(0,publicFeedbackCardCount).map((entry,i)=>{
  const mine=reactions[entry.id]||'';
  const likes=entry.likes+Number(mine==='like'), dislikes=entry.dislikes+Number(mine==='dislike');
  const tone=feedbackAvatarTones[i%feedbackAvatarTones.length];
  return `<figure class="panel public-feedback-card">
   <figcaption class="feedback-author">${feedbackMugshot(entry,i)}
    <span><strong>${esc(entry.name)}</strong><span>${esc(entry.location)}</span></span></figcaption>
   <blockquote>${esc(entry.feedback)}</blockquote>
   <div class="feedback-actions" role="group" aria-label="${esc(entry.name)} की राय पर प्रतिक्रिया">
    <button type="button" class="feedback-reaction" data-feedback-reaction="like" data-feedback-id="${esc(entry.id)}" aria-pressed="${mine==='like'}" aria-label="पसंद, ${likes}">${thumbUp}<span class="reaction-label">पसंद</span><span class="reaction-count">${likes}</span></button>
    <button type="button" class="feedback-reaction" data-feedback-reaction="dislike" data-feedback-id="${esc(entry.id)}" aria-pressed="${mine==='dislike'}" aria-label="नापसंद, ${dislikes}">${thumbDown}<span class="reaction-label">नापसंद</span><span class="reaction-count">${dislikes}</span></button>
   </div>
  </figure>`;
 }).join('');
}
''' + js[pf_b:]
js = js.replace("savePublicFeedback(state,{name:draft.name,...draft.response});",
                "savePublicFeedback(state,{id:'pf-'+Date.now(),name:draft.name,likes:0,dislikes:0,...draft.response});")
js = js.replace(" if(item.hasAttribute('data-state-summary')){", r''' if(item.dataset.feedbackReaction&&r.state){
   const reactions=feedbackReactions(r.state), id=item.dataset.feedbackId, choice=item.dataset.feedbackReaction;
   reactions[id]=reactions[id]===choice?'':choice;
   saveFeedbackReactions(r.state,reactions);
   const track=main.querySelector('#public-feedback-track'), left=track.scrollLeft;
   track.innerHTML=publicFeedbackCards(r.state);
   track.scrollLeft=left;
   track.querySelector(`[data-feedback-id="${CSS.escape(id)}"][data-feedback-reaction="${choice}"]`)?.focus({preventScroll:true});
   live.textContent=reactions[id]?(choice==='like'?'पसंद दर्ज हुई':'नापसंद दर्ज हुई'):'प्रतिक्रिया हटाई गई';
   return;
 }
 if(item.hasAttribute('data-state-summary')){''', 1)

# ---- Poll results redesign + Rate-your-constituency widget beside the poll ----
pr_a = js.index('function partyPollResults(state,options,vote,sessionOnly){'); pr_b = js.index('\n}\n', pr_a) + 3
js = js[:pr_a] + r'''const infoIcon='<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/></svg>';
function partyPollResults(state,options,vote,sessionOnly){
 const shares=samplePartyShares(state,options,vote);
 const total=shares.reduce((sum,party)=>sum+party.votes,0);
 const rows=shares.map(party=>{
  const share=total?100*party.votes/total:0;
  const color=electionPartyColors[party.short]||'#9CA3AF';
  const mine=party.id===vote;
  return `<li class="poll-row${mine?' is-mine':''}">
   <span class="poll-row-party">${partyResponseLogo(party)}<span>${esc(party.short)}</span>${mine?'<span class="poll-choice-marker">आपकी पसंद</span>':''}</span>
   <span class="poll-row-bar" aria-hidden="true"><span style="width:${share.toFixed(2)}%;background:${color}"></span></span>
   <strong>${share.toFixed(2)}%</strong>
  </li>`;
 }).join('');
 return `<div class="poll-result" data-party-poll-results aria-labelledby="poll-results-title">
  <h3 tabindex="-1" id="poll-results-title">पाठकों का मूड: कौन सी पार्टी आगे</h3>
  <p class="poll-sub">पोल में हिस्सा लेने वाले पाठकों की पसंद (${total.toLocaleString('en-IN')} वोट)</p>
  <ul class="poll-rows" aria-label="दलों का वोट शेयर">${rows}</ul>
  <div class="poll-foot">
   <p>${infoIcon}<span>ये आंकड़े पाठकों की ऑनलाइन वोटिंग पर आधारित हैं। यह कोई आधिकारिक सर्वे या एग्जिट पोल नहीं है। ${sessionOnly?'आपका वोट इस सत्र के लिए सेव है।':'आपका वोट इसी ब्राउज़र में सेव है।'}</span></p>
   <button type="button" class="secondary" data-poll-reset>पोल रीसेट करें</button>
  </div>
 </div>`;
}
function rateSeatStatus(state,seat){
 if(!seat)return '<p class="rate-status">रेटिंग देने के लिए पहले अपनी सीट चुनें</p>';
 const ballot=seatActivity(state,seat).ballot;
 if(!validRatings(ballot))return `<p class="rate-status">${esc(seat.name)} के लिए आपने अभी रेटिंग नहीं दी है</p>`;
 const avg=ballot.ratings.reduce((a,b)=>a+b,0)/ballot.ratings.length;
 const [label,tone]=ratingBand(avg);
 return `<p class="rate-status rate-status-done tone-${tone}">आपकी रेटिंग <strong>${avg.toFixed(1)}/5</strong> <span class="rating-badge">${label}</span></p>`;
}
function rateSeatWidget(state,seatId=''){
 const followed=followedSeats().find(item=>item.key===activeMySeat&&item.state===state);
 const id=seatId||(followed?.seat.index!=null?followed.seat.id:'');
 const seat=state.data.find(x=>x.id===id)||null;
 const rated=seat&&validRatings(seatActivity(state,seat).ballot);
 const options=[...state.data].sort((a,b)=>a.name.localeCompare(b.name,'hi'))
  .map(x=>`<option value="${x.id}"${x.id===id?' selected':''}>${esc(x.name)} (${x.number})</option>`).join('');
 return `<section class="panel rate-widget" data-rate-widget aria-labelledby="rate-widget-title">
  <h3 id="rate-widget-title">अपनी सीट को रेटिंग दें</h3>
  <p class="poll-sub">इन ${issueNames.length} मुद्दों पर अपनी विधानसभा सीट को 1 से 5 के बीच रेटिंग दें</p>
  <label class="rate-select-label" for="rate-seat-select">अपनी विधानसभा सीट चुनें</label>
  <select id="rate-seat-select" data-rate-seat-select><option value="">सीट चुनें</option>${options}</select>
  <div data-rate-status>${rateSeatStatus(state,seat)}</div>
  <button class="primary rate-widget-cta" type="button" data-rate="${seat?seatKey(state,seat):''}" aria-haspopup="dialog"${seat?'':' disabled'}>${rated?'रेटिंग बदलें':'रेटिंग दें'} →</button>
  <p class="rate-hint">मोबाइल नंबर सत्यापित करने के बाद रेटिंग दर्ज होती है</p>
 </section>`;
}
''' + js[pr_b:]
js = js.replace("  <div class=\"opinion-panels\">\n   ${panel}\n   ${partyPollSection(state)}\n  </div>",
                "  <div class=\"opinion-panels\">\n   ${panel}\n   <div class=\"opinion-pair\">${partyPollSection(state)}${rateSeatWidget(state)}</div>\n  </div>")
js = js.replace("    if(stateSide)stateSide.outerHTML=sidePanel(state,null);",
                "    if(stateSide)stateSide.outerHTML=sidePanel(state,null);\n    const rateWidget=main.querySelector('[data-rate-widget]');\n    if(rateWidget)rateWidget.outerHTML=rateSeatWidget(state,seat.id);")
js = js.replace(" if(e.target.hasAttribute('data-schedule-seat')){", r''' if(e.target.hasAttribute('data-rate-seat-select')){
   const state=route().state, seat=state.data.find(x=>x.id===e.target.value)||null;
   const widget=e.target.closest('[data-rate-widget]'), cta=widget.querySelector('[data-rate]');
   widget.querySelector('[data-rate-status]').innerHTML=rateSeatStatus(state,seat);
   cta.disabled=!seat;
   cta.dataset.rate=seat?seatKey(state,seat):'';
   cta.textContent=(seat&&validRatings(seatActivity(state,seat).ballot)?'रेटिंग बदलें':'रेटिंग दें')+' →';
   return;
 }
 if(e.target.hasAttribute('data-schedule-seat')){''', 1)

# ---- remove the "How UP voted" section; its data lives on in the map widget ----
for en, hi in [(" votingHistory(s)+\n", ""),
               ("   main.querySelector('.election-history').outerHTML=votingHistory(s,year);\n", ""),
               ("const historyLink=href(state,'','',{section:'historical-result'});", "const historyLink=href(state,'','',{section:'map'});"),
               ('data-jump="historical-result"', 'data-jump="map"')]:
    if en not in js: missing.append('HIST ' + en)
    js = js.replace(en, hi)

# ---- My constituency dashboard: consistent stats strip, rating rings, poll bars, portraits ----
ms_a = js.index('function mySeatDashboard({key,state,seat}){'); ms_b = js.index('\n}\n', ms_a) + 3
js = js[:ms_a] + r"""function seatPartyTile(party){
 if(!party)return '';
 if(electionPartyColors[party.short])return partyLogo(party);
 return `<span class="seat-party-tile" style="background:${party.color||'#E5E7EB'};color:${party.accent||'#0F1A2E'}" aria-hidden="true">${esc(party.short)}</span>`;
}
function seatVoteTracker(data,year){
 const colorOf=p=>electionPartyColors[p?.short]||'#374151';
 const w=Number(data.incumbentShare), ru=Number(data.runnerShare), rest=Math.max(0,100-w-ru);
 return `<div class="vote-tracker my-seat-vote-tracker" role="img" aria-label="${year} वोट शेयर: ${esc(data.incumbent.party.short)} ${w}%, ${esc(data.runnerUp.party.short)} ${ru}%, अन्य ${rest.toFixed(1)}%">
  <div class="vote-tracker-bar" aria-hidden="true"><span style="width:${w}%;background:${colorOf(data.incumbent.party)}"></span><span style="width:${ru}%;background:${colorOf(data.runnerUp.party)}"></span></div>
  <ul class="vote-tracker-legend" aria-hidden="true">
   <li><i style="background:${colorOf(data.incumbent.party)}"></i>${esc(data.incumbent.party.short)} <strong>${w}%</strong></li>
   <li><i style="background:${colorOf(data.runnerUp.party)}"></i>${esc(data.runnerUp.party.short)} <strong>${ru}%</strong></li>
   <li><i class="is-rest"></i>अन्य <strong>${rest.toFixed(1)}%</strong></li>
  </ul></div>`;
}
function mySeatDashboard({key,state,seat}){
 const hasProfile=seat.index!=null;
 const sample=hasProfile?constituencySample(state,seat):null;
 const candidates=hasProfile?contestantList(state).filter(person=>person.seat===seat):[];
 const ballot=seatActivity(state,seat).ballot;
 const hasRatings=validRatings(ballot);
 const ratings=hasRatings?ballot.ratings:hasProfile?constituencyRatingAverages(seat,null):null;
 const poll=samplePartyShares(state,partyPollOptions(state),null,seat.number);
 const date=isScheduled()&&hasProfile?dayFor(seat):'इंतजार';
 const na='<b>—</b><span>उपलब्ध नहीं</span>';
 const mla=sample?.incumbent;
 const runner=sample?.runnerUp;
 const personStat=(label,person,share)=>`<div class="stat my-seat-person">${person?portrait(person):''}<div><span class="my-seat-stat-label">${label}</span><strong>${person?esc(person.name):'उपलब्ध नहीं'}</strong>${person?`<small>${esc(person.party.name)}</small><span class="my-seat-share">${share}%<small> वोट शेयर</small></span>`:''}</div></div>`;
 const numStat=(value,label)=>`<div class="stat"><b>${value}</b><span>${label}</span></div>`;
 const stats=`<p class="my-seat-context">सीट ${seat.number}${hasProfile?` · ${esc(seat.district)} · ${esc(seat.category)}`:''} · 2022 चुनाव · उदाहरण के आंकड़े</p>
  <div class="my-seat-stats">
   ${personStat('विजेता · मौजूदा विधायक',mla,sample?.incumbentShare)}
   ${personStat('उपविजेता',runner,sample?.runnerShare)}
   ${numStat(sample?sample.electors.toLocaleString('en-IN'):'—','कुल मतदाता')}
   ${numStat(sample?sample.stations.toLocaleString('en-IN'):'—','मतदान केंद्र')}
   ${numStat(sample?sample.turnout+'%':'—','2022 मतदान प्रतिशत')}
  </div>`;
 const people=candidates.length?`<ul class="my-seat-people">${candidates.map(person=>`<li><a href="${href(state,'candidates',person.id)}">${portrait(person)}<span><strong>${esc(person.name)}</strong><small>${esc(person.party.name)} · नमूना</small></span></a></li>`).join('')}</ul>`:'';
 let ratingBlock='';
 if(ratings){
  const overall=ratings.reduce((a,b)=>a+b,0)/ratings.length, [ol,ot]=ratingBand(overall);
  ratingBlock=`<div class="my-seat-overall tone-${ot}"><span>कुल रेटिंग</span><strong>${overall.toFixed(1)}<small>/5</small></strong><span class="rating-badge">${ol}</span></div>
   <ul class="my-seat-rating-list">${issueNames.map((issue,index)=>{const v=ratings[index],[l,t]=ratingBand(v);
    return `<li class="tone-${t}"><span class="rating-card-icon">${opinionIcon(index)}</span><span class="my-seat-rating-name">${esc(issue)}<span class="rating-badge">${l}</span></span><span class="rating-ring-wrap" role="img" aria-label="${esc(issue)}: 5 में से ${v.toFixed(1)}">${ratingRing(v)}</span></li>`;}).join('')}</ul>`;
 }
 const total=poll.reduce((sum,party)=>sum+party.votes,0);
 const pollRows=poll.map(party=>{const share=total?100*party.votes/total:0;
  return `<li class="poll-row"><span class="poll-row-party">${partyResponseLogo(party)}<span>${esc(party.short)}</span></span>
   <span class="poll-row-bar" aria-hidden="true"><span style="width:${share.toFixed(2)}%;background:${electionPartyColors[party.short]||'#9CA3AF'}"></span></span><strong>${share.toFixed(1)}%</strong></li>`;}).join('');
 return `<div class="panel my-seat-panel" id="my-seat-details" role="tabpanel" aria-labelledby="my-seat-tab-${key.replace('/','-')}" tabindex="0">
  ${stats}
  ${sample?seatVoteTracker(sample,'2022'):''}
  ${hasProfile?`<div class="my-seat-date">${seatDateCallout(state,seat)}</div>`:''}
  <div class="my-seat-grid">
   <div class="my-seat-card"><h4>प्रमुख उम्मीदवार</h4>
    <p class="muted">${isCurrent()?'उदाहरण के लिए उम्मीदवार सूची':'उम्मीदवारों की आधिकारिक सूची का इंतजार है। नीचे नमूना प्रोफाइल हैं।'}</p>
    ${people}</div>
   <div class="my-seat-card"><h4>बुनियादी सुविधाओं की रेटिंग</h4>
    <p class="muted">${hasRatings?'आपकी सेव की गई रेटिंग':hasProfile?'नमूना रेटिंग':'इस सीट के लिए रेटिंग उपलब्ध नहीं है।'}</p>
    ${ratingBlock}
    </div>
   <div class="my-seat-card"><h4>दलों के पोल नतीजे</h4>
    <p class="muted">नमूना वोट · ${esc(seat.name)}</p>
    <ul class="poll-rows my-seat-poll-rows" aria-label="दलों का नमूना वोट शेयर">${pollRows}</ul></div>
  </div>
  ${hasProfile?`<div class="my-seat-cta">
   <div><strong>${esc(seat.name)} में सड़क, पानी, बिजली का क्या हाल है?</strong><span>${hasRatings?'आप इस सीट को रेटिंग दे चुके हैं। चाहें तो बदल सकते हैं।':'6 मुद्दों पर 1 से 5 के बीच रेटिंग दें'} · ${esc(state.name)} में आप किसे वोट देंगे, पोल में बताएं</span></div>
   <div class="my-seat-cta-actions">${ratingButton(state,seat,hasRatings?'रेटिंग बदलें →':'अपनी सीट को रेटिंग दें →','primary')}<a class="secondary my-seat-poll-cta" href="${href(state,'','',{section:'party-poll'})}" data-jump="party-poll">${partyPollVote(state,partyPollOptions(state))?'पोल नतीजे देखें':'पोल में वोट दें'}</a><a class="secondary my-seat-view-cta" href="${href(state,'constituencies',seat.id)}">सीट देखें →</a></div>
  </div>`:''}
 </div>`;
}
""" + js[ms_b:]

# ---- remove Short videos + Election reading list sections ----
for en in (" electionReadingList(s)+\n", " shortVideosSection()+\n", " columnsAndNewsSection(s)+\n", " electionFeatureSection(s)+\n", " electionQuickReadsSection(s)+\n"):
    if en not in js: missing.append('RM ' + en)
    js = js.replace(en, "")

# ---- move election schedule after manifesto compare ----
mf = " section('घोषणापत्र तुलना',manifestoCompare(s),href(s,'manifestos'),'पूरी तुलना देखें','manifestos',true)+\n"
if " electionSchedule(r)+\n" in js and mf in js:
    js = js.replace(" electionSchedule(r)+\n", "", 1).replace(mf, mf + " electionSchedule(r)+\n", 1)
else: missing.append('MOVE schedule')

# ---- Popular candidate cards: party logo + centred metrics like party cards ----
for en, hi in [('     <p class="candidate-party">${esc(p.party.name)}</p>\n     <dl class="candidate-meta">',
                '     <p class="candidate-party">${seatPartyTile(p.party)}<span>${esc(p.party.name)}</span></p>\n     <dl class="candidate-meta party-election-metrics">')]:
    if en not in js: missing.append('CAND ' + en)
    js = js.replace(en, hi)

# ---- top stats: drop polling stations ----
_ps = "  ${stat(history.stations.toLocaleString('en-IN'),'मतदान केंद्र (2022)','','panel')}\n"
if _ps not in js: missing.append('STATS polling')
js = js.replace(_ps, "")

# ---- party logos supplied by the team (embedded, trimmed, 160px webp) ----
_ext = "const external='';\n return `<span class=\"party-logo\" aria-hidden=\"true\" title=\"${esc(p.symbol||p.short)}\"><span>${fallback}</span>${external}</span>`;"
if _ext not in js: missing.append('LOGO partyLogo')
js = js.replace(_ext, "const logoSrc=partyLogoImages[p.short];\n const external=logoSrc?`<img src=\"${logoSrc}\" alt=\"\" width=\"72\" height=\"72\" decoding=\"async\">`:'';\n return `<span class=\"party-logo${logoSrc?' has-logo':''}\" aria-hidden=\"true\" title=\"${esc(p.symbol||p.short)}\">${logoSrc?'':`<span>${fallback}</span>`}${external}</span>`;")
js = js.replace("const partyLogoSource='';", "const partyLogoSource='';\nconst partyLogoImages=" + _json.dumps(PARTY_LOGOS) + ";")

# ---- party cards: drop symbol + alliance rows ----
_pf = js[js.index('function partyCard(s,p){'):]
_pa = _pf.index('  <dl class="party-election-facts">'); _pb = _pf.index('</dl>\n', _pa) + 6
js = js.replace(_pf[_pa:_pb], '', 1)

# ---- BJP, SP, INC, AAP as the lead four (party cards + poll) ----
for en, hi in [
 ("['JDL',2,0.21,16]]", "['JDL',2,0.21,16],['AAP',0,0.38,349]]"),
 ("const cards=historicalParties(s).filter(p=>p.short!=='IND').slice(0,6).map(p=>partyCard(s,p)).join('');",
  "const ranked=historicalParties(s).filter(p=>p.short!=='IND');\n const cards=[...leadParties.map(short=>ranked.find(p=>p.short===short)).filter(Boolean),...ranked.filter(p=>!leadParties.includes(p.short))].slice(0,6).map(p=>partyCard(s,p)).join('');"),
 ("const options=historicalParties(state).filter(p=>p.short!=='IND').slice(0,4);",
  "const hist=historicalParties(state);\n const options=leadParties.map(short=>hist.find(p=>p.short===short)||(()=>{const [name,symbol,mark,asset]=historicalPartyInfo[short];return {name,symbol,mark,asset,short};})());"),
 ("const partyLogoSource='';", "const partyLogoSource='';\nconst leadParties=['BJP','SP','INC','AAP'];"),
]:
    if en not in js: missing.append('LEAD ' + en[:50])
    js = js.replace(en, hi, 1)

# ---- sample candidates belong to real parties: BJP, INC, SP, BSP, AAP, CPI ----
_pa = js.index("const parties=[\n"); _pb = js.index("\n];\n", _pa) + 4
js = js[:_pa] + """const parties=['BJP','INC','SP','BSP','AAP','CPI'].map(short=>{
 const [name,symbol,mark,asset]=historicalPartyInfo[short];
 return {id:'2022-'+short.toLowerCase().replace(/[^a-z0-9]/g,''),name,short,symbol,mark,asset,color:electionPartyColors[short],accent:'#FFFFFF'};
});
""" + js[_pb:]
for en, hi in [
 ("const historicalPartyInfo={", "const historicalPartyInfo={\n CPI:['भारतीय कम्युनिस्ट पार्टी','बाली और हंसिया',''],"),
 ("const electionPartyColors = {", "const electionPartyColors = {\n CPI:'#D71920',"),
 ("parties:[...historicalParties(s),...parties].map(", "parties:[...historicalParties(s),...parties.filter(x=>!historicalParties(s).some(h=>h.id===x.id))].map("),
]:
    if en not in js: missing.append('PARTY ' + en[:40])
    js = js.replace(en, hi, 1)

# ---- manifesto: no issue dropdown; big party chips with logos ----
for en, hi in [
 ("""<label><input type="checkbox" name="party" value="${p.id}"${selected.parties.includes(p.id)?' checked':''}>${esc(p.short)}</label>""",
  """<label class="manifesto-chip" title="${esc(p.name)}"><input class="sr" type="checkbox" name="party" value="${p.id}" aria-label="${esc(p.name)}"${selected.parties.includes(p.id)?' checked':''}>${partyLogo(p)}<span>${esc(p.short)}</span></label>"""),
 ("""   <label>मुद्दा <select name="topic" aria-label="मुद्दा"><option value="all">सभी मुद्दे</option>${manifestoTopics.map(([topic])=>`<option>${esc(topic)}</option>`).join('')}</select></label>\n""",
  """   <input type="hidden" name="topic" value="all">\n"""),
 ("const comparisonParties=s=>historicalParties(s).filter(p=>p.short!=='IND');",
  "const comparisonParties=s=>{const ranked=historicalParties(s).filter(p=>p.short!=='IND');return [...leadParties.map(short=>ranked.find(p=>p.short===short)).filter(Boolean),...ranked.filter(p=>!leadParties.includes(p.short))];};"),
]:
    if en not in js: missing.append('MANI ' + en[:40])
    js = js.replace(en, hi, 1)

# ---- key constituency cards: sitting MLA portrait + party logo ----
_ci = '     <dt>मौजूदा विधायक</dt><dd>${esc(incumbent.name)}<span>${esc(incumbent.party.name)}</span></dd>'
if _ci not in js: missing.append('CONST incumbent')
js = js.replace(_ci, '     <dt>मौजूदा विधायक</dt><dd class="constituency-mla">${portrait(incumbent)}<span class="constituency-mla-text"><strong>${esc(incumbent.name)}</strong><span class="constituency-mla-party">${seatPartyTile(incumbent.party)}${esc(incumbent.party.name)}</span></span></dd>')

# ---- default: three followed constituencies when the reader follows none ----
_init = "const initialStage=new URLSearchParams(location.search).get('stage');"
if _init not in js: missing.append('FOLLOW init')
js = js.replace(_init, """if(!followedSeats().length){
 const defaultState=states[0];
 for(const seat of defaultState.data.slice(0,3))saveSeatActivity(defaultState,seat,{following:true});
 if(!activeMySeat)activeMySeat=seatKey(defaultState,defaultState.data[0]);
}
""" + _init, 1)

# ---- map widget: leader portraits / party logos ----
for en, hi in [
 ('const result=(label,person,share)=>`<div class="preview-result">\n  <div><p class="preview-role">',
  'const result=(label,person,share)=>`<div class="preview-result">\n  <span class="preview-avatar">${person.name?portrait(person):seatPartyTile(person.party)}</span><div><p class="preview-role">'),
 ('<div class="state-sum-side-head"><div><span class="state-sum-label">सत्ता पक्ष</span>',
  '<div class="state-sum-side-head"><span class="state-sum-logo">${ruling[0]?partyLogo(ruling[0]):\'\'}</span><div><span class="state-sum-label">सत्ता पक्ष</span>'),
 ('<div class="state-sum-side-head"><div><span class="state-sum-label">विपक्ष और अन्य</span>',
  '<div class="state-sum-side-head"><span class="state-sum-logo">${opposition[0]&&electionPartyColors[opposition[0].short]?partyLogo(opposition[0]):\'\'}</span><div><span class="state-sum-label">विपक्ष और अन्य</span>'),
]:
    if en not in js: missing.append('LEADER ' + en[:40])
    js = js.replace(en, hi, 1)

# ---- countdown banner replaced by breaking ticker: drop its JS ----
_ca = js.index("const announcementTime=document.querySelector('#sample-announcement');")
_cb = js.index("if(Number.isFinite(countdownTarget))updateElectionCountdown();") + len("if(Number.isFinite(countdownTarget))updateElectionCountdown();")
js = js[:_ca] + js[_cb:]

# ---- key constituency cards: drop poll-date row ----
_cp = "    <dl class=\"constituency-poll\"><dt>मतदान की तारीख</dt><dd>${isScheduled()?dayFor(seat)+' · नमूना':'इंतजार'}</dd></dl>\n"
if _cp not in js: missing.append('CPOLL')
js = js.replace(_cp, '', 1)

# ---- remove Spotlight section ----
if " spotlightSection(s)+videosSection(s);" not in js: missing.append('SPOT')
js = js.replace(" spotlightSection(s)+videosSection(s);", " videosSection(s);", 1)

# ---- Top news section (lead + list + ad column) after the map ----
_tn = r"""function topNewsSection(s){
 const stories=[...stateNews[s.id],...politicsBriefs];
 const [lead,...rest]=stories;
 const when=d=>`<time datetime="${d}">${electionNewsDate.format(new Date(d))}</time>`;
 const tagOf=st=>st.tag||'राजनीति';
 const item=(st,i)=>`<article class="top-item"><a href="${esc(st.url)}" target="_blank" rel="noopener">
   ${newsVisual(st.image??i%4,null,true)}
   <div><h3>${esc(st.title)}</h3><p class="top-meta">${esc(tagOf(st))} · ${when(st.date)}</p></div></a></article>`;
 return `<section class="section top-news" id="top-news" aria-label="टॉप खबरें">
  <div class="top-grid">
   <article class="top-lead"><a href="${esc(lead.url)}" target="_blank" rel="noopener">
    <span class="top-lead-media">${newsVisual(lead.image,null)}<span class="top-chip">${esc(tagOf(lead))}</span></span>
    <h3>${esc(lead.title)}</h3><p class="top-summary">${esc(lead.summary)}</p>
    <p class="top-meta"><span class="top-chip is-light">यूपी चुनाव</span>${when(lead.date)}</p></a></article>
   <div class="top-col">${rest.slice(0,4).map(item).join('')}</div>
   <div class="top-col top-col-ad"><aside class="top-ad" aria-label="विज्ञापन"><span>विज्ञापन</span></aside>${rest.slice(4,6).map((st,i)=>item(st,i+4)).join('')}</div>
  </div>
 </section>`;
}
"""
js = js.replace("function morePoliticsSection(){", _tn + "function morePoliticsSection(){", 1)
_hm = "`<div id=\"map\">${mapPanel(r,selected)}</div>`+"
if _hm not in js: missing.append('TOP home')
js = js.replace(_hm, "topNewsSection(s)+\n " + _hm, 1)

# ---- constituency map: drop map/list toggle ----
_sw = """<div class="switch" aria-label="व्यू"><button type="button" data-mode="map" aria-pressed="${layout.mode==='map'}">नक्शा</button><button type="button" data-mode="list" aria-pressed="${layout.mode==='list'}">सूची</button></div>"""
if _sw not in js: missing.append('SWITCH')
js = js.replace(_sw, '', 1)

# ---- top stats: drop ECI source line ----
js, _n = re.subn(r'<p class="snapshot-source">स्रोत: <a href="\$\{eci\}/electoral-statistics-pocket-books"[^<]*</a></p>', '', js, count=1)
if not _n: missing.append('SRC')

# ---- popular candidate cards: drop elections-fought line ----
_ce = '     <span class="candidate-experience">${experience(p)}</span>\n'
if _ce not in js: missing.append('CEXP')
js = js.replace(_ce, '', 1)

# ---- share CTAs: manifesto, schedule, seat lookup ----
_shareFn = r"""const shareIcon='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.59 13.51 6.83 3.98M15.41 6.51l-6.82 3.98"/></svg>';
const shareButton=(section,title)=>`<div class="share-row"><button type="button" class="share-cta" data-share-section="${section}" data-share-title="${esc(title)}">${shareIcon}<span>शेयर करें</span></button></div>`;
async function shareSection(button,r){
 const section=button.dataset.shareSection;
 let text=button.dataset.shareTitle;
 if(section==='schedule-lookup'){
  const name=main.querySelector('[data-schedule-seat]')?.value;
  if(name){
   const phase=samplePhaseFor(r.state.id,name), [date]=stateScheduleSamples[r.state.id].phases[phase-1];
   text=`${name} में मतदान: चरण ${phase}, ${scheduleLookupDate.format(new Date(date+'T00:00:00Z'))} (नमूना कार्यक्रम)`;
  }
 }
 const url=new URL(href(r.state,'','',{section:section==='schedule-lookup'?'election-schedule':section}),location.href);
 const data={title:text,text,...(url.protocol==='file:'?{}:{url:url.href})};
 const copyText=data.url?text+'\n'+data.url:text;
 try{
  if(navigator.share){await navigator.share(data);return;}
  await navigator.clipboard.writeText(copyText);
  const label=button.querySelector('span');label.textContent='कॉपी हो गया';
  setTimeout(()=>{label.textContent='शेयर करें';},2000);
  live.textContent='लिंक कॉपी हो गया।';
 }catch(error){
  if(error.name==='AbortError')return;
  openDialog('शेयर करें',`<label class="share-fallback">लिंक कॉपी करें<textarea rows="3" readonly>${esc(copyText)}</textarea></label>`,true);
  dialog.querySelector('textarea').select();
 }
}
"""
js = js.replace("function morePoliticsSection(){", _shareFn + "function morePoliticsSection(){", 1)
for en, hi in [
 ("  <div data-manifesto-table>${manifestoTable(s,selected)}</div>\n",
  "  <div data-manifesto-table>${manifestoTable(s,selected)}</div>\n"),
 ("   <tbody>${rows}</tbody>\n  </table>\n  <div class=\"section-callout\">",
  "   <tbody>${rows}</tbody>\n  </table>\n  <div class=\"section-callout\">"),
 ("    <div data-schedule-seat-result aria-live=\"polite\">${scheduleSeatResult(s,selectedName)}</div>\n",
  "    <div data-schedule-seat-result aria-live=\"polite\">${scheduleSeatResult(s,selectedName)}</div>\n    ${shareButton('schedule-lookup','आपकी सीट पर मतदान कब है?')}\n"),
 (" if(item.hasAttribute('data-state-summary')){", " if(item.dataset.shareSection&&r.state){shareSection(item,r);return;}\n if(item.hasAttribute('data-state-summary')){"),
]:
    if en not in js: missing.append('SHARE ' + en[:40])
    js = js.replace(en, hi, 1)

# ---- poll: 7 parties (+ अन्य) ----
for en, hi in [
 ("const options=leadParties.map(short=>hist.find(p=>p.short===short)||",
  "const options=[...leadParties,'BSP','RLD','AD(S)'].map(short=>hist.find(p=>p.short===short)||"),
 (""" const weights=[39,26,16,12,7];
 return options.map((party,index)=>({...party,votes:
  weights[index===4?index:(index+state.seats+offset)%4]+Number(party.id===vote)
 })).sort((a,b)=>b.votes-a.votes);""",
  """ const weights=[34,26,9,6,12,4,3,2,2];
 const named=options.length-1;
 return options.map((party,index)=>({...party,votes:
  (index===named?4:weights[offset?(index+offset)%named:index])+Number(party.id===vote)
 })).sort((a,b)=>b.votes-a.votes);"""),
]:
    if en not in js: missing.append('POLL7 ' + en[:40])
    js = js.replace(en, hi, 1)

# ---- searchable seat picker (replaces native selects in schedule lookup + rate widget) ----
_sp = r"""function seatPicker(id,selectHtml,current){
 return `<div class="searchbox seat-picker" data-seat-picker><div class="searchform"><input id="${id}-input" type="search" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="${id}-list" autocomplete="off" placeholder="सीट का नाम या संख्या खोजें" value="${esc(current||'')}" data-seat-picker-input><span class="seat-picker-icon" aria-hidden="true">${icon('search')}</span></div><div class="suggest seat-picker-list" id="${id}-list" role="listbox" hidden></div>${selectHtml}</div>`;
}
const seatOptionName=o=>o.text.replace(/\s*\(\d+\)$/,'');
function seatPickerHits(picker,q){
 const state=route().state, key=norms(q);
 const items=[...picker.querySelector('select').options].filter(o=>o.value).map(o=>{
  const name=seatOptionName(o), seat=state.data.find(x=>x.id===o.value||x.name===name);
  return {value:o.value,name,meta:seat?`सीट ${seat.number} · ${seat.district}`:'',hay:[name,seat?.alias||'',seat?String(seat.number):''].join(' ')};
 });
 return (key?items.filter(i=>norms(i.hay).includes(key)):items).slice(0,40);
}
function openSeatPicker(input){
 const picker=input.closest('[data-seat-picker]'), list=picker.querySelector('.seat-picker-list');
 const hits=seatPickerHits(picker,input.dataset.dirty?input.value:'');
 list.innerHTML=hits.length?hits.map(i=>`<button type="button" role="option" class="seat-option" data-seat-value="${esc(i.value)}"><strong>${esc(i.name)}</strong>${i.meta?`<small>${esc(i.meta)}</small>`:''}</button>`).join(''):'<p>कोई सीट नहीं मिली</p>';
 list.hidden=false; input.setAttribute('aria-expanded','true');
}
function closeSeatPicker(picker){
 picker.querySelector('.seat-picker-list').hidden=true;
 picker.querySelector('input').setAttribute('aria-expanded','false');
}
function syncSeatPicker(picker){
 const sel=picker.querySelector('select'), input=picker.querySelector('input');
 input.value=sel.value&&sel.selectedOptions[0]?seatOptionName(sel.selectedOptions[0]):'';
 delete input.dataset.dirty;
}
"""
js = js.replace("function morePoliticsSection(){", _sp + "function morePoliticsSection(){", 1)
_spev = r"""main.addEventListener('focusin',e=>{const input=e.target.closest('[data-seat-picker-input]');if(input){delete input.dataset.dirty;input.select();openSeatPicker(input);}});
main.addEventListener('input',e=>{const input=e.target.closest('[data-seat-picker-input]');if(input){input.dataset.dirty='1';openSeatPicker(input);}});
main.addEventListener('mousedown',e=>{if(e.target.closest('.seat-option'))e.preventDefault();});
main.addEventListener('focusout',e=>{const picker=e.target.closest('[data-seat-picker]');if(picker&&!picker.contains(e.relatedTarget)){closeSeatPicker(picker);syncSeatPicker(picker);}});
main.addEventListener('keydown',e=>{
 const picker=e.target.closest('[data-seat-picker]');if(!picker)return;
 const input=picker.querySelector('input'), opts=[...picker.querySelectorAll('.seat-option')], at=opts.indexOf(document.activeElement);
 if(e.key==='Escape'){closeSeatPicker(picker);syncSeatPicker(picker);input.focus();return;}
 if(e.key==='Enter'&&e.target===input&&opts[0]){e.preventDefault();opts[0].click();return;}
 if(e.key==='ArrowDown'){e.preventDefault();if(picker.querySelector('.seat-picker-list').hidden)openSeatPicker(input);(opts[at+1]||picker.querySelector('.seat-option'))?.focus();}
 if(e.key==='ArrowUp'){e.preventDefault();if(at<=0)input.focus();else opts[at-1].focus();}
});
"""
js = js.replace("main.addEventListener('change',e=>{", _spev + "main.addEventListener('change',e=>{", 1)
for en, hi in [
 ("""    <label class="sr" for="schedule-lookup-seat">विधानसभा सीट</label>
    <select id="schedule-lookup-seat" data-schedule-seat>${scheduleSeatOptions(names,selectedName)}</select>""",
  """    <label class="sr" for="schedule-lookup-seat-input">विधानसभा सीट खोजें</label>
    ${seatPicker('schedule-lookup-seat',`<select id="schedule-lookup-seat" class="sr" tabindex="-1" aria-hidden="true" data-schedule-seat>${scheduleSeatOptions(names,selectedName)}</select>`,selectedName)}"""),
 ("""<label class="rate-select-label" for="rate-seat-select">अपनी विधानसभा सीट चुनें</label>
  <select id="rate-seat-select" data-rate-seat-select><option value="">सीट चुनें</option>${options}</select>""",
  """<label class="rate-select-label" for="rate-seat-select-input">अपनी विधानसभा सीट चुनें</label>
  ${seatPicker('rate-seat-select',`<select id="rate-seat-select" class="sr" tabindex="-1" aria-hidden="true" data-rate-seat-select><option value="">सीट चुनें</option>${options}</select>`,seat?seat.name:'')}"""),
 (" field.innerHTML=scheduleSeatOptions(names,choice);",
  " field.innerHTML=scheduleSeatOptions(names,choice);\n const seatPickerBox=field.closest('[data-seat-picker]');\n if(seatPickerBox&&!seatPickerBox.contains(document.activeElement))syncSeatPicker(seatPickerBox);"),
 (" if(item.dataset.shareSection&&r.state){",
  """ if(item.dataset.seatValue!==undefined){
   const picker=item.closest('[data-seat-picker]'), sel=picker.querySelector('select');
   sel.value=item.dataset.seatValue;
   sel.dispatchEvent(new Event('change',{bubbles:true}));
   closeSeatPicker(picker); syncSeatPicker(picker);
   picker.querySelector('input').blur();
   return;
 }
 if(item.dataset.shareSection&&r.state){"""),
]:
    if en not in js: missing.append('PICK ' + en[:50])
    js = js.replace(en, hi, 1)

# ---- manifesto: compare min 2, max 3 parties ----
for en, hi in [
 ("const manifestoPartyLimit=2;", "const manifestoPartyLimit=3, manifestoPartyMin=2;"),
 ("return {parties:comparisonParties(s).slice(0,manifestoPartyLimit).map(p=>p.id),topic:'all'};", "return {parties:comparisonParties(s).slice(0,manifestoPartyMin).map(p=>p.id),topic:'all'};"),
 ("if(active.length<manifestoPartyLimit)return empty('दो दल चुनें','तुलना के लिए दो दल चुनें।');", "if(active.length<manifestoPartyMin)return empty('कम से कम दो दल चुनें','तुलना के लिए 2 या 3 दल चुनें।');"),
 ("<legend>अधिकतम दो दल चुनें</legend>", "<legend>तुलना के लिए 2 या 3 दल चुनें</legend>"),
 ("status.textContent=ids.length===manifestoPartyLimit?'दो दल दिखाए गए हैं।':'दो दल चुनें।';", "status.textContent=ids.length>=manifestoPartyMin?`${ids.length} दलों की तुलना दिखाई गई है।`:'कम से कम दो दल चुनें।';"),
 ("'दूसरा दल चुनने से पहले एक दल हटाएं।'", "'अधिकतम 3 दल चुने जा सकते हैं। नया दल चुनने से पहले एक दल हटाएं।'"),
 # videos right after news
 (" stateNewsSection(s)+\n morePoliticsSection()+\n adSlot+\n videosSection(s);", " stateNewsSection(s)+\n videosSection(s)+\n morePoliticsSection()+\n adSlot;"),
]:
    if en not in js: missing.append('MAN3 ' + en[:50])
    js = js.replace(en, hi, 1)

# ---- Constituency landing page (rebuilt from home components) ----
_pc_old = """ const cards=featured.map(p=>{
   const [first,last]=p.name.split(/ (?=[^ ]+$)/);
   return `<a class="panel candidate-card linked" href="${href(s,'candidates',p.id)}">"""
_pc_new = """ const cards=featured.map(p=>candidateCard(s,p)).join('');
 return `<div id="candidate-track" data-carousel class="candidate-track" tabindex="0" role="region" aria-label="चर्चित उम्मीदवारों की प्रोफाइल">${cards}</div>`;
}
function candidateCard(s,p){
   const [first,last]=p.name.split(/ (?=[^ ]+$)/);
   return `<a class="panel candidate-card linked" href="${href(s,'candidates',p.id)}">"""
_pc_tail_old = """    ${cardViewMore}
   </a>`;
 }).join('');
 return `<div id="candidate-track" data-carousel class="candidate-track" tabindex="0" role="region" aria-label="चर्चित उम्मीदवारों की प्रोफाइल">${cards}</div>`;
}"""
_pc_tail_new = """    ${cardViewMore}
   </a>`;
}"""
for en, hi in [(_pc_old,_pc_new),(_pc_tail_old,_pc_tail_new)]:
    if en not in js: missing.append('SEATPG cand ' + en[:30])
    js = js.replace(en, hi, 1)

# seat-scoped poll (on constituency pages)
for en, hi in [
 ("function partyPollKey(state){\n return 'ht-election-party-poll-2027:'+state.id;\n}",
  "const pollSeat=()=>{const r=route();return r.page==='constituencies'?r.state?.data.find(x=>x.id===r.id)||null:null;};\nfunction partyPollKey(state){\n const seat=pollSeat();\n return 'ht-election-party-poll-2027:'+state.id+(seat?':'+seat.id:'');\n}"),
 ("<h3 id=\"poll-question\" tabindex=\"-1\">${esc(state.name)} में आप किसे वोट देंगे?</h3>",
  "<h3 id=\"poll-question\" tabindex=\"-1\">${esc(pollSeat()?.name||state.name)} में आप किसे वोट देंगे?</h3>"),
 ("<p class=\"poll-note\" id=\"poll-storage-note\">हर राज्य के लिए एक वोट। इसी ब्राउज़र में सेव रहता है।</p>",
  "<p class=\"poll-note\" id=\"poll-storage-note\">${pollSeat()?'हर सीट के लिए एक वोट':'हर राज्य के लिए एक वोट'}। इसी ब्राउज़र में सेव रहता है।</p>"),
 (" const shares=samplePartyShares(state,options,vote);\n", " const shares=samplePartyShares(state,options,vote,pollSeat()?.number||0);\n"),
 ("const url=new URL(href(r.state,'','',{section:section==='schedule-lookup'?'election-schedule':section}),location.href);",
  "const url=new URL(section==='seat-date'?href(r.state,'constituencies',r.id):href(r.state,'','',{section:section==='schedule-lookup'?'election-schedule':section}),location.href);"),
]:
    if en not in js: missing.append('SEATPG poll ' + en[:40])
    js = js.replace(en, hi, 1)

_seat = r"""function seatStatsStrip(s,x){
 const sample=constituencySample(s,x), mla=sample.incumbent, runner=sample.runnerUp;
 const personStat=(label,person,share)=>`<div class="stat my-seat-person">${person?portrait(person):''}<div><span class="my-seat-stat-label">${label}</span><strong>${person?esc(person.name):'उपलब्ध नहीं'}</strong>${person?`<small>${esc(person.party.name)}</small><span class="my-seat-share">${share}%<small> वोट शेयर</small></span>`:''}</div></div>`;
 const numStat=(value,label)=>`<div class="stat"><b>${value}</b><span>${label}</span></div>`;
 return `<div class="my-seat-stats seat-page-stats">
  ${personStat('विजेता · मौजूदा विधायक',mla,sample.incumbentShare)}
  ${personStat('उपविजेता',runner,sample.runnerShare)}
  ${numStat(sample.electors.toLocaleString('en-IN'),'कुल मतदाता')}
  ${numStat(sample.stations.toLocaleString('en-IN'),'मतदान केंद्र')}
  ${numStat(sample.turnout+'%','2022 मतदान प्रतिशत')}
 </div>`;
}
function seatDateCallout(s,x){
 const [date]=stateScheduleSamples[s.id].phases[x.phase-1];
 const dateText=scheduleLookupDate.format(new Date(date+'T00:00:00Z'));
 return `<div class="section-callout seat-date-callout">
  <div class="section-callout-banner"><div>${icon('calendar')}<h3>${esc(x.name)} में मतदान कब है?</h3></div></div>
  <div class="seat-date-row"><p><small>चरण ${x.phase} · नमूना कार्यक्रम</small><time datetime="${date}">${dateText}</time></p>
   ${shareButton('seat-date',`${x.name} में मतदान: चरण ${x.phase}, ${dateText} (नमूना कार्यक्रम)`)}</div>
 </div>`;
}
function seatRateCard(s,x){
 const rated=validRatings(seatActivity(s,x).ballot);
 return `<section class="panel rate-widget seat-rate-card" aria-labelledby="seat-rate-title">
  <h3 id="seat-rate-title">${esc(x.name)} को रेटिंग दें</h3>
  <p class="poll-sub">इन ${issueNames.length} मुद्दों पर अपनी सीट को 1 से 5 के बीच रेटिंग दें</p>
  <div>${rateSeatStatus(s,x)}</div>
  ${ratingButton(s,x,rated?'रेटिंग बदलें →':'रेटिंग दें →','primary rate-widget-cta')}
  <p class="rate-hint">मोबाइल नंबर सत्यापित करने के बाद रेटिंग दर्ज होती है</p>
 </section>`;
}
function renderCommunity(s,x){
 const activity=seatActivity(s,x), ballot=validRatings(activity.ballot)?activity.ballot:null;
 const ratings=constituencyRatingAverages(x,ballot), count=36+x.number%37+Number(Boolean(ballot));
 const overall=ratings.reduce((a,b)=>a+b,0)/ratings.length, [label,tone]=ratingBand(overall);
 const cards=ratings.map((v,index)=>{
  const [l,t]=ratingBand(v), pct=Math.round(Math.min(92,Math.max(8,(v-2)*40)));
  return `<li class="rating-card tone-${t}"><span class="rating-card-icon">${opinionIcon(index)}</span>
   <div class="rating-card-body"><h4>${esc(issueNames[index])}</h4><span class="rating-badge">${l}</span></div>
   <div class="rating-ring-wrap" role="img" aria-label="${esc(issueNames[index])}: 5 में से ${v.toFixed(1)}, ${l}">${ratingRing(v)}</div></li>`;
 }).join('');
 const open=window.__seatBreakupClosed!==x.id;
 return `<section class="seat-rating-breakup-panel" id="seat-rating-breakup" aria-label="${esc(x.name)}: ${issueNames.length} मुद्दों की रेटिंग"${open?'':' hidden'}>
   <ul class="rating-cards seat-rating-breakup">${cards}</ul>
  </section>
  <div class="seat-opinion-pair">
  <section class="panel seat-rating-box tone-${tone}" aria-labelledby="seat-rating-title">
   <h3 id="seat-rating-title">${esc(x.name)} की कुल रेटिंग</h3>
   <button type="button" class="seat-rating-summary" data-seat-breakup-toggle="${esc(x.id)}" aria-expanded="${open}" aria-controls="seat-rating-breakup">
     <div class="rating-gauge-wrap" role="img" aria-label="${esc(x.name)} की कुल रेटिंग 5 में से ${overall.toFixed(1)}, ${label}">${ratingGauge(overall)}
      <p class="rating-overall-value" aria-hidden="true"><strong>${overall.toFixed(1)}</strong><span>/5</span></p></div>
     <div class="seat-rating-meta"><span class="rating-badge">${label}</span>
      <p><strong>${count}</strong> लोगों की राय पर आधारित${ballot?' · आपकी रेटिंग शामिल':''}</p>
      <span class="seat-rating-toggle"><span class="when-closed">${issueNames.length} मुद्दों की रेटिंग देखें</span><span class="when-open">रेटिंग छिपाएं</span><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M6 9l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2"/></svg></span>
     </div>
   </button>
   <div class="seat-rating-cta"><p class="rate-hint">मोबाइल नंबर सत्यापित करने के बाद रेटिंग दर्ज होती है</p>
    <div class="cta-with-count">${ratingButton(s,x,validRatings(activity.ballot)?'रेटिंग बदलें':'रेटिंग दें','primary')}<span class="cta-count"><strong>${count}</strong> लोगों ने रेटिंग दी</span></div></div>
  </section>
  ${partyPollSection(s)}
 </div>`;
}
if(!window.__seatBreakupBound){window.__seatBreakupBound=true;
 document.addEventListener('click',e=>{const t=e.target.closest('[data-seat-breakup-toggle]');if(!t)return;
  const panel=document.getElementById('seat-rating-breakup');if(!panel)return;
  const open=panel.hidden;panel.hidden=!open;t.setAttribute('aria-expanded',String(open));
  window.__seatBreakupClosed=open?null:t.dataset.seatBreakupToggle;
  if(open)panel.scrollIntoView({behavior:'smooth',block:'start'});});}
function renderSeatComments(s,x){
 const activity=seatActivity(s,x);
 const samples=[
  {id:'sample-1',portrait:6,name:'राहुल वर्मा',body:'बेहतर बस कनेक्टिविटी और सुरक्षित क्रॉसिंग से रोज का सफर आसान होगा।',likes:14,dislikes:2},
  {id:'sample-2',portrait:3,name:'सीमा यादव',body:'पानी की आपूर्ति और सड़क मरम्मत पर नियमित अपडेट मिलने चाहिए।',likes:9,dislikes:1},
  {id:'sample-3',portrait:4,name:'अमित शुक्ला',body:'युवाओं के लिए रोजगार और स्किल सेंटर इस सीट का सबसे बड़ा मुद्दा है।',likes:21,dislikes:3},
  {id:'sample-4',portrait:9,name:'प्रिया सिंह',body:'बारिश में कई गलियों में पानी भर जाता है। जल निकासी की स्थायी व्यवस्था होनी चाहिए।',likes:17,dislikes:1},
  {id:'sample-5',portrait:8,name:'मोहम्मद आरिफ',body:'सरकारी अस्पताल में डॉक्टरों की कमी है। ओपीडी का समय बढ़ाया जाना चाहिए।',likes:12,dislikes:2},
  {id:'sample-6',portrait:7,name:'सुनीता देवी',body:'महिलाओं की सुरक्षा के लिए बाजार और बस स्टैंड पर रोशनी और पुलिस गश्त बढ़े।',likes:26,dislikes:0},
  {id:'sample-7',portrait:0,name:'विकास गुप्ता',body:'छोटे व्यापारियों के लिए पार्किंग और साफ-सफाई की बेहतर व्यवस्था जरूरी है।',likes:8,dislikes:1}
 ];
 const comments=[...(activity.comments||[]),...samples].slice(0,4);
 const cards=comments.map((c,i)=>{
  const mine=activity.reactions?.[c.id]||'';
  const likes=(c.likes||0)+Number(mine==='पसंद'), dislikes=(c.dislikes||0)+Number(mine==='नापसंद');
  return `<figure class="panel public-feedback-card reader-comment" id="comment-${esc(c.id)}">
   <figcaption class="feedback-author">${c.portrait!=null?`<span class="candidate-portrait feedback-mugshot" style="background-position:${(c.portrait%4)*100/3}% ${Math.floor(c.portrait/4)*50}%" aria-hidden="true"></span>`:feedbackMugshot({id:'c-'+c.id,name:c.name},i)}<span><strong>${esc(c.name)}</strong><span>${esc(x.name)}</span></span></figcaption>
   <blockquote>${esc(c.body)}</blockquote>
   <div class="feedback-actions" role="group" aria-label="${esc(c.name)} की टिप्पणी पर प्रतिक्रिया">
    <button type="button" class="feedback-reaction is-like" data-reaction="पसंद" data-comment-id="${esc(c.id)}" aria-pressed="${mine==='पसंद'}" aria-label="पसंद, ${likes}">${thumbUp}<span class="reaction-label">पसंद</span><span class="reaction-count">${likes}</span></button>
    <button type="button" class="feedback-reaction is-dislike" data-reaction="नापसंद" data-comment-id="${esc(c.id)}" aria-pressed="${mine==='नापसंद'}" aria-label="नापसंद, ${dislikes}">${thumbDown}<span class="reaction-label">नापसंद</span><span class="reaction-count">${dislikes}</span></button>
   </div>
  </figure>`;
 }).join('');
 return `<div class="public-feedback-grid seat-feedback-row" role="region" aria-label="${esc(x.name)} पर पाठकों की राय" tabindex="0">${cards}</div>
  <form class="section-callout comment-form seat-comment-form" data-constituency-comment>
   <div class="section-callout-banner"><div>${icon('file')}<h3><label for="constituency-comment">${esc(x.name)} में क्या मायने रखता है? अपनी राय लिखें</label></h3></div></div>
   <textarea id="constituency-comment" name="comment" maxlength="280" rows="3" required placeholder="${esc(x.name)} में सबसे अहम मुद्दा क्या है?"></textarea>
   <div class="seat-comment-actions"><span class="rate-hint">अधिकतम 280 अक्षर · इसी ब्राउज़र में सेव</span><button class="primary" type="submit">टिप्पणी पोस्ट करें</button></div>
  </form>`;
}
function refreshCommunity(s,x,selector,preserveDraft=true){
 const box=main.querySelector('#community-content');
 if(box)box.innerHTML=renderCommunity(s,x);
 const cm=main.querySelector('#seat-comments-content');
 if(cm){
  const draft=preserveDraft?cm.querySelector('textarea')?.value||'':'';
  cm.innerHTML=renderSeatComments(s,x);
  const t=cm.querySelector('textarea'); if(t)t.value=draft;
 }
 const statusBox=main.querySelector('.seat-page-hero [data-seat-rate-cta]');
 if(statusBox){const rated=validRatings(seatActivity(s,x).ballot);statusBox.outerHTML=ratingButton(s,x,rated?'रेटिंग बदलें':'सीट को रेटिंग दें','primary').replace('<button ','<button data-seat-rate-cta ');}
 main.querySelector(selector)?.focus({preventScroll:true});
}
function seatHistory(s,x){
 const years=assemblyYears(s).slice(0,5);
 const nameFor=(seed)=>names[(seed)%names.length];
 const rows=years.map((year,cycle)=>{
  const d=constituencyPreviewSample(s,x,year);
  const winName=d.incumbent.name||nameFor(x.number+cycle*5);
  const runName=d.runnerUp.name||nameFor(x.number+cycle*5+3);
  const cell=(n,p)=>`<span class="seat-hist-person">${seatPartyTile(p)}<span><strong>${esc(n)}</strong><small>${esc(p.name||p.short)}</small></span></span>`;
  return [`<strong class="seat-hist-year">${year}</strong>`,cell(winName,d.incumbent.party),`<strong>${d.incumbentShare}%</strong>`,cell(runName,d.runnerUp.party),`${d.runnerShare}%`,`${d.turnout}%`];
 });
 return `<p class="count">उदाहरण के लिए नतीजे · उम्मीदवारों के नाम नमूना हैं</p>${dataTable(['वर्ष','विजेता','वोट शेयर','उपविजेता','वोट शेयर','मतदान प्रतिशत'],rows)}`;
}
function seatDetail(r,x){
 const s=r.state, rated=validRatings(seatActivity(s,x).ballot);
 const list=s.people.filter(p=>p.seat===x);
 const hero=`<div class="seat-page-hero">
  <p class="my-seat-context">सीट ${x.number} · ${esc(x.district)} जिला · ${esc(x.category)} · 2022 चुनाव · उदाहरण के आंकड़े</p>
  ${seatStatsStrip(s,x)}
  ${seatDateCallout(s,x)}
 </div>`;
 const head=header(s,x.name,`${s.name} विधानसभा सीट`,'विधानसभा सीट',false);
 return head.slice(0,-12)+`<span class="seat-head-follow">${followButton(s,x)}</span></div></div>`+`<div class="pagecontent landing-page">${

  hero+
  section('जनता की आवाज',`<div id="community-content">${renderCommunity(s,x)}</div><div id="seat-comments-content" class="seat-comments-inline">${renderSeatComments(s,x)}</div>`,'','','community')+
  adSlot+
  section('पिछले 5 चुनाव नतीजे',seatHistory(s,x),'','','seat-history')+
  section('चर्चित उम्मीदवार',popularCandidates(s),href(s,'candidates'),'सभी उम्मीदवार देखें','people',true,'candidate-track')+
  adSlot+
  stateNewsSection(s)+
  videosSection(s)+
  morePoliticsSection()
 }</div>`;
}
"""
_sd_a = js.index('function seatDetail(r,x){'); _sd_b = js.index('\n}\n', _sd_a) + 3
js = js[:_sd_a] + _seat + js[_sd_b:]
# remove the old renderCommunity + refreshCommunity (now redefined above; keep the first definitions out)
for fn in ['function renderCommunity(s,x){', 'function refreshCommunity(s,x,selector,preserveDraft=true){']:
    first = js.index(fn); second = js.find(fn, first + 10)
    if second == -1: missing.append('SEATPG dup ' + fn); continue
    # drop the FIRST (older) definition
    end = js.index('\n}\n', first) + 3
    js = js[:first] + js[end:]

# ---- constituency page: no bottom quick links ----
_fl = "   if(r.page)markup+=`<nav class=\"footlinks section\""
if _fl not in js: missing.append('FOOTLINKS')
js = js.replace(_fl, "   if(r.page&&!(r.page==='constituencies'&&r.id))markup+=`<nav class=\"footlinks section\"", 1)

# ---- candidate + party landing pages: no tabs/search, no "other candidates" / "related news" ----
js = js.replace("function infoPage(r,title,description,body,trail=title){",
 "function detailPage(r,title,description,body,trail=title){\n return header(r.state,title,description,trail)+`<div class=\"pagecontent landing-page\">${body}</div>`;\n}\nfunction infoPage(r,title,description,body,trail=title){",1)
for fn in ['function candidateDetail(r,p){','function partyDetail(r,p){']:
    a = js.index(fn); b = js.index('\n}\n', a) + 3
    blk = js[a:b].replace('return infoPage(', 'return detailPage(')
    js = js[:a] + blk + js[b:]
_rm = [
 "+\n section('इस सीट के अन्य उम्मीदवार',isCurrent()?`<div class=\"cards\">${contestantList(s).filter(c=>c.id!==p.id&&c.seat===p.seat).map(c=>personCard(s,c)).join('')||empty('कोई अन्य नमूना उम्मीदवार नहीं','ज्यादा जानकारी के लिए सीट या नामांकन सूची देखें।')}</div>`:empty('उम्मीदवार सूची का इंतजार','सूची जारी होने के बाद उम्मीदवार यहां दिखेंगे।'),href(s,'constituencies',p.seat.id),'सीट देखें')",
 "+\n section('संबंधित खबरें',newsModule(s)),'उम्मीदवार प्रोफाइल');",
 "+\n    section('संबंधित खबरें',newsModule(s)),'दल प्रोफाइल');",
 "+\n section('संबंधित खबरें',newsModule(s)),'दल प्रोफाइल');",
]
_rep = ["", ",'उम्मीदवार प्रोफाइल');", ",'दल प्रोफाइल');", ",'दल प्रोफाइल');"]
for en, hi in zip(_rm,_rep):
    if en not in js: missing.append('CPD ' + en[:50])
    js = js.replace(en, hi, 1)

# ---- Party landing page (home components) ----
for en, hi in [
 ("function constituencyCards(s){\n const cards=s.data.slice(0,8).map(seat=>{", "function constituencyCards(s,seats=s.data.slice(0,8),trackId='constituency-track'){\n const cards=seats.map(seat=>{"),
 ("<div id=\"constituency-track\" data-carousel class=\"candidate-track constituency-track\"", "<div id=\"${trackId}\" data-carousel class=\"candidate-track constituency-track\""),
]:
    if en not in js: missing.append('PARTYPG ' + en[:40])
    js = js.replace(en, hi, 1)
_pd = r"""function partyManifesto(s,p){
 const available=comparisonParties(s);
 let idx=available.findIndex(x=>x.short===p.short); if(idx<0)idx=String(p.short||'').length;
 const rows=[['प्रदेश की प्राथमिकताएं','priorities',manifestoPriorities[s.id]],...manifestoTopics.map(([topic,ic,...ex])=>[topic,ic,ex])];
 return `<div class="manifesto-scroll" tabindex="0" role="region" aria-label="${esc(p.name)} के प्रमुख वादे">
  <table class="manifesto-table party-manifesto-table"><caption class="sr">${esc(p.name)} के घोषणापत्र के प्रमुख वादे (उदाहरण)</caption>
   <thead><tr><th scope="col">मुद्दा</th><th scope="col"><div>${partyLogo(p)}<span>${esc(p.name)} का वादा</span></div></th></tr></thead>
   <tbody>${rows.map(([topic,ic,ex],i)=>`<tr><th scope="row"><div>${icon(ic)}<span>${esc(topic)}</span></div></th><td>${esc(ex[(idx+i)%ex.length])}</td></tr>`).join('')}</tbody>
  </table></div>
  <p class="count">डिजाइन समीक्षा के लिए उदाहरण · ये वादे काल्पनिक हैं</p>`;
}
function partyDetail(r,p){
 const s=r.state;
 const hist=historicalParties(s).find(h=>h.short===p.short)||null;
 const numStat=(value,label)=>`<div class="stat"><b>${value}</b><span>${label}</span></div>`;
 const stats=`<div class="my-seat-stats party-page-stats">
   <div class="stat my-seat-person">${partyLogo(p)}<div><span class="my-seat-stat-label">${esc(p.short)}</span><strong>${esc(p.name)}</strong>${p.symbol?`<small>चुनाव चिह्न: ${esc(p.symbol)}</small>`:''}</div></div>
   ${numStat(hist?hist.seats:'—','2022 में जीती सीटें')}
   ${numStat(hist?hist.voteShare.toFixed(2)+'%':'—','2022 वोट शेयर')}
   ${numStat(hist?hist.contested.toLocaleString('en-IN'):'—','लड़ी गई सीटें')}
   ${numStat(esc(hist?.alliance||'—'),'गठबंधन')}
  </div>`;
 const cands=s.people.filter(c=>c.party.id===p.id||c.party.short===p.short);
 const seen=new Set(), featured=[];
 for(const c of cands){if(seen.has(c.id))continue;seen.add(c.id);featured.push(c);if(featured.length===8)break;}
 const candTrack=featured.length?`<div id="party-candidate-track" data-carousel class="candidate-track" tabindex="0" role="region" aria-label="${esc(p.name)} के चर्चित उम्मीदवार">${featured.map(c=>candidateCard(s,c)).join('')}</div>`
  :empty('इस दल के नमूना उम्मीदवार नहीं','उम्मीदवार सूची जारी होने पर यहां दिखेंगे।');
 const seats=[...new Set(cands.map(c=>c.seat))];
 const seatList=(seats.length?seats:s.data).slice(0,8);
 return detailPage(r,p.name,`${s.name} विधानसभा चुनाव 2027 · दल प्रोफाइल`,
  `<div class="seat-page-hero">${stats}</div>`+
  section('घोषणापत्र',partyManifesto(s,p),href(s,'manifestos'),'सभी दलों की तुलना देखें','party-manifesto',true)+
  section('चर्चित उम्मीदवार',candTrack,href(s,'candidates','',{party:p.id}),'सभी उम्मीदवार देखें','party-people',true,featured.length?'party-candidate-track':'')+
  section('प्रमुख सीटें',constituencyCards(s,seatList,'party-seat-track'),href(s,'constituencies'),'सभी सीटें देखें','party-seats',true,'party-seat-track')+
  adSlot+
  section('पोल नतीजे',`<div class="opinion-pair opinion-pair-single">${partyPollSection(s)}</div>`,'','','party-poll-section')+
  electionSchedule(r)+
  adSlot+
  stateNewsSection(s)+
  videosSection(s)+
  morePoliticsSection(),
  'दल प्रोफाइल');
}
"""
_pa = js.index('function partyDetail(r,p){'); _pb = js.index('\n}\n', _pa) + 3
js = js[:_pa] + _pd + js[_pb:]
js = js.replace("   if(r.page&&!(r.page==='constituencies'&&r.id))markup+=", "   if(r.page&&!((r.page==='constituencies'||r.page==='parties'||r.page==='candidates')&&r.id))markup+=", 1)

# ---- home Public Speaks: same UI as constituency page (4 in a row + inline comment box) ----
_ps_a = js.index('function publicSpeaksSection(state){'); _ps_b = js.index('\n}\n', _ps_a) + 3
js = js[:_ps_a] + r"""function publicSpeaksSection(state){
 return `<section class="section" id="public-speaks" aria-labelledby="public-speaks-title">
  <div class="sectionhead"><h2 class="section-title" id="public-speaks-title">${sectionTitle('जनता की आवाज')}</h2></div>
  <div class="public-feedback-grid seat-feedback-row" id="public-feedback-track" role="region" aria-label="पाठकों की राय" tabindex="0">
   ${publicFeedbackCards(state)}
  </div>
  <form class="section-callout comment-form seat-comment-form" data-home-feedback>
   <div class="section-callout-banner"><div>${icon('file')}<h3><label for="home-feedback-text">आपकी सीट पर क्या मायने रखता है? अपनी राय लिखें</label></h3></div></div>
   <textarea id="home-feedback-text" name="feedback" maxlength="280" rows="3" required placeholder="आपके इलाके में सबसे अहम मुद्दा क्या है?"></textarea>
   <div class="seat-comment-actions"><span class="rate-hint">अधिकतम 280 अक्षर · इसी ब्राउज़र में सेव</span><button class="primary" type="submit">टिप्पणी पोस्ट करें</button></div>
  </form>
 </section>`;
}
""" + js[_ps_b:]
for en, hi in [
 ("const publicFeedbackCardCount=5;", "const publicFeedbackCardCount=4;"),
 (" if(e.target.matches('[data-constituency-comment]')){", """ if(e.target.matches('[data-home-feedback]')){
   e.preventDefault();
   const state=route().state, field=e.target.elements.feedback, text=String(field.value||'').trim();
   if(!text){field.focus();live.textContent='पोस्ट करने से पहले टिप्पणी लिखें।';return;}
   savePublicFeedback(state,{id:'pf-'+Date.now(),name:'आप',location:state.name,feedback:text,likes:0,dislikes:0});
   const track=main.querySelector('#public-feedback-track');
   if(track){track.innerHTML=publicFeedbackCards(state);track.scrollLeft=0;}
   field.value='';
   live.textContent='आपकी टिप्पणी पोस्ट हो गई।';
   return;
 }
 if(e.target.matches('[data-constituency-comment]')){"""),
]:
    if en not in js: missing.append('HOMECM ' + en[:40])
    js = js.replace(en, hi, 1)

# ---- map seat view: one combined vote-share tracker under the title ----
_tt = "return `${inDialog?'':`<div><div class=\"eyebrow\">सीट की झलक</div><h3>${esc(seat.name)}</h3></div>`}"
if _tt not in js: missing.append('VSBAR')
js = js.replace(_tt, r"""const colorOf=p=>electionPartyColors[p?.short]||'#374151';
 const w=Number(data.incumbentShare), ru=Number(data.runnerShare), rest=Math.max(0,100-w-ru);
 const voteBar=`<div class="vote-tracker" role="img" aria-label="${year} वोट शेयर: ${esc(data.incumbent.party.short)} ${w}%, ${esc(data.runnerUp.party.short)} ${ru}%, अन्य ${rest.toFixed(1)}%">
  <div class="vote-tracker-bar" aria-hidden="true"><span style="width:${w}%;background:${colorOf(data.incumbent.party)}"></span><span style="width:${ru}%;background:${colorOf(data.runnerUp.party)}"></span></div>
  <ul class="vote-tracker-legend" aria-hidden="true">
   <li><i style="background:${colorOf(data.incumbent.party)}"></i>${esc(data.incumbent.party.short)} <strong>${w}%</strong></li>
   <li><i style="background:${colorOf(data.runnerUp.party)}"></i>${esc(data.runnerUp.party.short)} <strong>${ru}%</strong></li>
   <li><i class="is-rest"></i>अन्य <strong>${rest.toFixed(1)}%</strong></li>
  </ul></div>`;
 return `${inDialog?voteBar:`<div><div class="eyebrow">सीट की झलक</div><h3>${esc(seat.name)}</h3></div>${voteBar}`}""", 1)

# ---- party logo before party name (seat preview, मेरी सीट, seat page stats) ----
_pn1 = '<strong>${esc(person.name)}</strong><span>${esc(person.party.name)}</span>'
if _pn1 not in js: missing.append('PLOGO 1')
js = js.replace(_pn1, '<strong>${esc(person.name)}</strong><span class="party-with-logo">${seatPartyTile(person.party)}${esc(person.party.name)}</span>', 1)
js = js.replace('<small>${esc(person.party.name)}</small>', '<small class="party-with-logo">${seatPartyTile(person.party)}${esc(person.party.name)}</small>')

# ---- map seat view: phase + polling date ----
_pdold = """ <p class="preview-date">2027 मतदान की तारीख <strong>${isScheduled()?dayFor(seat)+' · नमूना':'इंतजार'}</strong>${isScheduled()?` · चरण ${seat.phase}`:''}</p>"""
if _pdold not in js: missing.append('PDATE')
js = js.replace(_pdold, """ <div class="preview-date preview-poll">${icon('calendar')}<div><span class="preview-poll-label">2027 मतदान · चरण ${seat.phase}</span><strong><time datetime="${stateScheduleSamples[s.id].phases[seat.phase-1][0]}">${scheduleLookupDate.format(new Date(stateScheduleSamples[s.id].phases[seat.phase-1][0]+'T00:00:00Z'))}</time></strong><small>नमूना कार्यक्रम</small></div></div>""", 1)

js = js.replace('''    <div class="poll-actions">
     <button class="primary" type="submit">वोट दें</button>
    </div>''','''    <div class="poll-actions cta-with-count">
     <button class="primary" type="submit">वोट दें</button>
     <span class="cta-count"><strong>${samplePartyShares(state,options,'',pollSeat()?.number||0).reduce((a,p)=>a+p.votes,0).toLocaleString('en-IN')}</strong> लोगों ने वोट दिया</span>
    </div>''',1)

# ---- rule: party / candidate / constituency names link to their landing pages ----
js += r"""
const entityLinkSkip='a,button,label,option,select,textarea,script,style,svg,h1,input,[data-no-entity-link],.poll-chip,.seat-picker,.breaking';
let entityIndexCache=null;
function entityIndex(s){
 if(entityIndexCache&&entityIndexCache.id===s.id)return entityIndexCache.map;
 const map=new Map();
 const add=(k,url)=>{k=String(k||'').trim();if(k&&!map.has(k))map.set(k,url);};
 [...historicalParties(s),...parties].forEach(p=>{add(p.name,href(s,'parties',p.id));});
 [...historicalParties(s),...parties].forEach(p=>{add(p.short,href(s,'parties',p.id));});
 s.data.forEach(x=>add(x.name,href(s,'constituencies',x.id)));
 s.people.forEach(x=>add(x.name,href(s,'candidates',x.id)));
 entityIndexCache={id:s.id,map};return map;
}
let entityLinking=false;
function linkEntities(root){
 const s=route().state; if(!s||!root)return;
 const map=entityIndex(s), here=location.hash;
 entityLinking=true;
 const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode(n){
  const t=n.nodeValue.trim(); if(!t||!(map.has(t)||(t.includes(' · ')&&t.split(' · ').some(x=>map.has(x.trim())))))return NodeFilter.FILTER_REJECT;
  const el=n.parentElement; if(!el||el.closest(entityLinkSkip))return NodeFilter.FILTER_REJECT;
  return NodeFilter.FILTER_ACCEPT;}});
 const hits=[];while(walker.nextNode())hits.push(walker.currentNode);
 const mk=(txt,url)=>{const a=document.createElement('a');a.className='entity-link';a.href=url;a.textContent=txt;return a;};
 hits.forEach(n=>{const t=n.nodeValue.trim();
  if(map.has(t)){const url=map.get(t);if(here&&url===here)return;n.parentNode.replaceChild(mk(n.nodeValue,url),n);return;}
  const frag=document.createDocumentFragment();
  n.nodeValue.split(/( · )/).forEach(part=>{const k=part.trim(),url=map.get(k);
   if(url&&url!==here){const lead=part.match(/^\s*/)[0],tail=part.match(/\s*$/)[0];if(lead)frag.append(lead);frag.append(mk(k,url));if(tail&&tail!==part)frag.append(tail);}
   else frag.append(part);});
  n.parentNode.replaceChild(frag,n);});
 entityLinking=false;
}
let entityLinkQueued=false;
new MutationObserver(()=>{if(entityLinking||entityLinkQueued)return;entityLinkQueued=true;
 queueMicrotask(()=>{entityLinkQueued=false;linkEntities(main);});}).observe(main,{childList:true,subtree:true});
linkEntities(main);
"""

# drop HT-only data no longer rendered
js = re.sub(r"\nconst votingPhoto=\{.*?\n\};\n", "\nconst votingPhoto=null;\n", js, flags=re.S)
js = re.sub(r"\nconst electionEditors=\[.*?\nfunction editorsSection\(\)\{.*?\n\}\n", "\n", js, flags=re.S)

# JS colors: map neutral/teal UI colours (not party data colours) to token hexes
def js_hex(m):
    h = m.group(0)
    (r, g, b), a = hex_rgb(h)
    if a < 1: return h
    return TOK[token_for(h)]
for name in ['seatColor', 'geometry', 'constituencyCardMap', 'miniMap', 'olderVotingHistory', 'swatches']:
    i = js.index('function ' + name + '(')
    j = js.index('\nfunction ', i + 10) if '\nfunction ' in js[i+10:] else len(js)
    js = js[:i] + HEX.sub(js_hex, js[i:j]) + js[j:]
js = js.replace("style=\"margin-top:12px;color:#345b6b\"", "style=\"margin-top:12px\"")
# selected seat = crimson active state (map + cards)
js = js.replace("if(seat.id===selected?.id)return '" + TOK['ink-900'] + "';", "if(seat.id===selected?.id)return '" + TOK['khabar-600'] + "';")
js = js.replace('class="highlighted-seat" points="${selected.poly}" fill="' + TOK['ink-900'] + '" stroke="' + TOK['ink-900'] + '"',
                'class="highlighted-seat" points="${selected.poly}" fill="' + TOK['khabar-600'] + '" stroke="' + TOK['khabar-800'] + '"')
js = js.replace("const scheduleMapPhaseColors=['#a9d6e0',", "const scheduleMapPhaseColors=['#d7dbe0',")
js = js.replace("const schedulePhaseColors=['#00675c',", "const schedulePhaseColors=['#374151',")

# ---------- Khabar layer: tokens + DS overrides ----------
root = ''':root{
 --khabar-50:#FFF5F5;--khabar-100:#FFCDD2;--khabar-200:#EF9A9A;--khabar-300:#E57373;--khabar-400:#D75050;--khabar-500:#C63030;
 --khabar-600:#B71C1C;--khabar-700:#9E1414;--khabar-800:#851010;--khabar-900:#6B0C0C;
 --ink-900:#0F1A2E;--ink-700:#374151;--ink-500:#6B7280;--ink-300:#9CA3AF;--ink-100:#E5E7EB;
 --paper:#FAFAF8;--card:#FFFFFF;--surface-raised:#F3F4F2;--line:#E5E7EB;--line-strong:#D1D5DB;
 --cat-politics:#1A237E;--cat-politics-bg:#E8EAF6;--cat-sports:#E65100;--cat-sports-bg:#FFF3E0;--cat-business:#1B5E20;--cat-business-bg:#E8F5E9;
 --cat-entertainment:#6A1B9A;--cat-entertainment-bg:#F3E5F5;--cat-technology:#0277BD;--cat-technology-bg:#E1F5FE;--cat-international:#00695C;--cat-international-bg:#E0F2F1;
 --success-600:#2E7D32;--success-100:#E8F5E9;--warning-600:#F57F17;--warning-100:#FFFDE7;--info-600:#0277BD;--info-100:#E1F5FE;
 --scrim-86:rgba(15,26,46,0.86);--scrim-28:rgba(15,26,46,0.28);--scrim-04:rgba(15,26,46,0.04);--overlay-soft:rgba(15,26,46,0.50);
 --radius-none:0;--radius-xs:2px;--radius-sm:4px;--radius-md:8px;--radius-lg:12px;--radius-xl:16px;--radius-full:9999px;
 --shadow-xs:0 1px 2px rgba(15,26,46,0.06);--shadow-sm:0 1px 3px rgba(15,26,46,0.10),0 1px 2px rgba(15,26,46,0.06);
 --shadow-md:0 4px 6px rgba(15,26,46,0.10),0 2px 4px rgba(15,26,46,0.06);--shadow-lg:0 10px 15px rgba(15,26,46,0.10),0 4px 6px rgba(15,26,46,0.05);
 --shadow-xl:0 20px 25px rgba(15,26,46,0.10),0 8px 10px rgba(15,26,46,0.04);
 --duration-sm:160ms;--ease-out:cubic-bezier(0.16,1,0.3,1);
 --font-devanagari:"Noto Sans Devanagari",sans-serif;--font-latin:"Poppins",sans-serif;--font-body:"Poppins","Noto Sans Devanagari",sans-serif;
 --max:1280px;color-scheme:light;
}'''

layer = '''
/* ===== Khabar DS layer (authored) ===== */
body{background:var(--paper);color:var(--ink-900);font-family:var(--font-devanagari);line-height:1.7}
.wrap{width:min(100% - var(--space-gutter,32px),var(--max))}
#main{background:var(--card)}
h1,h2,h3,.section-title{font-family:var(--font-devanagari);font-weight:700;letter-spacing:0}
h1{font-size:clamp(28px,4vw,36px);line-height:1.25}
.section-title{font-size:clamp(22px,2.4vw,28px);line-height:1.3}
.maptop .section-title{font-size:clamp(18px,2vw,22px)}
.section-title em,h2 em{font-style:normal;color:inherit;font-weight:700}
h3{font-size:18px;line-height:1.4;font-weight:600}
.mono,.stat b,.snapshot-grid .stat b,.party-seat-count,.seat-side-total strong,time,output{font-family:var(--font-latin)}
a{color:var(--ink-900)}
a:hover{color:var(--khabar-600);text-decoration:none}
:is(button,a,input,select,textarea,summary,[tabindex]):focus-visible{outline:2px solid var(--khabar-600);outline-offset:2px}
button,.primary,.secondary,a.primary,a.secondary{border-radius:var(--radius-sm);font-family:var(--font-devanagari)}
.primary{background:var(--khabar-600);border-color:var(--khabar-600);color:var(--card)}
.primary:hover{background:var(--khabar-700);border-color:var(--khabar-700);color:var(--card)}
.secondary{background:var(--card);border:1px solid var(--line-strong);color:var(--ink-900)}
.secondary:hover{border-color:var(--khabar-600);color:var(--khabar-600)}
.text-cta{color:var(--khabar-600);font-weight:600}
.text-cta:hover{color:var(--khabar-700)}
.panel,.card{background:var(--card);border-color:var(--line)}
.eyebrow,.crumb a{color:var(--khabar-600);font-family:var(--font-devanagari)}
.status{border-radius:var(--radius-full)}
input,select,textarea{border-radius:var(--radius-sm);border-color:var(--line-strong);font-family:var(--font-devanagari)}
.skip-link{position:absolute;left:var(--space-2,8px);top:var(--space-2,8px);z-index:100;background:var(--card);color:var(--ink-900);padding:8px 16px;border-radius:var(--radius-sm);transform:translateY(-200%)}
.skip-link:focus{transform:none}
/* election notice: calm info strip, not alarm */
.election-notice{background:var(--surface-raised);color:var(--ink-900);border-block:1px solid var(--line)}
.election-notice p{font-weight:500}
.countdown-label{font-weight:700;color:var(--ink-700)}
.countdown-unit{background:var(--card);border:1px solid var(--line-strong);border-radius:var(--radius-sm);color:var(--ink-900)}
.countdown-unit b{font-family:var(--font-latin);color:var(--khabar-600)}
.election-notice-body{padding:8px 16px}
.ad-slot{background:var(--surface-raised);color:var(--ink-500);border:1px dashed var(--line-strong)}
dialog{border-radius:var(--radius-lg);box-shadow:var(--shadow-lg)}
dialog::backdrop{background:var(--overlay-soft)}
.election-news-art,.news-visual{background-color:var(--surface-raised)}
.politics-byline,.election-news-tag{color:var(--ink-500)}
/* Sage hierarchy: ink headlines + numbers, crimson reserved for the section rule, primary CTA, active states */
h1,h2,h3,.section-title,.stat b,.snapshot-grid .stat b,.party-seat-count,.seat-side-total strong{color:var(--ink-900)}
.section-title::after{background:var(--khabar-600);width:40px;height:3px;margin-top:8px}
.text-cta{color:var(--ink-900);text-decoration:underline;text-decoration-color:var(--line-strong);text-underline-offset:4px}
.text-cta:hover{color:var(--khabar-600);text-decoration-color:currentColor}
.public-feedback-card blockquote{color:var(--ink-900);font:400 15px/1.75 var(--font-devanagari)}
.election-reading-grid li > span{color:var(--ink-300);font-family:var(--font-latin)}
.election-quick-grid button > span{color:var(--ink-500);text-transform:none;font-weight:500}
.opinion-issue svg,.manifesto-table th svg,.rating-question-icon svg,.section-callout-banner svg{color:var(--ink-500)}
.eyebrow{color:var(--ink-500);font-weight:600;letter-spacing:0;text-transform:none}
.crumb a{color:var(--khabar-600)}
.section-callout-banner{background:var(--surface-raised);border-color:var(--line)}
#main h1{color:var(--ink-900)}
/* map widget: light panel */
.side{background:var(--surface-raised);color:var(--ink-900);border-left:1px solid var(--line);border-radius:0 var(--radius-lg) var(--radius-lg) 0;gap:var(--space-4,16px)}
.side h3,.side strong,.side dd,.side .preview-share,.side .preview-person{color:var(--ink-900)}
.side .eyebrow,.side .preview-context,.side .preview-note,.side .preview-role,.side .constituency-preview dt,.side .preview-person span,.side .preview-share small,.side .muted{color:var(--ink-500)}
.side .preview-numbers > div{background:var(--card);border:1px solid var(--line)}
.side .preview-election{border-color:var(--line)}
.side .primary{background:var(--khabar-600);border-color:var(--khabar-600);color:var(--card)}
.side .preview-actions .secondary,.side .follow-button{background:var(--card);color:var(--ink-900);border-color:var(--line-strong)}
.side .preview-actions .secondary:hover,.side .follow-button:hover{background:var(--card);border-color:var(--khabar-600);color:var(--khabar-600)}
.side:focus{outline:none}
.side-back{align-self:flex-start;border:0;background:none;padding:0;min-height:44px;color:var(--ink-700);font-size:14px;font-weight:600;cursor:pointer}
.side-back:hover{color:var(--khabar-600)}
.state-summary{display:flex;flex-direction:column;gap:16px}
.state-summary h3{font-size:clamp(22px,2.4vw,28px);line-height:1.3}
.state-sum-context,.state-sum-hint{font-size:14px;color:var(--ink-500);margin-top:4px}
.state-sum-winner{display:grid;gap:4px;background:var(--card);border:1px solid var(--line);border-radius:var(--radius-md);padding:12px 16px}
.state-sum-label{font-size:12px;font-weight:600;color:var(--ink-500)}
.state-sum-winner strong{font-size:18px;line-height:1.4}
.state-sum-winner span:last-child{font-size:14px;color:var(--ink-700)}
.state-sum-bar{position:relative;display:flex;height:12px;background:var(--line)}
.state-sum-bar span{flex:none;height:100%}
.state-sum-bar i{position:absolute;top:-4px;bottom:-4px;width:2px;background:var(--ink-900)}
.state-sum-list{list-style:none;margin:0;padding:0}
.state-sum-list li{display:grid;grid-template-columns:12px minmax(0,1fr) 48px 56px;align-items:center;gap:8px;padding:8px 0;border-bottom:1px solid var(--line);font-size:14px}
.state-sum-list.no-share li{grid-template-columns:12px minmax(0,1fr) 48px}
.state-sum-list li i{width:12px;height:12px;border-radius:var(--radius-xs)}
.state-sum-list strong,.state-sum-list small{text-align:right;font-family:var(--font-latin)}
.state-sum-list small{font-size:13px;color:var(--ink-500)}
.state-sum-list .state-sum-head{padding-top:0;font-size:12px;color:var(--ink-500)}
.state-sum-head span:nth-child(n+3){text-align:right}
.state-sum-facts{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:0}
.state-sum-facts div{background:var(--card);border:1px solid var(--line);border-radius:var(--radius-md);padding:8px 12px}
.state-sum-facts dt{font-size:12px;color:var(--ink-500)}
.state-sum-facts dd{margin:0;font-family:var(--font-latin);font-weight:600;font-size:16px}
/* hero stats: Khabar category palette, solid colours (no gradients) */
.state-election-hero .snapshot-grid .stat{--c:var(--cat-politics);--c-bg:var(--cat-politics-bg);background:var(--c-bg);border:1px solid color-mix(in srgb,var(--c) 22%,var(--card));border-radius:0;text-align:center;padding:16px 12px;color:var(--ink-900)}
.state-election-hero .snapshot-grid .stat:nth-child(2){--c:var(--cat-business);--c-bg:var(--cat-business-bg)}
.state-election-hero .snapshot-grid .stat:nth-child(3){--c:var(--cat-entertainment);--c-bg:var(--cat-entertainment-bg)}
.state-election-hero .snapshot-grid .stat:nth-child(4){--c:var(--cat-sports);--c-bg:var(--cat-sports-bg)}
.state-election-hero .snapshot-grid .stat:nth-child(5){--c:var(--cat-technology);--c-bg:var(--cat-technology-bg)}
.state-election-hero .snapshot-grid .stat:nth-child(6){--c:var(--cat-international);--c-bg:var(--cat-international-bg)}
.state-election-hero .snapshot-grid .stat b{color:var(--c);font-size:clamp(22px,2.4vw,30px);font-weight:700}
.state-election-hero .snapshot-grid .stat span{color:var(--ink-900);font-weight:600;font-size:14px;margin-top:4px}
@media (max-width:650px){.state-election-hero .snapshot-grid .stat{padding:12px 8px}.state-election-hero .snapshot-grid .stat b{font-size:20px;white-space:normal}.state-election-hero .snapshot-grid .stat span{font-size:12px}}
/* Janta ki rai report card */
.tone-good{--tone:var(--success-600);--tone-bg:var(--success-100)}
.tone-avg{--tone:var(--cat-sports);--tone-bg:var(--cat-sports-bg)}
.tone-poor{--tone:var(--khabar-600);--tone-bg:var(--khabar-50)}
.rating-badge{display:inline-flex;align-items:center;min-height:24px;padding:2px 10px;border-radius:var(--radius-full);background:var(--tone);color:var(--card);font-size:13px;font-weight:700;line-height:1.4}
.opinion-panels{grid-template-columns:minmax(0,1fr);row-gap:32px}
.opinion-panels > .opinion-panel + .opinion-panel{border-inline-start:0;padding-inline-start:0;border-block-start:1px solid var(--line);padding-block-start:24px}
.rating-report-head h3{font-size:clamp(20px,2.2vw,24px);line-height:1.35}
.rating-report-head p{color:var(--ink-500);font-size:15px;margin-top:4px}
.rating-report-grid{display:grid;grid-template-columns:minmax(260px,1fr) minmax(0,2fr);gap:16px;margin-top:8px}
.rating-overall{display:flex;flex-direction:column;align-items:center;gap:8px;background:var(--card);border:1px solid var(--line);border-radius:var(--radius-xl);padding:24px}
.rating-overall h4{align-self:flex-start;font-size:18px;font-weight:700}
.rating-gauge-wrap{position:relative;width:min(100%,260px);margin-top:8px}
.rating-gauge{display:block;width:100%;height:auto;overflow:visible}
.gauge-track,.gauge-value{fill:none;stroke-width:16;stroke-linecap:round}
.gauge-track{stroke:var(--line)}
.gauge-value{stroke:var(--tone)}
.rating-overall-value{position:absolute;left:0;right:0;bottom:-4px;text-align:center;font-family:var(--font-latin);color:var(--ink-500)}
.rating-overall-value strong{font-size:48px;line-height:1;color:var(--ink-900)}
.rating-overall-value span{font-size:18px}
.rating-overall .rating-badge{margin-top:12px}
.rating-overall-note{font-size:14px;color:var(--ink-500)}
.rating-overall-note strong{color:var(--ink-900);font-family:var(--font-latin)}
.rating-cards{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.rating-card{display:grid;grid-template-columns:48px minmax(0,1fr) 64px;align-items:center;gap:16px;background:var(--card);border:1px solid var(--line);border-radius:var(--radius-xl);padding:16px}
.rating-card-icon{display:grid;place-items:center;width:48px;height:48px;border-radius:var(--radius-lg);background:var(--surface-raised);color:var(--ink-900)}
.rating-card h4{font-size:17px;font-weight:700;line-height:1.4}
.rating-card p{font-size:13px;color:var(--ink-500);margin:2px 0 6px}
.rating-ring-wrap{position:relative;width:64px;height:64px}
.rating-ring{width:64px;height:64px}
.ring-track,.ring-value{fill:none;stroke-width:6}
.ring-track{stroke:var(--line)}
.ring-value{stroke:var(--tone);stroke-linecap:round}
.rating-ring-value{position:absolute;inset:0;display:grid;place-items:center;font-family:var(--font-latin);font-weight:700;font-size:16px;color:var(--ink-900)}
@media (max-width:900px){.rating-report-grid{grid-template-columns:minmax(0,1fr)}}
@media (max-width:560px){.rating-cards{grid-template-columns:minmax(0,1fr)}.rating-card{grid-template-columns:44px minmax(0,1fr) 56px;gap:12px;padding:12px}.rating-card-icon{width:44px;height:44px}.rating-ring-wrap,.rating-ring{width:56px;height:56px}}
.state-sum-rating{display:grid;grid-template-columns:1fr auto;align-items:center;gap:4px 12px;background:var(--card);border:1px solid var(--line);border-radius:var(--radius-md);padding:12px 16px;color:var(--ink-900);text-decoration:none}
.state-sum-rating:hover{border-color:var(--tone);color:var(--ink-900)}
.state-sum-rating .state-sum-label{grid-column:1/-1}
.state-sum-rating-value{font-family:var(--font-latin);color:var(--ink-500)}
.state-sum-rating-value strong{font-size:24px;color:var(--tone)}
.state-sum-rating .rating-badge{justify-self:end}
/* Poll + rate widget pair */
.opinion-pair{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(280px,1fr);gap:16px;align-items:stretch}
.opinion-pair > .panel{background:var(--card);border:1px solid var(--line);border-radius:var(--radius-xl);padding:24px;margin:0}
.opinion-panels > .opinion-pair .opinion-panel{border-block-start:1px solid var(--line);padding-block-start:24px}
.opinion-pair h3{font-size:clamp(20px,2vw,24px);line-height:1.35}
.poll-sub{color:var(--ink-500);font-size:15px;margin-top:4px}
.poll-rows{list-style:none;margin:24px 0 0;padding:0;display:grid;gap:16px}
.poll-row{display:grid;grid-template-columns:minmax(120px,180px) minmax(0,1fr) 72px;align-items:center;gap:16px}
.poll-row-party{display:flex;align-items:center;gap:12px;font-family:var(--font-latin);font-weight:700;font-size:16px;flex-wrap:wrap}
.poll-row-party .party-logo,.poll-row-party > svg{width:36px;height:36px;flex:none}
.poll-row-party .party-logo-fallback{font-size:20px}
.poll-row-party .poll-choice-marker{margin:0;padding:2px 8px;border-radius:var(--radius-full);background:var(--khabar-50);color:var(--khabar-700);font-family:var(--font-devanagari);font-size:12px;font-weight:600}
.poll-row-bar{display:block;height:16px;background:var(--line);border-radius:var(--radius-sm);overflow:hidden}
.poll-row-bar span{display:block;height:100%;border-radius:var(--radius-sm)}
.poll-row strong{text-align:right;font-family:var(--font-latin);font-size:16px}
.poll-foot{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;margin-top:24px;padding-top:16px;border-top:1px dashed var(--line-strong)}
.poll-foot p{display:flex;gap:8px;align-items:flex-start;flex:1 1 280px;color:var(--ink-500);font-size:14px;line-height:1.6}
.poll-foot svg{flex:none;margin-top:2px}
.poll-foot .secondary{min-height:44px}
.rate-widget{display:flex;flex-direction:column;gap:12px}
.rate-issues{list-style:none;margin:4px 0 0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.rate-issues li{display:flex;align-items:center;gap:8px;padding:8px 10px;background:var(--surface-raised);border-radius:var(--radius-md);font-size:13px;font-weight:500}
.rate-issues svg{width:18px;height:18px;flex:none;color:var(--ink-500)}
.rate-select-label{font-size:14px;font-weight:600;margin-top:4px}
.rate-widget select{min-height:44px;padding:8px 12px;background:var(--card);border:1px solid var(--line-strong);border-radius:var(--radius-sm);font-size:15px}
.rate-status{font-size:14px;color:var(--ink-500);display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.rate-status strong{font-family:var(--font-latin);color:var(--ink-900)}
.rate-widget-cta{min-height:44px;width:100%;justify-content:center}
.rate-widget-cta:disabled{background:var(--line);border-color:var(--line);color:var(--ink-500);cursor:not-allowed}
.rate-hint{font-size:12px;color:var(--ink-500)}
.party-poll form[data-party-poll]{display:flex;flex-direction:column;gap:8px;height:100%}
.party-poll form .poll-note{font-size:15px;color:var(--ink-500)}
.party-poll .poll-choices{margin-top:16px}
.party-poll .poll-options{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:12px}
.party-poll .poll-chip{min-height:64px;padding:8px 16px;gap:12px;font-size:16px;font-family:var(--font-latin);border:1px solid var(--line-strong);border-radius:var(--radius-md);background:var(--card)}
.party-poll .poll-chip .party-logo,.party-poll .poll-chip > svg{width:36px;height:36px}
.party-poll .poll-chip .party-logo-fallback{font-size:20px}
.party-poll .poll-chip:has(input:checked){background:var(--khabar-50);border-color:var(--khabar-600);box-shadow:inset 0 0 0 1px var(--khabar-600)}
.party-poll form .poll-actions{margin-top:auto;padding-top:16px}
.party-poll form .poll-actions .primary{min-width:160px;min-height:44px}
@media (max-width:900px){.opinion-pair{grid-template-columns:minmax(0,1fr)}}
@media (max-width:560px){.opinion-pair > .panel{padding:16px}.poll-row{grid-template-columns:minmax(0,1fr) 64px;gap:8px 12px}.poll-row-bar{grid-column:1/-1;grid-row:2;height:12px}.poll-row strong{grid-row:1;grid-column:2}}
/* Public Speaks cards: square corners, avatar, reactions */
#public-speaks .public-feedback-grid,#public-speaks .public-feedback-card,#public-speaks .section-callout,#public-speaks .section-callout-banner{border-radius:0}
.public-feedback-card{gap:16px;padding:16px}
.public-feedback-card blockquote{order:2;flex:1}
.feedback-author{order:1;display:flex;align-items:center;gap:12px;margin:0;padding:0;border:0}
.public-feedback-card .feedback-author{margin-top:0;padding-top:0;border-top:0}
.feedback-author strong{display:block;font-size:15px;line-height:1.4}
.feedback-author > span:last-child > span{display:block;color:var(--ink-500);font-size:13px}
.public-feedback-card figcaption .feedback-avatar{display:grid;color:var(--c);font-size:15px}
.feedback-avatar{--c:var(--cat-politics);--c-bg:var(--cat-politics-bg);flex:0 0 40px;display:grid;place-items:center;width:40px;height:40px;border-radius:var(--radius-full);background:var(--c-bg);color:var(--c);font-weight:700;font-size:15px;font-family:var(--font-devanagari);line-height:1}
.feedback-avatar.tone-business{--c:var(--cat-business);--c-bg:var(--cat-business-bg)}
.feedback-avatar.tone-entertainment{--c:var(--cat-entertainment);--c-bg:var(--cat-entertainment-bg)}
.feedback-avatar.tone-sports{--c:var(--cat-sports);--c-bg:var(--cat-sports-bg)}
.feedback-avatar.tone-technology{--c:var(--cat-technology);--c-bg:var(--cat-technology-bg)}
.feedback-avatar.tone-international{--c:var(--cat-international);--c-bg:var(--cat-international-bg)}
.feedback-actions{order:3;display:flex;gap:8px;padding-top:12px;border-top:1px solid var(--line)}
.feedback-reaction{display:inline-flex;align-items:center;gap:6px;min-height:44px;min-width:44px;padding:0 12px;border:1px solid var(--line-strong);border-radius:var(--radius-sm);background:var(--card);color:var(--ink-700);font-family:var(--font-latin);font-size:14px;font-weight:500;cursor:pointer;transition:color var(--duration-sm),border-color var(--duration-sm),background var(--duration-sm)}
.feedback-reaction:hover{border-color:var(--ink-500);color:var(--ink-900)}
.feedback-reaction[data-feedback-reaction="like"][aria-pressed="true"]{background:var(--success-100);border-color:var(--success-600);color:var(--success-600)}
.feedback-reaction[data-feedback-reaction="dislike"][aria-pressed="true"]{background:var(--khabar-50);border-color:var(--khabar-600);color:var(--khabar-600)}
.feedback-reaction[aria-pressed="true"] svg{fill:currentColor;fill-opacity:.15}
/* reader mugshots (same illustrated sprite as candidate cards) */
.public-feedback-card .feedback-author{align-items:center;gap:16px}
.public-feedback-card .candidate-portrait.feedback-mugshot{display:block;flex:0 0 100px;width:100px;height:100px;margin:0;border-radius:var(--radius-full);border:1px solid var(--line)}
/* colourful reactions */
.feedback-reaction{gap:8px;padding:0 14px;border-radius:var(--radius-full);font-family:var(--font-devanagari);font-weight:600}
.feedback-reaction .reaction-count{font-family:var(--font-latin);font-weight:700}
.feedback-reaction[data-feedback-reaction="like"]{background:var(--success-100);border-color:color-mix(in srgb,var(--success-600) 35%,var(--card));color:var(--success-600)}
.feedback-reaction[data-feedback-reaction="dislike"]{background:var(--khabar-50);border-color:var(--khabar-100);color:var(--khabar-600)}
.feedback-reaction[data-feedback-reaction="like"]:hover{border-color:var(--success-600);color:var(--success-600)}
.feedback-reaction[data-feedback-reaction="dislike"]:hover{border-color:var(--khabar-600);color:var(--khabar-600)}
.feedback-reaction[data-feedback-reaction="like"][aria-pressed="true"]{background:var(--success-600);border-color:var(--success-600);color:var(--card)}
.feedback-reaction[data-feedback-reaction="dislike"][aria-pressed="true"]{background:var(--khabar-600);border-color:var(--khabar-600);color:var(--card)}
.feedback-reaction[aria-pressed="true"] svg{fill:currentColor;fill-opacity:.25}
@media (max-width:560px){.feedback-reaction .reaction-label{display:none}}
/* Janta ki rai: square cards */
:is(#janta-ki-rai,#community) :is(.rating-overall,.rating-card,.rating-card-icon,.opinion-pair > .panel,.poll-chip,.poll-row-bar,.poll-row-bar span,.state-sum-winner,select){border-radius:0}
/* map widget: ruling vs opposition */
.state-sum-side{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--ink-900);padding:12px 16px}
.state-sum-side.is-opposition{border-left-color:var(--ink-300)}
.state-sum-side-head{display:flex;justify-content:space-between;align-items:flex-start;gap:12px}
.state-sum-side-head > div{display:grid;gap:2px}
.state-sum-side-head > div > strong{font-size:16px;line-height:1.4}
.state-sum-side-note{font-size:13px;color:var(--ink-500)}
.state-sum-total{display:grid;justify-items:end;font-size:12px;color:var(--ink-500);line-height:1.2}
.state-sum-total strong{font-family:var(--font-latin);font-size:28px;color:var(--ink-900);line-height:1.1}
.state-sum-parties{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:6px}
.state-sum-parties li{display:inline-flex;align-items:center;gap:6px;padding:4px 8px;background:var(--surface-raised);font-family:var(--font-latin);font-size:13px}
.state-sum-parties li i{width:10px;height:10px}
.state-sum-parties strong{font-weight:700}
/* joined card strips (hairline dividers, no gaps) — matches Public Speaks */
.state-election-hero .snapshot-grid{gap:1px;background:var(--line);border:1px solid var(--line)}
.state-election-hero .snapshot-grid .stat{border:0}
.opinion-panels{row-gap:0}
.rating-report-grid{gap:1px;background:var(--line);border:1px solid var(--line)}
.rating-cards{gap:1px;background:var(--line)}
:is(#janta-ki-rai,#community) :is(.rating-overall,.rating-card){border:0}
.opinion-pair{gap:1px;background:var(--line);border:1px solid var(--line);border-top:0}
:is(#janta-ki-rai,#community) .opinion-pair > .panel{border:0}
:is(#janta-ki-rai,#community) .opinion-panels > .opinion-pair .opinion-panel{border-block-start:0}
/* map widget: square corners */
.side,#main > #map .side,.side :is(.state-sum-side,.state-sum-rating,.state-sum-facts div,.state-sum-winner,.state-sum-bar,.preview-numbers > div,.preview-election,.preview-result){border-radius:0}
/* My constituency: stats strip = top stats; joined cards */
.my-seat-stats{display:grid;grid-template-columns:1.6fr 1.6fr 1fr 1fr 1fr;gap:1px;background:var(--line);border:1px solid var(--line);margin-top:12px}
.my-seat-stats .stat{--c:var(--cat-politics);--c-bg:var(--cat-politics-bg);background:var(--c-bg);border:0;border-radius:0;padding:16px 12px;text-align:center;display:flex;flex-direction:column;justify-content:center;min-width:0}
.my-seat-stats .stat:nth-child(2){--c:var(--cat-business);--c-bg:var(--cat-business-bg)}
.my-seat-stats .stat:nth-child(3){--c:var(--cat-entertainment);--c-bg:var(--cat-entertainment-bg)}
.my-seat-stats .stat:nth-child(4){--c:var(--cat-sports);--c-bg:var(--cat-sports-bg)}
.my-seat-stats .stat:nth-child(5){--c:var(--cat-technology);--c-bg:var(--cat-technology-bg)}
.my-seat-stats .stat:nth-child(6){--c:var(--cat-international);--c-bg:var(--cat-international-bg)}
.my-seat-context{margin-top:12px;font-size:14px;color:var(--ink-500)}
.my-seat-share{display:flex;align-items:baseline;gap:4px;font-family:var(--font-latin);font-weight:700;font-size:16px;color:var(--ink-900)}
.my-seat-person .my-seat-share small{font-size:13px;font-family:var(--font-devanagari);font-weight:400;color:var(--ink-500)}
.my-seat-cta{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:16px;padding:16px;background:var(--khabar-50);border:1px solid var(--khabar-100);border-top:0}
.my-seat-cta > div:first-child{display:grid;gap:2px;flex:1 1 320px}
.my-seat-cta strong{font-size:17px;line-height:1.4}
.my-seat-cta span{font-size:14px;color:var(--ink-700)}
.my-seat-cta-actions{display:flex;flex-wrap:wrap;gap:8px}
.my-seat-poll-cta{border-color:var(--ink-900)!important;font-weight:700}
.my-seat-cta-actions > *{min-height:44px;display:inline-flex;align-items:center;padding:0 20px}
.my-seat-stats .stat b{color:var(--c);font-family:var(--font-latin);font-size:clamp(20px,2.2vw,28px);font-weight:700;line-height:1.2}
.my-seat-stats .stat > span{color:var(--ink-900);font-weight:600;font-size:14px;margin-top:4px}
.my-seat-stats .my-seat-person{flex-direction:row;align-items:center;gap:12px;text-align:left;justify-content:flex-start}
.my-seat-person > div{display:grid;gap:2px;min-width:0}
.my-seat-person strong{color:var(--c);font-size:18px;line-height:1.35}
.my-seat-person small{font-size:13px;color:var(--ink-700)}
.my-seat-stat-label{font-size:12px;font-weight:600;color:var(--ink-700)}
.my-seat-stats .candidate-portrait{flex:0 0 64px;width:64px;height:64px;margin:0;border-radius:var(--radius-full);border:2px solid var(--card)}
.my-seat-stats .party-logo,.seat-party-tile{flex:0 0 64px;width:64px;height:64px;border-radius:0;background:var(--card)}
.seat-party-tile{display:grid;place-items:center;font-family:var(--font-latin);font-weight:700;font-size:18px;border:2px solid var(--card)}
.my-seat-grid{gap:1px;background:var(--line);border:1px solid var(--line);border-top:0;margin-top:0}
.my-seat-grid .my-seat-card{background:var(--card);border:0;border-radius:0;padding:16px;display:flex;flex-direction:column;gap:8px}
.my-seat-card h4{font-size:17px;font-weight:700;margin:0}
.my-seat-people{list-style:none;margin:4px 0 0!important;padding:0!important;display:grid;gap:0!important}
.my-seat-people li + li{border-top:1px solid var(--line)}
.my-seat-people a{display:flex;align-items:center;gap:12px;padding:10px 0;color:var(--ink-900)}
.my-seat-people .candidate-portrait{flex:0 0 56px;width:56px;height:56px;margin:0;border-radius:var(--radius-full);border:1px solid var(--line)}
.my-seat-people span{display:grid;color:var(--ink-900)!important}
.my-seat-people strong{font-size:15px}
.my-seat-people small{font-size:13px;color:var(--ink-500)}
.my-seat-people a:hover strong{color:var(--khabar-600)}
.my-seat-overall{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:10px 12px;background:var(--tone-bg)}
.my-seat-overall > span:first-child{font-size:14px;font-weight:600}
.my-seat-overall strong{font-family:var(--font-latin);font-size:24px;color:var(--tone)}
.my-seat-overall small{font-size:14px;color:var(--ink-500)}
.my-seat-rating-list{list-style:none;margin:0!important;padding:0!important;display:grid;gap:0!important}
.my-seat-rating-list li{display:grid;grid-template-columns:36px minmax(0,1fr) 44px;align-items:center;gap:10px;padding:8px 0;border-bottom:1px solid var(--line)}
.my-seat-rating-list .rating-card-icon{width:36px;height:36px;border-radius:0}
.my-seat-rating-list .rating-card-icon svg{width:18px;height:18px}
.my-seat-rating-name{display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;font-size:14px;font-weight:600;color:var(--ink-900)!important}
.my-seat-rating-name .rating-badge{font-size:11px;min-height:20px;padding:1px 8px}
.my-seat-rating-list .rating-ring-wrap,.my-seat-rating-list .rating-ring{width:44px;height:44px}
.my-seat-rating-list .rating-ring-value{font-size:13px}
.my-seat-rate{align-self:flex-start;min-height:44px;margin-top:4px}
.my-seat-poll-rows{margin-top:4px!important;gap:12px!important;padding:0!important}
.my-seat-poll-rows .poll-row{grid-template-columns:minmax(80px,96px) minmax(0,1fr) 52px;gap:10px}
.my-seat-poll-rows .poll-row-party{font-size:14px;gap:8px}
.my-seat-poll-rows .poll-row-party .party-logo,.my-seat-poll-rows .poll-row-party > svg{width:28px;height:28px}
.my-seat-poll-rows .poll-row-bar{height:10px;border-radius:0}
.my-seat-poll-rows .poll-row-bar span{border-radius:0}
.my-seat-poll-rows .poll-row strong{font-size:14px}
.my-seat-rating-list .rating-badge{color:var(--card)!important}
.my-seat-stats .my-seat-date b{font-family:var(--font-devanagari);font-size:clamp(18px,1.8vw,22px)}
@media (max-width:1100px){.my-seat-stats{grid-template-columns:repeat(2,minmax(0,1fr))}}@media (max-width:560px){.my-seat-stats .my-seat-person,.my-seat-stats .stat:last-child{grid-column:1/-1}}
/* popular candidates: party logo + centred metrics */
.candidate-card .candidate-party{display:flex;align-items:center;justify-content:center;gap:8px;font-size:14px;font-weight:600;color:var(--ink-900)}
.candidate-card .candidate-party .seat-party-tile,.candidate-card .candidate-party .party-logo{flex:0 0 32px;width:32px;height:32px;font-size:11px;border:1px solid var(--line);border-radius:0}
.candidate-card .candidate-meta.party-election-metrics{grid-template-columns:repeat(2,minmax(0,1fr));gap:0;text-align:center;border-block:1px solid var(--line);border-top:1px solid var(--line);padding:10px 0;margin-top:4px}
.candidate-card .candidate-meta dt{font-size:12px;color:var(--ink-500)}
.candidate-card .candidate-meta dd{font-size:16px;font-weight:700;line-height:1.35;margin:4px 0 0;color:var(--ink-900)}
.candidate-card .candidate-experience{display:block;text-align:center}
/* top stats: 5 cards */
.state-election-hero .snapshot-grid{grid-template-columns:repeat(5,minmax(0,1fr))}
@media (max-width:910px){.state-election-hero .snapshot-grid{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:650px){.state-election-hero .snapshot-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.state-election-hero .snapshot-grid .stat:last-child{grid-column:1/-1}}
/* manifesto party chips */
.manifesto-controls{grid-template-columns:minmax(0,1fr)}
.manifesto-controls legend{font-size:15px;margin-bottom:12px}
.manifesto-controls fieldset div{display:flex;flex-wrap:nowrap;gap:12px;overflow-x:auto;scroll-snap-type:x proximity;scrollbar-width:thin;padding-bottom:6px}
.manifesto-compare,.manifesto-controls,.manifesto-controls fieldset{min-width:0;max-width:100%}

.manifesto-controls fieldset{display:block;width:100%}
.manifesto-controls fieldset div{width:100%}
.manifesto-controls fieldset label.manifesto-chip{position:relative;flex:0 0 auto;min-width:132px;scroll-snap-align:start;white-space:nowrap}
.manifesto-controls fieldset label.manifesto-chip{display:flex;align-items:center;gap:12px;min-height:64px;padding:8px 16px;border:1px solid var(--line-strong);border-radius:0;background:var(--card);font-family:var(--font-latin);font-size:16px;font-weight:700;cursor:pointer}
.manifesto-chip .party-logo,.manifesto-chip > svg{flex:0 0 36px;width:36px;height:36px}
.manifesto-chip .party-logo-fallback{font-size:20px}
.manifesto-chip .party-logo .abbreviation{font-size:11px}
.manifesto-controls fieldset label.manifesto-chip:hover{border-color:var(--ink-500)}
.manifesto-controls fieldset label.manifesto-chip:has(input:checked){background:var(--khabar-50);border-color:var(--khabar-600);box-shadow:inset 0 0 0 1px var(--khabar-600)}
.manifesto-chip:has(input:focus-visible){outline:2px solid var(--khabar-600);outline-offset:2px}
/* map widget: white background */
.side,#main > #map .side{background:var(--card)}
/* seat view in map widget: same card/divider UI as state stats */
.side .constituency-preview{display:flex;flex-direction:column;gap:12px}
.side .preview-election{display:grid;gap:8px;padding:0;border:0}
.side .preview-note{font-size:12px}
.side .preview-result{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--ink-900);padding:12px 16px}
.side .preview-result + .preview-result{border-left-color:var(--ink-300)}
.side .preview-role{font-size:12px;font-weight:600}
.side .preview-person{font-size:16px;line-height:1.4;margin-top:2px}
.side .preview-person span{font-size:13px;font-weight:400}
.side .preview-result .preview-share{font-family:var(--font-latin);font-size:24px;line-height:1.1;color:var(--ink-900)}
.side .preview-result .preview-share small{font-family:var(--font-devanagari);font-size:12px}
.side .preview-numbers{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:0}
.side .preview-numbers > div{background:var(--card);border:1px solid var(--line);padding:8px 12px}
.side .preview-numbers > div:last-child:nth-child(odd){grid-column:1/-1}
.side .preview-numbers dt{font-size:12px;color:var(--ink-500)}
.side .preview-numbers dd{margin:0;font-family:var(--font-latin);font-weight:600;font-size:16px;color:var(--ink-900)}
.side .preview-date{background:var(--card);border:1px solid var(--line);padding:8px 12px;font-size:14px;color:var(--ink-700)}
.side .preview-date strong{color:var(--ink-900)}
/* key constituency cards: MLA portrait */
.constituency-incumbent dd.constituency-mla{display:flex;align-items:center;gap:12px;margin-top:6px}
.constituency-mla .candidate-portrait{flex:0 0 56px;width:56px;height:56px;margin:0;border-radius:var(--radius-full);border:1px solid var(--line)}
.constituency-mla-text{display:grid;gap:2px;min-width:0}
.constituency-incumbent .constituency-mla-text strong{font-size:15px;font-weight:700;color:var(--ink-900)}
.constituency-incumbent dd .constituency-mla-party{display:flex;align-items:center;gap:6px;font-size:13px;color:var(--ink-700);font-weight:500}
.constituency-mla-party .party-logo,.constituency-mla-party .seat-party-tile{flex:0 0 20px;width:20px;height:20px;border:0;border-radius:0;font-size:8px}
.constituency-mla-party .party-logo-fallback{font-size:12px}
/* wider map widget + leader images */
.maphero,#main > #map .maphero{grid-template-columns:minmax(0,1.8fr) minmax(360px,1fr)}
@media (max-width:1100px){.maphero,#main > #map .maphero{grid-template-columns:minmax(0,1.4fr) minmax(320px,1fr)}}
.preview-result{grid-template-columns:auto minmax(0,1fr) auto;gap:12px}
.preview-avatar{display:block}
.preview-avatar .candidate-portrait{width:56px;height:56px;margin:0;border-radius:var(--radius-full);border:1px solid var(--line)}
.preview-avatar .party-logo,.preview-avatar .seat-party-tile{width:56px;height:56px;border:1px solid var(--line);border-radius:var(--radius-full);background:var(--card)}
.state-sum-side-head{display:grid;grid-template-columns:auto minmax(0,1fr) auto;align-items:center}
.state-sum-logo:empty{display:none}
.state-sum-side-head:has(.state-sum-logo:empty){grid-template-columns:minmax(0,1fr) auto}
.state-sum-logo .party-logo{width:48px;height:48px;border:1px solid var(--line);border-radius:var(--radius-full);background:var(--card)}
/* Top news section */
.top-news .sectionhead{display:flex;align-items:center;justify-content:space-between;gap:16px}
.top-news .top-all{width:auto;font-size:15px}
.top-grid{display:grid;grid-template-columns:minmax(0,2fr) minmax(0,1.15fr) minmax(0,1.15fr)}
.top-grid > * + *{border-left:1px solid var(--line);padding-left:24px;margin-left:24px}
.top-lead a{display:grid;gap:12px;color:var(--ink-900)}
.top-lead-media{position:relative;display:block}
.top-lead .news-visual{aspect-ratio:16/9}
.top-chip{display:inline-flex;align-items:center;padding:2px 10px;background:var(--khabar-600);color:var(--card);font-size:13px;font-weight:700;line-height:1.6}
.top-lead-media .top-chip{position:absolute;left:12px;top:12px;z-index:2}
.top-chip.is-light{background:var(--khabar-50);color:var(--khabar-700);margin-right:12px}
.top-lead h3{font-size:clamp(22px,2.2vw,28px);line-height:1.4;font-weight:700}
.top-summary{font-size:16px;line-height:1.75;color:var(--ink-700)}
.top-meta{display:flex;align-items:center;flex-wrap:wrap;gap:0 6px;font-size:14px;color:var(--ink-500)}
.top-lead a:hover h3,.top-item a:hover h3{color:var(--khabar-600)}
.top-col{display:flex;flex-direction:column}
.top-item a{display:grid;grid-template-columns:120px minmax(0,1fr);gap:12px;align-items:start;padding:12px 0;color:var(--ink-900)}
.top-item + .top-item a{border-top:1px solid var(--line)}
.top-col > .top-item:first-child a{padding-top:0}
.top-item .news-thumb{aspect-ratio:4/3;border-radius:0}
.top-item .news-thumb small{display:none}
.top-item h3{font-size:16px;line-height:1.55;font-weight:600;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.top-item .top-meta{margin-top:6px;font-size:13px}
.top-ad{display:grid;place-items:center;aspect-ratio:300/250;margin-bottom:12px;background:var(--surface-raised);border:1px dashed var(--line-strong);color:var(--ink-500);font-size:14px}
@media (max-width:1024px){.top-grid{grid-template-columns:minmax(0,1.4fr) minmax(0,1fr)}.top-col-ad{grid-column:1/-1;border-left:0!important;margin:24px 0 0!important;padding:24px 0 0!important;border-top:1px solid var(--line);display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 24px}.top-col-ad .top-ad{grid-row:span 2;margin:0}}
@media (max-width:680px){.top-grid{grid-template-columns:minmax(0,1fr)}.top-grid > * + *{border-left:0;margin-left:0;padding-left:0;border-top:1px solid var(--line);margin-top:16px;padding-top:16px}.top-col-ad{grid-template-columns:minmax(0,1fr)}.top-col-ad .top-ad{grid-row:auto;margin-bottom:12px}.top-item a{grid-template-columns:104px minmax(0,1fr)}}
@media (max-width:560px){.state-sum-side-head{gap:10px}.state-sum-logo .party-logo{width:36px;height:36px}.state-sum-side{padding:12px}.state-sum-total strong{font-size:24px}}
/* page tabs: bigger text, 12px vertical padding */
#main > .page-tabs{padding:12px 40px}
.page-tabs .sectnav{gap:28px}
.page-tabs .sectnav a{font-size:17px;font-weight:700}
@media (max-width:650px){#main > .page-tabs{padding:12px 16px}.page-tabs .sectnav{gap:20px}.page-tabs .sectnav a{font-size:16px}}
/* hero: tighter bottom */
#main.state-home > .state-election-hero{padding-top:12px!important;padding-bottom:12px!important}
/* every section: 20px top + bottom */
#main > :is(.section,#map,.election-history),#main > :is(.pagecontent,.homeindex) > .section{padding-top:20px!important;padding-bottom:20px!important;margin-top:0!important;margin-bottom:0!important}
#main > .section > .sectionhead:first-child,#main > .section > .section-title:first-child{margin-top:0}
#map-content{margin-top:16px;flex:1;display:flex;flex-direction:column}
#map-content .maparea{flex:1;display:flex;align-items:center;background-color:var(--card)}
.state-summary{gap:12px}
@media (max-width:650px){.side.is-state{display:flex;border-left:0;border-top:1px solid var(--line);border-radius:0 0 var(--radius-lg) var(--radius-lg)}}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
/* card hover: white bg, 2px crimson stroke, drop shadow */
:is(.candidate-card,.constituency-card,.party-result-card,.public-feedback-card){position:relative;transition:box-shadow var(--duration-sm) var(--ease-out)}
:is(.candidate-card,.constituency-card,.party-result-card,.public-feedback-card):is(:hover,:focus-within),
.panel.linked:is(.candidate-card,.party-result-card):is(:hover,:focus-visible){background:var(--card);border-color:var(--line);box-shadow:inset 0 0 0 2px var(--khabar-600),var(--shadow-lg);z-index:2}
.constituency-card .constituency-card-link:hover,.constituency-card .linked:hover{background:transparent;box-shadow:none}
:is(#candidate-track,#constituency-track,#party-track,#public-feedback-track){padding-block:8px}
/* text CTAs: no stroke, brand red */
.text-cta,.card-view-more,.election-news-read{border:0!important;box-shadow:none!important;outline-offset:2px}
.text-cta,.section-cta .text-cta{color:var(--khabar-600);text-decoration:none}
.text-cta:hover,.text-cta:focus-visible{color:var(--khabar-700);text-decoration:none;background:transparent}
.card-view-more,.election-news-read{color:var(--khabar-600)}
.linked:hover .card-view-more,.linked:focus-visible .card-view-more{color:var(--khabar-700);background:transparent}
/* breaking ticker: marquee (authored on top of the locked snippet) */
.ticker{background:var(--card);border-block:1px solid var(--line)}
.ticker .page-wrap{padding-right:0}
.ticker-items{overflow:hidden;padding:0;gap:0;mask-image:linear-gradient(90deg,transparent 0,#000 24px,#000 calc(100% - 24px),transparent 100%)}
.ticker-track{display:flex;align-items:center;flex:none;gap:0;animation:ticker-scroll 60s linear infinite}
.ticker-items:hover .ticker-track,.ticker-items:focus-within .ticker-track{animation-play-state:paused}
.ticker-track a{display:inline-flex;align-items:center;gap:8px;padding:0 20px;font-family:var(--font-devanagari);font-weight:500;color:var(--ink-900);white-space:nowrap}
.ticker-track a::after{content:"";width:5px;height:5px;margin-left:24px;border-radius:var(--radius-full);background:var(--khabar-200)}
.ticker-track a:hover{color:var(--khabar-600)}
.ticker-tag{color:var(--khabar-600);font-weight:700}
@keyframes ticker-scroll{from{transform:translateX(0)}to{transform:translateX(-100%)}}
@media (prefers-reduced-motion:reduce){.ticker-items{overflow-x:auto;mask-image:none}.ticker-track{animation:none}.ticker-track[aria-hidden]{display:none}}
@media (max-width:768px){.ticker{height:44px;padding-top:0}.ticker .page-wrap{padding-left:0}}
/* news + video card hover: white bg, 2px crimson stroke, drop shadow */
:is(.election-news-card,.election-video-card){position:relative;background:var(--card);transition:box-shadow var(--duration-sm) var(--ease-out)}
:is(.election-news-card,.election-video-card):is(:hover,:focus-visible,:focus-within){background:var(--card);box-shadow:inset 0 0 0 2px var(--khabar-600),var(--shadow-lg);z-index:2;text-decoration:none}
:is(#state-news-track,#election-video-grid){padding-block:8px}
/* section bottom CTAs: 18px, underline on hover */
.section-cta .text-cta{font-size:18px;text-decoration:none}
.section-cta .text-cta:hover,.section-cta .text-cta:focus-visible{text-decoration:underline;text-decoration-thickness:2px;text-underline-offset:4px}
/* share CTA */
.share-row{display:flex;justify-content:flex-end;margin-top:16px}
.share-cta{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 18px;border:1px solid var(--line-strong);border-radius:var(--radius-sm);background:var(--card);color:var(--ink-900);font-family:var(--font-devanagari);font-size:15px;font-weight:600;cursor:pointer}
.share-cta:hover,.share-cta:focus-visible{border-color:var(--khabar-600);color:var(--khabar-600)}
#schedule-lookup-controls{grid-template-columns:minmax(0,1fr) auto auto;gap:16px}
#schedule-lookup-controls .share-row{margin:0;justify-content:flex-end}
@media (max-width:650px){#schedule-lookup-controls{grid-template-columns:minmax(0,1fr) auto}#schedule-lookup-controls select{grid-column:1/-1;width:100%}[data-schedule-seat-result]{justify-self:start;text-align:left}}
/* callouts: one background */
.section-callout{background:var(--surface-raised);border:1px solid var(--line)}
.section-callout .section-callout-banner{background:transparent;border:0}
/* seat picker (search UI, same as map search) */
.seat-picker{position:relative;width:100%;min-width:0}
.seat-picker .searchform{background:var(--card);border:1px solid var(--line-strong);border-radius:0;min-height:44px;padding:0 12px}
.section-callout,#schedule-lookup-controls,.rate-widget{overflow:visible}
.seat-picker input:focus,.seat-picker input:focus-visible{outline:none}
.seat-picker input{font-family:var(--font-devanagari);font-size:15px;color:var(--ink-900)}
.seat-picker input::-webkit-search-cancel-button{display:none}
.seat-picker-icon{display:grid;place-items:center;color:var(--khabar-600)}
.seat-picker .suggest{inset:calc(100% + 4px) 0 auto;width:100%;max-height:300px;z-index:30;padding:4px;border-radius:0}
.seat-option{display:block;width:100%;padding:8px 10px;border:0;border-radius:0;background:none;text-align:left;cursor:pointer;font-family:var(--font-devanagari)}
.seat-option strong{display:block;font-size:15px;font-weight:600;color:var(--ink-900)}
.seat-option small{display:block;font-size:13px;color:var(--ink-500)}
.seat-option:hover,.seat-option:focus-visible{background:var(--khabar-50);outline:none}
.seat-option:hover strong,.seat-option:focus-visible strong{color:var(--khabar-600)}
#schedule-lookup-controls .seat-picker{width:min(100%,360px)}
@media (max-width:650px){#schedule-lookup-controls .seat-picker{grid-column:1/-1;width:100%}}
/* section titles: +4px */
#main .section-title{font-size:clamp(26px,calc(2.4vw + 4px),32px)}
#main .maptop .section-title{font-size:clamp(22px,calc(2vw + 4px),26px)}
/* constituency landing page */
.seat-page-hero{display:grid;gap:16px;padding:8px 0 20px}
.seat-page-actions{display:flex;flex-wrap:wrap;gap:8px}
.seat-page-actions > *{min-height:44px;display:inline-flex;align-items:center;padding:0 18px}
.seat-page-stats{margin-top:0}
.seat-date-callout{margin:0}
.seat-date-row{display:flex;align-items:center;justify-content:flex-end;gap:16px;padding:0 12px 12px;flex-wrap:wrap}
.seat-date-row p{text-align:right}
.seat-date-row small{display:block;color:var(--ink-500);font-size:15px}
.seat-date-row time{display:block;font-weight:700;font-size:18px;color:var(--ink-900)}
.seat-date-row .share-row{margin:0}
.seat-comment-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0;background:var(--card);border-top:1px solid var(--line);border-left:1px solid var(--line)}
.seat-comment-grid .public-feedback-card{border:0;border-right:1px solid var(--line);border-bottom:1px solid var(--line);border-radius:0;background:var(--card)}
.feedback-reaction.is-like{background:var(--success-100);border-color:color-mix(in srgb,var(--success-600) 35%,var(--card));color:var(--success-600)}
.feedback-reaction.is-dislike{background:var(--khabar-50);border-color:var(--khabar-100);color:var(--khabar-600)}
.feedback-reaction.is-like[aria-pressed="true"]{background:var(--success-600);border-color:var(--success-600);color:var(--card)}
.feedback-reaction.is-dislike[aria-pressed="true"]{background:var(--khabar-600);border-color:var(--khabar-600);color:var(--card)}
.seat-comment-form{display:grid;gap:8px;margin-top:16px;padding:16px;background:var(--surface-raised);border:1px solid var(--line)}
.seat-comment-form label{font-weight:700;font-size:16px}
.seat-comment-form textarea{width:100%;min-height:96px;padding:12px;border:1px solid var(--line-strong);border-radius:0;background:var(--card);font:inherit;font-size:15px}
.seat-comment-actions{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.seat-comment-actions .primary{min-height:44px;padding:0 20px}
.seat-candidate-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0;margin-top:8px}
.seat-candidate-grid .candidate-card{border:1px solid var(--line);border-radius:0;background:var(--card)}
.seat-candidate-grid .candidate-card + .candidate-card{border-left:0}
.seat-hist-person{display:flex;align-items:center;gap:8px}
.seat-hist-person > span{display:grid}
.seat-hist-person small{color:var(--ink-500);font-size:14px}
.seat-hist-person .party-logo,.seat-hist-person .seat-party-tile{flex:0 0 32px;width:32px;height:32px;border:1px solid var(--line);border-radius:0;font-size:10px}
.seat-hist-year{font-size:18px}
@media (max-width:1100px){.seat-comment-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){.seat-comment-grid{grid-template-columns:minmax(0,1fr)}}
@media (max-width:900px){.seat-candidate-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
/* seat date callout: single compact row */
.seat-date-callout{display:flex;align-items:center;justify-content:space-between;gap:12px 24px;flex-wrap:wrap;padding:8px 12px}
.seat-date-callout .section-callout-banner{padding:0;min-height:0}
.seat-date-callout .section-callout-banner h3{margin:0}
.seat-date-callout .seat-date-row{padding:0;gap:16px;flex-wrap:nowrap}
.seat-date-callout .seat-date-row p{display:flex;align-items:baseline;gap:8px;white-space:nowrap;text-align:left}
.seat-date-callout .seat-date-row small{display:inline}
.seat-date-callout .seat-date-row time{display:inline}
@media (max-width:640px){.seat-date-callout{gap:8px}.seat-date-callout .seat-date-row{width:100%;justify-content:space-between;flex-wrap:nowrap}.seat-date-callout .seat-date-row p{flex-direction:column;align-items:flex-start;gap:0;white-space:normal}.seat-date-callout .share-cta{padding:0 12px;white-space:nowrap}.seat-date-callout .seat-date-row time{font-size:16px}}
/* seat comments = home Public Speaks strip */
.seat-feedback-row{grid-auto-columns:25%}
.seat-feedback-row .public-feedback-card{scroll-snap-align:start}
@media (max-width:1000px){.seat-feedback-row{grid-auto-columns:calc(100% / 3)}}
@media (max-width:650px){.seat-feedback-row{grid-auto-columns:min(84%,300px)}}
.seat-comment-form.section-callout{display:grid;gap:12px;margin-top:16px;padding:12px 16px 16px;background:var(--surface-raised);border:1px solid var(--line)}
.seat-comment-form .section-callout-banner{padding:0}
.seat-comment-form .section-callout-banner h3,.seat-comment-form .section-callout-banner label{font-size:17px;font-weight:700;margin:0}
/* seat page: follow in title line */
.seat-head-follow{align-self:center}
@media (max-width:650px){.seat-head-follow{align-self:flex-start}}
.seat-head-follow .follow-button{min-height:44px;padding:0 20px;font-size:15px;font-weight:700}
/* party landing page */
.party-page-stats{grid-template-columns:minmax(0,1.8fr) repeat(4,minmax(0,1fr))}
.party-page-stats .my-seat-person .party-logo{flex:0 0 64px;width:64px;height:64px;border-radius:var(--radius-full);border:2px solid var(--card);background:var(--card)}
.party-page-stats .stat:nth-child(5) b{font-family:var(--font-devanagari);font-size:clamp(18px,1.8vw,22px)}
.opinion-pair-single{grid-template-columns:minmax(0,1fr)!important}
.party-manifesto-table th:first-child{width:32%}
@media (max-width:1100px){.party-page-stats{grid-template-columns:repeat(2,minmax(0,1fr))}.party-page-stats .my-seat-person{grid-column:1/-1}}
/* combined vote-share tracker (seat preview) */
.vote-tracker{display:grid;gap:8px}
.vote-tracker-bar{display:flex;height:12px;background:var(--line);overflow:hidden}
.vote-tracker-bar > span{display:block;height:100%}
.vote-tracker-legend{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:4px 16px;font-size:14px;color:var(--ink-700)}
.vote-tracker-legend li{display:inline-flex;align-items:center;gap:6px;font-family:var(--font-latin)}
.vote-tracker-legend i{width:10px;height:10px;display:inline-block}
.vote-tracker-legend i.is-rest{background:var(--line)}
.vote-tracker-legend strong{color:var(--ink-900)}
/* party logo before party name */
/* seat page: rating (left) + vote (right) */
''' + open('/sessions/dreamy-friendly-cannon/mnt/outputs/build/cf_flow.css',encoding='utf-8').read() + '''
/* rating dialog stepper */
dialog.center:has([data-rating-form])[open]{position:fixed!important;inset:0!important;margin:auto!important;width:min(640px,calc(100% - 32px))!important;height:fit-content!important;max-height:calc(100dvh - 32px)!important;padding:28px 32px!important;border:0!important;border-radius:20px!important;box-shadow:0 24px 64px rgba(15,26,46,.22)!important}
dialog.center:has([data-rating-form]) .dialoghead{align-items:center}
dialog.center:has([data-rating-form]) .dialoghead h2{font-size:28px;line-height:1.3;margin:0}
dialog.center:has([data-rating-form]) .rating-close{width:40px;height:40px;border-radius:50%;border:0;background:var(--surface-raised,#F3F3F1);display:grid;place-items:center;color:var(--ink-900);padding:0}
dialog.center:has([data-rating-form]) .rating-close:hover{background:var(--line)}
dialog.center:has([data-rating-form]) .dialog-body{display:block!important;margin-top:20px!important}
dialog .rating-map{display:none!important}
dialog.center:has([data-rating-form]) [data-rating-questions],dialog.center:has([data-rating-form]) .rating-question{border:0!important;padding:0!important;margin:0!important;background:none!important;box-shadow:none!important;min-width:0}
.rq-stars .rq-star{border:0!important;background:none!important;padding:0!important;width:auto!important;height:auto!important;min-width:0!important;font-size:inherit!important;outline:none}
.rq-card{min-width:0}
.rq-progress{display:grid;gap:10px;margin:0 0 20px}
.rq-mla{display:flex;align-items:center;gap:14px;padding:12px 16px;margin:0 0 20px;background:var(--paper,#FAFAF8);border:1px solid var(--line);border-radius:14px}
.rq-mla{justify-content:flex-start!important}
.rq-mla>.candidate-portrait{display:block;width:56px!important;height:56px!important;min-width:56px;max-width:56px;flex:0 0 56px!important;border-radius:50%!important;margin:0!important}
.rq-mla>div{flex:1 1 auto}
.rq-mla>div{display:flex;flex-direction:column;gap:2px;min-width:0}
.rq-mla-label{font-size:14px;color:var(--ink-500)}
.rq-mla strong{font-size:18px;color:var(--ink-900)}
.rq-mla-party{display:flex;align-items:center;gap:6px;font-size:15px;color:var(--ink-700)}
.rq-mla-party .party-logo,.rq-mla-party .seat-party-tile{flex:0 0 20px;width:20px;height:20px;border:0;border-radius:0;background:transparent;font-size:8px}
.rq-mla-share{margin:0!important;margin-left:auto!important;text-align:right;display:flex;flex-direction:column;align-items:flex-end;flex:0 0 auto}
.rq-mla-share strong{font-size:28px;line-height:1.1;color:var(--ink-900);font-family:var(--font-latin)}
.rq-mla-share span{font-size:13px;color:var(--ink-500);white-space:nowrap}
@media(max-width:560px){.rq-mla{padding:12px!important;gap:10px!important}.rq-mla>.candidate-portrait{width:44px!important;height:44px!important;min-width:44px;max-width:44px;flex-basis:44px!important}.rq-mla-share strong{font-size:22px}.rq-mla-share span{font-size:12px}.rq-yr{display:none}.rq-mla strong{font-size:16px}.rq-mla-party{font-size:13px}}
.rq-mla-party .party-logo img{padding:0;width:100%;height:100%;object-fit:contain}
.rq-progress-text{display:flex;justify-content:space-between;align-items:baseline;gap:12px}
.rq-progress-text strong{font-size:16px;color:var(--khabar-600)}
.rq-progress-text span{font-size:14px;color:var(--ink-500)}
.rq-segments{display:grid;grid-template-columns:repeat(6,1fr);gap:6px}
.rq-segments span{height:6px;border-radius:3px;background:var(--line)}
.rq-segments span.is-done{background:var(--khabar-600)}
.rq-card{border:1px solid var(--line);border-radius:14px;padding:24px;display:grid;gap:18px}
.rq-head{display:flex;align-items:center;gap:14px}
.rq-icon{width:44px;height:44px;border-radius:10px;background:var(--khabar-50,#FFEBEE);color:var(--khabar-600);display:grid;place-items:center}
.rq-icon svg{width:22px;height:22px}
.rq-label{font-size:14px;font-weight:700;color:var(--khabar-600);letter-spacing:.02em}
.rq-card h3{font-size:22px;line-height:1.4;margin:0}
.rq-stars{display:grid!important;grid-template-columns:repeat(5,1fr);gap:8px;border:0!important}
.rq-star{all:unset;box-sizing:border-box;cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:8px;text-align:center}
.rq-star-box{width:56px;height:56px;border-radius:12px;border:1.5px solid var(--line-strong,#C9C9C9);display:grid;place-items:center;color:transparent;background:var(--card);transition:background .15s,border-color .15s,transform .1s}
.rq-star-box svg path{stroke:var(--ink-500)}
.rq-star:hover .rq-star-box{border-color:#D4A04A}
.rq-star:active .rq-star-box{transform:scale(.95)}
.rq-star.is-filled .rq-star-box{background:#FDF0D9;border-color:#D4A04A;color:#D4A04A}
.rq-star.is-filled .rq-star-box svg path{stroke:#D4A04A}
.rq-star:focus-visible .rq-star-box{outline:2px solid var(--khabar-600);outline-offset:2px}
.rq-star-label{font-size:14px;color:var(--ink-700)}
.rq-hint{margin:0!important;padding:12px 16px;background:var(--surface-raised,#F3F3F1);border-radius:8px;font-size:15px;color:var(--ink-700)}
.rq-actions{display:flex;justify-content:space-between;gap:12px;margin-top:24px}
.rq-actions button{min-width:150px;height:44px;border-radius:8px;font-size:16px;font-weight:600}
.rq-actions .secondary{background:var(--card);border:1.5px solid var(--ink-900);color:var(--ink-900)}
.rq-actions .primary:disabled{background:var(--line)!important;border-color:var(--line)!important;color:var(--ink-500)!important;cursor:not-allowed}
dialog.center:has([data-rating-form]) .public-feedback-form{border:1px solid var(--line);border-radius:14px;padding:24px}
dialog.center:has([data-rating-form]) .public-feedback-form input{border-radius:8px}
dialog.center:has([data-rating-form]) .public-feedback-actions .primary{border-radius:8px;min-width:150px;height:44px}
@media(max-width:560px){dialog.center:has([data-rating-form]) .dialoghead h2{font-size:22px}dialog.center:has([data-rating-form])[open]{padding:20px 16px!important;border-radius:16px!important}.rq-card{padding:16px}.rq-star-box{width:48px;height:48px}.rq-star-label{font-size:11px;white-space:nowrap}.rq-stars{gap:4px!important}.rq-actions button{min-width:0;flex:1}.rq-card h3{font-size:19px}}
.seat-comments-inline{margin-top:20px}
.entity-link{color:inherit!important;text-decoration:none!important;font:inherit}
.entity-link:hover,.entity-link:focus-visible{color:var(--khabar-600,#B71C1C)!important;text-decoration:underline!important;text-underline-offset:3px}
.my-seat-date{margin:16px 0}
.my-seat-vote-tracker{margin:16px 0 0}
.landing-page>*+:is(section,aside,.section){border-top:1px solid var(--line)}
.seat-opinion-pair{display:grid;grid-template-columns:1fr 1fr;gap:20px;align-items:stretch}
.seat-opinion-pair>*{margin:0!important;border-radius:0}
.seat-rating-box{padding:20px;display:flex;flex-direction:column;gap:14px}
.seat-rating-box h3{margin:0;font-size:20px}
.seat-rating-summary{all:unset;box-sizing:border-box;cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:8px;padding:16px 24px 20px;border:1px solid transparent;width:100%}
.seat-rating-summary:hover{border-color:var(--khabar-600,#B71C1C)}
.seat-rating-summary:focus-visible{outline:2px solid var(--khabar-600,#B71C1C);outline-offset:2px}
.seat-rating-summary .rating-gauge-wrap{position:relative}
.seat-rating-meta{display:flex;flex-direction:column;align-items:center;gap:6px;text-align:center}
.seat-rating-meta .rating-badge{margin-top:12px}
.seat-rating-meta p{margin:0;font-size:16px!important;color:var(--ink-600,#555)}
.seat-rating-toggle{display:inline-flex;align-items:center;gap:4px;color:var(--khabar-600,#B71C1C);font-weight:600;font-size:14px}
.seat-rating-toggle svg{transition:transform .2s}
.seat-rating-summary[aria-expanded="true"] .seat-rating-toggle svg{transform:rotate(180deg)}
.seat-rating-summary .when-open,.seat-rating-summary[aria-expanded="true"] .when-closed{display:none}
.seat-rating-summary[aria-expanded="true"] .when-open{display:inline}
.seat-rating-breakup-panel{margin:0 0 20px;scroll-margin-top:120px}
.seat-rating-breakup-panel[hidden]{display:none}
.seat-rating-breakup{display:grid!important;grid-template-columns:repeat(6,minmax(0,1fr))!important;gap:1px!important;margin:0!important;padding:1px!important;list-style:none;background:var(--line)}
#community .seat-rating-breakup .rating-card{grid-template-columns:minmax(0,1fr) 48px!important;grid-template-rows:auto auto;align-items:start!important;border:0;border-radius:0;margin:0;padding:12px!important;gap:10px!important;background:var(--card)}
.seat-rating-breakup .rating-card-icon{display:grid!important;grid-column:1;grid-row:1;width:32px!important;height:32px!important;border-radius:0}
.seat-rating-breakup .rating-card-icon svg{width:18px;height:18px}
.seat-rating-breakup .rating-card-body{grid-column:1/-1;grid-row:2}
.seat-rating-breakup .rating-ring-wrap{grid-column:2;grid-row:1;align-self:start}
.seat-rating-breakup .rating-card-body p{font-size:13px!important}
.seat-rating-breakup .rating-card-icon svg{width:16px;height:16px}
.seat-rating-breakup .rating-card-body h4{font-size:15px;margin:0}
.seat-rating-breakup .rating-card-body p{margin:2px 0 4px}
.seat-rating-breakup .rating-ring-wrap,.seat-rating-breakup .rating-ring-wrap svg{width:48px;height:48px}
.seat-opinion-pair>:nth-child(2){border:1px solid var(--line,#E5E5E5);padding:20px;background:#fff}
.seat-rating-cta{display:flex;flex-direction:column;align-items:flex-start;gap:6px;margin-top:auto}
.seat-rating-cta .primary{width:160px;height:44px;padding:8px 13px;font-size:14px}
.seat-opinion-pair>:nth-child(2){display:flex;flex-direction:column}
.seat-rating-cta .rate-hint{margin:0}
.seat-rating-cta{align-items:stretch!important}
.cta-with-count{display:flex!important;align-items:center;justify-content:space-between;gap:12px;flex-wrap:nowrap}
.cta-with-count .primary{flex:0 1 160px;min-width:110px}
.cta-count{text-align:right;white-space:nowrap}
.cta-count{font-size:14px;color:var(--ink-500)}
.cta-count strong{color:var(--ink-900);font-family:var(--font-latin)}
.seat-opinion-pair .poll-actions{margin-top:auto}
.seat-opinion-pair .party-poll form{display:flex;flex-direction:column;height:100%}
@media(max-width:900px){.seat-opinion-pair{grid-template-columns:1fr}.seat-rating-breakup{display:flex!important;overflow-x:auto;scroll-snap-type:x mandatory}.seat-rating-breakup .rating-card{flex:0 0 200px;scroll-snap-align:start}}

.party-with-logo{display:flex!important;align-items:center;gap:6px;margin-top:4px;width:100%}
.party-with-logo .party-logo,.party-with-logo .seat-party-tile{flex:0 0 20px;width:20px;height:20px;border:0;border-radius:0;background:transparent;font-size:8px}
.party-with-logo .party-logo img{padding:0}
.party-with-logo .party-logo-fallback{font-size:12px}
/* seat preview: phase + date */
.side .preview-date.preview-poll{display:flex;align-items:center;gap:12px;padding:10px 12px}
.preview-poll > svg{flex:none;color:var(--khabar-600);width:22px;height:22px}
.preview-poll > div{display:grid;gap:2px}
.preview-poll-label{font-size:13px;font-weight:600;color:var(--ink-500)}
.preview-poll strong{font-size:17px;color:var(--ink-900)}
.preview-poll small{font-size:12px;color:var(--ink-500)}
/* primary CTAs: black */
.primary,a.primary,button.primary,.side .primary,.rate-widget-cta,.party-poll form .poll-actions .primary{background:var(--ink-900);border-color:var(--ink-900);color:var(--card)}
.primary:hover,a.primary:hover,button.primary:hover,.side .primary:hover{background:var(--ink-700);border-color:var(--ink-700);color:var(--card)}
.rate-widget-cta:disabled{background:var(--line);border-color:var(--line);color:var(--ink-500)}
.party-logo.has-logo{background:var(--card)}
.party-logo.has-logo img{padding:2px;background:transparent}
'''

# ---- rating dialog: stepper UI (design ref), centred ----
_rq = [
("""  <div class="rating-progress">
   <span data-rating-progress></span>
   <progress aria-label="बुनियादी सुविधाओं की रेटिंग के पूरे हुए सवाल" data-rating-progress-bar max="${ratingQuestions.length}" value="0"></progress>
  </div>""",
"""  ${seat.index!=null?(()=>{const smp=constituencySample(state,seat),m=smp.incumbent;return m?`<div class="rq-mla">${portrait(m)}<div><span class="rq-mla-label">मौजूदा विधायक</span><strong>${esc(m.name)}</strong><span class="rq-mla-party">${seatPartyTile(m.party)}${esc(m.party.name)}</span></div><p class="rq-mla-share"><strong>${smp.incumbentShare}%</strong><span>वोट शेयर<span class="rq-yr"> · 2022</span></span></p></div>`:'';})():''}
  <div class="rating-progress rq-progress">
   <div class="rq-progress-text" data-rating-progress></div>
   <progress class="sr" aria-label="बुनियादी सुविधाओं की रेटिंग के पूरे हुए सवाल" data-rating-progress-bar max="${ratingQuestions.length}" value="0"></progress>
   <div class="rq-segments" data-rating-segments aria-hidden="true"></div>
  </div>"""),
(""" const progressBar=dialog.querySelector('[data-rating-progress-bar]');""",
 """ const progressBar=dialog.querySelector('[data-rating-progress-bar]');
 const segs=dialog.querySelector('[data-rating-segments]');"""),
]
for en, hi in _rq:
    if en not in js: missing.append('RQ ' + en[:40])
    js = js.replace(en, hi, 1)
_sq_a = js.index(' function showQuestion(){')
_sq_b = js.index(' function saveResponse(){')
js = js[:_sq_a] + r""" const rqStar='<svg viewBox="0 0 24 24" width="26" height="26"><path d="M12 2.8l2.8 5.8 6.3.9-4.6 4.4 1.1 6.3L12 17.2l-5.6 3 1.1-6.3L2.9 9.5l6.3-.9z" fill="currentColor" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>';
 function setProgress(done){
  const total=ratingQuestions.length;
  progress.innerHTML=done?`<strong>सभी ${total} सवालों के जवाब दिए गए</strong><span>आखिरी चरण</span>`:`<strong>सवाल ${index+1} / ${total}</strong><span>${total-index} बाकी</span>`;
  if(segs)segs.innerHTML=ratingQuestions.map((_,i)=>`<span class="${done||i<=index?'is-done':''}"></span>`).join('');
 }
 function showQuestion(){
  const selected=ratings[index];
  setProgress(false);
  question.innerHTML=`<div class="rq-card">
    <div class="rq-head"><span class="rq-icon">${opinionIcon(index)}</span><span class="rq-label">${esc(issueNames[index])}</span></div>
    <h3 id="rating-issue" tabindex="-1">${esc(ratingQuestions[index])}</h3>
    <div class="rating-stars rq-stars" role="group" aria-labelledby="rating-issue">${ratingChoices.map((choice,i)=>{
     const value=i+1, filled=value<=selected;
     return `<button type="button" data-rating-star="${value}" class="rq-star${filled?' is-filled':''}" aria-label="${value} स्टार · ${choice}" aria-pressed="${value===selected}"><span class="rq-star-box" aria-hidden="true">${rqStar}</span><span class="rq-star-label">${choice}</span></button>`;
    }).join('')}</div>
    <p class="rq-hint">रेटिंग देने के लिए स्टार पर टैप करें। 1 यानी बहुत खराब, 5 यानी बहुत अच्छा।</p>
   </div>
   <div class="rq-actions"><button type="button" class="secondary" data-rating-back>${index===0?'रद्द करें':'पीछे'}</button><button type="button" class="primary" data-rating-next${selected?'':' disabled'}>${index+1===ratingQuestions.length?'आगे बढ़ें':'अगला'}</button></div>`;
  showStep(questions);
 }

 question?.addEventListener('click',event=>{
  if(questions.hidden)return;
  if(event.target.closest('[data-rating-back]')){
   if(index===0){dialog.close();return;}
   index-=1;showQuestion();return;
  }
  if(event.target.closest('[data-rating-next]')){
   if(!ratings[index])return;
   if(index+1===ratingQuestions.length){setProgress(true);showStep(form);return;}
   index+=1;showQuestion();return;
  }
  const star=event.target.closest('[data-rating-star]');
  if(!star)return;
  const selected=Number(star.dataset.ratingStar);
  ratings[index]=selected;
  progressBar.value=index+1;
  question.querySelectorAll('[data-rating-star]').forEach(button=>{
   const filled=Number(button.dataset.ratingStar)<=selected;
   button.classList.toggle('is-filled',filled);
   button.setAttribute('aria-pressed',String(button===star));
  });
  question.querySelector('[data-rating-next]').disabled=false;
 });

""" + js[_sq_b:]

# ---- comment flow: name/location -> login -> OTP (see cf_flow.js / cf_flow.css) ----
_cfdir='/sessions/dreamy-friendly-cannon/mnt/outputs/build/'
js += '\n' + open(_cfdir+'cf_flow.js',encoding='utf-8').read()
_cf = [
("""   if(!text){field.focus();live.textContent='पोस्ट करने से पहले टिप्पणी लिखें।';return;}
   savePublicFeedback(state,{id:'pf-'+Date.now(),name:'आप',location:state.name,feedback:text,likes:0,dislikes:0});
   const track=main.querySelector('#public-feedback-track');
   if(track){track.innerHTML=publicFeedbackCards(state);track.scrollLeft=0;}
   field.value='';
   live.textContent='आपकी टिप्पणी पोस्ट हो गई।';
   return;""",
"""   if(!text){field.focus();live.textContent='पोस्ट करने से पहले टिप्पणी लिखें।';return;}
   openCommentFlow(state,null,text,({name,location})=>{
    savePublicFeedback(state,{id:'pf-'+Date.now(),name,location,feedback:text,likes:0,dislikes:0});
    const track=main.querySelector('#public-feedback-track');
    if(track){track.innerHTML=publicFeedbackCards(state);track.scrollLeft=0;}
    field.value='';
   });
   return;"""),
("""   const comments=seatActivity(r.state,x).comments||[];
   const comment={id:'local-'+Date.now(),name:'आप',body,likes:0,dislikes:0};
   saveSeatActivity(r.state,x,{comments:[comment,...comments]});
   refreshCommunity(r.state,x,`[data-comment-id="${comment.id}"]`,false);
   live.textContent='आपकी टिप्पणी पोस्ट हो गई।';
   return;""",
"""   openCommentFlow(r.state,x,body,({name,location})=>{
    const comments=seatActivity(r.state,x).comments||[];
    const comment={id:'local-'+Date.now(),name,location,body,likes:0,dislikes:0};
    saveSeatActivity(r.state,x,{comments:[comment,...comments]});
    refreshCommunity(r.state,x,`[data-comment-id="${comment.id}"]`,false);
   });
   return;"""),
("<span><strong>${esc(c.name)}</strong><span>${esc(x.name)}</span></span></figcaption>",
 "<span><strong>${esc(c.name)}</strong><span>${esc(c.location||x.name)}</span></span></figcaption>"),
]
for en, hi in _cf:
    if en not in js: print('MISSING CF', en[:60])
    js = js.replace(en, hi, 1)

import os
GRAY = '' if os.environ.get('NO_GRAY') else (open('/sessions/dreamy-friendly-cannon/mnt/outputs/build/gray_bump.css').read() if os.path.exists('/sessions/dreamy-friendly-cannon/mnt/outputs/build/gray_bump.css') else '')
doc = f'''<!doctype html>
<html lang="hi" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="उत्तर प्रदेश विधानसभा चुनाव 2027 — सीटें, उम्मीदवार, दल और मतदान कार्यक्रम। लाइव हिन्दुस्तान डिजाइन प्रोटोटाइप।">
<meta name="robots" content="noindex,nofollow">
<title>उत्तर प्रदेश विधानसभा चुनाव 2027 | लाइव हिन्दुस्तान</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;500;700&family=Poppins:wght@400;500;600;700&display=swap" rel="stylesheet">
<!-- Khabar locked snippet: web-header.html (verbatim CSS) -->
<style>{hdr_css}</style>
<!-- Khabar locked snippet: web-footer.html (verbatim CSS) -->
<style>{ftr_css}</style>
<style>
{root}
{src_css}
{layer}
{GRAY}
</style>
</head>
<body>{new_body}<script>{js}</script>
</body>
</html>
'''
# Latin/number font: Noto Sans instead of Poppins (team request)
doc = doc.replace('family=Poppins:wght@400;500;600;700', 'family=Noto+Sans:wght@400;500;600;700')
doc = doc.replace('"Poppins"', '"Noto Sans"').replace("'Poppins'", "'Noto Sans'")
open(OUT, 'w', encoding='utf-8').write(doc)
open('/tmp/out.js', 'w', encoding='utf-8').write(js)
print('written', len(doc)); print('RAW not found:', len(missing))
for m in missing: print('  -', m[:110])
