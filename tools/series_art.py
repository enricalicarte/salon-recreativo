"""Genera las ilustraciones de las series (LLOGUER, Villabobo, Villabobo del Mar, Superbobo, Zona 14, Skyline) para Alica Play (play/img/). Uso: python3 tools/series_art.py

- lloguer.jpg (1600x900) y lloguer-v.jpg (vertical): cartel completo.
- lloguer-bg.jpg, lloguer-mid.png, lloguer-fg.png: las tres capas del collage, para el movimiento en paralaje.
- lloguer-1/2/3.jpg: miniaturas de episodios y extras, con encuadres distintos.
"""
import os
from playwright.sync_api import sync_playwright
here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(os.path.dirname(here), 'play', 'img')
os.makedirs(out, exist_ok=True)
J = [  # (archivo, ancho, alto, parámetros, png transparente)
    ('lloguer.jpg', 1600, 900, '', False),
    ('lloguer-v.jpg', 675, 900, '&vert=1', False),
    ('lloguer-bg.jpg', 1600, 900, '&layer=bg', False),
    ('lloguer-mid.png', 1600, 900, '&layer=mid', True),
    ('lloguer-fg.png', 1600, 900, '&layer=fg', True),
    ('lloguer-1.jpg', 640, 360, '&vb=880,150,720,405', False),
    ('lloguer-2.jpg', 640, 360, '&vb=1180,90,520,292', False),
    ('lloguer-3.jpg', 640, 360, '&vb=60,140,800,450', False),
    ('villabobo.jpg', 1600, 900, '', False, 'villabobo'),
    ('villabobo-v.jpg', 675, 900, '&vert=1&vc=800', False, 'villabobo'),
    ('villabobo-1.jpg', 640, 360, '&vb=40,380,640,360', False, 'villabobo'),
    ('villabobo-2.jpg', 640, 360, '&vb=480,200,640,360', False, 'villabobo'),
    ('villabobo-3.jpg', 640, 360, '&vb=940,330,640,360', False, 'villabobo'),
    ('villabobo-4.jpg', 640, 360, '&vb=200,250,640,360', False, 'villabobo'),
    ('villabobo-5.jpg', 640, 360, '&vb=700,380,640,360', False, 'villabobo'),
    ('villabobo-del-mar.jpg', 1600, 900, '', False, 'villabobo-del-mar'),
    ('villabobo-del-mar-v.jpg', 675, 900, '&vert=1&vc=1150', False, 'villabobo-del-mar'),
    ('villabobo-del-mar-1.jpg', 640, 360, '&vb=0,420,640,360', False, 'villabobo-del-mar'),
    ('villabobo-del-mar-2.jpg', 640, 360, '&vb=960,200,640,360', False, 'villabobo-del-mar'),
    ('villabobo-del-mar-3.jpg', 640, 360, '&vb=380,420,640,360', False, 'villabobo-del-mar'),
    ('villabobo-del-mar-4.jpg', 640, 360, '&vb=100,330,640,360', False, 'villabobo-del-mar'),
    ('villabobo-del-mar-5.jpg', 640, 360, '&vb=820,420,640,360', False, 'villabobo-del-mar'),
    ('superbobo.jpg', 1600, 900, '', False, 'superbobo'),
    ('superbobo-v.jpg', 675, 900, '&vert=1&vc=700', False, 'superbobo'),
    ('superbobo-1.jpg', 640, 360, '&vb=0,500,640,360', False, 'superbobo'),
    ('superbobo-2.jpg', 640, 360, '&vb=420,230,640,360', False, 'superbobo'),
    ('superbobo-3.jpg', 640, 360, '&vb=960,100,640,360', False, 'superbobo'),
    ('superbobo-4.jpg', 640, 360, '&vb=700,540,640,360', False, 'superbobo'),
    ('superbobo-5.jpg', 640, 360, '&vb=200,300,640,360', False, 'superbobo'),
    ('zona14.jpg', 1600, 900, '', False, 'zona14'),
    ('zona14-v.jpg', 675, 900, '&vert=1&vc=820', False, 'zona14'),
    ('zona14-1.jpg', 640, 360, '&vb=480,420,640,360', False, 'zona14'),
    ('zona14-2.jpg', 640, 360, '&vb=100,420,640,360', False, 'zona14'),
    ('zona14-3.jpg', 640, 360, '&vb=800,330,640,360', False, 'zona14'),
    ('zona14-4.jpg', 640, 360, '&vb=600,520,640,360', False, 'zona14'),
    ('zona14-5.jpg', 640, 360, '&vb=300,300,640,360', False, 'zona14'),
    ('skyline.jpg', 1600, 900, '', False, 'skyline'),
    ('skyline-v.jpg', 675, 900, '&vert=1&vc=860', False, 'skyline'),
    ('skyline-1.jpg', 640, 360, '&vb=60,300,640,360', False, 'skyline'),
    ('skyline-2.jpg', 640, 360, '&vb=380,280,640,360', False, 'skyline'),
    ('skyline-3.jpg', 640, 360, '&vb=780,260,640,360', False, 'skyline'),
    ('skyline-4.jpg', 640, 360, '&vb=1000,230,640,360', False, 'skyline'),
    ('skyline-5.jpg', 640, 360, '&vb=960,420,640,360', False, 'skyline'),
]
with sync_playwright() as p:
    b = p.chromium.launch()
    for row in J:
        f, w, h, q, png = row[:5]; m = row[5] if len(row) > 5 else 'lloguer'
        pg = b.new_page(viewport={'width': w, 'height': h})
        pg.goto(f'file://{here}/series_art.html?m=' + m + q)
        pg.wait_for_timeout(250)
        pg.screenshot(path=os.path.join(out, f), type='png' if png else 'jpeg', omit_background=png, **({} if png else {'quality': 84}))
        pg.close()
    b.close()
print('ok', len(J))
