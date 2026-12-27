import docx
from docx.enum.section import WD_SECTION
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn

doc = docx.Document()
s1 = doc.sections[0]
p = doc.add_paragraph('Title Across Full Width')

s2 = doc.add_section(WD_SECTION.CONTINUOUS)
sectPr = s2._sectPr
cols = sectPr.find(qn('w:cols'))
if cols is None:
    cols = parse_xml(f'<w:cols {nsdecls("w")} w:num="2" w:space="500"/>')
    sectPr.append(cols)
else:
    cols.set(qn('w:num'), '2')
    cols.set(qn('w:space'), '500')

p2 = doc.add_paragraph('Left column text ' * 30)
p3 = doc.add_paragraph('Right column text ' * 30)
doc.save('test_2col.docx')
print('2-column docx test passed!')
