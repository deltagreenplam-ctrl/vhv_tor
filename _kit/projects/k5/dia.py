# SVG helpers for ก-1 explainer diagrams (diagram-design style, master-flow colours)
INK, MUTED, SOFT, PAPER = '#0f172a', '#475569', '#64748b', '#ffffff'
HUB, ACC, CH, WK, TR = '#1e3a8a', '#dc2626', '#2563eb', '#0d9488', '#7c3aed'
F = "'Sarabun','Leelawadee UI','Tahoma',sans-serif"
CAT = {'ch': CH, 'wk': WK, 'tr': TR, 'bs': HUB, 'acc': ACC, 'ink': INK}


def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def defs():
    m = ''
    for n, c in (('a', MUTED), ('h', HUB), ('r', ACC), ('t', WK)):
        m += (f'<marker id="m{n}" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">'
              f'<polygon points="0 0, 8 3, 0 6" fill="{c}"/></marker>')
    return f'<defs>{m}</defs>'


def svg(w, h, body, title):
    return (f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" '
            f'style="min-width:{min(w, 980)}px"><title>{esc(title)}</title>{defs()}'
            f'<rect width="{w}" height="{h}" fill="{PAPER}"/>{body}</svg>')


def t(x, y, s, size=13, color=INK, weight=400, anchor='middle'):
    return (f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" '
            f'font-family="{F}" text-anchor="{anchor}">{esc(s)}</text>')


def node(x, y, w, h, code, name, subs=(), kind='plain', cat='ink'):
    c = CAT[cat]
    fill, stroke, sw = {'plain': (PAPER, INK, 1), 'store': ('#f1f5f9', MUTED, 1),
                        'focal': ('#eef2fb', HUB, 1.6), 'k1': ('#ecfdf8', WK, 1.8),
                        'deep': ('#fef2f2', ACC, 1.4)}[kind]
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>']
    if code:
        tw = max(36, 9 * len(code) + 10)
        o.append(f'<rect x="{x+8}" y="{y+8}" width="{tw}" height="17" rx="2" fill="none" stroke="{c}" stroke-opacity=".6" stroke-width=".8"/>')
        o.append(t(x + 8 + tw / 2, y + 21, code, 12, c, 600))
    cx = x + w / 2
    ny = y + (h / 2 + 5 if not subs else h / 2 - 9 * len(subs) + 8)
    if code and not subs and h < 60:
        ny = y + h / 2 + 10
    if code and h < 90:
        ny = max(ny, y + 44)
    o.append(t(cx, ny, name, 15, INK, 600))
    for i, s in enumerate(subs):
        o.append(t(cx, ny + 18 + i * 17, s, 12.5, MUTED))
    return ''.join(o)


def arrow(d, c='a', dash=False):
    col = {'a': MUTED, 'h': HUB, 'r': ACC, 't': WK}[c]
    da = ' stroke-dasharray="5,4"' if dash else ''
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="1.3"{da} marker-end="url(#m{c})"/>'


def lab(x, y, s, c=MUTED, anchor='middle'):
    w = 7.2 * len(s) + 10
    rx = x - w / 2 if anchor == 'middle' else x
    return (f'<rect x="{rx}" y="{y-12}" width="{w}" height="17" rx="2" fill="{PAPER}"/>'
            + t(rx + w / 2, y + 1, s, 12, c, 500))


def zone(x, y, w, h, label, color=SOFT, dash=False):
    da = ' stroke-dasharray="4,4"' if dash else ''
    lw = 7.4 * len(label) + 14
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="rgba(15,23,42,.02)" stroke="{color}" stroke-opacity=".45" stroke-width="1"{da}/>'
            f'<rect x="{x+12}" y="{y-9}" width="{lw}" height="17" rx="2" fill="{PAPER}"/>'
            + t(x + 12 + lw / 2, y + 4, label, 12, color, 600))


def seq(lifelines, msgs, w=1200, top=30, gap=40, frags=(), title=''):
    """lifelines: [(code,name,cat)], msgs: [(i,j,text,colour,dashed)] or ('note',i,text)"""
    n = len(lifelines)
    xs = [90 + k * (w - 180) / (n - 1) for k in range(n)]
    H = top + 70 + gap * (len(msgs) + 1) + 30
    o = []
    for k, ll in enumerate(lifelines):
        code, name, cat = ll[:3]
        x = xs[k]
        kind = ll[3] if len(ll) > 3 else ('focal' if code in ('ก-10', 'ก-7') else ('deep' if code == 'ก-5' else 'plain'))
        o.append(f'<line x1="{x}" y1="{top+56}" x2="{x}" y2="{H-14}" stroke="#cbd5e1" stroke-width="1" stroke-dasharray="3,4"/>')
        o.append(node(x - 84, top, 168, 60, code, name, (), kind, cat))
    for f in frags:
        a, b, s, e, label, col = f
        y1 = top + 70 + gap * a - 8
        y2 = top + 70 + gap * b + 14
        x1 = xs[s] - 70
        x2 = xs[e] + 70
        o.append(f'<rect x="{x1}" y="{y1}" width="{x2-x1}" height="{y2-y1}" rx="4" fill="none" stroke="{col}" stroke-width="1" stroke-dasharray="5,4"/>')
        lw = 7.4 * len(label) + 14
        o.append(f'<rect x="{x1}" y="{y1}" width="{lw}" height="18" fill="{col}"/>')
        o.append(t(x1 + lw / 2, y1 + 13, label, 12, PAPER, 600))
    cnt = [0]
    for r, m in enumerate(msgs):
        y = top + 70 + gap * (r + 1)
        if m[0] == 'sp':
            continue
        if m[0] == 'note':
            _, i, s = m
            o.append(f'<rect x="{xs[i]-110}" y="{y-14}" width="220" height="22" rx="3" fill="#fffbeb" stroke="#d97706" stroke-opacity=".5"/>')
            o.append(t(xs[i], y + 1, s, 12, '#92400e', 500))
            continue
        i, j, s, c, dash = m
        if i == j:
            x = xs[i]
            tw = 7 * len(s) + 10
            if x + 52 + tw > w - 8:
                o.append(arrow(f'M {x},{y-8} H {x-44} V {y+6} H {x-6}', c, dash))
                o.append(f'<rect x="{x-48-tw}" y="{y-12}" width="{tw}" height="18" fill="{PAPER}"/>')
                o.append(t(x - 52, y + 2, s, 12.5, INK, 400, 'end'))
            else:
                o.append(arrow(f'M {x},{y-8} H {x+44} V {y+6} H {x+6}', c, dash))
                o.append(f'<rect x="{x+48}" y="{y-12}" width="{tw}" height="18" fill="{PAPER}"/>')
                o.append(t(x + 52, y + 2, s, 12.5, INK, 400, 'start'))
            continue
        x1, x2 = xs[i], xs[j]
        d = 1 if x2 > x1 else -1
        o.append(arrow(f'M {x1+4*d},{y} H {x2-6*d}', c, dash))
        o.append(f'<rect x="{min(x1,x2)+(abs(x2-x1)-7*len(s)-12)/2}" y="{y-21}" width="{7*len(s)+12}" height="16" fill="{PAPER}"/>')
        o.append(t((x1 + x2) / 2, y - 8, s, 12.5, INK))
        cnt[0] += 1
        o.append(f'<circle cx="{x1+12*d}" cy="{y+12}" r="8" fill="{PAPER}" stroke="#cbd5e1"/>')
        o.append(t(x1 + 12 * d, y + 16, f'{cnt[0]}', 10.5, SOFT, 600))
    return svg(w, H, ''.join(o), title)
