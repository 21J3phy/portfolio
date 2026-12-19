"""Generate the static portfolio in place with Python 3.9+ and no dependencies."""
import studies
import json
import re
from html import escape, unescape
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
data = json.loads((HERE / 'content.json').read_text())
work = data['work']
tujora_link = f'<a href="https://{work["tujora"]["website"]}/">Tujora</a>'
email = 'niravsurabhi@gmail.com'
github = 'https://github.com/21J3phy'
linkedin = 'https://www.linkedin.com/in/niravss'
resume = '<a href="/Resume.pdf">Résumé <span aria-hidden="true">↗</span></a>'
socials = f'<a href="{github}">GitHub ↗</a><a href="{linkedin}">LinkedIn ↗</a>'
mail = f'<a href="mailto:{email}">{email}</a>'
media = '/core/media/'
pictures = {
    'marschair': ('marschair', 'MARSChair fork and dock on a simplified mobile base', [640, 1200, 1920], 480),
    'absolute-zero': ('ftc-final', 'Blue bumper and exposed drive hardware on Team 12096’s robot', [640, 1200], 480),
    'hopper': ('hopper-drawing-iso', 'Isometric CAD drawing of the six-legged HOPPER rover', [640, 1200], 510),
    'so-101': ('armsim-scene', 'Simulated arm reaching over a table of colored objects', [640], 480),
    'vortex': ('vortex-rig', 'Wind rig with cylinder and pivoting fin on a sliding carriage', [640], 296),
    'tujora': ('bark', 'Bark simulation showing the shaft and reachable directions for a generic robot', [640, 1280], 400),
}
films = {
    'reel': ('workshop', 'Workshop reel', 'MARSChair CAD and room simulation, a physical vacuum engine, then HOPPER in simulated lunar gravity.'),
    'marschair': ('marschair-rows', 'Setting up the room', 'MuJoCo simulation at five times the speed of the source replay. The base places two tables and four chairs.'),
    'hopper': ('hopper-jump', 'Walking, jumping and landing', 'The rover traveled 2.28 m in this lunar simulation. The design study recorded 2.31 m in a separate run.'),
    'so-101': ('so101', 'Two target predictions', 'The orange dot shows the prediction. The white rings identify the target in both simulated camera views.'),
    'enginesound': ('enginesound', 'EngineSound', 'A scripted V12 rev drives the app’s gauges and synthesized audio. The cutaway shows the crank at 1/40 speed.'),
    'spareme': ('spareme', 'SpareMe', 'Website demo of a sample call to reschedule a dental appointment.'),
    'charya': ('charya', 'Charya', 'Website demo of the workspace switching into focus mode.'),
    'lego-vacuum-engine': ('vacuum-engine', 'Vacuum engine', 'Bench footage of the single-cylinder mechanism.'),
}


def film(key, text):
    src, title, caption = films[key]
    small = f' data-small="{media}workshop-small.mp4"' if key == 'reel' else ''
    return f'<a class="watch" aria-label="{text} · {title}" href="{media}{src}.mp4" data-film="{title}" data-caption="{caption}"{small}><span aria-hidden="true">▶</span>{text}</a>'


def image(key, hero=False):
    src, alt, widths, height = pictures[key]
    # The line drawing is a small thumbnail. Keep the large export for the CAD gallery.
    if key == 'hopper':
        widths = [640]
    if not widths:
        return f'<img src="{media}{src}.svg" alt="{alt}" width="800" height="480" loading="lazy">'
    sources = ', '.join(f'{media}{src}-{w}.webp {w}w' for w in widths)
    size = 'min(52vw, 960px)' if hero else 'min(32vw, 600px)'
    load = 'fetchpriority="high"' if hero else 'loading="lazy"'
    return (f'<img src="{media}{src}-{widths[0]}.webp" srcset="{sources}" sizes="(max-width: 720px) 92vw, {size}" '
            f'width="640" height="{height}" alt="{alt}" {load} decoding="async">')


def page(key, title, description, body):
    route = '/' if key == 'home' else f'/{key}/'
    file = ROOT / route.strip('/') / 'index.html'
    file.parent.mkdir(exist_ok=True, parents=True)
    case = key.startswith('work/')
    slug = key.split('/')[-1]
    share = f'studies/share/{slug}.png' if case else 'media/home.png'
    alt = 'Nirav Surabhi and the MARSChair CAD assembly'
    if case:
        alt = work[slug].get('share_alt') or work[slug]['name']+' · '+work[slug]['short']
    assets = '<link rel="stylesheet" href="/core/study.css"><script src="/core/study.js"></script>' if case else ''
    title = escape(title + ' · Nirav Surabhi' if key != 'home' else 'Nirav Surabhi · Robotics and mechanical design')
    description = escape(work[slug]['short'] if case else description)
    if key == 'home':
        description = 'Nirav Surabhi builds robots and the software that moves them. He co-founded Tujora, where he builds Bark, a benchmark for surgical robots.'
    info = {
        '@context': 'https://schema.org',
        '@type': 'ProfilePage' if key in ('home','about') else 'WebPage',
        'url': 'https://niravsurabhi.com'+route,
        'name': unescape(title), 'description': unescape(description),
        'image': 'https://niravsurabhi.com/core/'+share,
    }
    person = {'@type':'Person','name':'Nirav Surabhi','url':'https://niravsurabhi.com/',
              'sameAs':[github,linkedin,'https://x.com/21J3phy']}
    info['mainEntity' if key in ('home','about') else 'author'] = person
    links = []
    for dest, label in [('projects', 'Projects'), ('about', 'About'), ('writing', 'Writing'), ('contact', 'Contact')]:
        current = ' aria-current="page"' if key == dest else (' aria-current="location"' if case and dest == 'projects' else '')
        links.append(f'<a href="/{dest}/"{current}>{label}</a>')
    webring = '''
  <nav class="webring" aria-label="Purdue Hackers webring">
    <svg viewBox="0 0 360 80" aria-hidden="true" fill="none" stroke="currentColor">
      <path id="belt" d="M40 8h280a32 32 0 0 1 0 64H40a32 32 0 0 1 0-64Z"/>
      <use class="teeth" href="#belt" stroke-width="4" stroke-dasharray="5 5"/>
      <defs><g id="pulley">
        <circle r="29" stroke-width="5" stroke-dasharray="5.11 4"/>
        <circle r="27" stroke-width="2"/>
        <circle r="21" stroke-width="1"/>
        <circle r="24" stroke-width="2" stroke-dasharray="0.5 18.35" stroke-linecap="round"/>
      </g></defs>
      <g transform="translate(40 40)"><use href="#pulley"/></g>
      <g transform="translate(320 40)"><use href="#pulley"/></g>
    </svg>
    <a href="https://ring.purduehackers.com/prev" aria-label="Previous site in the webring">←</a>
    <a href="https://ring.purduehackers.com/">Purdue Hackers <span>webring</span></a>
    <a href="https://ring.purduehackers.com/next" aria-label="Next site in the webring">→</a>
  </nav>''' if key == 'home' else ''
    dialog = '''
<dialog id="stage" aria-labelledby="film-title" aria-describedby="film-description">
  <div><form method="dialog"><h2 id="film-title"></h2><button autofocus aria-label="Close video">×</button></form>
  <video playsinline controls preload="none" aria-labelledby="film-title"></video>
  <p id="film-description"></p></div>
</dialog>''' if 'data-film=' in body else ''
    schema = json.dumps(info, ensure_ascii=False).replace('<', r'\u003c')
    file.write_text(f'''<!doctype html>
<!-- Generated by dev/core/build.py -->
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<meta name="theme-color" content="#f8f6ef">
<link rel="canonical" href="https://niravsurabhi.com{route}">
<meta property="og:site_name" content="Nirav Surabhi">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="https://niravsurabhi.com{route}">
<meta property="og:image" content="https://niravsurabhi.com/core/{share}">
<meta property="og:image:alt" content="{escape(alt)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{description}">
<meta name="twitter:image" content="https://niravsurabhi.com/core/{share}">
<meta name="twitter:image:alt" content="{escape(alt)}">
<meta name="twitter:creator" content="@21J3phy">
<script type="application/ld+json">{schema}</script>
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/core/mark.svg">
<link rel="preload" href="/fonts/Archivo-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/core/site.css">
<script defer src="/core/site.js"></script>
{assets}
</head>
<body data-page="{key}">
<a class="skip" href="#main">Skip to content</a>
<header>
  <a class="wordmark" href="/" aria-label="NS · Nirav Surabhi home"><img src="/core/mark.svg" width="36" height="36" alt="">NS</a>
  <nav aria-label="Main">{''.join(links)}{resume}</nav>
</header>
<main id="main" tabindex="-1">
{body}
</main>
<footer id="contact">
  {mail}
  <div><a href="/original.html?mode=tour">Driving tour</a>{socials} {resume} <a href="/contact/">Contact</a></div>{webring}
</footer>{dialog}
</body>
</html>
''')


def home():
    intro = data['intro'].replace('Tujora', tujora_link).replace('MARS Lab', '<a href="/work/marschair/">MARS Lab</a>')
    features = ''
    for k in ('absolute-zero', 'tujora', 'hopper'):
        w = work[k]
        features += f'''<a class="{k}" href="/work/{k}/">
      <div>{image(k)}</div><h3>{w['name']} ↗</h3><p>{w['short']}</p>
    </a>'''
    rows = ''.join(f'<a href="/work/{k}/"><h3>{work[k]["name"]}</h3><p>{work[k]["short"]}</p><span aria-hidden="true">↗</span></a>'
                   for k in ('marschair', 'so-101', 'vortex'))
    page('home', '', data['intro'], f'''
<section class="intro">
  <div>
    <h1>Nirav<br>Surabhi</h1>
    <p>{intro}</p>
    <div class="actions"><a class="jump" href="#work"><span aria-hidden="true">↓</span> Selected work</a>
      {film('reel','Watch reel · 11s')}</div>
  </div>
  <figure class="machine">
    <a href="/work/marschair/">{image('marschair', True)}</a>
    <figcaption><i>Fig. 1</i> <a href="/work/marschair/">MARSChair, attachment CAD ↗</a></figcaption>
  </figure>
</section>
<section id="work">
  <div class="rule"><h2>Selected work</h2><a data-archive href="/projects/">Project archive ↗</a></div>
  <div class="features">{features}</div>
  <div class="rows">{rows}</div>
</section>
<section id="about" class="aside">
  <img src="{media}face-600.webp" width="600" height="600" loading="lazy" alt="Nirav Surabhi">
  <div><h2>About me</h2><p>{data['bio'][0]}</p><p>{data['availability']}</p>
  <div class="actions"><a data-about href="/about/">More about me ↗</a><a href="/contact/">Get in touch ↗</a></div></div>
</section>''')


def projects():
    captions = {'marschair':'Attachment CAD on a reference base', 'tujora':'Bark · Simulated pivot cone',
                'hopper':'Lunar rover CAD', 'so-101':'Simulated tabletop', 'absolute-zero':'Team 12096 on the field', 'vortex':'Wind rig and test carriage'}
    actions = {'marschair':'Watch room simulation', 'hopper':'Watch jump simulation', 'so-101':'Compare predictions'}
    output = '''<h1 class="title">Project archive</h1>
<nav class="jump-list" aria-label="Archive sections"><a href="#robotics">Robotics</a>
<a href="#software">Software</a><a href="#experiments">Experiments</a></nav>
<section id="robotics"><h2>Robotics and hardware</h2>'''
    for k, w in work.items():
        action = film(k, actions[k]) if k in actions else studies.website_link(w)
        if k == 'vortex':
            action = '<a class="text-link" href="/paper.pdf">Read the paper (PDF) ↗</a>'
        progress = f'<p>{escape(w["short"])}</p>' if w.get('progress') else ''
        output += f'''
  <article id="{k}" class="project">
    <figure class="{k}"><a href="/work/{k}/">{image(k)}</a><figcaption>{captions[k]}</figcaption></figure>
    <div><h3><a href="/work/{k}/">{w['name']} ↗</a></h3><small>{w['role']}</small><p>{w['lead']}</p>{progress}{action}</div>
  </article>'''
    output += '</section>'
    for k, group in data['archive'].items():
        output += f'<section class="catalog" id="{k}"><h2>{group["title"]}</h2><div>'
        for item in group['items']:
            slug, title, url = item['id'], item['name'], item['url']
            if url:
                title = f'<a href="{escape(url)}">{title} ↗</a>'
            clip = film(slug, 'Watch demo' if k == 'software' else 'Watch bench footage') if slug in films else ''
            output += f'''<article id="{slug}"><h3>{title}</h3><p>{escape(item['text'])}</p>{clip}</article>\n'''
        output += '</div></section>'
    page('projects', 'Projects', 'Robotics, mechanical design, software and experiments by Nirav Surabhi.', output)


def writing():
    # Keep the original posts in the Notes app as the single source of truth.
    blog = (ROOT / 'blog/index.html').read_text()
    posts = re.findall(r'<article data-post id="([^"]+)" data-date="([^"]+)"[^>]*>\s*<header><p>(.*?)</p><h1>(.*?)</h1></header>', blog)
    if not posts or len(posts) != len(re.findall(r'<article data-post\s+id="', blog)):
        raise ValueError('Check the blog article markup before rebuilding the writing index.')
    rows = ''.join(f'<a href="/blog/#{slug}"><time datetime="{date}">{stamp}</time><h2>{title}</h2><span aria-hidden="true">↗</span></a>'
                   for slug,date,stamp,title in posts)
    page('writing','Writing','Essays from the Notes app on my phone.',f'''
<h1 class="title">Writing</h1>
<p class="deck">I write these in the Notes app on my phone.</p>
<div class="posts">{rows}</div>''')


def personal():
    first, second, last = data['bio']
    second = escape(second).replace('Tujora', tujora_link).replace('Bark', '<a href="/work/tujora/">Bark</a>')
    page('about','About',first,f'''
<section class="bio">
  <div><h1>About me</h1><p>{first}</p><p>{second}</p>
  <p id="guitar">{last}</p>
  <a class="text-link" href="/original.html?mode=page#guitar">Hear my guitar recordings ↗</a></div>
  <img src="{media}face-600.webp" width="600" height="600" alt="Nirav Surabhi">
</section>
<section class="split"><h2>Working together</h2><div><p>{data['availability']}</p>
<a class="text-link" href="/contact/">Contact and résumés ↗</a></div></section>''')
    page('contact','Contact','Contact Nirav Surabhi about engineering roles and collaborations.',f'''
<h1 class="title">Contact</h1><section class="split contact"><h2>Email</h2><div>{mail}<p>{data['availability']}</p></div></section>
<section class="split"><h2>Résumés</h2><div><a href="/Resume.pdf">General (PDF) ↗</a>
<a href="/Resume-Mechanical.pdf">Mechanical engineering (PDF) ↗</a></div></section>
<section class="split"><h2>Elsewhere</h2><div>{socials}<a href="https://x.com/21J3phy">X ↗</a></div></section>''')


if __name__ == '__main__':
    home()
    projects()
    writing()
    personal()
    studies.render(page, work)
    routes = ['/', '/projects/', '/writing/', '/about/', '/contact/', '/blog'] + [f'/work/{key}/' for key in work]
    urls = ''.join(f'  <url><loc>https://niravsurabhi.com{route}</loc></url>\n' for route in routes)
    (ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+urls+'</urlset>\n')
