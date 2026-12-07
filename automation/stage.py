from pathlib import Path
from xml.etree import ElementTree as ET
from urllib.parse import urlparse
import shutil
root=Path(__file__).resolve().parent.parent
out=root/'_site'
if out.exists(): shutil.rmtree(out)
out.mkdir()
for node in ET.parse(root/'sitemap.xml').findall('.//{*}loc'):
    path=urlparse(node.text).path.lstrip('/')+'index.html'
    dest=out/path
    dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(root/path,dest)
# Keep retired URLs out of sitemap, but include their redirects in deployments.
redirect = 'blog/coupon-expiration-check/index.html'
dest = out/redirect
dest.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(root/redirect, dest)
for name in ('.nojekyll','404.html','sitemap.xml','rss.xml','robots.txt','site.webmanifest','apple-touch-icon.png','favicon.png','engineerlab-secret-code-favicon.ico'):
    shutil.copy2(root/name,out/name)
shutil.copytree(root/'assets',out/'assets')
print('Staged',len(list(out.rglob('index.html'))),'HTML pages')
