#!/usr/bin/env python3
"""Draw the animated artwork for the organization profile (profile/*.svg).

Plain SVG with CSS animation, so GitHub shows it without scripts. The fonts are built into each picture and cut
down to the letters it uses: Bricolage Grotesque, Fraunces Italic and JetBrains Mono (SIL OFL, see art/fonts/).
Needs: pip install fonttools brotli.   Run: python3 art/make-profile-art.py
"""
import base64
import html
import io
import math
import re
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'profile'
FONTS = ROOT / 'art/fonts'
SANS = "Nx, Inter, 'Segoe UI', Helvetica, Arial, sans-serif"
SERIF = "NxAccent, Georgia, serif"
MONO = "NxMono, Menlo, Consolas, monospace"
FACES = [('Nx', '100 599', 'body'), ('Nx', '600 749', 'bodyb'), ('Nx', '750 900', 'display'),
         ('NxAccent', '100 900', 'accent'), ('NxMono', '100 900', 'mono')]

INK, INK2, INK3 = '#0B0D17', '#14123A', '#1E1150'
INDIGO, VIOLET, ORANGE, CYAN, GREEN = '#4F46E5', '#8B5CF6', '#F97316', '#22D3EE', '#22C55E'
WA = '#25D366'
SOFT, FAINT = '#C7C2FF', '#8E8AB8'

BASE_CSS = """
@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }
.rise { opacity: 0; animation: rise .9s cubic-bezier(.2,.7,.2,1) forwards; }
@keyframes rise { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: none; } }
.pulse { stroke-dashoffset: 100; animation: pulse 4s linear infinite; }
@keyframes pulse { to { stroke-dashoffset: 0; } }
.spin { animation: spin 14s linear infinite; } @keyframes spin { to { transform: rotate(360deg); } }
.blink { animation: blink 1.6s ease-in-out infinite; } @keyframes blink { 50% { opacity: .3; } }
.nudge { animation: nudge 1.8s ease-in-out infinite; } @keyframes nudge { 50% { transform: translateX(5px); } }
"""


def font_css(doc):
    chars = set(html.unescape(''.join(re.findall(r'>([^<>]+)<', doc)))) | {' '}
    out = []
    for fam, weight, name in FACES:
        if f'{fam},' not in doc:
            continue
        font = TTFont(FONTS / f'{name}.woff2')
        opts = subset.Options()
        opts.flavor, opts.name_IDs, opts.layout_features = 'woff2', [], ['kern', 'liga', 'calt']
        sub = subset.Subsetter(opts)
        sub.populate(text=''.join(chars))
        sub.subset(font)
        buf = io.BytesIO()
        font.flavor = 'woff2'
        font.save(buf)
        data = base64.b64encode(buf.getvalue()).decode()
        out.append(f"@font-face {{ font-family: {fam}; font-weight: {weight}; src: url(data:font/woff2;base64,{data}) format('woff2'); }}")
    return ''.join(out)


def svg(w, h, body, css, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{title}"><title>{title}</title><style>{font_css(body)}{BASE_CSS}{css}</style>{body}</svg>\n')


def backdrop(w, h, rx=22):
    return f'''<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{INK}"/><stop offset=".6" stop-color="{INK2}"/><stop offset="1" stop-color="{INK3}"/></linearGradient>
<radialGradient id="g1" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#7C3AED" stop-opacity=".5"/><stop offset="1" stop-color="#7C3AED" stop-opacity="0"/></radialGradient>
<radialGradient id="g2" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#E0571B" stop-opacity=".32"/><stop offset="1" stop-color="#E0571B" stop-opacity="0"/></radialGradient>
<pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#fff" stroke-opacity=".035"/></pattern>
<clipPath id="frame"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath></defs>
<g clip-path="url(#frame)"><rect width="{w}" height="{h}" fill="url(#bg)"/><rect width="{w}" height="{h}" fill="url(#grid)"/>
<circle cx="{w*.82:.0f}" cy="{h*.15:.0f}" r="{h*.75:.0f}" fill="url(#g1)" class="drift"/><circle cx="{w*.06:.0f}" cy="{h*.95:.0f}" r="{h*.6:.0f}" fill="url(#g2)" class="drift2"/>'''


BACK_CSS = """.drift { animation: drift 12s ease-in-out infinite alternate; } @keyframes drift { to { transform: translate(-40px, 20px); } }
.drift2 { animation: drift2 10s ease-in-out infinite alternate; } @keyframes drift2 { to { transform: translate(30px, -16px); } }"""


def circuits(w, h, paths):
    out = ['<g fill="none" stroke="#8B85FF" stroke-opacity=".18" stroke-width="1.4">'] + [f'<path d="{p}"/>' for p in paths] + ['</g>']
    for i, p in enumerate(paths):
        col = [ORANGE, CYAN, VIOLET][i % 3]
        out.append(f'<path d="{p}" fill="none" stroke="{col}" stroke-width="2.2" stroke-linecap="round" pathLength="100" '
                   f'stroke-dasharray="5 95" class="pulse" style="animation-duration:{3.6 + i % 3}s;animation-delay:{i * .6:.1f}s"/>')
    return ''.join(out)


def hero():
    w, h, L = 1280, 420, 9
    paths = ['M0 70 H180 L220 110 H420', 'M640 0 V40 L680 80', 'M1280 300 H1130 L1090 260 H900',
             'M0 330 H150 L190 290 H330', 'M760 70 H900 L940 100 H1100 L1140 60 H1280', 'M700 420 V350 L740 320 H980']
    phrases = ['and actually sell.', 'and rank on Google.', 'and bring in leads.']
    rot, rcss = [], []
    n = len(phrases)
    for i, ph in enumerate(phrases):
        a, b = i * 100 / n, (i + 1) * 100 / n
        rot.append(f'<text x="0" y="0" font-family="{SERIF}" font-style="italic" font-size="31" font-weight="600" fill="{ORANGE}" class="ph{i}">{ph}</text>')
        rcss.append(f'.ph{i} {{ opacity: 0; animation: ph{i} {L * 1.5}s infinite; }}'
                    f'@keyframes ph{i} {{ 0%, {a:.2f}% {{ opacity: 0; transform: translateY(10px); }} {a + 2:.2f}%, {b - 2:.2f}% {{ opacity: 1; transform: none; }} '
                    f'{b:.2f}%, 100% {{ opacity: 0; transform: translateY(-10px); }} }}')
    bars = []
    heights = [52, 72, 58, 84, 100]
    cols = [INDIGO, '#6366F1', '#7C3AED', VIOLET, ORANGE]
    for i, (hh, c) in enumerate(zip(heights, cols)):
        x = 882 + i * 44
        bars.append(f'<rect x="{x}" y="{302 - hh}" width="30" height="{hh}" rx="5" fill="{c}" class="bar" style="animation-delay:{i * .12:.2f}s"/>')
    pcts = [(0, '0'), (1, '38'), (2, '67'), (3, '84'), (4, '92')]
    pc, pcss = [], []
    for k, v in pcts:
        a, b = 8 + k * 6, (8 + (k + 1) * 6) if k < 4 else 92
        pc.append(f'<text x="1138" y="238" text-anchor="middle" font-family="{MONO}" font-size="19" font-weight="700" fill="#fff" class="pc{k}">{v}</text>')
        pcss.append(f'.pc{k} {{ opacity: 0; animation: pc{k} {L}s infinite; }} @keyframes pc{k} {{ 0%, {a}% {{ opacity: 0; }} {a + .01}%, {b}% {{ opacity: 1; }} {b + .01}%, 100% {{ opacity: 0; }} }}')
    body = backdrop(w, h) + circuits(w, h, paths) + f'''
<g class="rise"><g transform="translate(118 150)"><circle r="62" fill="none" stroke="{VIOLET}" stroke-opacity=".5" stroke-width="2" stroke-dasharray="4 10" class="spin"/>
<path d="M0 -52 L45 -26 L45 26 L0 52 L-45 26 L-45 -26 Z" fill="url(#hex)" class="float"/>
<text x="0" y="17" text-anchor="middle" font-family="{SANS}" font-size="50" font-weight="800" fill="#fff" class="float">N</text></g></g>
<defs><linearGradient id="hex" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{INDIGO}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>
<linearGradient id="title" x1="0" x2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="{SOFT}"/></linearGradient>
<linearGradient id="line" x1="0" x2="1"><stop offset="0" stop-color="{INDIGO}"/><stop offset="1" stop-color="{ORANGE}"/></linearGradient></defs>
<text x="208" y="128" font-family="{SANS}" font-size="15" font-weight="700" letter-spacing="3.2" fill="{SOFT}" class="rise">DIGITAL AGENCY · OPEN SOURCE</text>
<text x="206" y="186" font-family="{SANS}" font-size="52" font-weight="800" letter-spacing="-1.3" fill="url(#title)" class="rise" style="animation-delay:.12s">Nexonic Technologies</text>
<text x="208" y="234" font-family="{SANS}" font-size="27" font-weight="700" fill="#fff" class="rise" style="animation-delay:.25s">Websites that look good</text>
<g transform="translate(532 234)">{''.join(rot)}</g>
<text x="208" y="276" font-family="{SANS}" font-size="16.5" fill="{SOFT}" class="rise" style="animation-delay:.4s">Web design · SEO · Google &amp; Meta Ads · AI chatbots · E-commerce</text>
<g class="rise" style="animation-delay:.55s"><rect x="206" y="304" width="300" height="42" rx="21" fill="#fff" fill-opacity=".06" stroke="#fff" stroke-opacity=".14"/>
<circle cx="228" cy="325" r="5" fill="{GREEN}" class="blink"/><text x="244" y="331" font-family="{SANS}" font-size="16" font-weight="600" fill="#fff">nexonictechnologies.com</text></g>
<g class="rise" style="animation-delay:.35s">
<rect x="860" y="112" width="330" height="212" rx="16" fill="#0E1022" stroke="#fff" stroke-opacity=".12"/>
<circle cx="880" cy="131" r="5" fill="#FF5F57"/><circle cx="897" cy="131" r="5" fill="#FEBC2E"/><circle cx="914" cy="131" r="5" fill="#28C840"/>
<rect x="936" y="124" width="200" height="14" rx="7" fill="#fff" fill-opacity=".07"/>
<text x="882" y="178" font-family="{SANS}" font-size="13" font-weight="600" fill="{SOFT}">Organic traffic</text>
<text x="882" y="204" font-family="{SANS}" font-size="23" font-weight="800" fill="#fff">Growing</text>
<path d="M1000 196 L1030 186 L1052 190 L1078 170 L1096 160" fill="none" stroke="{GREEN}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" pathLength="100" class="spark"/>
{''.join(bars)}
<circle cx="1138" cy="232" r="27" fill="none" stroke="#fff" stroke-opacity=".1" stroke-width="5"/>
<circle cx="1138" cy="232" r="27" fill="none" stroke="{GREEN}" stroke-width="5" stroke-linecap="round" pathLength="100" stroke-dasharray="92 100" class="ring" transform="rotate(-90 1138 232)"/>
{''.join(pc)}
<text x="1138" y="282" text-anchor="middle" font-family="{SANS}" font-size="11.5" fill="{FAINT}">PageSpeed</text>
</g>
<g class="toast"><rect x="930" y="340" width="262" height="50" rx="14" fill="#fff"/>
<circle cx="956" cy="365" r="13" fill="{GREEN}"/><path d="M950 365 L955 370 L963 360" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
<text x="978" y="361" font-family="{SANS}" font-size="13.5" font-weight="800" fill="{INK}">New lead from Google</text>
<text x="978" y="378" font-family="{SANS}" font-size="12" fill="#5B5F6E">Contact form · just now</text></g>
</g>'''
    css = BACK_CSS + ''.join(rcss) + ''.join(pcss) + f"""
.float {{ animation: float 5s ease-in-out infinite; }} @keyframes float {{ 50% {{ transform: translateY(-4px); }} }}
.bar {{ transform-box: fill-box; transform-origin: bottom; animation: bar {L}s cubic-bezier(.3,.8,.3,1) infinite; }}
@keyframes bar {{ 0%, 6% {{ transform: scaleY(0); }} 30%, 92% {{ transform: scaleY(1); }} 100% {{ transform: scaleY(0); }} }}
.ring {{ stroke-dashoffset: 92; animation: ring {L}s ease-out infinite; }}
@keyframes ring {{ 0%, 8% {{ stroke-dashoffset: 92; }} 38%, 92% {{ stroke-dashoffset: 0; }} 100% {{ stroke-dashoffset: 92; }} }}
.spark {{ stroke-dasharray: 100; stroke-dashoffset: 100; animation: spark {L}s ease-in-out infinite; }}
@keyframes spark {{ 0%, 10% {{ stroke-dashoffset: 100; }} 40%, 92% {{ stroke-dashoffset: 0; }} 100% {{ stroke-dashoffset: 100; }} }}
.toast {{ opacity: 0; animation: toast {L}s cubic-bezier(.2,.8,.2,1) infinite; }}
@keyframes toast {{ 0%, 44% {{ opacity: 0; transform: translateY(20px); }} 50%, 88% {{ opacity: 1; transform: none; }} 94%, 100% {{ opacity: 0; transform: translateY(8px); }} }}
"""
    return svg(w, h, body, css, 'Nexonic Technologies: websites that look good and actually sell. Web design, SEO, Google and Meta Ads, AI chatbots, e-commerce.')


def _tape_items(words, size, color='#fff', gap=36):
    one = sum(len(html.unescape(wd)) * size * .58 + gap for wd in words)
    reps = max(1, math.ceil(1700 / one))
    items, x = [], 0
    for _ in range(2 * reps):
        for wd in words:
            items.append(f'<text x="{x:.0f}" y="0" font-family="{SANS}" font-size="{size}" font-weight="800" fill="{color}">{wd}</text>')
            x += len(html.unescape(wd)) * size * .58 + gap
            items.append(f'<text x="{x - 25:.0f}" y="0" font-family="{SERIF}" font-style="italic" font-size="{size}" fill="{ORANGE}">✦</text>')
    return ''.join(items), x / 2


def ribbon():
    w, h, size = 1280, 210, 20
    a = ['Website Design', 'SEO &amp; Google Ranking', 'Google &amp; Meta Ads', 'AI Chatbots', 'E-commerce', 'Social Media', 'EdTech']
    b = ['Free apps', 'Open source', 'No ads', 'No tracking', 'Download Manager', 'IPTV', 'Scruvix', 'TV Server', 'Sentinel']
    def tape(ang, fill, words, cls):
        items, half = _tape_items(words, size)
        return (f'<g transform="translate(640 105) rotate({ang})"><rect x="-800" y="-26" width="1600" height="46" fill="{fill}"/>'
                f'<g class="{cls}" transform="translate(-760 8)">{items}</g></g>'), half
    t1, h1 = tape(-6, '#1F2240', a, 'tapeL')
    t2, h2 = tape(6, 'url(#tp)', b, 'tapeR')
    rr = 52
    body = f'''<defs><clipPath id="c"><rect width="{w}" height="{h}" rx="22"/></clipPath>
<linearGradient id="tp" x1="0" x2="1"><stop offset="0" stop-color="{INDIGO}"/><stop offset="1" stop-color="#7C3AED"/></linearGradient>
<path id="ring" d="M640 105 m-{rr} 0 a{rr} {rr} 0 1 1 {2*rr} 0 a{rr} {rr} 0 1 1 -{2*rr} 0"/></defs>
<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{INK}"/>{t1}{t2}</g>
<g class="spin" style="transform-origin:640px 105px;animation-duration:16s"><circle cx="640" cy="105" r="66" fill="{ORANGE}"/>
<text font-family="{SANS}" font-size="12.5" font-weight="800" fill="#fff"><textPath href="#ring" textLength="{2*math.pi*rr - 4:.1f}" lengthAdjust="spacing">WEB · SEO · ADS · AI · OPEN SOURCE · </textPath></text></g>
<text x="640" y="117" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="32" font-weight="600" fill="#fff">N</text>'''
    css = f""".tapeL {{ animation: tapeL 40s linear infinite; }} .tapeR {{ animation: tapeR 44s linear infinite; }}
@keyframes tapeL {{ from {{ transform: translate(-760px, 8px); }} to {{ transform: translate({-760 - h1:.0f}px, 8px); }} }}
@keyframes tapeR {{ from {{ transform: translate({-760 - h2:.0f}px, 8px); }} to {{ transform: translate(-760px, 8px); }} }}"""
    return svg(w, h, body, css, 'Website design, SEO, Google and Meta Ads, AI chatbots, e-commerce, social media, EdTech; free open-source apps')


def button(kind):
    w, h = 300, 76
    spec = {
        'project': (ORANGE, '#fff', 'START A PROJECT', 'Get a free quote', 'M-9 4 L0 -9 L9 4 M0 -9 V10'),
        'whatsapp': (WA, '#fff', 'MESSAGE US DIRECTLY', 'Chat on WhatsApp', None),
        'join': (INDIGO, '#fff', 'JOIN THE COMMUNITY', 'Request an invite', 'M-9 0 H9 M0 -9 V9'),
        'website': ('#1F2240', '#fff', 'VISIT THE WEBSITE', 'nexonictechnologies.com', 'M-8 8 L8 -8 M-2 -8 H8 V2'),
        'follow': ('#7C3AED', '#fff', 'NEW RELEASES IN YOUR FEED', 'Follow on GitHub', 'M-4 -10 A5 5 0 1 0 -4 0 A5 5 0 1 0 -4 -10 M-13 11 C-13 3 5 3 5 11 M10 -4 V4 M6 0 H14'),
    }[kind]
    bg, fg, small, big, icon = spec
    if kind == 'whatsapp':  # a plain chat bubble, not the WhatsApp logo
        glyph = ('<path d="M-11 -9 H11 A4 4 0 0 1 15 -5 V6 A4 4 0 0 1 11 10 H-2 L-9 16 V10 H-11 A4 4 0 0 1 -15 6 V-5 A4 4 0 0 1 -11 -9 Z" fill="#fff"/>'
                 f'<circle cx="-6" cy="0.5" r="2" fill="{WA}" class="dot"/><circle cx="0" cy="0.5" r="2" fill="{WA}" class="dot" style="animation-delay:.2s"/>'
                 f'<circle cx="6" cy="0.5" r="2" fill="{WA}" class="dot" style="animation-delay:.4s"/>')
        circle = 'rgba(0,0,0,.14)'
    else:
        glyph = f'<path d="{icon}" fill="none" stroke="#fff" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" class="bob"/>'
        circle = 'rgba(255,255,255,.16)' if kind != 'project' else 'rgba(0,0,0,.14)'
    body = f'''<defs><clipPath id="b"><rect width="{w}" height="{h}" rx="18"/></clipPath>
<linearGradient id="s" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".28"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>
<g clip-path="url(#b)"><rect width="{w}" height="{h}" fill="{bg}"/><rect x="-120" width="80" height="{h}" fill="url(#s)" class="sweep"/></g>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="17.5" fill="none" stroke="#fff" stroke-opacity=".12"/>
<circle cx="40" cy="38" r="22" fill="{circle}"/><g transform="translate(40 38)">{glyph}</g>
<text x="76" y="32" font-family="{SANS}" font-size="12" font-weight="700" letter-spacing="1.4" fill="{fg}" fill-opacity=".8">{small}</text>
<text x="76" y="56" font-family="{SANS}" font-size="{17 if len(big) > 18 else 20}" font-weight="800" letter-spacing="-.3" fill="{fg}">{big}</text>
<text x="282" y="50" text-anchor="end" font-family="{SANS}" font-size="20" fill="{fg}" class="nudge">→</text>'''
    css = """.sweep { transform: skewX(-18deg); animation: sweep 4.6s ease-in-out infinite; }
@keyframes sweep { 0%, 50% { transform: translateX(0) skewX(-18deg); } 82%, 100% { transform: translateX(540px) skewX(-18deg); } }
.bob { animation: bob 1.8s ease-in-out infinite; } @keyframes bob { 50% { transform: translateY(-2px); } }
.dot { animation: dot 1.2s ease-in-out infinite; } @keyframes dot { 50% { transform: translateY(-2px); opacity: .5; } }"""
    return svg(w, h, body, css, f'{small.title()}: {big}')


def process():
    w, h, L = 1280, 250, 8
    steps = [('01', 'Discover', 'your business, customers and goals'), ('02', 'Design', 'the pages and the look'),
             ('03', 'Build', 'fast, secure and SEO-ready'), ('04', 'Grow', 'rankings, leads and sales')]
    xs = [170, 483, 797, 1110]
    icons = [
        lambda x: f'<circle cx="{x-4}" cy="96" r="12" fill="none" stroke="currentColor" stroke-width="3"/><path d="M{x+5} 105 L{x+14} 114" stroke="currentColor" stroke-width="3.4" stroke-linecap="round"/>',
        lambda x: f'<rect x="{x-17}" y="86" width="34" height="27" rx="4" fill="none" stroke="currentColor" stroke-width="3"/><path d="M{x-17} 94 H{x+17} M{x-8} 94 V113" stroke="currentColor" stroke-width="3"/>',
        lambda x: f'<path d="M{x-6} 88 L{x-17} 100 L{x-6} 112 M{x+6} 88 L{x+17} 100 L{x+6} 112" fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>',
        lambda x: f'<path d="M{x-17} 110 L{x-6} 98 L{x+2} 105 L{x+16} 89 M{x+7} 89 H{x+16} V98" fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>',
    ]
    nodes, css = [], [BACK_CSS]
    for i, (n, t, sub) in enumerate(steps):
        x, a = xs[i], i * 25
        nodes.append(f'''<circle cx="{x}" cy="100" r="40" fill="#15173A" stroke="#fff" stroke-opacity=".12" stroke-width="1.5"/>
<circle cx="{x}" cy="100" r="40" fill="none" stroke="{ORANGE}" stroke-width="3" class="h{i}" style="transform-origin:{x}px 100px"/>
<g class="i{i}" style="color:{FAINT}">{icons[i](x)}</g>
<text x="{x}" y="172" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{ORANGE}" letter-spacing="1">{n}</text>
<text x="{x}" y="200" text-anchor="middle" font-family="{SANS}" font-size="23" font-weight="800" fill="#fff">{t}</text>
<text x="{x}" y="224" text-anchor="middle" font-family="{SANS}" font-size="14.5" fill="{SOFT}">{sub}</text>''')
        css.append(f'''.h{i} {{ opacity: 0; animation: h{i} {L}s infinite; }}
@keyframes h{i} {{ 0%, {a}% {{ opacity: 0; transform: scale(.9); }} {a + 2}%, {a + 20}% {{ opacity: 1; transform: scale(1); }} {a + 25}%, 100% {{ opacity: 0; transform: scale(1.25); }} }}
.i{i} {{ animation: i{i} {L}s infinite; }} @keyframes i{i} {{ 0%, {a}% {{ color: {FAINT}; }} {a + 2}%, {a + 20}% {{ color: #fff; }} {a + 25}%, 100% {{ color: {FAINT}; }} }}''')
    body = backdrop(w, h) + f'''
<path d="M210 100 H1070" stroke="#fff" stroke-opacity=".15" stroke-width="2" stroke-dasharray="2 8" stroke-linecap="round"/>
<path d="M170 100 H1110" stroke="{ORANGE}" stroke-width="3" stroke-linecap="round" pathLength="100" stroke-dasharray="8 92" class="travel"/>
{''.join(nodes)}</g>'''
    css.append(f'''.travel {{ stroke-dashoffset: 8; animation: travel {L}s linear infinite; }}
@keyframes travel {{ 0% {{ stroke-dashoffset: 8; }} 75% {{ stroke-dashoffset: -92; }} 75.01%, 100% {{ stroke-dashoffset: 8; opacity: 0; }} }}''')
    return svg(w, h, body, ''.join(css), 'How we work: 1. Discover, 2. Design, 3. Build, 4. Grow')


def join():
    w, h = 1280, 320
    import random
    rnd = random.Random(11)
    cols, rows = 5, 4
    grid = {}
    for r in range(rows):
        for c in range(cols):
            grid[r, c] = (800 + c * 100 + (50 if r % 2 else 0) + rnd.randint(-14, 14), 52 + r * 70 + rnd.randint(-10, 10))
    pts = list(grid.values())
    pairs = []
    for (r, c), p1 in grid.items():
        for dr, dc in ((0, 1), (1, 0), (1, 1 if r % 2 else -1)):
            q = grid.get((r + dr, c + dc))
            if q:
                pairs.append((p1, q))
    edges = [f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]}" stroke="#8B85FF" stroke-opacity=".2" stroke-width="1.3"/>' for a, b in pairs]
    dots = ''.join(f'<circle cx="{x}" cy="{y}" r="{4 + (i * 7 % 3) * 2}" fill="{[INDIGO, VIOLET, ORANGE, CYAN][i * 3 % 4]}" class="node" '
                   f'style="animation-delay:{(i * 0.37) % 3:.2f}s;transform-origin:{x}px {y}px"/>' for i, (x, y) in enumerate(pts))
    links = ''.join(f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]}" stroke="{ORANGE}" stroke-width="2.2" stroke-linecap="round" pathLength="100" stroke-dasharray="14 86" class="pulse" '
                    f'style="animation-duration:{2.6 + i % 3 * .7:.1f}s;animation-delay:{i * .35:.2f}s"/>' for i, (a, b) in enumerate(pairs[::3]))
    body = backdrop(w, h) + ''.join(edges) + links + dots + f'''
<text x="80" y="104" font-family="{SANS}" font-size="15" font-weight="700" letter-spacing="3.2" fill="{SOFT}" class="rise">OPEN SOURCE COMMUNITY</text>
<text x="78" y="162" font-family="{SANS}" font-size="48" font-weight="800" letter-spacing="-1.2" fill="#fff" class="rise" style="animation-delay:.1s">Build with us.</text>
<text x="80" y="206" font-family="{SERIF}" font-style="italic" font-size="30" font-weight="600" fill="{ORANGE}" class="rise" style="animation-delay:.2s">Join the Nexonic community on GitHub.</text>
<text x="80" y="248" font-family="{SANS}" font-size="17" fill="{SOFT}" class="rise" style="animation-delay:.3s">Request an invite in one click, get the member badge, and help shape our free apps.</text>
<g class="rise" style="animation-delay:.45s"><g class="pop2" style="transform-origin:180px 284px"><rect x="80" y="262" width="200" height="44" rx="22" fill="{ORANGE}"/>
<text x="168" y="290" text-anchor="middle" font-family="{SANS}" font-size="16" font-weight="800" fill="#fff">Request to join</text>
<text x="254" y="290" text-anchor="middle" font-family="{SANS}" font-size="16" fill="#fff" class="nudge">→</text></g></g></g>'''
    css = BACK_CSS + """.node { animation: node 3s ease-in-out infinite; } @keyframes node { 50% { transform: scale(1.35); opacity: .7; } }
.pop2 { animation: pop2 2.6s ease-in-out infinite; } @keyframes pop2 { 50% { transform: scale(1.04); } }"""
    return svg(w, h, body, css, 'Build with us. Join the Nexonic community on GitHub: request an invite in one click.')


def main():
    (OUT / 'hero.svg').write_text(hero())
    (OUT / 'ribbon.svg').write_text(ribbon())
    (OUT / 'process.svg').write_text(process())
    (OUT / 'join.svg').write_text(join())
    for k in ('project', 'whatsapp', 'join', 'website', 'follow'):
        (OUT / f'button-{k}.svg').write_text(button(k))
    print('Wrote artwork to', OUT)


if __name__ == '__main__':
    main()
