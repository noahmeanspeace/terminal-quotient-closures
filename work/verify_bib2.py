import urllib.request
import urllib.parse
import json
import re
import time

headers = {'User-Agent': 'Mozilla/5.0 (compatible; SCI-Verifier/1.0; mailto:noahmeanspeace@gmail.com)'}

def check_url(label, url):
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            body = r.read().decode('utf-8', errors='replace')
            print(f"OK {label} ({r.status}): len={len(body)}")
            return body
    except Exception as e:
        print(f"ERR {label}: {e}")
        return None

# 1. Check arXiv abs pages for RG25 and R26
for label, aid in [('RG25', '2501.17812v1'), ('R26', '2609.06254v2')]:
    url = 'https://' + 'arxiv.org/abs/' + aid
    html = check_url(label, url)
    if html:
        m_title = re.search(r'<meta name="citation_title" content="([^"]+)"', html)
        m_auth = re.findall(r'<meta name="citation_author" content="([^"]+)"', html)
        m_date = re.search(r'<meta name="citation_date" content="([^"]+)"', html)
        m_id = re.search(r'<meta name="citation_arxiv_id" content="([^"]+)"', html)
        m_doi = re.search(r'<meta name="citation_doi" content="([^"]+)"', html)
        print(f"  title={m_title.group(1) if m_title else None}")
        print(f"  authors={m_auth}")
        print(f"  date={m_date.group(1) if m_date else None} id={m_id.group(1) if m_id else None} doi={m_doi.group(1) if m_doi else None}")
    time.sleep(2)

# 2. Check OpenAlex for Curto & Fialkow 1991 and Rozanova papers
oa_base = 'https://' + 'api.openalex.org/works?'
for label, q in [
    ('CF', 'Recursiveness, positivity, and truncated moment problems'),
    ('R26_OA', 'A model of a multiphase medium based on the closure of moment chains for the Vlasov-Poisson equations'),
    ('RG25_OA', 'The simplest solutions of cold plasma equations change in properties from a hydrodynamic to a kinetic model')
]:
    url = oa_base + urllib.parse.urlencode({'search': q, 'per-page': 2})
    body = check_url(label, url)
    if body:
        data = json.loads(body)
        for w in data.get('results', []):
            loc = w.get('primary_location') or {}
            src = (loc.get('source') or {}).get('display_name')
            bib = w.get('biblio') or {}
            auths = [a.get('author', {}).get('display_name') for a in w.get('authorships', [])]
            print(f"  OA {label}: title={w.get('title')} | authors={auths} | year={w.get('publication_year')} | src={src} | bib={bib} | doi={w.get('doi')} | landing={loc.get('landing_page_url')}")
    time.sleep(1)

# 3. Check Curto-Fialkow HJM URL
req = urllib.request.Request('https://' + 'www.math.uh.edu/~hjm/v017n4/0603CURTO.pdf', method='HEAD', headers=headers)
try:
    with urllib.request.urlopen(req, timeout=15) as r:
        print("CF PDF HEAD:", r.status, r.headers.get('Content-Type'))
except Exception as e:
    print("CF PDF ERR:", e)
