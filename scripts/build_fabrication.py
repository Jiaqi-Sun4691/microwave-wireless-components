"""Build labeled PCB fabrication data from the exact HFSS construction geometry."""
import sys, json, math, shutil, csv, zipfile, hashlib, types, re, sqlite3, gzip, base64, uuid
from pathlib import Path
# Install requirements.txt into your Python environment before running.
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union
from shapely.affinity import translate,scale
from shapely import wkt
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from gerbonara.rs274x import GerberFile
from gerbonara.excellon import ExcellonFile
from gerbonara.utils import MM
from PIL import Image, ImageDraw, ImageFont

SOURCE=Path(__file__).resolve().parent
OUT=Path(__file__).resolve().parents[1]
NAMES='姜力维 孙佳琦 王玉衡 康群昕'
SPECS=[('01_Wilkinson_1GHz','Wilkinson1000_final','build_wilkinson1000_final.py','WILKINSON 1.00GHz',3),('02_Wilkinson_2p45GHz','Wilkinson2450_final','build_wilkinson2450_final.py','WILKINSON 2.45GHz',3),('03_Branchline_1p45GHz','Branchline1450_final','build_branchline1450_final.py','BRANCHLINE 1.45GHz',4)]
for sub in ['fabrication','simulation','scripts','docs']: (OUT/sub).mkdir(parents=True,exist_ok=True)
LOGOS=json.loads((OUT/'reference/branding/logo_geometry.json').read_text(encoding='utf-8'))
def logo_shape(key,x,y,width):
 return translate(scale(wkt.loads(LOGOS[key]['geometry_wkt']),xfact=width,yfact=width,origin=(0,0)),x,y)

def value(a,key):return a[a.index(key)+1]
def num(v):return float(str(v).replace('mm',''))
class Stub:
 def __getattr__(self,key):return lambda *a:Stub()
class Editor(Stub):
 def __init__(self):self.objects={};self.materials={};self.board=None;self.vias=[]
 def CreateBox(self,p,a):
  xyz=[num(value(p,k)) for k in ['XPosition:=','YPosition:=','ZPosition:=','XSize:=','YSize:=','ZSize:=']]
  x,y,z,w,h,t=xyz;name=value(a,'Name:=');mat=value(a,'MaterialValue:=')
  if name=='Substrate':self.board=(x,y,w,h)
  if name=='Ground':self.ground_bottom=box(x,y,x+w,y+h)
  self.objects[name]=box(x,y,x+w,y+h) if name!='Ground' else Polygon();self.materials[name]=mat
 def CreatePolyline(self,p,a):
  pts=next(q for q in p if isinstance(q,list) and q[0]=='NAME:PolylinePoints')
  name=value(a,'Name:=');self.materials[name]=value(a,'MaterialValue:=')
  self.objects[name]=Polygon([(num(value(q,'X:=')),num(value(q,'Y:='))) for q in pts[1:]])
 def CreateCylinder(self,p,a):
  x,y=[num(value(p,k)) for k in ['XCenter:=','YCenter:=']];r=num(value(p,'Radius:='));name=value(a,'Name:=')
  self.objects[name]=Point(x,y).buffer(r,quad_segs=48);self.materials[name]=value(a,'MaterialValue:=');self.vias.append((x,y))
 def Unite(self,p,a):
  names=value(p,'Selections:=').split(',');self.objects[names[0]]=unary_union([self.objects[n] for n in names])
  for n in names[1:]:self.objects.pop(n);self.materials.pop(n)
 def Subtract(self,p,a):
  names=value(p,'Blank Parts:=').split(',');cuts=value(p,'Tool Parts:=').split(',');g=unary_union([self.objects[n] for n in cuts])
  for n in names:self.objects[n]=self.objects[n].difference(g)
  if not value(a,'KeepOriginals:='):
   for n in cuts:self.objects.pop(n);self.materials.pop(n)
 def GetFaceIDs(self,*a):return ['1']
 def GetFaceByPosition(self,*a):return 1
class Design(Stub):
 def __init__(self,e):self.e=e
 def SetActiveEditor(self,*a):return self.e
class Project(Stub):
 def __init__(self,e):self.e=e
 def SetActiveDesign(self,*a):return Design(self.e)
class Desktop(Stub):
 def __init__(self,e):self.e=e
 def NewProject(self):return Project(self.e)
def extract(script):
 e=Editor();m=types.ModuleType('ScriptEnv');m.Initialize=lambda *a:None;sys.modules['ScriptEnv']=m
 s=script.read_text(encoding='utf-8-sig').split('\ntry:\n')[0]
 env={'__file__':str(script),'oDesktop':Desktop(e)};exec(compile(s,str(script),'exec'),env)
 env['status']=lambda x:None;env['run']()
 x,y,w,h=e.board
 env['_ground_bottom']=translate(e.ground_bottom,-x,-y)
 if 'IsolationResistor' in e.objects:
  env['_resistor_center_x']=e.objects['IsolationResistor'].centroid.x-x
 return w,h,translate(unary_union([g for n,g in e.objects.items() if e.materials[n]=='"copper"']),-x,-y),env,[(a-x,b-y) for a,b in e.vias]

font=TTFont('C:/Windows/Fonts/simhei.ttf');glyphs=font.getGlyphSet();cmap=font.getBestCmap();upem=font['head'].unitsPerEm
class FlattenPen(BasePen):
 def __init__(self):super().__init__(glyphs);self.rings=[];self.points=[]
 def _moveTo(self,p):self.points=[p]
 def _lineTo(self,p):self.points.append(p)
 def _qCurveToOne(self,p1,p2):
  p0=self.points[-1]
  for i in range(1,9):
   t=i/8;self.points.append(tuple((1-t)**2*p0[j]+2*t*(1-t)*p1[j]+t*t*p2[j] for j in [0,1]))
 def _curveToOne(self,p1,p2,p3):
  p0=self.points[-1]
  for i in range(1,13):
   t=i/12;self.points.append(tuple((1-t)**3*p0[j]+3*t*(1-t)**2*p1[j]+3*t*t*(1-t)*p2[j]+t**3*p3[j] for j in [0,1]))
 def _closePath(self):
  if len(self.points)>=3:self.rings.append(self.points)
  self.points=[]
 def _endPath(self):self._closePath()
def textshape(text,x,y,height):
 scale=height/upem;out=[];cur=x
 for c in text:
  name=cmap.get(ord(c),'.notdef');p=FlattenPen();glyphs[name].draw(p)
  shape=Polygon()
  for ring in p.rings:
   q=Polygon([(cur+a*scale,y+b*scale) for a,b in ring]).buffer(0)
   shape=shape.symmetric_difference(q)
  out.append(shape);cur+=glyphs[name].width*scale
 return unary_union(out),cur-x
def polys(g):
 if g.is_empty:return []
 if g.geom_type=='Polygon':return [g]
 return [p for part in g.geoms for p in polys(part)]
def gerber(path,geom,outline=False):
 lines=['G04 Generated from verified HFSS geometry; units mm*','%FSLAX46Y46*%','%MOMM*%','%LPD*%','%ADD10C,0.050000*%','D10*','G01*']
 def coord(p,d):return 'X%dY%dD%02d*'%(round(p[0]*1e6),round(p[1]*1e6),d)
 def region(ring,dark):
  lines.append('%LPD*%' if dark else '%LPC*%');lines.append('G36*');ps=list(ring.coords)
  lines.append(coord(ps[0],2));lines.extend(coord(p,1) for p in ps[1:]);lines.append('G37*')
 for p in polys(geom):
  if outline:
   ps=list(p.exterior.coords);lines.append(coord(ps[0],2));lines.extend(coord(q,1) for q in ps[1:])
  else:
   region(p.exterior,True)
   for ring in p.interiors:region(ring,False)
 lines.append('M02*');path.write_text('\n'.join(lines)+'\n',encoding='ascii')

reference=[json.loads(x) for x in (Path(__file__).parent/'templates/pcb_format.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
def easyeda(path,w,h,top,bottom,silk,vias):
 # Create a fresh offline project; no friend account or library metadata is copied.
 common=[x for x in reference if x[0] in ['DOCTYPE','HEAD','CANVAS','LAYER','ACTIVE_LAYER','NET','RULE_TEMPLATE','RULE','RULE_SELECTOR']]
 common += [['LAYER_PHYS',1,None,0.035/.0254,None,None,1],['LAYER_PHYS',361,'FR4',1.6/.0254,4.4,.02,1],['LAYER_PHYS',2,None,.035/.0254,None,None,1]]
 k=0
 def fill(layer,geom):
  nonlocal k
  for p in polys(geom):
   # EasyEDA FILL paths support closed polygon boundaries; interior rings share one fill.
   paths=[]
   for ring in [p.exterior]+list(p.interiors):
    pts=list(ring.coords);q=[pts[0][0]/.0254,pts[0][1]/.0254,'L']
    for a,b in pts[1:]:q.extend([a/.0254,b/.0254])
    paths.append(q)
   common.append(['FILL','e'+str(k),0,'',layer,.2,0,paths,0]);k+=1
 # Original independent polygons avoid reliance on winding rules for microwave copper.
 fill(1,top);fill(2,bottom);fill(5,box(0,0,w,h));fill(6,box(0,0,w,h));fill(3,silk)
 for j,(x,y) in enumerate(vias):common.append(['VIA','via'+str(j),0,'','',x/.0254,y/.0254,.5/.0254,1.0/.0254,0,None,None,0,[]])
 common.append(['POLY','outline',0,'',11,.1/.0254,['R',0,h/.0254,w/.0254,h/.0254,0,0],0])
 content='\n'.join(json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in common)+'\n'
 path.with_suffix('.ePCB').write_text(content,encoding='utf-8')
 src=sqlite3.connect(':memory:')
 src.executescript((Path(__file__).parent/'templates/eprj_schema.sql').read_text(encoding='utf-8'))
 if path.exists():path.unlink()
 dst=sqlite3.connect(path)
 for (sql,) in src.execute("select sql from sqlite_master where type='table' and name!='sqlite_sequence'"):dst.execute(sql)
 pid=uuid.uuid4().hex;did=uuid.uuid4().hex
 dst.execute('insert into projects (uuid,archive,name,content,cbb_project,thumb,ticket,boards,pcb_count) values (?,0,?,\'\',0,\'\',1,?,1)',(pid,path.stem,json.dumps([{'name':path.stem,'pcb':did}])))
 encoded='base64'+base64.b64encode(gzip.compress(content.encode('utf-8'))).decode('ascii')
 dst.execute('insert into documents (uuid,title,display_title,description,docType,dataStr,project_uuid) values (?,?,?,\'\',3,?,?)',(did,'pcb1',path.stem,encoded,pid))
 dst.commit();assert dst.execute('pragma integrity_check').fetchone()[0]=='ok';dst.close();src.close()

def preview(path,w,h,top,silk,labels,vias):
 s=18;pad=80;im=Image.new('RGB',(int(w*s)+2*pad,int(h*s)+2*pad+70),'#f2f5f8');d=ImageDraw.Draw(im)
 def drawgeom(g,color):
  for p in polys(g):
   d.polygon([(pad+x*s,pad+(h-y)*s) for x,y in p.exterior.coords],fill=color)
   for r in p.interiors:d.polygon([(pad+x*s,pad+(h-y)*s) for x,y in r.coords],fill='#52714c')
 d.rectangle((pad,pad,pad+w*s,pad+h*s),fill='#52714c',outline='black',width=2)
 drawgeom(top,'#d7ac55');drawgeom(silk,'#ffffff')
 for x,y in vias:
  px,py=pad+x*s,pad+(h-y)*s;rr=.25*s
  d.ellipse((px-rr,py-rr,px+rr,py+rr),fill='#18242d')
 f=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',26)
 d.text((pad,20),path.stem+' / Top view',font=f,fill='#172b3e')
 d.text((pad,pad+h*s+20),f'{w:.3f} × {h:.3f} mm  |  FR4 1.6 mm / Cu 35 µm',font=f,fill='#172b3e')
 im.save(path)

summary=[]
for folder,project,script,title,nports in SPECS:
 dest=OUT/'fabrication'/folder;dest.mkdir(parents=True,exist_ok=True)
 w,h,top,env,vias=extract(SOURCE/script);board=box(0,0,w,h)
 assert w<=90 and h<=90 and top.difference(board.buffer(1e-6)).area<1e-6
 assert top.is_valid
 labels=[];label_shapes=[]
 def add(t,x,y,size=1.6):
  shape,width=textshape(t,x,y,size);shape=shape.buffer(.055,join_style=2);labels.append({'text':t,'x_mm':x,'y_mm':y,'height_mm':size})
  assert board.buffer(-.25).covers(shape),('text outside',t)
  assert top.buffer(.22).intersection(shape).area<1e-6,('text touches copper',t)
  assert shape.bounds[3]-shape.bounds[1]>=1.0,('silk text shorter than 1 mm',t)
  assert all(shape.distance(other)>.15 for other in label_shapes),('overlapping silk text',t)
  label_shapes.append(shape)
  return shape
 # Names and board identifiers remain in the margin, away from RF copper and SMA footprint.
 _,nw=textshape(NAMES,0,0,2.2);silk=add(NAMES,(w-nw)/2,1.0,2.2)
 title_size=1.6 if '2450' in project else 1.8
 _,tw=textshape(title+' REV1',0,0,title_size)
 silk=silk.union(add(title+' REV1',6 if '2450' in project else (w-tw)/2,h-3,title_size))
 if nports==4:
  ly=30.22884256
  for t,x,y in [('P1 IN',5.5,h/2+ly/2+3.8),('P2 THRU',w-14,h/2+ly/2+3.8),('P4 ISO',5.5,h/2-ly/2-4.0),('P3 COUP',w-14,h/2-ly/2-4.0)]:silk=silk.union(add(t,x,y,1.5))
 else:
  for t,x,y in [('P1 IN',4.9,h/2+2.7),('P2 OUT',w-14,h/2+10+2.5),('P3 OUT',w-14,h/2-10+2.7)]:silk=silk.union(add(t,x,y,1.4))
  # Place resistor value in the center free area between output leads.
  x1=env['_resistor_center_x']
  silk=silk.union(add('R1 100R',x1+9,h/2-.6,1.5))
  arrow=unary_union([LineString([(x1+8.5,h/2),(x1+1,h/2)]).buffer(.075),LineString([(x1+2,h/2+.28),(x1+1,h/2),(x1+2,h/2-.28)]).buffer(.075)])
  assert top.buffer(.22).intersection(arrow).area<1e-6
  silk=silk.union(arrow)
 # Official central graphics are used at printable scale; complete circular microtext
 # would be too small on the 2.45 GHz board. Graphics affect only the silk layer.
 if nports==4:
  logo_places=[('SUSTech',20,19,7,19.3,16.5),('EEE',33,19,7,35,16.5)]
 elif '2450' in project:
  logo_places=[('SUSTech',1.7,19.7,4.5,.6,27.4),('EEE',13.1,12.0,4.5,14.1,10.6)]
 else:
  logo_places=[('SUSTech',14,12,7,13.3,9.5),('EEE',26.5,12,7,28.5,9.5)]
 for key,x,y,lw,tx,ty in logo_places:
  logo=logo_shape(key,x,y,lw)
  assert board.buffer(.25).covers(logo) and top.distance(logo)>.3,('logo clearance',key,project)
  assert silk.distance(logo)>.15,('logo silk overlap',key,project)
  silk=silk.union(logo).union(add(key,tx,ty,1.4))
  labels.append({'text':key+' official central graphic','x_mm':x,'y_mm':y,'width_mm':lw,'height_mm':logo.bounds[3]-logo.bounds[1]})
 assert board.buffer(-.249).covers(top)
 layers={'GTL':top,'GBL':env['_ground_bottom'],'GTS':board,'GBS':board,'GTO':silk,'GBO':Polygon(),'GKO':board}
 validation=[]
 for ext,g in layers.items():
  p=dest/(folder+'.'+ext);gerber(p,g,ext=='GKO')
  parsed=GerberFile.open(p)
  difference=None
  if ext!='GKO':
   restored=Polygon()
   for obj in parsed.objects:
    assert obj.unit==MM and hasattr(obj,'outline')
    region=Polygon(obj.outline)
    restored=restored.union(region) if obj.polarity_dark else restored.difference(region)
   difference=restored.symmetric_difference(g).area
   assert difference<.001,('Gerber geometry mismatch',ext,difference)
  validation.append({'layer':ext,'parsed_objects':len(parsed.objects),'bbox_mm':parsed.bounding_box(unit=MM) if parsed.objects else None,'roundtrip_difference_mm2':difference})
 drill='M48\n; Plated ground vias, drill diameter 0.5 mm\nMETRIC,TZ\nG90\nT01C0.500\n%\nG05\nT01\n'+''.join('X%.6fY%.6f\n'%(x,y) for x,y in vias)+'M30\n'
 (dest/(folder+'.DRL')).write_text(drill,encoding='ascii')
 assert len(ExcellonFile.open(dest/(folder+'.DRL')).objects)==len(vias)
 archive=dest/(folder+'_Gerber.zip')
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
  for ext in list(layers)+['DRL']:z.write(dest/(folder+'.'+ext),folder+'.'+ext)
 easyeda(dest/(folder+'.eprj'),w,h,top,env['_ground_bottom'],silk,vias)
 preview(dest/(folder+'_Top.png'),w,h,top,silk,labels,vias)
 info={'id':folder,'title':title,'hfss_project':project,'hfss_script':script,'width_mm':w,'height_mm':h,'ports':nports,'top_copper_area_mm2':top.area,'silk_labels':labels,'ground_vias_mm':vias,'drill_mm':.5,'gerber_parse':validation,'notes':['Plated 0.5 mm ground vias','Full solder mask opening on top and bottom, per course instructions','SMA body to ground pads and bottom ground; center pin to center pad; do not bridge','EPRJ generated in offline project format; Gerber ZIP is the fabrication master','Two official central logo graphics adapted for monochrome PCB silk; fine circular text omitted']}
 (dest/'manifest.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8')
 summary.append(info)
(OUT/'docs/board_manifest.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps([{'id':x['id'],'size_mm':[x['width_mm'],x['height_mm']]} for x in summary],indent=2))
