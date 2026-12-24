from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from io import BytesIO
from pathlib import Path
from PIL import Image
import base64, re, qrcode

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'andre-dabit-cv.pdf'
font='/usr/share/fonts/truetype/lato'
pdfmetrics.registerFont(TTFont('R',font+'/Lato-Regular.ttf'))
pdfmetrics.registerFont(TTFont('B',font+'/Lato-Bold.ttf'))
W,H=A4;L=43;R=43;CW=W-L-R
D=HexColor('#242D38'); B=HexColor('#187BD2'); M=HexColor('#526577'); LINE=HexColor('#DDE5ED')
c=canvas.Canvas(str(OUT),pagesize=A4); c.setTitle('Andre Dabit - Professional CV'); c.setAuthor('Andre Dabit')
def txt(x,y,t,size=8.7,font='R',color=D):
 c.setFillColor(color);c.setFont(font,size);c.drawString(x,y,t)
def right(x,y,t,size=8,font='R',color=M):
 c.setFillColor(color);c.setFont(font,size);c.drawRightString(x,y,t)
def rule(y):
 c.setStrokeColor(LINE);c.setLineWidth(.6);c.line(L,y,W-R,y)
def wrap(s,width,size=8.8,font='R'):
 lines=[];cur=''
 for word in s.split():
  candidate=(cur+' '+word).strip()
  if pdfmetrics.stringWidth(candidate,font,size)>width and cur:lines.append(cur);cur=word
  else:cur=candidate
 if cur:lines.append(cur)
 return lines
def para(y,s,size=8.9,leading=12.7,indent=3,color=M,width=None):
 for row in wrap(s,width if width is not None else CW-2*indent,size):txt(L+indent,y,row,size,color=color);y-=leading
 return y
def section(y,no,title):
 txt(L,y,no,8.5,'B',B);txt(L+27,y,title.upper(),10,'B');rule(y-8)
 return y-25
def footer(n):
 rule(37);txt(L,24,'ANDRE DABIT  /  PROFESSIONAL CURRICULUM VITAE',7,'B',M);right(W-R,24,f'{n:02} / 02',8,'B',B)
def group(y,name,date):
 txt(L+3,y,name,10.5,'B',B);right(W-R,y,date,7.6,'B',M)
 return y-18
def role(y,name,date,desc):
 txt(L+3,y,name,9.2,'B');right(W-R,y,date,7.7,'R',M);y-=14
 return para(y,desc,8.8,12.3)-7

index=(ROOT/'index.html').read_text(encoding='utf-8')
academic_images=re.findall(r'class="academic-hero-photo"[^>]*><img src="data:image/webp;base64,([^"]+)',index)
if len(academic_images)!=2: raise RuntimeError('Expected two original academic project images in website')
academic_previews=[ImageReader(Image.open(BytesIO(base64.b64decode(raw))).convert('RGB')) for raw in academic_images]
def academic_thumb(i,heading_y):
 c.setFillColor(HexColor('#F0F4F8'))
 c.roundRect(W-R-83,heading_y-39,83,42,6,stroke=0,fill=1)
 c.drawImage(academic_previews[i],W-R-80,heading_y-37,width=77,height=37,preserveAspectRatio=True,anchor='c')
portrait=re.search(r'<img[^>]*alt="Portrait of Andre Dabit"[^>]*src="data:image/[^;]+;base64,([^"]+)',index)
if portrait:
 img=Image.open(BytesIO(base64.b64decode(portrait.group(1)))).convert('RGB')
else:
 raise RuntimeError('Headshot missing from existing Digital CV')
size=min(img.size);x=(img.width-size)//2;y=(img.height-size)//2
img=img.crop((x,y,x+size,y+size)).resize((400,400))
bf=BytesIO();img.save(bf,'JPEG',quality=90);bf.seek(0)
c.setFillColor(B);c.roundRect(L,H-59,42,3,1.3,stroke=0,fill=1)
txt(L,H-82,'ANDRE DABIT',25,'B')
txt(L,H-103,'CAD TOOLS & DESIGN  /  PROJECT & SYSTEMS MANAGEMENT  /  LEADERSHIP',8.3,'B',M)
c.drawImage(ImageReader(bf),W-R-85,H-156,width=85,height=85)
txt(L,H-135,'Kellyville, New South Wales, Australia',8.4)
txt(L,H-150,'+61 452 653 602  |  andredabit2021@gmail.com',8.4)
txt(L,H-165,'linkedin.com/in/andre-dabit-7b06a4243',8.4,'B',B)
c.linkURL('https://www.linkedin.com/in/andre-dabit-7b06a4243/',(L,H-169,L+300,H-155),relative=0)
rule(H-183);y=H-208
y=section(y,'01','Executive profile')
y=para(y,'Emerging business leader and construction professional with experience spanning site supervision, contract administration, construction logistics, technology systems and business operations. Progressed from hands-on site labouring into commercial coordination, site management and digital systems administration. Founding Director of REANCON Pty Ltd, with a long-term vision to develop connected enterprises through practical industry knowledge, design thinking and strategic leadership.',9,13.0);y-=12
y=section(y,'02','Core capabilities')
for a,b in [('Construction','Site supervision, subcontractor coordination, quality and defects'),('Commercial','Contract administration, claims, invoices and procurement'),('Technology','Systems administration, digital workflows and information'),('Design & Leadership','CAD and 3D design, business operations, mentoring')]:
 txt(L+3,y,a,8.7,'B');txt(L+95,y,b,8.35,'R',M);y-=16
y-=8
y=section(y,'03','Professional experience')
y=group(y,'DRAYCON BUILDING','NOV 2022 - PRESENT')
for title,date,desc in [
('Site Foreman','Jun 2026 - Present','Coordinates daily site operations, specialist trades, labour resources, construction logistics, certification interfaces and completion activities across residential developments.'),
('Systems Administrator','Jan 2024 - Present','Supports company-wide technology systems, operational workflows and digital information management alongside active construction responsibilities.'),
('Contract Administrator','Jan 2025 - Jun 2026','Assisted with subcontractor agreements, claims, invoices, commercial documentation and communications between site and project management.'),
('Junior Contracts Administrator','Jan 2024 - Jan 2025','Supported contract records, subcontractor correspondence, project documentation and general commercial administration.'),
('Construction Labourer','Nov 2022 - Jan 2024','Performed site preparation, material handling, construction support and practical labouring across active building projects.')
]:y=role(y,title,date,desc)
y=group(y-1,'REANCON PTY LTD','AUG 2025 - PRESENT')
y=role(y,'Founding Director','', 'Founded an entrepreneurial enterprise focused on connecting design, construction knowledge, business systems and commercial opportunities, with responsibility for its vision and operational direction.')
y=group(y,'OAKHILL COLLEGE','SEP 2024 - DEC 2025')
y=role(y,'Lasallian Captain','', 'Student leadership role involving mentoring, service initiatives and coordination of school and community activities.')
if y<54:raise RuntimeError('Page one content overflows: '+str(y))
footer(1);c.showPage()
txt(L,H-58,'ANDRE DABIT',17,'B')
right(W-R,H-56,'PROJECTS  /  QUALIFICATIONS  /  RECOGNITION',7.3,'B',B)
rule(H-70);y=H-92
y=section(y,'04','Draycon Building project portfolio')
txt(L+3,y,'Six residential developments across New South Wales and Queensland',8.4,'R',M);y-=18
projects=[
('The Grace - Stages 1 & 2','Hornsby NSW','152 apartments  |  Completed'),
('Sunrise','7 Smith Street, Epping NSW','71 apartments  |  Completed'),
('La Isla','24 Queen Street, Southport QLD','74 apartments  |  Completed'),
('Boutique','17 Parneno Street, Chevron Island QLD','42 apartments  |  Completed'),
('Waverley Gardens','15 Waverley Street, Southport QLD','60 apartments  |  Completed'),
('SALT','4 Twenty Second Avenue, Palm Beach QLD','23 apartments  |  Active construction')]
# Balanced two-column portfolio keeps each project's title, location and
# scale in its own block; no row can collide with the next project.
column_gap=17
column_width=(CW-column_gap)/2
for row_index in range(3):
 row_y=y-row_index*52
 for col_index in range(2):
  i=row_index*2+col_index
  name,loc,stats=projects[i]
  x=L+3+col_index*(column_width+column_gap)
  txt(x,row_y,f'{i+1:02}',8.4,'B',B)
  txt(x+24,row_y,name,8.8,'B')
  txt(x+24,row_y-15,loc,7.65,'R',M)
  txt(x+24,row_y-28,stats,7.4,'R',M)
  c.setStrokeColor(LINE)
  c.setLineWidth(.6)
  c.line(x,row_y-38,x+column_width-5,row_y-38)
y-=3*52+6
y=section(y,'05','Education and technical design')
txt(L+3,y,'Western Sydney University',9.2,'B');right(W-R,y,'2026 - 2030 (expected)',7.8);y-=15
txt(L+3,y,'Bachelor of Construction Management (Honours)  |  In progress',8.5,'R',M);y-=20
txt(L+3,y,'Oakhill College - Higher School Certificate',9.2,'B');right(W-R,y,'2025',8);y-=15
y=para(y,'Industrial Technology Graphics, Business Studies and VET Construction, including advanced CAD design, automotive modelling, technical evaluation and a nominated HSC major work.',8.5,12);y-=5
academic_thumb(0,y)
txt(L+3,y,'REAN Automotives  |  Year 11 (2024)',8.9,'B',D);y-=14
y=para(y,'Designed a luxury sports coupe and dealership, combining automotive CAD, architecture, brand identity and 3D visualisation.',8.25,11.2,width=CW-94);y-=6
academic_thumb(1,y)
txt(L+3,y,'REAN Performance  |  Year 12 (2025)',8.9,'B',D);y-=14
y=para(y,'Formula One-inspired racing car: aerodynamic and steering research, CAD design and a scaled physical model; SHAPE nominated.',8.25,11.2,width=CW-94);y-=8
y=section(y,'06','Licences and training')
for left,righttext in [
('General Construction Induction (White Card)','Licence to Perform Dogging'),
('Licence to Operate Tower Crane','Excavator and Skid Steer competencies')]:
 txt(L+3,y,'- '+left,8.2);txt(L+258,y,'- '+righttext,8.2);y-=17
y-=8
y=section(y,'07','Community leadership and service')
y=para(y,'Former Lasallian Captain, Oakhill College; supported mentoring, student participation, school events and community initiatives. Volunteering and service involvement includes The Salvation Army, St Vincent de Paul (Vinnies Night Van), Act for Peace and Lasallian organisations.',8.7,12);y-=12
y=section(y,'08','Awards, achievements and initiatives')
for title,desc in [
('Bishop of Parramatta Award for Student Excellence (2025)','Recognition for leadership, service and contribution to the Oakhill College community.'),
('SHAPE Industrial Technology nomination (NESA)','HSC design nomination recognising the Formula 1-style CAD model and technical development.'),
('Entrepreneurial initiative - REANCON Pty Ltd','Established a business venture connecting design, construction-related expertise and systems innovation.')]:
 txt(L+3,y,title,8.7,'B');y-=14
 y=para(y,desc,8.3,11.5)-7
if y<115:raise RuntimeError('Page two content may collide with QR: '+str(y))
q=qrcode.QRCode(box_size=5,border=1);q.add_data('https://andre-dabit.vercel.app');q.make(fit=True)
qbuf=BytesIO();q.make_image(fill_color='#242D38',back_color='white').convert('RGB').save(qbuf,'PNG');qbuf.seek(0)
c.drawImage(ImageReader(qbuf),W-R-54,64,width=54,height=54)
txt(L,93,'VIEW INTERACTIVE PROFESSIONAL CV',8.4,'B',B)
txt(L,78,'andre-dabit.vercel.app',9,'B')
txt(L,63,'Full galleries, project information and professional links',8,'R',M)
txt(L,48,'Connect on LinkedIn: linkedin.com/in/andre-dabit-7b06a4243',7.5,'B',B)
c.linkURL('https://www.linkedin.com/in/andre-dabit-7b06a4243/',(L,43,W-R-65,59),relative=0)
c.linkURL('https://andre-dabit.vercel.app',(L,60,W-R,120),relative=0)
footer(2);c.save();print(OUT)
