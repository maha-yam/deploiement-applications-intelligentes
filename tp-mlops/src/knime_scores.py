"""Lit les noeuds Scorer d'un workflow KNIME execute et calcule precision,
rappel et F1 de la classe 1 (TP 5, etape 9).
Usage : python src/knime_scores.py knime/tp5-fraude"""
import glob, gzip, re, sys
import xml.etree.ElementTree as ET
MODELES = {'12': 'Regression logistique', '13': 'Foret aleatoire', '14': 'Gradient Boosting'}
def fils(e, cle):
    return next(c for c in e if c.get('key') == cle)
def matrice(noeud):
    r = ET.fromstring(gzip.open(noeud + '/internal/internals.xml.gz').read())
    m = [[int(fils(fils(ligne, 'scorerCount'), str(j)).get('value')) for j in (0, 1)]
         for ligne in (fils(r, '0'), fils(r, '1'))]
    vals = [fils(fils(r, 'values'), str(i)).get('value') for i in (0, 1)]
    if vals == ['1', '0']: m = [m[1][::-1], m[0][::-1]]
    s = open(noeud + '/settings.xml', encoding='utf-8').read()
    if 'Prediction' in re.search(r'key="first"[^>]*value="([^"]*)"', s)[1]:
        m = [list(x) for x in zip(*m)]          # colonnes inversees : on transpose
    return m
if __name__ == '__main__':
    for n in sorted(glob.glob(sys.argv[1] + '/Scorer*')):
        (vn, fp), (fn, vp) = matrice(n); num = re.search(r'#(\d+)', n)[1]
        p = vp / (vp + fp) if vp + fp else 0; r = vp / (vp + fn)
        print(f'{MODELES.get(num, num):22} VN={vn} FP={fp} FN={fn} VP={vp} total={vn+fp+fn+vp} '
              f'| precision {p:.3f} rappel {r:.3f} F1 {2*p*r/(p+r) if p+r else 0:.3f}')
