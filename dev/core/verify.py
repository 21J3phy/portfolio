"""Offline regression checks for the generated portfolio. Run after build.py."""
import json
import struct
from html.parser import HTMLParser
from math import dist, isclose
from pathlib import Path
from statistics import median
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[2]
SITE = 'https://niravsurabhi.com'


class Document(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.ids = set()
        self.meta = {}
        self.links = []
        self.anchors = set()
        self.tags = []
        self.feed(path.read_text())
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append(tag)
        if tag == 'a':
            self.anchors.add(a.get('href'))
        if 'id' in a:
            assert a['id'] not in self.ids, (self.path, a['id'])
            self.ids.add(a['id'])
        if tag == 'meta':
            self.meta[a.get('property', a.get('name'))] = a.get('content')
        if a.get('rel') == 'canonical':
            self.meta['canonical'] = a['href']
        if tag == 'img':
            assert 'alt' in a, self.path
            if a['src'].endswith('.svg'):
                assert 'viewBox' in ElementTree.parse(ROOT/a['src'].lstrip('/')).getroot().attrib
            else:
                assert 'width' in a and 'height' in a, self.path
        for key in ('href', 'src', 'poster', 'data-small'):
            if a.get(key):
                self.links.append(a[key])
        for source in a.get('srcset','').split(','):
            if source.strip():
                self.links.append(source.strip().split()[0])


def check_pages():
    urls = [loc.text for loc in ElementTree.parse(ROOT/'sitemap.xml').findall('.//{*}loc')]
    assert len(urls) == len(set(urls))
    routes = {urlsplit(url).path.rstrip('/') for url in urls}
    assert routes == {'', '/blog', '/about', '/writing', '/projects', '/contact'} | {
        '/work/'+name for name in json.loads((ROOT/'dev/core/content.json').read_text())['work']}
    pages = {route: Document(ROOT/route.lstrip('/')/'index.html') for route in routes}
    for suffix in ('prev', '', 'next'):
        href = 'https://ring.purduehackers.com/' + suffix
        assert href in pages[''].anchors, f'Missing webring link {href}'
    for route, doc in pages.items():
        m = doc.meta
        assert m['canonical'] == m['og:url'] and m['canonical'] in urls, route
        assert m['description'] and m['og:title'] and m['og:image:alt'], route
        assert m['twitter:card'] == 'summary_large_image' and m['twitter:image'] == m['og:image'], route
        image = ROOT / urlsplit(m['og:image']).path.lstrip('/')
        assert struct.unpack('>II', image.read_bytes()[16:24]) == (1200, 630), image
        if route != '/blog':
            assert doc.tags.count('h1') == 1, route
        for link in doc.links:
            url = urlsplit(urljoin(m['canonical'], link))
            if url.hostname != 'niravsurabhi.com':
                continue
            path = url.path.rstrip('/')
            if path in pages:
                if url.fragment:
                    assert url.fragment in pages[path].ids, (route, link)
            else:
                assert (ROOT/path.lstrip('/')).is_file(), (route, link)
    assert not any('/drive/' in link or link.endswith('.glb') for link in pages[''].links)
    print(f'Checked {len(pages)} pages, metadata, social images and internal references.')


def check_data():
    def load(name):
        return json.loads((ROOT/'dev/core/evidence'/f'{name}.json').read_text())

    run = load('bark')
    rows = run['rings']
    assert run['version'] == '1.0.0-draft.1' and run['model'] == '1.0.0'
    assert len(rows)*run['tiltStep'] == 90
    assert all(len(row)*run['azimuthStep'] == 360 and set(row) <= set('01') for row in rows)
    assert 1 + sum(len(row) for row in rows) == run['directions'] == 3241
    assert 1 + sum(row.count('1') for row in rows) == run['found'] == 2699
    cone = rows[:int(run['halfAngle']/run['tiltStep'])]
    assert 1 + sum(row.count('1') for row in cone) == run['standard'] == 1081
    for i,row in enumerate(rows, 1):
        for column in (0, len(row)//2):
            assert (row[column] == '1') == (i*run['tiltStep'] <= run['pitch']/2)
    assert run['pitch'] == 120 and run['depth'] == 251.875 and run['volume'] == 25419
    print('Verified Bark reach map, pitch limits, insertion range and workspace.')

    sweep = load('sweep')
    assert len(sweep) == len({tuple(row[:3]) for row in sweep}) == 105
    assert sum(bool(row[7]) for row in sweep) == 55
    assert [(r['slope_deg'],r['gait']) for r in load('gaits')] == [
        (s,g) for s in (0,10,20,30) for g in ('tripod','two at a time','one at a time')]
    floors = load('floor')
    assert len(floors) == len({(r['seed'],r['floor']) for r in floors}) == 100
    assert round(median(r['table_error_mm'] for r in floors),2) == 1.68
    samples = load('stereo')
    assert len(samples) == 5
    for r in samples:
        error = 1000 * dist(r['true_xyz_base'],r['pred_xyz_base'])
        disparity = r['left'][0] - r['right'][0]
        assert isclose(error, r['error_mm'], abs_tol=.001), r['id']
        assert isclose(r['baseline'] * r['focal'] / disparity, r['depth'], abs_tol=.01), r['id']
    print('Checked the architecture sweep, gait grid, placement trials and stereo geometry.')


if __name__ == '__main__':
    check_pages()
    check_data()
