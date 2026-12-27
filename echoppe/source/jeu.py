"""Le jeu de caractères d'Échoppe, et la forme de chaque glyphe : la lettre d'un côté, son outil de l'autre.

  A        la capitale et son premier outil
  A.t2     la même et son second outil (il sort tout seul quand la lettre revient)
  A.ss01   la capitale nue
"""
import unicodedata
from shapely.affinity import translate
from shapely.geometry import LineString
import lettres, outils, signes
from lettres import union, H, X

_CMAP = """0020:space 0021:exclam 0022:quotedbl 0023:numbersign 0024:dollar 0025:percent 0026:ampersand 0027:quotesingle
0028:parenleft 0029:parenright 002A:asterisk 002B:plus 002C:comma 002D:hyphen 002E:period 002F:slash 0030:zero 0031:one 0032:two
0033:three 0034:four 0035:five 0036:six 0037:seven 0038:eight 0039:nine 003A:colon 003B:semicolon 003C:less 003D:equal 003E:greater
003F:question 0040:at 0041:A 0042:B 0043:C 0044:D 0045:E 0046:F 0047:G 0048:H 0049:I 004A:J 004B:K 004C:L 004D:M 004E:N 004F:O 0050:P
0051:Q 0052:R 0053:S 0054:T 0055:U 0056:V 0057:W 0058:X 0059:Y 005A:Z 005B:bracketleft 005C:backslash 005D:bracketright
005E:asciicircum 005F:underscore 0060:grave 0061:a 0062:b 0063:c 0064:d 0065:e 0066:f 0067:g 0068:h 0069:i 006A:j 006B:k 006C:l 006D:m
006E:n 006F:o 0070:p 0071:q 0072:r 0073:s 0074:t 0075:u 0076:v 0077:w 0078:x 0079:y 007A:z 007B:braceleft 007C:bar 007D:braceright
007E:asciitilde 00A0:uni00A0 00A1:exclamdown 00A2:cent 00A3:sterling 00A5:yen 00A7:section 00A8:dieresis 00A9:copyright
00AA:ordfeminine 00AB:guillemotleft 00AE:registered 00AF:macron 00B0:degree 00B4:acute 00B6:paragraph 00B7:periodcentered
00B8:cedilla 00BA:ordmasculine 00BB:guillemotright 00BF:questiondown 00C0:Agrave 00C1:Aacute 00C2:Acircumflex 00C3:Atilde
00C4:Adieresis 00C5:Aring 00C6:AE 00C7:Ccedilla 00C8:Egrave 00C9:Eacute 00CA:Ecircumflex 00CB:Edieresis 00CC:Igrave 00CD:Iacute
00CE:Icircumflex 00CF:Idieresis 00D0:Eth 00D1:Ntilde 00D2:Ograve 00D3:Oacute 00D4:Ocircumflex 00D5:Otilde 00D6:Odieresis
00D7:multiply 00D8:Oslash 00D9:Ugrave 00DA:Uacute 00DB:Ucircumflex 00DC:Udieresis 00DD:Yacute 00DE:Thorn 00DF:germandbls
00E0:agrave 00E1:aacute 00E2:acircumflex 00E3:atilde 00E4:adieresis 00E5:aring 00E6:ae 00E7:ccedilla 00E8:egrave 00E9:eacute
00EA:ecircumflex 00EB:edieresis 00EC:igrave 00ED:iacute 00EE:icircumflex 00EF:idieresis 00F0:eth 00F1:ntilde 00F2:ograve
00F3:oacute 00F4:ocircumflex 00F5:otilde 00F6:odieresis 00F7:divide 00F8:oslash 00F9:ugrave 00FA:uacute 00FB:ucircumflex
00FC:udieresis 00FD:yacute 00FE:thorn 00FF:ydieresis 0100:Amacron 0101:amacron 0102:Abreve 0103:abreve 0104:Aogonek 0105:aogonek
0106:Cacute 0107:cacute 010A:Cdotaccent 010B:cdotaccent 010C:Ccaron 010D:ccaron 010E:Dcaron 010F:dcaron 0110:Dcroat 0111:dcroat
0112:Emacron 0113:emacron 0116:Edotaccent 0117:edotaccent 0118:Eogonek 0119:eogonek 011A:Ecaron 011B:ecaron 011E:Gbreve
011F:gbreve 0120:Gdotaccent 0121:gdotaccent 0122:uni0122 0123:uni0123 0126:Hbar 0127:hbar 012A:Imacron 012B:imacron 012E:Iogonek
012F:iogonek 0130:Idotaccent 0131:dotlessi 0136:uni0136 0137:uni0137 0139:Lacute 013A:lacute 013B:uni013B 013C:uni013C
013D:Lcaron 013E:lcaron 0141:Lslash 0142:lslash 0143:Nacute 0144:nacute 0145:uni0145 0146:uni0146 0147:Ncaron 0148:ncaron
0150:Ohungarumlaut 0151:ohungarumlaut 0152:OE 0153:oe 0154:Racute 0155:racute 0158:Rcaron 0159:rcaron 015A:Sacute 015B:sacute
015E:Scedilla 015F:scedilla 0160:Scaron 0161:scaron 0164:Tcaron 0165:tcaron 016A:Umacron 016B:umacron 016E:Uring 016F:uring
0170:Uhungarumlaut 0171:uhungarumlaut 0172:Uogonek 0173:uogonek 0174:Wcircumflex 0175:wcircumflex 0176:Ycircumflex
0177:ycircumflex 0178:Ydieresis 0179:Zacute 017A:zacute 017B:Zdotaccent 017C:zdotaccent 017D:Zcaron 017E:zcaron 0218:uni0218
0219:uni0219 021A:uni021A 021B:uni021B 0237:uni0237 02C6:circumflex 02C7:caron 02D8:breve 02D9:dotaccent 02DA:ring 02DB:ogonek
02DC:tilde 02DD:hungarumlaut 0300:gravecomb 0301:acutecomb 0302:uni0302 0303:tildecomb 0304:uni0304 0306:uni0306 0307:uni0307
0308:uni0308 030A:uni030A 030B:uni030B 030C:uni030C 0326:uni0326 0327:uni0327 0328:uni0328 1E80:Wgrave 1E81:wgrave 1E82:Wacute
1E83:wacute 1E84:Wdieresis 1E85:wdieresis 1E9E:uni1E9E 1EF2:Ygrave 1EF3:ygrave 2013:endash 2014:emdash 2018:quoteleft
2019:quoteright 201A:quotesinglbase 201C:quotedblleft 201D:quotedblright 201E:quotedblbase 2022:bullet 2026:ellipsis
2039:guilsinglleft 203A:guilsinglright 20AC:Euro 2122:trademark 2212:minus 017F:longs 2020:dagger 2021:daggerdbl
0312:uni0312 00B2:uni00B2 00B3:uni00B3 00B9:uni00B9 00BC:onequarter 00BD:onehalf 00BE:threequarters 2030:uni2030 2116:uni2116"""

CMAP = {int(c, 16): n for c, n in (m.split(':') for m in _CMAP.split())}
MARQUES = {0x300: 'gravecomb', 0x301: 'acutecomb', 0x302: 'uni0302', 0x303: 'tildecomb', 0x304: 'uni0304', 0x306: 'uni0306', 0x307: 'uni0307', 0x308: 'uni0308',
           0x30A: 'uni030A', 0x30B: 'uni030B', 0x30C: 'uni030C', 0x312: 'uni0312', 0x326: 'uni0326', 0x327: 'uni0327', 0x328: 'uni0328'}
DESSOUS = ('uni0326', 'uni0327', 'uni0328')
CHASSANTS = {'grave': 'gravecomb', 'acute': 'acutecomb', 'circumflex': 'uni0302', 'tilde': 'tildecomb', 'macron': 'uni0304', 'breve': 'uni0306', 'dotaccent': 'uni0307',
             'dieresis': 'uni0308', 'ring': 'uni030A', 'hungarumlaut': 'uni030B', 'caron': 'uni030C', 'cedilla': 'uni0327', 'ogonek': 'uni0328'}
VIRGULE = set('ĢģĶķĻļŅņ')
CHIFFRES = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']
CAPS = [chr(c) for c in range(65, 91)] + list(outils.DE) + ['Dcroat']
CORNE = {'d': 0, 'l': 0, 't': 34, 'L': -6}                                 # le caron des hautes : une cale sur le côté, et sa montée
YM, YB = 694.0, -58.0                                                      # là où un accent se pose, dessus et dessous
MONTE = 98.0                                                               # de combien l'accent d'une capitale monte
# le milieu optique des lettres dont l'encre ment (le reste est mesuré)
MILIEU = {'dotlessi': 62, 'uni0237': 62, 'L': 62, 'l': 62}
BAS = {'c': 128, 's': 150, 'a': 268, 'e': 196, 'i': 84, 'u': 268, 'k': 170, 'l': 104, 'n': 160, 'r': 110, 't': 120, 'g': 160, 'o': 150, 'd': 150,
       'C': 150, 'S': 176, 'A': 300, 'E': 230, 'I': 82, 'U': 300, 'K': 180, 'L': 160, 'N': 174, 'R': 180, 'T': 196, 'G': 170, 'O': 160, 'D': 170}


def milieu(l, g):
    if l in MILIEU: return MILIEU[l]
    h = H if l in CAPS else X
    b = g.intersection(lettres.boite(-500, 1500, h - 150, h - 20)).bounds; return (b[0] + b[2]) / 2


def sol(g, x):
    """Le bas de l'encre à l'abscisse x."""
    return g.intersection(LineString([(x, -400), (x, 1000)])).bounds[1]


def pose(l, g, m, A):
    """L'accent m, posé sur la lettre l de forme g."""
    if m == 'uni0326': return translate(A[m], BAS[l], 0)
    if m in DESSOUS:
        x = BAS[l]; return translate(A[m], x, sol(g, x + (4 if m == 'uni0327' else 22)))
    if m == 'uni030C' and l in CORNE:
        q = translate(A['caron.alt'], 0, CORNE[l]); h = g.intersection(lettres.boite(-500, 1500, 560, 900)); x = h.bounds[0]
        while h.distance(translate(q, x)) < 26 or translate(q, x).bounds[0] < h.bounds[0] + 40: x += 1
        return translate(q, x)
    haut = l in CAPS or l == 'l'
    return translate(A[m], milieu(l, g), MONTE if haut else 0)


def rogne(o, q):
    d = o.difference(q.buffer(27, join_style=2, mitre_limit=2)); return union(*[g for g in getattr(d, 'geoms', [d]) if g.area > 700])


class Jeu:
    """lettre[n], outil[n] : les formes ; sorte[n] : min, cap, chi, sig, acc ; corps[n] : la lettre qui porte n ; famille[n] : les capitales qui se partagent leurs deux outils."""
    def __init__(self):
        L = lettres.toutes(); L['Dcroat'] = L['Eth']; self.L = L
        self.O = outils.outils(L); self.O['Dcroat'] = self.O['Eth']; self.A = signes.marques(); S = signes.signes(L)
        self.lettre, self.outil, self.sorte, self.corps, self.famille, self.tirage, self.accent = {}, {}, {}, {}, {}, {}, {}
        self.rognes = []
        for code, n in CMAP.items():
            if n in ('space', 'uni00A0') or n in self.lettre: continue
            if n in L: self._lettre(n, n, None)
            elif n in S: self._pose(n, S[n], None, 'sig', n)
            elif n in MARQUES.values(): self._pose(n, self.A[n], None, 'acc', n)
            elif n in CHASSANTS: self._pose(n, self.A[CHASSANTS[n]], None, 'sig', n)
            else:
                d = unicodedata.normalize('NFD', chr(code)); assert len(d) == 2 and ord(d[1]) in MARQUES, n
                m = MARQUES[ord(d[1])]
                if chr(code) in VIRGULE: m = 'uni0312' if n == 'uni0123' else 'uni0326'
                self._lettre(n, d[0], m)
        for n in ('z', 'zacute', 'zcaron', 'zdotaccent'):               # le z des latins (ss04)
            g = L['z.ss04']; q = pose('z', g, self.accent[n][0] and MARQUES[ord(unicodedata.normalize('NFD', chr(next(c for c, x in CMAP.items() if x == n)))[1])], self.A) if n in self.accent else None
            self._pose(n + '.ss04', union(g, q) if q else g, None, 'min', 'z.ss04')
        for c in CHIFFRES: self._pose(c + '.tf', L[c], None, 'chi', c + '.tf')
        self._pose('caron.alt', self.A['caron.alt'], None, 'acc', 'caron.alt')

    def _pose(self, n, g, o, sorte, corps): self.lettre[n], self.outil[n], self.sorte[n], self.corps[n] = g, o, sorte, corps

    def _lettre(self, n, l, m):
        b = {'i': 'dotlessi', 'j': 'uni0237'}.get(l, l) if m and m not in DESSOUS else l
        g = self.L[b]; q = pose(b, g, m, self.A) if m else None; t = union(g, q) if m else g
        if m: self.accent[n] = (b, q)
        if l not in CAPS: self._pose(n, t, None, 'chi' if l in CHIFFRES else 'min', b); return
        o = list(self.O[l]); f = outils.DE.get('Eth' if l == 'Dcroat' else l, l); libre = [q is None or x.distance(q) >= 26 for x in o]
        self._pose(n + '.ss01', t, None, 'cap', b + '.ss01')
        if not any(libre): o = [rogne(x, q) for x in o]; libre = [True, True]; self.rognes.append(n)      # les deux outils passent par là : ils s'arrêtent avant l'accent
        k = 0 if libre[0] else 1                                           # l'accent prend la place du premier outil : la lettre garde le second
        self._pose(n, t, o[k], 'cap', b + ('.t2' if k else '')); self.famille[n], self.tirage[n] = f, k + 1
        if all(libre): self._pose(n + '.t2', t, o[1], 'cap', b + '.t2'); self.famille[n + '.t2'], self.tirage[n + '.t2'] = f, 2

    def encre(self, n): return self.lettre[n] if self.outil[n] is None else union(self.lettre[n], self.outil[n])
