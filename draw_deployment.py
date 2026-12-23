"""Redraw the deployment schematic with embedded Bitstream Vera fonts (ReportLab)."""
from pathlib import Path
import reportlab
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

fonts=Path(reportlab.__file__).parent/'fonts'
for name,file in [('Regular','Vera.ttf'),('Bold','VeraBd.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(fonts/file)))
out=Path(__file__).with_name('fig2_deployment_architecture.pdf')
c=Canvas(str(out),pagesize=(514,183),invariant=1,initialFontName='Regular')
c.setTitle('Deployment tiers and observer locations')
c.setAuthor('Anonymous Authors')
ink='#172c40'
def label(x,y,s,size=8,face='Regular',color=ink,width=514,center=True):
    assert pdfmetrics.stringWidth(s,face,size)<width,s
    c.setFillColor(HexColor(color))
    c.setFont(face,size)
    (c.drawCentredString if center else c.drawString)(x,y,s)
def line(x,y,u,v,color=ink,w=.7):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(w)
    c.line(x,y,u,v)
def arrow(x,y,u,v,color=ink):
    line(x,y,u,v,color)
    if u==x:
        line(u-2.1,v+3.2,u,v,color)
        line(u+2.1,v+3.2,u,v,color)
    else:
        line(u-3.2,v+2.1,u,v,color)
        line(u-3.2,v-2.1,u,v,color)
c.translate(0,28)
label(0,146,'Increasing tenant isolation',9,'Bold',center=False)
arrow(145,149,512,149,'#385a72')
label(257,129,'Prefill to decode transfer across RDMA, PCIe or NVLink',8.5,'Bold','#7B3A05')
line(152,124,362,124,'#A2581F')
for x in [152,257,362]:
    arrow(x,124,x,115,'#A2581F')
tiers=[
 ('Shared API','Cache, batch, host','#e9f1fb','#214977'),
 ('Isolated caches','Shared devices','#e3f4f2','#0b5759'),
 ('Dedicated GPU','Shared CPU host','#fbf1d9','#74430c'),
 ('Confidential VM','TDX + H100 CC','#f6e8ee','#763555'),
 ('Trusted host','Dedicated server','#edeaf9','#49377a')]
for i,(name,detail,bg,fg) in enumerate(tiers):
    x=47+105*i
    c.setStrokeColor(HexColor(fg))
    c.setFillColor(HexColor(bg))
    c.setLineWidth(.7)
    c.roundRect(x-46.5,62,93,50,3,stroke=1,fill=1)
    label(x,100,'TIER '+str(i+1),7.6,'Bold',fg,90)
    label(x,85,name,8.5,'Bold',ink,91)
    label(x,71,detail,7.9,'Regular',ink,91)
    if i<4:arrow(x+48,87,x+57,87)
label(257,49,'Shared interconnects can remain observable at tiers 3 and 4.',8.2)
line(0,42,514,42,'#869aab')
label(0,30,'Observer locations',8.25,'Bold',center=False)
for i,(code,location) in enumerate([('A1','Remote API'),('A2','Co-resident'),('A3','Untrusted host'),('A4','Passive network'),('EM','Physical proximity')]):
    x=47+105*i
    label(x,17,code,8.6,'Bold',tiers[i][3],89)
    label(x,5,location,8.15,width=91)
    if i<4:line(x+52.5,4,x+52.5,25,'#adc0cf',.5)
c.translate(0,-28)
line(0,27,514,27,'#869aab')
label(0,15,'Horizon evidence outside the counts',8,'Bold',center=False)
for i,topic in enumerate(['Batching','Cache policy','Sparse execution','Host visibility','Network traces']):
    label(47+105*i,3,'T'+str(i+1)+'  '+topic,7.5,'Regular',tiers[i][3],94)
c.showPage()
c.save()

