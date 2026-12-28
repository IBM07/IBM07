"""Palette, fonts and shared SVG shapes."""
from html import escape

W = 1200
SANS = "'Segoe UI','Helvetica Neue',Arial,sans-serif"
MONO = "Consolas,'SF Mono',Menlo,monospace"
THEMES = {
    "dark": dict(bg="#0b0f17", sky="#131a2b", ink="#f4f7fb", sub="#9aa7bd", line="#26324a", road="#1a2234",
                 panel="#131a2b", a="#ff8a3d", b="#3ddc97", c="#6aa8ff", top="#2b3856", left="#1c263d",
                 right="#151d30", win="#ffd27a"),
    "light": dict(bg="#ffffff", sky="#eaf2ff", ink="#141a26", sub="#4d5a70", line="#cfd9e8", road="#dfe6f1",
                  panel="#f3f6fb", a="#c4510a", b="#0f7a50", c="#1f5fc4", top="#f4f7fc", left="#ccd7e9",
                  right="#b4c2da", win="#1f5fc4"),
}


def text(x, y, s, size, fill, weight=400, anchor="start", font=SANS):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}">{escape(str(s), quote=False)}</text>')


def rect(x, y, w, h, fill, rx=0, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" {extra}/>'


def poly(pts, fill, extra=""):
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}" {extra}/>'


def box(x, y, w, h, t):
    """Isometric box; (x, y) is the front-bottom corner."""
    a, l, r = (x, y), (x - w * .866, y - w * .5), (x + w * .866, y - w * .5)
    up = lambda p: (p[0], p[1] - h)
    back = (x, y - w)
    return (poly([l, a, up(a), up(l)], t["left"]) + poly([a, r, up(r), up(a)], t["right"])
            + poly([up(l), up(a), up(r), up(back)], t["top"]))


def svg(t, height, body, label, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}" '
            f'role="img" aria-label="{escape(label)}">'
            f'<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.move{{display:none}}}}</style>'
            f'{rect(0, 0, W, height, t["bg"], 20)}{body}</svg>\n')
