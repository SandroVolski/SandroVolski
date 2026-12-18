"""Preview local: SVGs inline + setCurrentTime(T) para ver as animações em um instante exato. Uso: python _preview.py T"""
import re, sys
T = sys.argv[1] if len(sys.argv) > 1 else "6"
md = open('../README.md', encoding='utf-8').read()
def inline(m):
    name = m.group(1)
    s = open(name, encoding='utf-8').read()
    s = re.sub(r'<svg ', '<svg data-w="%s" ' % m.group(2), s, 1)
    return s
html = re.sub(r'<img src="profile/([^"]+\.svg)" width="([^"]+)"[^>]*/>', inline, md)
html = re.sub(r'^## (.*)$', r'<h2>\1</h2>', html, flags=re.M)
page = ('<!doctype html><meta charset=utf-8><style>body{background:#0d1117;color:#e6edf3;font-family:Segoe UI,sans-serif;width:900px;margin:16px auto}'
        'svg{max-width:100%;height:auto;vertical-align:top}</style><body>' + html +
        '<script>document.querySelectorAll("svg").forEach(function(s){var w=s.getAttribute("data-w");if(w){s.style.width=w.indexOf("%")>0?w:(w+"px")}'
        's.pauseAnimations();s.setCurrentTime(@@T@@);});</script></body>').replace('@@T@@', T)
open('_preview.html', 'w', encoding='utf-8').write(page)
