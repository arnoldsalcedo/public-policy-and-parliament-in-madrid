#!/usr/bin/env python3
"""Anotación lingüística ParlaMint (.ana) de un componente de sesión.

Tokenización, segmentación en frases, lematización, POS, rasgos
morfológicos UD, dependencias UD y entidades nombradas con spaCy
(es_core_news_sm), codificados como en los corpus ParlaMint
publicados: seg > s > (name >) w/pc con @lemma @pos @msd, y
linkGrp UD-SYN por frase. Sin capas propias.
"""
import copy, sys
import spacy
from lxml import etree

NS = {'tei': 'http://www.tei-c.org/ns/1.0'}
T = '{http://www.tei-c.org/ns/1.0}'
XML_ID = '{http://www.w3.org/XML/1998/namespace}id'
NER = {'PER': 'PER', 'LOC': 'LOC', 'ORG': 'ORG', 'MISC': 'MISC'}

def annotate(src, dst):
    nlp = spacy.load('es_core_news_sm')
    tree = etree.parse(src)
    root = tree.getroot()
    stats = {'u': 0, 's': 0, 'w': 0, 'pc': 0, 'ne': 0, 'link': 0}
    for u in root.findall('.//tei:u', NS):
        uid = u.get(XML_ID)
        stats['u'] += 1
        for pi, seg in enumerate(u.findall('tei:seg', NS), 1):
            # texto hablado: nodos de texto directos y colas, sin incident/vocal/gap
            parts = []
            if seg.text:
                parts.append(seg.text)
            kept = []
            for child in list(seg):
                k=copy.deepcopy(child); k.tail=None; kept.append(k)
                if child.tail:
                    parts.append(child.tail)
            text = ' '.join(''.join(parts).split())
            for child in list(seg):
                seg.remove(child)
            seg.text = None
            seg.set(XML_ID, f'{uid}.p{pi}')
            if not text:
                for k in kept:
                    seg.append(k)
                continue
            doc = nlp(text)
            ent_of = {}
            for ent in doc.ents:
                for tok in ent:
                    ent_of[tok.i] = ent
            for si, sent in enumerate(doc.sents, 1):
                sid = f'{uid}.p{pi}.s{si}'
                s_el = etree.SubElement(seg, T + 's')
                s_el.set(XML_ID, sid)
                stats['s'] += 1
                wid = {}
                open_name = None
                for wi, tok in enumerate(sent, 1):
                    wid[tok.i] = f'{sid}.w{wi}'
                for wi, tok in enumerate(sent, 1):
                    ent = ent_of.get(tok.i)
                    parent = s_el
                    if ent is not None:
                        if open_name is None or open_name[0] is not ent:
                            stats['ne'] += 1
                            name_el = etree.SubElement(s_el, T + 'name')
                            name_el.set('type', NER.get(ent.label_, 'MISC'))
                            name_el.set(XML_ID, f'{uid}.ne{stats["ne"]}')
                            open_name = (ent, name_el)
                        parent = open_name[1]
                    else:
                        open_name = None
                    tag = 'pc' if tok.pos_ == 'PUNCT' else 'w'
                    el = etree.SubElement(parent, T + tag)
                    el.set(XML_ID, wid[tok.i])
                    if tag == 'w':
                        el.set('lemma', tok.lemma_.strip())
                    el.set('pos', tok.pos_)
                    feats = str(tok.morph)
                    el.set('msd', f'UPosTag={tok.pos_}' + (f'|{feats}' if feats else ''))
                    if tok.whitespace_ == '':
                        el.set('join', 'right')
                    el.text = tok.text
                    stats[tag] += 1
                lg = etree.SubElement(s_el, T + 'linkGrp')
                lg.set('targFunc', 'head argument')
                lg.set('type', 'UD-SYN')
                for tok in sent:
                    link = etree.SubElement(lg, T + 'link')
                    link.set('ana', f'ud-syn:{tok.dep_.lower()}')
                    head = sid if tok.head is tok else wid[tok.head.i]
                    link.set('target', f'#{head} #{wid[tok.i]}')
                    stats['link'] += 1
            for k in kept:
                seg.append(k)
    # cabecera: nota de anotación y recuento de etiquetas
    for p in root.findall('.//tei:projectDesc/tei:p', NS):
        p.text += (' Versión .ana: anotación lingüística ParlaMint por defecto '
                   '(tokenización, frases, lemas, POS, rasgos UD, dependencias '
                   'UD-SYN y entidades nombradas) con spaCy es_core_news_sm.')
    counts = {}
    for el in root.iter():
        if isinstance(el.tag, str):
            counts[etree.QName(el).localname] = counts.get(etree.QName(el).localname, 0) + 1
    for tu in root.findall('.//tei:tagUsage', NS):
        tu.set('occurs', str(counts.get(tu.get('gi'), 0)))
    ns_el = root.find('.//tei:tagsDecl/tei:namespace', NS)
    existing = {tu.get('gi') for tu in ns_el.findall('tei:tagUsage', NS)}
    for gi in sorted(counts):
        if gi not in existing:
            tu = etree.SubElement(ns_el, T + 'tagUsage')
            tu.set('gi', gi)
            tu.set('occurs', str(counts[gi]))
            tu.text = gi
    for ch in root.findall('.//tei:revisionDesc', NS):
        c = etree.SubElement(ch, T + 'change')
        c.set('when', '2026-12-28')
        c.text = (f"Anotación lingüística .ana con spaCy es_core_news_sm: "
                  f"{stats['s']} frases, {stats['w']} palabras, {stats['pc']} signos, "
                  f"{stats['ne']} entidades, {stats['link']} dependencias UD.")
    tree.write(dst, xml_declaration=True, encoding='UTF-8', pretty_print=True)
    print(stats)

if __name__ == '__main__':
    annotate(sys.argv[1], sys.argv[2])
