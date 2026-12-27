"""La plume et le squelette de Krummstab.

Chaque lettre est un squelette (des tracés) écrit avec une plume large tenue à 40 degrés.
La torsion plie le squelette, jamais le contour : la plume garde ses pleins et ses déliés à toutes les positions du curseur.
"""
import math
import numpy as np

PLUME, FIL, ANGLE = 112.0, 15.0, 40.0           # la plume : sa largeur, son délié, son angle
DOSES = (0.0, 1.0, 1.8)                         # la torsion aux trois positions du curseur : 0, 50, 100
REPOS = 1                                       # la position de référence (le défaut)
PAS = 6.0                                       # la finesse du squelette


# ---------------------------------------------------------------- les morceaux de tracé
def _bez(p0, p1, p2, p3, n):
    out = []
    for i in range(1, n + 1):
        s = i / n; m = 1 - s
        out.append((m**3*p0[0] + 3*m*m*s*p1[0] + 3*m*s*s*p2[0] + s**3*p3[0], m**3*p0[1] + 3*m*m*s*p1[1] + 3*m*s*s*p2[1] + s**3*p3[1]))
    return out


def _unit(x, y):
    n = math.hypot(x, y) or 1.0
    return x / n, y / n


def droit(pts):
    """Une ligne brisée : (x, y) est un coin vif, (x, y, r) un coin arrondi."""
    out = [tuple(pts[0][:2])]
    for i in range(1, len(pts) - 1):
        p = pts[i]
        r = p[2] if len(p) > 2 else 0
        if not r:
            out.append(tuple(p[:2])); continue
        a, b = pts[i - 1], pts[i + 1]
        ua = _unit(a[0] - p[0], a[1] - p[1]); ub = _unit(b[0] - p[0], b[1] - p[1])
        ang = math.acos(max(-1, min(1, ua[0]*ub[0] + ua[1]*ub[1])))
        la, lb = math.dist(a[:2], p[:2]), math.dist(b[:2], p[:2])
        d = min(r / math.tan(ang / 2), (0.98 if len(a) < 3 else 0.6)*la, (0.98 if len(b) < 3 else 0.6)*lb)
        s, e = (p[0] + ua[0]*d, p[1] + ua[1]*d), (p[0] + ub[0]*d, p[1] + ub[1]*d)
        k = 0.56 if ang > 1.2 else 0.62
        out.append(s)
        out += _bez(s, (s[0] - ua[0]*d*k, s[1] - ua[1]*d*k), (e[0] - ub[0]*d*k, e[1] - ub[1]*d*k), e, 18)
    out.append(tuple(pts[-1][:2]))
    return out


def courbe(pts, dep=None, arr=None):
    """Une courbe tendue par des points (splines de Hobby) ; dep et arr : les directions des bouts, en degrés."""
    z = [complex(*p[:2]) for p in pts]
    n = len(z) - 1
    d = [abs(z[i+1] - z[i]) for i in range(n)]
    psi = [0.0]*(n + 1)
    for i in range(1, n):
        q = (z[i+1] - z[i]) / (z[i] - z[i-1]); psi[i] = math.atan2(q.imag, q.real)
    A = np.zeros((n + 1, n + 1)); B = np.zeros(n + 1)
    if dep is None: A[0, 0], A[0, 1], B[0] = 1.0, 1.0, -psi[1] if n > 1 else 0.0
    else:
        q = complex(math.cos(math.radians(dep)), math.sin(math.radians(dep))) / (z[1] - z[0]); A[0, 0], B[0] = 1.0, math.atan2(q.imag, q.real)
    for i in range(1, n):
        A[i, i-1] = 1/d[i-1]; A[i, i] = 2/d[i-1] + 2/d[i]; A[i, i+1] = 1/d[i]
        B[i] = -(2*psi[i]/d[i-1] + (psi[i+1] if i + 1 < n else 0.0)/d[i])
    if arr is None: A[n, n-1], A[n, n], B[n] = 1.0, 1.0, 0.0
    else:
        q = complex(math.cos(math.radians(arr)), math.sin(math.radians(arr))) / (z[n] - z[n-1]); A[n, n], B[n] = 1.0, math.atan2(q.imag, q.real)
    th = np.linalg.solve(A, B)
    out = [(z[0].real, z[0].imag)]
    for i in range(n):
        t, f = th[i], -(psi[i+1] + th[i+1]) if i + 1 < n else -th[n]
        c = z[i+1] - z[i]
        u = z[i] + c*complex(math.cos(t), math.sin(t))*_vit(t, f)/3; v = z[i+1] - c*complex(math.cos(-f), math.sin(-f))*_vit(f, t)/3
        out += _bez((z[i].real, z[i].imag), (u.real, u.imag), (v.real, v.imag), (z[i+1].real, z[i+1].imag), 26)
    return out


def _vit(t, f):
    st, ct, sf, cf = math.sin(t), math.cos(t), math.sin(f), math.cos(f)
    a = math.sqrt(2)*(st - sf/16)*(sf - st/16)*(ct - cf)
    return min(4.0, max(0.25, (2 + a)/(1 + 0.5*(math.sqrt(5) - 1)*ct + 0.5*(3 - math.sqrt(5))*cf)))


def tour(cx, cy, a0, a1, r0, r1, n=60):
    """Un bout de spirale autour de (cx, cy), de l'angle a0 à l'angle a1 (degrés), du rayon r0 au rayon r1."""
    out = []
    for i in range(n + 1):
        s = i / n; a = math.radians(a0 + (a1 - a0) * s); r = r0 + (r1 - r0) * (s * s * (3 - 2 * s) * .6 + s * .4)
        out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def cap(pts, fin=True):
    """La direction d'un tracé à son bout, en degrés."""
    a, b = (pts[-2], pts[-1]) if fin else (pts[0], pts[1])
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def suite(*morceaux):
    """Met bout à bout des morceaux de tracé."""
    out = []
    for m in morceaux:
        for p in m:
            if not out or math.dist(out[-1], p) > 0.05: out.append(tuple(p[:2]))
    return out


# ---------------------------------------------------------------- la torsion
def derive(y):
    """De combien le bâton s'écarte de son axe à la hauteur y, pour une torsion de 1 (y : tableau ou nombre)."""
    y = np.asarray(y, float)
    s = -24.0 * np.sin(2 * math.pi * (y - 40.0) / 440.0)
    s = s + np.where(y > 480, 0.10 * (y - 480), 0.0) - np.where(y < 0, 0.10 * -y, 0.0)
    return s


class Trace:
    """Un coup de plume. pts : le squelette au repos. plume : (largeur, délié, angle). plie : comment la torsion le déplace."""
    def __init__(self, pts, plume=None, plie=None):
        self.pts = np.array([p[:2] for p in pts], float)
        self.plume = plume or (PLUME, FIL, ANGLE)
        self.plie = plie or (lambda P, q: np.column_stack([P[:, 0] + q * derive(P[:, 1]), P[:, 1]]))

    def bec(self):
        w, b, a = self.plume
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        return np.array([(x*c - y*s, x*s + y*c) for x, y in ((-w/2, -b/2), (w/2, -b/2), (w/2, b/2), (-w/2, b/2))])


class Epine(Trace):
    """Une épine : pas un coup de plume, une petite forme pleine, déjà à sa place. Ses points se suivent d'une torsion à l'autre."""
    def __init__(self, pts): super().__init__(pts, plie=lambda P, q: P)
    def bec(self): return np.zeros((1, 2))


def raide(yc):
    """Un petit signe (accent, point) ne se plie pas : il suit la torsion d'un bloc, à la hauteur yc."""
    return lambda P, q: P + np.array([q * float(derive(yc)), 0.0])


def reduit(k, x0, y0, yc=None):
    """Une lettre réduite k fois et posée en (x0, y0) : elle se plie à son échelle, et suit la torsion de l'endroit où elle est."""
    def f(P, q):
        loc = np.column_stack([P[:, 0] + q * derive(P[:, 1]), P[:, 1]]) * k + np.array([x0, y0])
        return loc + np.array([q * float(derive(yc)), 0.0]) if yc is not None else loc
    return f
