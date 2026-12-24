#!/usr/bin/env python3
"""Make an upload-ready LinkedIn project package using the public CV."""
from pathlib import Path
import re,base64,html,urllib.request,zipfile,io,json
root=Path(__file__).resolve().parents[1]
s=(root/'index.html').read_text()
cards=re.findall(r'<article class="project-card">(.*?)</article>',s,re.S)
assert len(cards)==6, len(cards)
projects=[
 ('01_The_Grace','The Grace — Stages 1 & 2','Hornsby, New South Wales','Completed',
  '152 apartments | Four four-storey buildings | Two stages | Shared basement parking',
  'Post-construction defects and remediation coordination, including waterproofing, painting, concrete crack injection, efflorescence treatment and general maintenance. Assisted with defect assessment, subcontractor coordination and monitoring corrective works.'),
 ('02_Sunrise','Sunrise','7 Smith Street, Epping, New South Wales','Completed',
  '71 apartments | Five storeys | Two basement levels | Two penthouse residences',
  'Supported site operations, logistics, trades and labour coordination, inductions, ITP inspections, defects and remedial works. Also assisted with subcontractor progress claims, supplier invoices and project administration.'),
 ('03_La_Isla','La Isla','24 Queen Street, Southport, Queensland','Completed',
  '74 residences | 14 levels including rooftop | Two basement levels | Rooftop pool, spa and lounge',
  'Assisted with construction completion, logistics, material coordination and finishing works. Continued involvement in defect rectification and maintenance, including concrete crack injection and floor levelling.'),
 ('04_Boutique','Boutique','17 Parneno Street, Chevron Island, Queensland','Completed',
  '42 residences | 16 levels | Two basement levels | Pool, spa, gym and rooftop amenities',
  'Undertook Site Foreman responsibilities during construction completion and handover. Coordinated subcontractors, specialist building services, resources and procurement; supported contract administration, compliance inspections, Occupation Certificate requirements and handover.'),
 ('05_Waverley_Gardens','Waverley Gardens','15 Waverley Street, Southport, Queensland','Completed',
  '60 apartments | Three basement levels | Nine above-ground levels | Rooftop gym, BBQ and lounge',
  'Contributed to completing a development acquired at approximately 85% progress. Coordinated final trades, service fit-offs, defect rectification, certification, Occupation Certificate requirements and handover.'),
 ('06_SALT','SALT','4 Twenty Second Avenue, Palm Beach, Queensland','Active construction',
  '23 apartments | Two basement levels | Rooftop outdoor lounge and BBQ',
  'Currently undertaking Site Foreman, Contract Administrator and Systems Administrator responsibilities, coordinating daily works, subcontractors, logistics, project documentation, supplier invoices and claims, and digital workflows. Final certification and handover are future stages, not completed work.'),
]
out=io.BytesIO()
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=8) as z:
 readme=['LINKEDIN PROJECT SHOWCASE — ANDRE DABIT','Six Draycon Building development projects','',
         'These are project descriptions of involvement, not claims of sole delivery or ownership.',
         'Verify image licensing/permission before publicly reusing externally hosted photographs.','']
 for (slug,name,addr,status,scale,scope),card in zip(projects,cards):
  match=re.search(r'<img\s+[^>]*class="project-photo"[^>]*src="([^"]+)"',card)
  if not match: raise RuntimeError('Missing project photo '+name)
  src=html.unescape(match.group(1))
  if src.startswith('data:image/'):
   mime,raw=src.split(',',1);ext='png' if 'png' in mime else 'jpg' if 'jpeg' in mime else 'webp'
   data=base64.b64decode(raw)
  else:
   req=urllib.request.Request(src,headers={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/128.0 Safari/537.36','Referer':'https://www.realestate.com.au/'})
   try:
    with urllib.request.urlopen(req,timeout=20) as r:
     data=r.read()
     ct=r.headers.get('Content-Type','').lower()
   except Exception as e:
    print('Photo unavailable: '+name+' '+str(e),flush=True)
    data=b''
    ct=''
   ext='png' if 'png' in ct else 'webp' if 'webp' in ct else 'jpg'
  if data and len(data)>1000:
   z.writestr(slug+'.'+ext,data)
  else:
   z.writestr(slug+'_PHOTO_LINK.txt',src+'\n')
  content=f'{name}\n{addr}\nStatus: {status}\n\nPROJECT OVERVIEW\n{scale}\n\nMY INVOLVEMENT\n{scope}\n\nImage source: {src[:200] if not src.startswith("data:") else "Embedded image supplied in CV"}\n'
  z.writestr(slug+'_LinkedIn.txt',content)
  readme.extend([name,addr,scale,'My involvement: '+scope,''])
 z.writestr('ALL_PROJECT_DESCRIPTIONS.txt','\n'.join(readme))
archive=root/'linkedin-cv-projects.zip'
archive.write_bytes(out.getvalue())
print('Created',archive.name,archive.stat().st_size,'bytes')
print('Archive entries:',','.join(zipfile.ZipFile(archive).namelist()))
