#!/usr/bin/env python3
"""Build two evidence packs from faithful, attributed source crops and audit JSON.
Requires reportlab and Pillow. Output paths may be supplied as first argument.
"""
from pathlib import Path
import json
import sys
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib.utils import ImageReader
from PIL import Image

ROOT=Path(__file__).resolve().parent
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent/'output/pdf'
OUT.mkdir(parents=True,exist_ok=True)
FIG=ROOT/'evidence_figures'
W,H=595.276,841.89
INK=HexColor('#132a39'); BLUE=HexColor('#126e91'); GREEN=HexColor('#14745e')
LIGHT=HexColor('#edf4f7'); GREY=HexColor('#566775'); RED=HexColor('#ad3e26')

def txt(c,text,x,y,size=10,color=INK,font='Helvetica'):
    c.setFillColor(color);c.setFont(font,size);c.drawString(x,H-y-size,text)

def para(c,text,x,y,width=515,size=10.2,leading=14,color=INK):
    style=ParagraphStyle('p',fontName='Helvetica',fontSize=size,leading=leading,textColor=color,
                         spaceBefore=0,spaceAfter=0)
    p=Paragraph(text,style);_,h=p.wrap(width,H)
    p.drawOn(c,x,H-y-h)
    return y+h

def header(c,topic,title,sub,page,total):
    c.setFillColor(INK);c.rect(0,H-10,W,10,fill=1,stroke=0)
    txt(c,topic.upper()+'  /  COMPUTATIONAL EVIDENCE',40,30,9,BLUE,'Helvetica-Bold')
    txt(c,title,40,53,22,INK,'Helvetica-Bold')
    para(c,sub,40,87,size=10,leading=13,color=GREY)
    c.setStrokeColor(HexColor('#c8d7df'));c.line(40,42,W-40,42)
    txt(c,'Research checkpoint  |  25 October 2026  |  No new translation claimed',40,H-33,8,GREY)
    txt(c,f'{page} / {total}',W-66,H-33,8,GREY)

def image(c,name,x,y,width,height=None):
    im=Image.open(FIG/(name+'.png'))
    if height is None:height=width*im.height/im.width
    c.drawImage(ImageReader(im),x,H-y-height,width,height,mask='auto')
    return (x,y,width,height,im.width,im.height)

def box(c,im,rect,color=BLUE):
    x,y,w,h,iw,ih=im;a,b,r,s=rect
    c.setStrokeColor(color);c.setLineWidth(1.5)
    c.rect(x+a/iw*w,H-y-(b+s)/ih*h,r/iw*w,s/ih*h,fill=0,stroke=1)

def table(c,rows,x,y,widths,size=10):
    t=Table(rows,colWidths=widths,rowHeights=None)
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),INK),('TEXTCOLOR',(0,0),(-1,0),white),
                          ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTNAME',(0,1),(-1,-1),'Helvetica'),
                          ('FONTSIZE',(0,0),(-1,-1),size),('LEADING',(0,0),(-1,-1),size+3),
                          ('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),
                          ('ROWBACKGROUNDS',(0,1),(-1,-1),[white,LIGHT]),
                          ('LINEBELOW',(0,-1),(-1,-1),.5,HexColor('#c8d7df'))]))
    _,h=t.wrap(W,H);t.drawOn(c,x,H-y-h);return y+h

def section(c,text,y):txt(c,text,40,y,12,BLUE,'Helvetica-Bold')

def source(c,text,y):return para(c,text,40,y,size=8.5,leading=11,color=GREY)

def linear_a():
    c=canvas.Canvas(str(OUT/'Linear_A_Evidence.pdf'),pagesize=(W,H))
    c.setTitle('Linear A: two record-boundary repairs in a pinned digital corpus')
    c.setAuthor('Computational decipherment research checkpoint')
    header(c,'Linear A','Two record-boundary repairs',
           'New result: inscription ownership errors in a digital edition. GORILA supplies the earlier readings.',1,3)
    para(c,'An exhaustive comparison found <b>4 discrepant records among 1,721 representations</b>. '
           'They form two conserving pairs: numerical spans included in one continuous transcription are absent '
           'from the adjacent record. Published photographs, tracings and normalized editions support restoring '
           'their ownership. This repairs research data; it does not decipher ancient words.',40,123)
    section(c,'Pair 1: HT61 includes material belonging to HT62[+]73',215)
    para(c,'HT61 has a single legible entry ending in <b>6</b>; the edition marks the lower lines vacant. '
           'The extra continuous span contains the entries with <b>15 plus a fraction mark</b> and <b>4</b> '
           'printed on line 2 of HT62[+]73. The aligned <i>words</i> field already assigns them there.',40,240)
    a=image(c,'HT61-photo',40,320,120)
    b=image(c,'HT61-tracing',172,320,150)
    d=image(c,'HT62-tracing',337,320,218)
    box(c,b,(204,30,76,95))
    box(c,d,(13,126,375,72),GREEN)
    para(c,'<b>HT61 photograph</b><br/>The numeral is in the top row.',40,505,120,9,12)
    para(c,'<b>HT61 tracing</b><br/>Blue: attested numeral 6.<br/>Blank lower writing area.',172,505,150,9,12)
    para(c,'<b>HT62[+]73 tracing</b><br/>Green: the transferred entries on line 2. The rest of the broken tablet is cropped.',337,505,218,9,12)
    section(c,'Correction with no invented signs',584)
    para(c,'Move the final misplaced span from HT61 into HT62+73 after its first transcribed line. '
           'The integer-glyph diagnostic changes from <b>25 to 6</b> for HT61 and from <b>111 to 130</b> '
           'for HT62+73. These sums count integer signs only; they are <b>not ancient account totals</b> '
           'and do not evaluate the fraction mark.',40,610)
    source(c,'Images: Godart &amp; Olivier, <i>GORILA</i> I (1976), printed pp.114 and 116; '
             'normalized edition checked at pp.115 and 117. Faithful research crops from the complete scan '
             'mirrored in lineara.xyz. Boxes and captions added here. Source rights remain with their holders.',714)
    c.showPage()

    header(c,'Linear A','A second conserving transfer',
           'Independent pair: HT135b / HT136a. The numerical ownership is clearer than the sign-variant identity.',2,3)
    para(c,'HT135b ends with the numeral <b>2</b>, followed by vacant lines in the edition. '
           'Its digital continuous field adds a sign followed by <b>30</b>. GORILA places that entry on '
           '<b>HT136a, line 2</b>; HT136a line 3 carries <b>23</b>. The separate digital word list agrees '
           'with this ownership. The photographs are worn; the facsimiles and normalized edition make the '
           'numerical attribution explicit.',40,123)
    a=image(c,'HT135b-photo',40,241,115)
    b=image(c,'HT135b-tracing',165,241,125)
    d=image(c,'HT136a-photo',315,241,100)
    e=image(c,'HT136a-tracing',435,241,115)
    box(c,b,(20,60,33,55))
    box(c,e,(13,70,152,85),GREEN)
    para(c,'<b>HT135b: photo and tracing</b><br/>Blue: two vertical units. The extra 30 entry is absent.',40,470,250,9,12)
    para(c,'<b>HT136a: photo and tracing</b><br/>Green: first legible entry, with 30. The 23 entry follows below.',315,470,235,9,12)
    section(c,'Repair the boundary; retain the unresolved variant',535)
    para(c,'Moving that span gives integer-glyph diagnostics <b>32 to 2</b> for HT135b and <b>23 to 53</b> '
           'for HT136a. Every moved code point is retained. The moved sign is encoded <b>U+10610 (AB021F)</b>, '
           'where the word list has <b>U+10613 (AB022F)</b>. That discrepancy remains flagged: boundary '
           'repair alone does not justify selecting a graphic variant.',40,561)
    para(c,'The combined inference is narrow: <b>two modern record-boundary errors are the best explanation</b>. '
           'The conserving numerical inventories and the edition support it. This evidence supplies no new '
           'sound value, commodity meaning, grammatical ending or language affiliation.',40,650)
    source(c,'Images: <i>GORILA</i> I, printed pp.230 and 232; normalized edition checked at pp.231 and 233. '
             'The first legible HT136a entry is line 2, not the damaged line 1. Source photographs and '
             'facsimiles are one editorial lineage, not independent ancient attestations.',727)
    c.showPage()

    header(c,'Linear A','Validation, scope and next test',
           'The frozen input is preserved. A separate derivative records the two ownership-only moves.',3,3)
    section(c,'Exact audit, not a fitted accounting model',125)
    para(c,'Scan all 1,721 records for the multiset of Aegean integer numerals U+10107-U+10133 in '
           '<i>words</i> versus <i>transcription</i>. Four records differ. A preceding audit of <b>971 clear '
           'integer token pairs</b> across 266 records found no raw-glyph versus Arabic-value mismatch; one '
           'unaligned record was excluded from that preceding audit. Neither field is assumed to be an '
           'independent witness. Candidate ownership was checked against the edition after detection.',40,151)
    table(c,[['Record','Words','Continuous before','After move'],
             ['HT61','6','25','6'],['HT62+73','130','111','130'],
             ['HT135b','2','32','2'],['HT136a','53','23','53']],40,263,[130,80,165,140])
    para(c,'After both moves: <b>0 numeral-inventory discrepancies</b>; the global inventory of all '
           'non-newline code points is unchanged. Newline placement in the derivative is a serialization '
           'choice, not a restored physical line edition. Agreement on this test does not establish that the '
           'other 1,717 records are correct.',40,431)
    section(c,'What is new, and what remains unproved',508)
    para(c,'Newly documented here: these two paired boundary defects in the pinned digital corpus and a '
           'reproducible conservative repair. GORILA already provides the ancient readings. Existing issue #6 '
           '(June 2026) reports other data defects; these pairs were not listed in the issue body checked. '
           'No exhaustive priority claim is made. No p-value, shuffled null or held-out prediction is appropriate '
           'for this exact source audit. Earlier unsuccessful decipherment tests remain in the research bundle.',40,534)
    section(c,'Next discriminating experiment',631)
    para(c,'Audit all sign inventories and physical line boundaries, including non-numerical spans. Then rerun '
           'account-scope and formula tests on original and corrected representations, grouping joins and duplicate '
           'editions by physical tablet. Require a prediction on whole tablets and a second site before claiming '
           'a new functional reading. Conventional Linear B-derived syllable labels are identifiers here, '
           'not independently validated Linear A pronunciations.',40,657,size=9.6,leading=13)
    source(c,'Reproduce: python lead_evidence_audit.py. Results: evidence_results/linear_a_*.json.<br/>'
             'Corpus: github.com/mwenge/lineara.xyz @ 9c81beba669a4ffec3f5b29d4e7748d02c060eff.<br/>'
             '<link href="https://github.com/mwenge/lineara.xyz/issues/6" color="#126e91">Preceding corpus audit: issue #6</link>'
             ' | <link href="https://cefael.efa.gr/" color="#126e91">Primary edition publisher: EFA / Cefael</link>. '
             'Complete hashes, character moves, source URLs and visual provenance accompany the code.',740)
    c.save()

def rongorongo():
    c=canvas.Canvas(str(OUT/'Rongorongo_Evidence.pdf'),pagesize=(W,H))
    c.setTitle('Rongorongo: delimiter serialization differs from its published structural interpretation')
    c.setAuthor('Computational decipherment research checkpoint')
    header(c,'Rongorongo','A source-model mismatch in order',
           'New implementation audit; earlier graphic analysis credited to Paul Horley (2007).',1,2)
    para(c,'The pinned parser converts the compact form <b>001.009:005</b> into <b>1-5-9</b>. '
           'Horley compared expanded occurrences and proposed <b>1-9-5</b> for that compound. The mismatch '
           'is demonstrable in the code; the reading proposal belongs to Horley. An exhaustive scan locates '
           '<b>12 affected compact forms</b> in the 13-artifact snapshot, including one marked uncertain.',40,123)
    section(c,'Visual anchor: the expanded compound in two passages',224)
    a=image(c,'rr-expanded',40,255,515)
    box(c,a,(764,0,224,142),GREEN)
    box(c,a,(764,151,224,126),GREEN)
    para(c,'<b>Green boxes:</b> Horley labels the expanded Bv4 components 001, 009, 005; Sa5 '
           'supplies a related compound without the suffixed hands. This supports a specific order hypothesis '
           'for this compound. It does not establish word boundaries, a pronunciation or a translation.',40,422,size=10,leading=14)
    section(c,'The deterministic mismatch',505)
    table(c,[['Representation','Order'],['Published expanded comparison','1 - 9 - 5'],
             ['Upstream clean_char("001.009:005")','1 - 5 - 9'],
             ['Source-motivated alternative path','1 - 9 - 5']],40,530,[345,170],9.8)
    para(c,'The parser splits at the dot, then reverses the colon pair. A sequence model can therefore treat '
           'expanded and compact spellings differently even if both express the same graphic compound. '
           '<b>Preserve the compound and both order paths</b> until occurrence-level collation settles them; '
           'do not replace this with a universal top-down rule for other ligatures.',40,659)
    source(c,'Authentic published tracings, not generated glyphs: Horley, "Structural Analysis of Rongorongo '
             'Inscriptions", <i>Rapa Nui Journal</i> 21(1), 2007, p.27, Fig.2, Bv4/Sa5 detail. '
             'Crop and green boxes added here. Original photograph pixels were not independently collated for '
             'all 12 compact forms. Source rights remain with their holders.',737)
    c.showPage()

    header(c,'Rongorongo','Measured impact and firm limits',
           'A source-informed sensitivity experiment, not a blind test of an unknown language.',2,2)
    section(c,'All affected forms, without cherry-picking',124)
    table(c,[['Artifact / lines','All forms','No ? / !'],
             ['A: Ab1, Ab2, Ab7, Ab8','8','8'],['P: Pr1','1','1'],
             ['R: Ra6, Ra7, Ra8','3','2'],['Total','12','11']],40,150,[345,85,85],9.5)
    para(c,'All 12 serialize as 1-5-9. Substituting the source-motivated 1-9-5 path leaves the unigram '
           'inventory unchanged. Across complete lines, bigrams <b>1-9</b> and <b>9-5</b> each rise from '
           '<b>6 to 18</b>; <b>1-5</b> falls from <b>25 to 13</b>. These counts include the uncertain Ra8 '
           'form and precede Horley sign decomposition. They measure sensitivity to order, not linguistic fit.',40,306)
    section(c,'What this verifies',410)
    para(c,'The implementation does not realize the published order hypothesis for this specific compound. '
           'The same discrepancy was inherited by our initial processing; it is now explicitly recorded. '
           'An extracted copy of the upstream function and a synthetic compact token reproduce the operation '
           'without model training. No probabilistic or decipherment-success claim follows.',40,437)
    section(c,'What could still contradict the interpretation',520)
    para(c,'The expanded examples do not prove every compact occurrence is equivalent. Orientation and reading '
           'order may vary by ligature. Moreover, this exact compact type has <b>zero matches</b> in the pinned '
           '<i>horley_parallels.csv</i>; we therefore demonstrate no effect on its published seq2seq experiments. '
           'Repeated and related passages are not independent successes. The audit gives no new lunar-calendar '
           'translation, sound value, word meaning or Rapa Nui particle assignment.',40,547)
    section(c,'Next discriminating experiment',642)
    para(c,'Collate the compact A, P and R forms against photographs or modern critical tracings, retaining '
           'orientation and damage. Freeze this one compound rule on whole passage families; compare its ability '
           'to predict expanded counterparts in other families with reversed and order-shuffled controls. '
           'Use Rapa Nui grammatical and oral-text context only after the graphic rule survives that test.',40,668,size=9.7,leading=13)
    source(c,'Reproduce: python lead_evidence_audit.py; evidence_results/rongorongo_serialization_audit.json.<br/>'
             '<link href="https://evols.library.manoa.hawaii.edu/server/api/core/bitstreams/d68c64ef-12c2-4d79-ae8a-afb56a43c762/content" color="#126e91">Horley 2007 primary article</link>'
             ' | <link href="https://github.com/jgregoriods/rongopy" color="#126e91">Code and data: rongopy</link>, '
             'commit f7f6e80de273d756f68215b351c05df986e1fa70. Exact occurrences, source hashes, '
             'all bigram changes and preceding failed tests are retained in the research bundle.',743)
    c.save()

if __name__=='__main__':
    linear_a();rongorongo()
    print(OUT)
