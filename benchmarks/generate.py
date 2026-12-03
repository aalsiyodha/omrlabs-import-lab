import pathlib, hashlib, json
root=pathlib.Path(__file__).parent
def make_pdf(path,stream):
    objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>',b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',b'<< /Length '+str(len(stream)).encode()+b' >>\nstream\n'+stream+b'\nendstream']
    buf=bytearray(b'%PDF-1.4\n');offsets=[0]
    for i,o in enumerate(objects,1):
        offsets.append(len(buf));buf.extend(f'{i} 0 obj\n'.encode()+o+b'\nendobj\n')
    start=len(buf);buf.extend(f'xref\n0 {len(offsets)}\n0000000000 65535 f \n'.encode())
    for x in offsets[1:]:buf.extend(f'{x:010} 00000 n \n'.encode())
    buf.extend(f'trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n'.encode())
    path.write_bytes(buf);return hashlib.sha256(buf).hexdigest()
def text(x,y,s):return f'BT /F1 11 Tf 1 0 0 1 {x} {y} Tm ({s.replace(chr(40),chr(92)+chr(40)).replace(chr(41),chr(92)+chr(41))}) Tj ET\n'
lines=[]
for x in [40,190,340,490]:lines.append(f'{x} 530 m {x} 680 l S\n')
for y in [530,560,590,620,650,680]:lines.append(f'40 {y} m 490 {y} l S\n')
lines.append(text(40,720,'Q.1) Consider the following table:'))
for i,row in enumerate([['Item','Property','Type'],['Gold','Non fungible','Tangible'],['Painting','Non fungible','Tangible'],['Patent','Fungible','Intangible'],['Currency','Fungible','Tangible']]):
    for k,v in enumerate(row):lines.append(text(46+k*150,663-i*30,v))
for y,s in [(510,'How many of the rows are correct?'),(490,'(a) One'),(475,'(b) Two'),(460,'(c) Three'),(445,'(d) Four'),(410,'Q.2) Which is the largest number?'),(390,'(a) 2'),(375,'(b) 4'),(360,'(c) 6'),(345,'(d) 8'),(310,'Q.3) Select the first letter.'),(290,'(a) A'),(275,'(b) B'),(260,'(c) C'),(245,'(d) D'),(210,'This test paper was created by Synthetic Publisher')]:lines.append(text(40,y,s))
sha=make_pdf(root/'ruled-unkeyed.pdf',''.join(lines).encode())
(root/'reference.json').write_text(json.dumps(dict(sha256=sha,expectedQuestions=3,fullScope=False,questions=[dict(number=2,stem='Which is the largest number?',options=[dict(label=l,text=t) for l,t in zip('ABCD',['2','4','6','8'])]),dict(number=3,stem='Select the first letter.',options=[dict(label=l,text=t) for l,t in zip('ABCD',['A','B','C','D'])])]),indent=2))
