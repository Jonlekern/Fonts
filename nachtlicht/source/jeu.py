"""Le jeu de caractères : chaque lettre, chaque signe, sa largeur, sa forme et son code."""
import unicodedata
from fontTools.agl import UV2AGL
import formes
from lumiere import M, boite
ACC = {'\u0300': 'grave', '\u0301': 'acute', '\u0302': 'circumflex', '\u0303': 'tilde', '\u0304': 'macron', '\u0306': 'breve', '\u0307': 'dotaccent', '\u0308': 'dieresis', '\u030A': 'ring', '\u030B': 'hungarumlaut', '\u030C': 'caron', '\u0327': 'cedilla', '\u0328': 'ogonek', '\u0326': 'commaaccent'}
ACCENTUEES = 'ÀÁÂÃÄÅÇÈÉÊËÌÍÎÏÑÒÓÔÕÖÙÚÛÜÝĀĂĄĆĈĊČĎĒĔĖĘĚĜĞĠĢĤĨĪĬĮİĴĶĹĻĽŃŅŇŌŎŐŔŖŘŚŜŞŠŢŤŨŪŬŮŰŲŴŶŸŹŻŽȘȚẀẂẄẼỲỸǦǨǪǴǸẞ'.replace('ẞ', '')
SIMPLES = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒØĐÞĦŁẞ'
COMPOSEES = {'Ǿ': ('Ø', 'acute'), 'Ǽ': ('Æ', 'acute')}
AIR = {'I': 160, 'exclam': 130, 'exclamdown': 130, 'bar': 130, 'brokenbar': 130, 'period': 84, 'periodcentered': 84, 'colon': 84, 'semicolon': 84, 'comma': 84, 'quotesingle': 90, 'quoteleft': 84, 'quoteright': 84, 'quotesinglbase': 84}
NOMS = {'\u2215': 'uni2215', 'ẞ': 'uni1E9E', 'Ð': 'Eth', '€': 'Euro', '№': 'uni2116', '−': 'minus', '·': 'periodcentered', 'µ': 'uni00B5', '\u00AF': 'macron', '\u00AD': 'uni00AD'}
def nom(c): return NOMS.get(c) or UV2AGL.get(ord(c)) or f'uni{ord(c):04X}'
SEULS = {'`': 'grave', '´': 'acute', '¨': 'dieresis', 'ˆ': 'circumflex', 'ˇ': 'caron', '˘': 'breve', '˙': 'dotaccent', '˚': 'ring', '˜': 'tilde', '˝': 'hungarumlaut', '¯': 'macron', '¸': 'cedilla', '˛': 'ogonek'}
SIGNES = {'.': 'period', ',': 'comma', ':': 'colon', ';': 'semicolon', '…': 'ellipsis', '!': 'exclam', '?': 'question', '¡': 'exclamdown', '¿': 'questiondown', "'": 'quotesingle', '"': 'quotedbl', '‘': 'quoteleft', '’': 'quoteright', '“': 'quotedblleft', '”': 'quotedblright', '‚': 'quotesinglbase', '„': 'quotedblbase', '‹': 'guilsinglleft', '›': 'guilsinglright', '«': 'guillemotleft', '»': 'guillemotright', '<': 'less', '>': 'greater', '(': 'parenleft', ')': 'parenright', '[': 'bracketleft', ']': 'bracketright', '{': 'braceleft', '}': 'braceright', '|': 'bar', '¦': 'brokenbar', '/': 'slash', '\\': 'backslash', '-': 'hyphen', '–': 'endash', '—': 'emdash', '_': 'underscore', '−': 'minus', '+': 'plus', '×': 'multiply', '÷': 'divide', '=': 'equal', '±': 'plusminus', '¬': 'logicalnot', '^': 'asciicircum', '~': 'asciitilde', '*': 'asterisk', '#': 'numbersign', '@': 'at', '&': 'ampersand', '§': 'section', '¶': 'paragraph', '%': 'percent', '‰': 'perthousand', '$': 'dollar', '¢': 'cent', '€': 'Euro', '¥': 'yen', '£': 'sterling', '©': 'copyright', '®': 'registered', '™': 'trademark', '°': 'degree', '†': 'dagger', '‡': 'daggerdbl', '•': 'bullet', '·': 'periodcentered', 'ª': 'ordfeminine', 'º': 'ordmasculine', 'µ': 'mu', '№': 'numero', '½': 'onehalf', '¼': 'onequarter', '¾': 'threequarters'}
SIGNES |= {str(i): n for i, n in enumerate(('zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'))}
SIGNES |= {c: n+'superior' for c, n in zip('⁰¹²³⁴⁵⁶⁷⁸⁹', ('zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'))} | {c: n+'inferior' for c, n in zip('₀₁₂₃₄₅₆₇₈₉', ('zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'))}
MEME = {'\u2011': '-', '\u2215': '/', '⁄': '/', 'μ': 'µ', 'ʼ': '’', '●': '■', '☼': '□', '☀': '□', '○': '□', 'Ð': 'Đ'}      # les signes qui partagent une boîte ; ■ la boîte éteinte, □ la boîte allumée et vide
BASSES = {'ß': 'ẞ', 'ı': 'I', 'ÿ': 'Ÿ', 'ð': 'Đ', 'ŉ': None}


class Jeu:
    def __init__(self):
        S = formes.signes(); self.lar, self.rects, self.air, self.car = {}, {}, {}, {}       # par nom de glyphe
        def pose(n, c, w, f, g=M, d=M): self.lar[n], self.rects[n], self.air[n], self.car[n] = w, f, (g, d), c
        for c in SIMPLES: w, f = formes.lettre(c); g = AIR.get(c, M); pose(nom(c), c, w, f, *self.deborde(c, w, f, g))
        for c in ACCENTUEES: b, a = unicodedata.normalize('NFD', c); w, f = formes.accentuee(b, ACC[a]); g = AIR.get(b, M); pose(nom(c), c, w, f, g, g)
        for c, (b, a) in COMPOSEES.items(): w, f = formes.accentuee(b, a); pose(nom(c), c, w, f, *self.deborde(c, w, f, M))
        for c, n in SIGNES.items(): w, f = S[n]; g = AIR.get(n, M); pose(nom(c), c, w, f, g, g)
        for c, a in SEULS.items(): w, f = S[a+'.seul']; pose(nom(c), c, w, f)
        pose('uni25A0', '■', 222, []); pose('uni25A1', '□', 222, [])
        self.forme = {n: formes.forme(f) if f else formes.box(0, 0, 0, 0).buffer(0) for n, f in self.rects.items()}; self.boite = {n: boite(self.lar[n], *self.air[n]) for n in self.lar}
        self.cmap = {ord(c): n for n, c in self.car.items()} | {ord(c): self.cmap_(d) for c, d in MEME.items()}
        self.petite = {}                                                            # minuscule : la même capitale, autrement éclairée
        for n, c in self.car.items():
            for m in {c.lower()} if len(c.lower()) == 1 and c.lower() != c else ():
                if m not in 'µμ': self.petite[ord(m)] = n
        self.petite |= {ord(m): nom(c) for m, c in BASSES.items() if c}; self.petite[ord('i')] = 'I'
    def cmap_(self, c): return next(n for n, x in self.car.items() if x == c)
    @staticmethod
    def deborde(c, w, f, g): x0, x1 = min(r[0] for r in f), max(r[2] for r in f); return g-min(0, x0)*.8, g+max(0, x1-w)*.8
