"""Fetch pinned browser dependencies. Run from the repository root."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

vendor = Path('dist/vendor')
vendor.mkdir(parents=True, exist_ok=True)
cm = 'https://cdn.jsdelivr.net/npm/codemirror@5.65.18/'
py = 'https://cdn.jsdelivr.net/pyodide/v0.27.7/full/'
assets = {name.split('/')[-1]: cm+name for name in [
    'lib/codemirror.css', 'lib/codemirror.js', 'addon/dialog/dialog.css',
    'addon/dialog/dialog.js', 'addon/edit/matchbrackets.js',
    'addon/search/searchcursor.js', 'keymap/vim.js', 'mode/python/python.js', 'LICENSE'
]}

def fetch(line):
    digest, name = line.split()
    path = vendor / name
    if path.exists() and sha256(path.read_bytes()).hexdigest() == digest:
        return
    with urlopen(assets.get(name, py+name), timeout=120) as response:
        content = response.read()
    if sha256(content).hexdigest() != digest:
        raise ValueError('Unexpected checksum for '+name)
    path.write_bytes(content)
    print('Installed',name)

with ThreadPoolExecutor(5) as pool:
    list(pool.map(fetch, Path('assets.sha256').read_text().splitlines()))
