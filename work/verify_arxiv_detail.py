import urllib.request
import re
import time

headers = {'User-Agent': 'Mozilla/5.0 (compatible; SCI-Verifier/1.0; mailto:noahmeanspeace@gmail.com)'}

for label, aid in [('RG25', '2501.17812'), ('R26', '2609.06254')]:
    url = 'https://' + 'arxiv.org/abs/' + aid
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as r:
        html = r.read().decode('utf-8', errors='replace')
    print(f"=== {label} ({aid}) ===")
    m_title = re.search(r'<h1 class="title mathjax">.*?</span>(.*?)</h1>', html, re.S)
    m_auth = re.search(r'<div class="authors">(.*?)</div>', html, re.S)
    m_hist = re.search(r'<div class="submission-history">(.*?)</div>', html, re.S)
    m_jref = re.search(r'<td class="tablecell jref">(.*?)</td>', html, re.S)
    m_doi = re.search(r'<td class="tablecell msc-classes">(.*?)</td>', html, re.S)
    if m_title: print("Title:", re.sub(r'\s+', ' ', m_title.group(1)).strip())
    if m_auth: print("Authors:", re.sub(r'<[^>]+>', '', m_auth.group(1)).strip())
    if m_jref: print("Journal ref:", re.sub(r'<[^>]+>', '', m_jref.group(1)).strip())
    if m_hist: print("History:", re.sub(r'<[^>]+>', ' ', m_hist.group(1)).strip())
    time.sleep(2)
