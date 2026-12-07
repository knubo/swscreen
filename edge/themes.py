# -*- coding: utf-8 -*-
# Colour profiles for edge.html. The colours in style.css are replaced by CSS variables
# (VARS) when edge.html is built, and each profile sets those variables.

# style.css colour -> variable name
VARS = {
    '#0b0d12': 'bg', '#e8e6df': 'txt', '#ffd54a': 'acc', '#000': 'ink', '#c9c6b8': 'menu',
    '#222': 'line2', '#151923': 'card', '#2b3244': 'line', '#232a3a': 'rowline', '#242c40': 'head',
    '#1b2130': 'row', '#2a3350': 'grp', '#fff': 'hi', '#aab1c4': 'note', '#9aa3b8': 'dim',
    '#9aa3bd': 'dim', '#ff8a65': 'warn', '#cfd6e6': 'txt2', '#b9bfd3': 'txt2', '#6b7390': 'faint',
    '#0f121a': 'side', '#10131b': 'sheet', '#5a6382': 'dots',
}

ORDER = ['bg', 'txt', 'acc', 'ink', 'menu', 'line2', 'card', 'line', 'rowline', 'head', 'row', 'grp',
         'hi', 'note', 'dim', 'warn', 'txt2', 'faint', 'side', 'sheet', 'dots']

# (id, name, description, colours in ORDER)
THEMES = [
    ('classic', 'Classic', 'Original yellow, brightest',
     '#0b0d12 #e8e6df #ffd54a #000 #c9c6b8 #222 #151923 #2b3244 #232a3a #242c40 #1b2130 #2a3350 '
     '#fff #aab1c4 #9aa3b8 #ff8a65 #cfd6e6 #6b7390 #0f121a #10131b #5a6382'),
    ('amber', 'Muted', 'Darker amber, grey text',
     '#07080b #b4b0a6 #b08a2c #0a0a0a #8f8b80 #18181a #0f1117 #20242f #191d27 #161a24 #12151d #1b202e '
     '#d3cfc3 #7f8596 #7a8194 #b0664c #a2a8b5 #4b5164 #090b10 #0b0d12 #3b4256'),
    ('imperial', 'Imperial', 'Cold blue and grey',
     '#05070a #a6afbc #56769c #04060a #868fa0 #14181e #0c1017 #1e2939 #161e2a #121a27 #0f151e #172133 '
     '#cfd7e2 #7a8497 #7c879c #a8765e #9aa4b4 #475165 #070a0f #090d13 #38435a'),
    ('night', 'Night', 'Red, keeps your night vision',
     '#000000 #96766e #86291e #000000 #775b54 #150a0a #0a0505 #28110f #190b0a #130707 #0e0606 #1a0a09 '
     '#b98378 #6a4c46 #71544d #a04c39 #8a6860 #49322e #040101 #060202 #38201e'),
    ('terminal', 'Terminal', 'Green on black',
     '#020403 #7aa781 #3a7f48 #010201 #668c6c #0b130c #050b06 #14271a #0e1a10 #0a160c #070f09 #0f1e12 '
     '#a3d2aa #59805f #5b8562 #a8844a #85b28c #385640 #020503 #030704 #2a412e'),
]

BRIGHTNESS = [100, 80, 65, 50, 35]
DEFAULT_THEME = 'amber'
DEFAULT_BRIGHTNESS = 80


def css_vars(css):
    """Replace the colours of style.css by var(--x)."""
    import re
    def sub(m):
        name = VARS.get(m.group(0).lower())
        return 'var(--%s)' % name if name else m.group(0)
    return re.sub(r'#[0-9a-fA-F]{3,6}\b', sub, css)


def theme_css():
    out = []
    for i, (tid, name, desc, cols) in enumerate(THEMES):
        vals = cols.split()
        assert len(vals) == len(ORDER), tid
        decl = ''.join('--%s:%s;' % (k, v) for k, v in zip(ORDER, vals))
        sel = 'html[data-theme="%s"]' % tid
        if tid == DEFAULT_THEME:
            sel = ':root,' + sel
        out.append('%s{%s}' % (sel, decl))
        # swatch on the profile screen shows each theme in its own colours
        out.append('.th[data-t="%s"]{%s}' % (tid, decl))
    return '\n'.join(out)


def settings_html(esc):
    tiles = ''.join(
        '<a href="#" class="th" data-t="%s"><b class="sw-h">%s</b><span class="sw-r"><i>Blaster</i><em>5D</em></span>'
        '<span class="sw-r"><i>Dodge</i><em>4D+1</em></span><small>%s</small></a>' % (tid, esc(name), esc(desc))
        for tid, name, desc, _ in THEMES)
    levels = ''.join('<a href="#" class="br" data-b="%d">%d %%</a>' % (b, b) for b in BRIGHTNESS)
    return ('<div class="set"><h2>Colour profile</h2><div class="ths">%s</div>'
            '<h2>Brightness</h2><div class="brs">%s</div>'
            '<p class="hint">Swipe up for Force powers &#9662;</p></div>' % (tiles, levels))
