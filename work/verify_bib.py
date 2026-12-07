import urllib.request
import urllib.parse
import json
import xml.etree.ElementTree as ET

dois = {
    'CKM': '10.4310/CMS.2012.v10.n4.a11',
    'DFV': '10.1016/j.jcp.2007.10.026',
    'HyQMOM': '10.1137/21M1406143',
    'GQMOM': '10.1016/j.jaerosci.2022.106096',
    'GR': '10.1007/s00208-013-0910-9',
    'JLY': '10.1142/S021989160800160X',
    'NEFU': '10.25587/2411-9326-2025-2-106-107',
    'RC21': '10.1007/s00033-020-01440-3',
}

headers = {'User-Agent': 'SCI-Verifier/1.0 (mailto:noahmeanspeace@gmail.com)'}
CR_BASE = 'https://' + 'api.crossref.org/works/'
ARXIV_BASE = 'https://' + 'export.arxiv.org/api/query?'

print("=== CROSSREF DOI CHECKS ===")
for k, d in dois.items():
    url = CR_BASE + urllib.parse.quote(d)
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            m = json.loads(r.read().decode('utf-8'))['message']
            authors = [f"{a.get('given','')} {a.get('family','')}".strip() for a in m.get('author', [])]
            title = m.get('title', [''])[0]
            journal = m.get('container-title', [''])[0]
            vol = m.get('volume', '')
            issue = m.get('issue', '')
            page = m.get('page', m.get('article-number', ''))
            year = m.get('published-print', m.get('published-online', m.get('issued', {}))).get('date-parts', [[None]])[0][0]
            print(f"OK {k} | {authors} | {title} | {journal} | vol={vol} issue={issue} page={page} year={year} | DOI={d}")
    except Exception as e:
        print(f"ERR {k} | {d} | {e}")

print("\n=== ARXIV API CHECKS ===")
arxiv_ids = {'R26': '2609.06254v2', 'RG25': '2501.17812v1'}
for k, aid in arxiv_ids.items():
    url = ARXIV_BASE + urllib.parse.urlencode({'id_list': aid})
    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            xml = r.read().decode('utf-8')
            root = ET.fromstring(xml)
            ns = {'a': 'http://www.w3.org/2005/Atom', 'arxiv': 'http://arxiv.org/schemas/atom'}
            entry = root.find('a:entry', ns)
            if entry is not None:
                eid = entry.find('a:id', ns).text if entry.find('a:id', ns) is not None else ''
                title = entry.find('a:title', ns).text.strip().replace('\n', ' ') if entry.find('a:title', ns) is not None else 'NONE'
                authors = [a.find('a:name', ns).text for a in entry.findall('a:author', ns)]
                pub = entry.find('a:published', ns).text if entry.find('a:published', ns) is not None else ''
                upd = entry.find('a:updated', ns).text if entry.find('a:updated', ns) is not None else ''
                doi_el = entry.find('arxiv:doi', ns)
                jref_el = entry.find('arxiv:journal_ref', ns)
                print(f"ARXIV {k} | id={eid} | authors={authors} | title={title} | pub={pub} | upd={upd} | doi={doi_el.text if doi_el is not None else None} | jref={jref_el.text if jref_el is not None else None}")
            else:
                print(f"ARXIV {k} | NO ENTRY")
    except Exception as e:
        print(f"ARXIV_ERR {k} | {aid} | {e}")

print("\n=== ARXIV SEARCH FOR ROZANOVA ===")
url = ARXIV_BASE + urllib.parse.urlencode({'search_query': 'au:Rozanova AND ti:moment', 'max_results': 5})
try:
    with urllib.request.urlopen(url, timeout=20) as r:
        xml = r.read().decode('utf-8')
        root = ET.fromstring(xml)
        ns = {'a': 'http://www.w3.org/2005/Atom'}
        for entry in root.findall('a:entry', ns):
            eid = entry.find('a:id', ns).text
            title = entry.find('a:title', ns).text.strip().replace('\n', ' ')
            authors = [a.find('a:name', ns).text for a in entry.findall('a:author', ns)]
            pub = entry.find('a:published', ns).text
            print(f"SEARCH | {eid} | {authors} | {title} | {pub}")
except Exception as e:
    print("ARXIV SEARCH ERR:", e)
