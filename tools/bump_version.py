# 每次更新網站前執行：版次 +0.1，並更新 index.html 裡所有檔案的 ?v= 版本號（避免瀏覽器用舊檔）
# 用法：python3 tools/bump_version.py
import re, os
p = os.path.join(os.path.dirname(__file__), '..', 'index.html')
s = open(p, encoding='utf-8').read()
m = re.search(r'<span id="ver" class="ver">v(\d+)\.(\d+)</span>', s)
major, minor = (int(m.group(1)), int(m.group(2)) + 1) if m else (1, 0)
ver = f'{major}.{minor}'
if m: s = s.replace(m.group(0), f'<span id="ver" class="ver">v{ver}</span>')
s = re.sub(r'(href|src)="((?:css|js|data)/[\w./-]+\.(?:css|js))(?:\?v=[\w.]+)?"', lambda x: f'{x.group(1)}="{x.group(2)}?v={ver}"', s)
open(p, 'w', encoding='utf-8').write(s)
print('v' + ver)
