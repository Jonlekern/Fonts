#!/usr/bin/env python3
"""Le jeu de caractères des six fontes : les 319 caractères du Latin de base, et la recette de chaque glyphe.

Trois sortes de glyphes :
  - dessiné   : une forme propre (« A », « ampersand », « gravecomb »...) ; les minuscules sont des petites capitales ;
  - fondu     : une lettre et un signe attaché (cédille, ogonek) dessinés d'un seul tenant ;
  - composé   : une lettre et un accent détaché, posé sur son ancre.
"""
import unicodedata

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
2039:guilsinglleft 203A:guilsinglright 20AC:Euro 2122:trademark 2212:minus"""

CMAP = {int(c, 16): n for c, n in (m.split(':') for m in _CMAP.split())}
NOM = {v: k for k, v in CMAP.items()}                     # nom du glyphe -> caractère

MAJ = [chr(c) for c in range(65, 91)]
# les capitales qui ne se décomposent pas, et le dessin qui les fait
PLUS = {'AE': 'AE', 'OE': 'OE', 'Oslash': 'Oslash', 'Eth': 'Eth', 'Thorn': 'Thorn', 'Lslash': 'Lslash', 'Hbar': 'Hbar',
        'uni1E9E': 'Germandbls', 'Dcroat': 'Eth'}
# les minuscules sont des petites capitales : le dessin de la capitale, en petit
PETITES = {chr(c + 32): chr(c) for c in range(65, 91)}
PETITES.update({'ae': 'AE', 'oe': 'OE', 'oslash': 'Oslash', 'eth': 'Eth', 'thorn': 'Thorn', 'lslash': 'Lslash', 'hbar': 'Hbar',
                'germandbls': 'Germandbls', 'dcroat': 'Eth', 'dotlessi': 'I', 'uni0237': 'J'})
CHIFFRES = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']
SIGNES = ['period', 'comma', 'colon', 'semicolon', 'ellipsis', 'exclam', 'exclamdown', 'question', 'questiondown',
          'periodcentered', 'bullet', 'hyphen', 'endash', 'emdash', 'underscore', 'quotesingle', 'quotedbl', 'quoteleft',
          'quoteright', 'quotesinglbase', 'quotedblleft', 'quotedblright', 'quotedblbase', 'guilsinglleft', 'guilsinglright',
          'guillemotleft', 'guillemotright', 'parenleft', 'parenright', 'bracketleft', 'bracketright', 'braceleft',
          'braceright', 'slash', 'backslash', 'bar', 'asterisk', 'numbersign', 'ampersand', 'at', 'percent', 'plus', 'minus',
          'multiply', 'divide', 'equal', 'less', 'greater', 'asciicircum', 'asciitilde', 'degree', 'dollar', 'cent', 'sterling',
          'yen', 'Euro', 'section', 'paragraph', 'copyright', 'registered', 'trademark', 'ordfeminine', 'ordmasculine']
MARQUES = {0x300: 'gravecomb', 0x301: 'acutecomb', 0x302: 'uni0302', 0x303: 'tildecomb', 0x304: 'uni0304', 0x306: 'uni0306',
           0x307: 'uni0307', 0x308: 'uni0308', 0x30A: 'uni030A', 0x30B: 'uni030B', 0x30C: 'uni030C', 0x326: 'uni0326',
           0x327: 'uni0327', 0x328: 'uni0328'}
DESSOUS = ('uni0326', 'uni0327', 'uni0328')
# les accents qui chassent : le même dessin que la marque, avec une largeur
CHASSANTS = {'grave': 'gravecomb', 'acute': 'acutecomb', 'circumflex': 'uni0302', 'tilde': 'tildecomb', 'macron': 'uni0304',
             'breve': 'uni0306', 'dotaccent': 'uni0307', 'dieresis': 'uni0308', 'ring': 'uni030A', 'hungarumlaut': 'uni030B',
             'caron': 'uni030C', 'cedilla': 'uni0327', 'ogonek': 'uni0328'}
# la cédille de ces lettres est une virgule
VIRGULE = set('ĢģĶķĻļŅņ')


def recette(nom):
    """Ce qu'il faut pour faire un glyphe. Renvoie un dictionnaire :
      {'sorte': 'vide'}
      {'sorte': 'dessin', 'dessin': 'A', 'petit': False}
      {'sorte': 'accent', 'dessin': 'gravecomb', 'chasse': True/False}
      {'sorte': 'compose', 'base': 'A', 'petit': False, 'marque': 'gravecomb', 'ancre': 'haut'|'bas'|'ogonek'|'coin', 'fondu': bool}
    """
    if nom in ('space', 'uni00A0'):
        return {'sorte': 'vide'}
    if nom in MAJ:
        return {'sorte': 'dessin', 'dessin': nom, 'petit': False}
    if nom in PLUS:
        return {'sorte': 'dessin', 'dessin': PLUS[nom], 'petit': False}
    if nom in PETITES:
        return {'sorte': 'dessin', 'dessin': PETITES[nom], 'petit': True}
    if nom in CHIFFRES or nom in SIGNES:
        return {'sorte': 'dessin', 'dessin': nom, 'petit': False}
    if nom in MARQUES.values():
        return {'sorte': 'accent', 'dessin': nom, 'chasse': False}
    if nom in CHASSANTS:
        return {'sorte': 'accent', 'dessin': CHASSANTS[nom], 'chasse': True}
    car = chr(NOM[nom])
    d = unicodedata.normalize('NFD', car)
    if len(d) != 2 or ord(d[1]) not in MARQUES:
        raise KeyError('pas de recette pour ' + nom)
    lettre, marque = d[0], MARQUES[ord(d[1])]
    petit = lettre.islower()
    base = lettre.upper()
    if car in VIRGULE:
        marque = 'uni0326'
    ancre = 'haut'
    if marque in ('uni0326', 'uni0327'):
        ancre = 'bas'
    elif marque == 'uni0328':
        ancre = 'ogonek'
    if base == 'L' and marque == 'uni030C':
        marque, ancre = 'caron.alt', 'coin'
    return {'sorte': 'compose', 'base': base, 'petit': petit, 'marque': marque, 'ancre': ancre,
            'fondu': marque in ('uni0327', 'uni0328')}


GLYPHES = [CMAP[c] for c in sorted(CMAP)]

if __name__ == '__main__':
    import collections
    c = collections.Counter(recette(n)['sorte'] for n in GLYPHES)
    print(len(GLYPHES), dict(c))
    for n in ('Lcaron', 'lcaron', 'uni0123', 'ccedilla', 'aogonek', 'idieresis', 'dcaron', 'Idotaccent', 'uni0219'):
        print(n, recette(n))
