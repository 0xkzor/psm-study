"""PDF page <-> printed page. Every printed number was looked at by eye (tools/numsheet.py).
Photographed twice, second photo not used: page 680 (PDF 691, 692) and page 998 (PDF 1010, 1013).
Never photographed: printed page 624 (between PDF 635 and 636)."""
DUP={692,1013}
MISSING={624}
def printed(n):
    if n<13 or n in DUP:return None
    if n<=635:return n-12
    if n<=691:return n-11
    return n-12 if n<1013 else n-13
def pdf(p):
    if p in MISSING:return None
    if p<=623:return p+12
    if p<=680:return p+11
    return p+12 if p<=1000 else p+13
