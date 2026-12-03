# -*- coding: utf-8 -*-
"""HFSS 2018.2 manufacturing Wilkinson divider. Run with Electronics Desktop.
Initial transmission-line dimensions; qualification requires exported results.
Port order: 1 input left, 2 output upper right, 3 output lower right.
"""
import os, math, traceback
import ScriptEnv
ROOT = os.path.dirname(os.path.abspath(__file__))
FREQ = 2.45
LOG = os.path.join(ROOT, 'wilkinson2450_final_status.txt')
def status(s):
    with open(LOG, 'a') as f: f.write(s + '\n')
def mm(x): return '%.8fmm' % x
def run():
    ScriptEnv.Initialize('Ansoft.ElectronicsDesktop')
    oDesktop.SetTempDirectory(os.path.join(ROOT, 'temp'))
    p = oDesktop.NewProject()
    p.InsertDesign('HFSS', 'Wilkinson2450', 'DrivenModal', '')
    d = p.SetActiveDesign('Wilkinson2450')
    e = d.SetActiveEditor('3D Modeler')
    e.SetModelUnits(['NAME:Units Parameter','Units:=','mm','Rescale:=',False])
    p.GetDefinitionManager().AddMaterial(['NAME:FR4_Project','CoordinateSystemType:=','Cartesian','BulkOrSurfaceType:=',1,['NAME:PhysicsTypes','set:=',['Electromagnetic']],'permittivity:=','4.4','dielectric_loss_tangent:=','0.02'])
    def attr(n,m):
        return ['NAME:Attributes','Name:=',n,'Flags:=','','Color:=','(190 140 60)','Transparency:=',0.88 if m=='vacuum' else 0,'PartCoordinateSystem:=','Global','MaterialValue:=','"'+m+'"','SolveInside:=',m!='copper']
    def box(n,x,y,z,dx,dy,dz,m):
        e.CreateBox(['NAME:BoxParameters','XPosition:=',mm(x),'YPosition:=',mm(y),'ZPosition:=',mm(z),'XSize:=',mm(dx),'YSize:=',mm(dy),'ZSize:=',mm(dz)],attr(n,m))
    def sheet(n,pts,material='vacuum'):
        points=['NAME:PolylinePoints']
        for x,y,z in pts+[pts[0]]: points.append(['NAME:PLPoint','X:=',mm(x),'Y:=',mm(y),'Z:=',mm(z)])
        seg=['NAME:PolylineSegments']
        for i in range(len(pts)): seg.append(['NAME:PLSegment','SegmentType:=','Line','StartIndex:=',i,'NoOfPoints:=',2])
        e.CreatePolyline(['NAME:PolylineParameters','IsPolylineCovered:=',True,'IsPolylineClosed:=',True,points,seg,['NAME:PolylineXSection','XSectionType:=','None','XSectionOrient:=','Auto','XSectionWidth:=','0mm','XSectionTopWidth:=','0mm','XSectionHeight:=','0mm','XSectionNumSegments:=','0','XSectionBendType:=','Corner']],attr(n,material))
    h,t=1.6,.035
    w50,w70=3.0829414054,1.6054502212
    quarter=1.18*299792458/(4*FREQ*1e9*math.sqrt(3.172235666))*1000
    span=quarter*.55
    sep=2.25
    rise=(quarter-span+sep)/2
    bx,by=span+36.,max(30.,2*rise+10.)
    x0=-bx/2+10.; x1=x0+span
    box('Substrate',-bx/2,-by/2,0,bx,by,h,'FR4_Project')
    box('Ground',-bx/2+.25,-by/2+.25,-t,bx-.5,by-.5,t,'copper')
    traces=[]
    box('Input',-bx/2,-w50/2,h,10.,w50,t,'copper'); traces.append('Input')
    for sign,label in [(1,'Upper'),(-1,'Lower')]:
        # Mirrored paths of equal physical length; the final resistor joins their outputs.
        for suffix,x,y,dx,dy in [('Rise',x0-w70/2,min(0,sign*rise),w70,rise),('Arm',x0,sign*rise-w70/2,span,w70),('Return',x1-w70/2,min(sign*sep,sign*rise),w70,rise-sep)]:
            n=label+suffix; box(n,x,y,h,dx,dy,t,'copper'); traces.append(n)
        n=label+'Fanout'
        # Constant perpendicular width and 45-degree bends in 50-ohm output leads.
        xa=x1+4.; xb=xa+10-sep
        c=w50/2.; k=c*(math.sqrt(2)-1)
        pts=[(x1-w70/2,sep-c,h),(xa+k,sep-c,h),(xb+k,10-c,h),(bx/2,10-c,h),(bx/2,10+c,h),(xb-k,10+c,h),(xa-k,sep+c,h),(x1-w70/2,sep+c,h)]
        sheet(n,[(x,sign*y,z) for x,y,z in pts],'copper')
        e.SweepAlongVector(['NAME:Selections','Selections:=',n,'NewPartsModelFlag:=','Model'],['NAME:VectorSweepParameters','DraftAngle:=','0deg','DraftType:=','Round','CheckFaceFaceIntersection:=',False,'SweepVectorX:=','0mm','SweepVectorY:=','0mm','SweepVectorZ:=',mm(t)])
        traces.append(n)
    e.Unite(['NAME:Selections','Selections:=',','.join(traces)],['NAME:UniteParameters','KeepOriginals:=',False])
    rf=traces[0]
    # SMA edge transition: 2.6 mm center pad, 4 mm long, then 2 mm taper.
    # Two 2 x 4.4 mm ground pads per connector, centers +/-2.85 mm.
    # Ground via outer diameter 0.57 mm; production drill diameter 0.5 mm.
    launch_ports = [(-bx/2,0),(bx/2,10),(bx/2,-10)]
    grounds=['Ground'];vias=[]
    for j,(xe,ye) in enumerate(launch_ports):
        inward=1 if xe<0 else -1
        def xx(v):return xe+inward*v
        cut='LaunchCut'+str(j)
        box(cut,min(xx(0),xx(6)),ye-w50,h-.001,6,2*w50,t+.002,'vacuum')
        e.Subtract(['NAME:Selections','Blank Parts:=',rf,'Tool Parts:=',cut],['NAME:SubtractParameters','KeepOriginals:=',False])
        sig='LaunchSignal'+str(j)
        coords=[(xx(.25),ye-1.3,h),(xx(4),ye-1.3,h),(xx(6),ye-w50/2,h),(xx(6),ye+w50/2,h),(xx(4),ye+1.3,h),(xx(.25),ye+1.3,h)]
        points=['NAME:PolylinePoints']
        for x,y,z in coords+[coords[0]]:points.append(['NAME:PLPoint','X:=',mm(x),'Y:=',mm(y),'Z:=',mm(z)])
        seg=['NAME:PolylineSegments']
        for k in range(len(coords)):seg.append(['NAME:PLSegment','SegmentType:=','Line','StartIndex:=',k,'NoOfPoints:=',2])
        e.CreatePolyline(['NAME:PolylineParameters','IsPolylineCovered:=',True,'IsPolylineClosed:=',True,points,seg,['NAME:PolylineXSection','XSectionType:=','None','XSectionOrient:=','Auto','XSectionWidth:=','0mm','XSectionTopWidth:=','0mm','XSectionHeight:=','0mm','XSectionNumSegments:=','0','XSectionBendType:=','Corner']],attr(sig,'copper'))
        e.SweepAlongVector(['NAME:Selections','Selections:=',sig,'NewPartsModelFlag:=','Model'],['NAME:VectorSweepParameters','DraftAngle:=','0deg','DraftType:=','Round','CheckFaceFaceIntersection:=',False,'SweepVectorX:=','0mm','SweepVectorY:=','0mm','SweepVectorZ:=',mm(t)])
        e.Unite(['NAME:Selections','Selections:=',rf+','+sig],['NAME:UniteParameters','KeepOriginals:=',False])
        for side in [-1,1]:
            pad='LaunchGround%d_%s'%(j,'P' if side>0 else 'N')
            box(pad,min(xx(.25),xx(4.4)),ye+side*2.85-1,h,4.15,2,t,'copper');grounds.append(pad)
            vn=pad+'Via'
            e.CreateCylinder(['NAME:CylinderParameters','XCenter:=',mm(xx(2.8)),'YCenter:=',mm(ye+side*2.85),'ZCenter:=',mm(-t),'Radius:=','0.285mm','Height:=',mm(h+2*t),'WhichAxis:=','Z','NumSides:=','0'],attr(vn,'copper'))
            grounds.append(vn);vias.append(vn)
    e.Subtract(['NAME:Selections','Blank Parts:=','Substrate','Tool Parts:=',','.join(vias)],['NAME:SubtractParameters','KeepOriginals:=',True])
    e.Unite(['NAME:Selections','Selections:=',','.join(grounds)],['NAME:UniteParameters','KeepOriginals:=',False])
    a=299792458/(4*FREQ*1e9)*1000
    box('Air',-bx/2-a,-by/2-a,-a,bx+2*a,by+2*a,h+t+2*a,'vacuum')
    e.Subtract(['NAME:Selections','Blank Parts:=','Air','Tool Parts:=','Substrate,Ground,'+rf],['NAME:SubtractParameters','KeepOriginals:=',True])
    b=d.GetModule('BoundarySetup')
    faces=[]
    for x,y,z in [(-bx/2-a,0,h/2),(bx/2+a,0,h/2),(0,-by/2-a,h/2),(0,by/2+a,h/2),(0,0,-a),(0,0,h+t+a)]:
        faces.append(int(e.GetFaceByPosition(['NAME:FaceParameters','BodyName:=','Air','XPosition:=',mm(x),'YPosition:=',mm(y),'ZPosition:=',mm(z)])))
    b.AssignRadiation(['NAME:Radiation','Faces:=',faces,'IsFssReference:=',False,'IsForPML:=',False])
    gap=sep-w50/2
    sheet('IsolationResistor',[(x1-.6,-gap,h),(x1+.6,-gap,h),(x1+.6,gap,h),(x1-.6,gap,h)])
    b.AssignLumpedRLC(['NAME:R100','Objects:=',['IsolationResistor'],['NAME:CurrentLine','Start:=',[mm(x1),mm(-gap),mm(h)],'End:=',[mm(x1),mm(gap),mm(h)]],'RLC Type:=','Parallel','UseResist:=',True,'Resistance:=','100ohm','UseInduct:=',False,'UseCap:=',False])
    pf=[]
    for i,(x,y) in enumerate([(-bx/2,0),(bx/2,10),(bx/2,-10)]):
        n='PortSheet'+str(i+1)
        x += .25 if x<0 else -.25
        sheet(n,[(x,y-1.3,0),(x,y+1.3,0),(x,y+1.3,h),(x,y-1.3,h)])
        face=int(e.GetFaceIDs(n)[0]); pf.append(face)
        b.AssignLumpedPort(['NAME:'+str(i+1),'Faces:=',[face],'RenormalizeAllTerminals:=',True,'DoDeembed:=',False,['NAME:Modes',['NAME:Mode1','ModeNum:=',1,'UseIntLine:=',True,['NAME:IntLine','Start:=',[mm(x),mm(y),'0mm'],'End:=',[mm(x),mm(y),mm(h)]],'CharImp:=','Zpi','AlignmentGroup:=',0,'RenormImp:=','50ohm']],'ShowReporterFilter:=',False,'ReporterFilter:=',[True],'Impedance:=','50ohm'])
    mesh=d.GetModule('MeshSetup')
    mesh.AssignLengthOp(['NAME:Ports','RefineInside:=',False,'Faces:=',pf,'RestrictElem:=',False,'RestrictLength:=',True,'MaxLength:=','0.5mm'])
    mesh.AssignLengthOp(['NAME:Traces','RefineInside:=',False,'Objects:=',[rf],'RestrictElem:=',False,'RestrictLength:=',True,'MaxLength:=','1.5mm'])
    an=d.GetModule('AnalysisSetup')
    an.InsertSetup('HfssDriven',['NAME:Setup1','Frequency:=','2.45GHz','MaxDeltaS:=',.005,'MaximumPasses:=',15,'MinimumPasses:=',3,'MinimumConvergedPasses:=',2,'PercentRefinement:=',25,'IsEnabled:=',True])
    an.InsertFrequencySweep('Setup1',['NAME:Sweep','IsEnabled:=',True,'RangeType:=','LinearCount','RangeStart:=','1.8375000000000001GHz','RangeEnd:=','3.0625GHz','RangeCount:=',601,'Type:=','Interpolating','SaveFields:=',False,'SaveRadFields:=',False,'InterpTolerance:=',.05,'InterpMaxSolns:=',100,'InterpMinSolns:=',5,'InterpMinSubranges:=',1,'InterpUseS:=',True])
    r=d.GetModule('ReportSetup')
    quantities=['dB(S(1,1))','dB(S(2,1))','dB(S(3,1))','dB(S(2,2))','dB(S(3,2))','ang_deg(S(2,1))','ang_deg(S(3,1))']
    r.CreateReport('Sparameters','Modal Solution Data','Data Table','Setup1 : Sweep',['Domain:=','Sweep'],['Freq:=',['All']],['X Component:=','Freq','Y Component:=',quantities],[])
    e.FitAll()
    p.SaveAs(os.path.join(ROOT,'Wilkinson2450_final.aedt'),True)
    status('BUILT: initial geometry; not yet qualified')
    d.ValidateDesign(os.path.join(ROOT,'wilkinson2450_final_validation.txt'))
    status('READY_FOR_SOLVE')
    status('SOLVING')
    d.Analyze('Setup1')
    p.Save()
    r.ExportToFile('Sparameters',os.path.join(ROOT,'Wilkinson2450_final.csv'))
    status('SOLVED: inspect convergence and specifications before qualification')
try:
    run()
except:
    status(traceback.format_exc())
    raise

