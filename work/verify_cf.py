import urllib.request
import subprocess
import os

headers = {'User-Agent': 'Mozilla/5.0 (compatible; SCI-Verifier/1.0)'}
url = 'https://' + 'www.math.uh.edu/~hjm/v017n4/0603CURTO.pdf'
pdf_path = r'./_cf_tmp.pdf'
req = urllib.request.Request(url, headers=headers)
with urllib.request.urlopen(req, timeout=20) as r:
    with open(pdf_path, 'wb') as f:
        f.write(r.read())
res = subprocess.run(['pdftotext', '-f', '1', '-l', '2', pdf_path, '-'], capture_output=True, text=True)
print("PAGE 1-2:")
print(res.stdout[:1200])
res_info = subprocess.run(['pdfinfo', pdf_path], capture_output=True, text=True)
print("PDFINFO:")
print(res_info.stdout)
os.remove(pdf_path)
