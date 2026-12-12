"""Build the profile card, offline HTML and README links from profile.json."""
import argparse
from functools import lru_cache
from html import escape
import json
import os
from pathlib import Path
import urllib.request

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
CFG = ROOT / 'profile.json'
ASSETS = ROOT / 'assets'
FONT = os.environ.get('MONO_FONT', '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf')
BENGALI = ASSETS / 'fonts/NotoSansBengali-Regular.ttf'
W, H = 1100, 565
INK, MUTED, LINE = '#ffffff', '#afafaf', '#484848'


@lru_cache
def font(size):
    try:
        return ImageFont.truetype(FONT, size)
    except OSError:
        return ImageFont.truetype('DejaVuSansMono.ttf', size)


def api(path):
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'jesan-ascii-profile'}
    if os.getenv('GH_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GH_TOKEN']
    request = urllib.request.Request('https://api.github.com' + path, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response), response.headers.get('Link', '')


def refresh(cfg):
    path = '/users/' + cfg['username']
    user, _ = api(path)
    starred = 0
    page = 1
    while True:
        data, link = api(f'{path}/starred?per_page=100&page={page}')
        starred += len(data)
        if 'rel="next"' not in link:
            break
        page += 1
    return {'public_repos': user['public_repos'], 'starred': starred}


def facts(cfg):
    return [('University', cfg['university']), ('Location', cfg['location']),
            ('Focus', cfg['focus']), ('Thesis', cfg['thesis'])]


def card(cfg):
    image = Image.new('RGB', (W, H), 'black')
    draw = ImageDraw.Draw(image)

    def text(x, y, value, size, color=INK, anchor='lm'):
        draw.text((x, y), value, font=font(size), fill=color, anchor=anchor)

    draw.rounded_rectangle((1, 1, W-2, H-2), radius=13, outline=LINE, width=2)
    for x, color in [(22, INK), (39, '#aaaaaa'), (56, '#666666')]:
        draw.ellipse((x-4, 18, x+4, 26), fill=color)
    text(79, 22, cfg['username'] + ' / PROFILE.README', 13, MUTED)
    text(W-20, 22, 'LIVING ASCII / 05', 13, anchor='rm')
    draw.line((2, 44, W-3, 44), fill=LINE)
    draw.line((530, 44, 530, H-32), fill=LINE)

    left, right = 557, 1072
    text(left, 87, 'jesan@github', 35)
    text(left, 128, cfg['name'], 18)
    text(left, 156, cfg['role'], 15, '#dddddd')
    for i, (label, value) in enumerate(facts(cfg)):
        y = 198 + i * 25
        text(left, y, label, 14, MUTED)
        text(left + 110, y, ':', 14, MUTED)
        text(left + 128, y, value, 14)

    text(left, 316, '// OFFICIAL LINKS', 13, MUTED)
    draw.line((left + 150, 316, right, 316), fill=LINE)
    for i, label in enumerate(cfg['accounts']):
        row, col = divmod(i, 3)
        text(left + col * 185, 348 + row * 26, label, 15)

    draw.line((left, 426, right, 426), fill=LINE)
    text(left, 451, '// ' + cfg['tagline'], 15, '#dddddd')
    draw.line((left + 264, 442, left + 264, 460), fill=LINE)
    draw.text((left + 292, 451), cfg['quote_bn'], font=ImageFont.truetype(BENGALI, 18),
              fill='#dddddd', anchor='lm', language='bn')
    prompt = '$ keep learning, keep building'
    text(left, 495, prompt, 15)
    cursor = left + round(font(15).getlength(prompt)) + 7

    draw.line((2, H-32, W-3, H-32), fill=LINE)
    text(16, H-16, 'CLICK TO OPEN INTERACTIVE PORTRAIT AND LINKS', 11, MUTED)
    stats = cfg['stats']
    text(W-16, H-16, f"{stats['public_repos']} PUBLIC REPOS   /   {stats['starred']} STARRED REPOS",
         12, '#dddddd', 'rm')
    return image, cursor


def render(cfg):
    base, cursor = card(cfg)
    frames = []
    with Image.open(ASSETS / 'living-portrait.gif') as src:
        for i in range(src.n_frames):
            src.seek(i)
            frame = base.copy()
            portrait = src.convert('L').convert('RGB')
            portrait.thumbnail((524, H-78), Image.Resampling.LANCZOS)
            frame.paste(portrait, (3+(527-portrait.width)//2, 44+(H-76-portrait.height)//2))
            draw = ImageDraw.Draw(frame)
            draw.text((15, 53), '[ LIVING ASCII ]', font=font(11), fill=MUTED)
            if i % 20 < 11:
                draw.rectangle((cursor, 487, cursor+7, 502), fill=INK)
            if not frames:
                palette = frame.quantize(colors=128)
            frames.append(frame.quantize(palette=palette, dither=Image.Dither.NONE))
    frames[0].save(ASSETS / 'terminal.gif', save_all=True, append_images=frames[1:],
                   duration=60, loop=0, optimize=True, disposal=1)
    frames[0].convert('RGB').save(ASSETS / 'preview.png')


def replace_block(path, name, contents):
    """Only rewrite the marked section, keeping hand-edited content intact."""
    before, start, rest = path.read_text(encoding='utf-8').partition(f'<!-- {name}:start -->')
    _, end, after = rest.partition(f'<!-- {name}:end -->')
    if not start or not end:
        raise ValueError(f'Missing {name} markers in {path.name}')
    path.write_text(f'{before}{start}\n{contents}\n{end}{after}', encoding='utf-8')


def render_pages(cfg):
    portfolio = escape(cfg['portfolio'])
    accounts = list(cfg['accounts'].items())
    rows = []
    for label, value in facts(cfg):
        value = escape(value)
        if label == 'Thesis':
            value = f'<a class="external" href="{portfolio}#current-research">{value}</a>'
        rows.append(f'    <dt>{label}</dt><dd>{value}</dd>')
    links = [f'    <a class="external" href="{escape(url)}">{escape(label)}</a>'
             for label, url in accounts]
    rows_html = '\n'.join(rows)
    links_html = '\n'.join(links)
    github = escape(cfg['accounts']['GitHub'])
    stats = cfg['stats']
    page = f"""<section class="info" aria-label="About Jesan">
  <h1>jesan@github</h1>
  <p class="name">{escape(cfg['name'])}</p>
  <p class="role">{escape(cfg['role'])}</p>
  <dl class="facts">
{rows_html}
  </dl>
  <h2 class="sectionTitle">// OFFICIAL LINKS</h2>
  <nav class="profiles" aria-label="Official links">
{links_html}
  </nav>
  <a class="quotes" href="{escape(cfg['quotes_url'])}">
    <span>// {escape(cfg['tagline'])}</span>
    <span lang="bn">{escape(cfg['quote_bn'])}</span>
  </a>
  <div class="prompt">$ keep learning, keep building<span class="cursor"></span></div>
</section>
</div>
<div class="bottomline">
  <a href="{portfolio}" class="external">ACADEMIC PORTFOLIO</a>
  <nav aria-label="GitHub repositories">
    <a href="{github}?tab=repositories"><strong id="public_repos">{stats['public_repos']}</strong> PUBLIC REPOS</a>
    <a href="{github}?tab=stars"><strong id="starred">{stats['starred']}</strong> STARRED REPOS</a>
  </nav>
</div>"""
    replace_block(ROOT / 'index.html', 'profile', page)

    lines = [f"> {cfg['tagline']}<br>", f"> [{cfg['quote_bn']}]({cfg['quotes_url']})", "",
             "## Official links", ""]
    for category, group in [('Research', accounts[:3]), ('Code', accounts[3:6]), ('Connect', accounts[6:])]:
        links = ' · '.join(f'[{label}]({url})' for label, url in group)
        lines.append(f'- **{category}** · {links}')
    replace_block(ROOT / 'README.md', 'profile', '\n'.join(lines))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--refresh', action='store_true')
    args = parser.parse_args()
    cfg = json.loads(CFG.read_text(encoding='utf-8'))
    if args.refresh:
        cfg['stats'] = refresh(cfg)
        CFG.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    render_pages(cfg)
    render(cfg)
