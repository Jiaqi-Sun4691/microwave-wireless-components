# -*- coding: utf-8 -*-
"""HFSS 2018.2 manufacturing branch-line coupler. Run with Electronics Desktop.
Initial transmission-line dimensions; qualification requires exported results.
Port order: 1 upper left, 2 upper right, 3 lower right, 4 lower left.
"""
import os, math, traceback
import ScriptEnv
ROOT = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(ROOT, 'branchline1450_final_status.txt')
def status(s):
    with open(LOG, 'a') as f: f.write(s + '\n')
def mm(x): return '%.8fmm' % x
def run():
    ScriptEnv.Initialize('Ansoft.ElectronicsDesktop')
    oDesktop.SetTempDirectory(os.path.join(ROOT, 'temp'))
    p = oDesktop.NewProject()
    p.InsertDesign('HFSS', 'Branchline1450', 'DrivenModal', '')
    d = p.SetActiveDesign('Branchline1450')
    e = d.SetActiveEditor('3D Modeler')
    e.SetModelUnits(['NAME:Units Parameter','Units:=','mm','Rescale:=',False])
    p.GetDefinitionManager().AddMaterial(['NAME:FR4_Project','CoordinateSystemType:=','Cartesian','BulkOrSurfaceType:=',1,['NAME:PhysicsTypes','set:=',['Electromagnetic']],'permittivity:=','4.4','dielectric_loss_tangent:=','0.02'])
    def attr(n,m):
        return ['NAME:Attributes','Name:=',n,'Flags:=','','Color:=','(190 140 60)','Transparency:=',0.88 if m=='vacuum' else 0,'PartCoordinateSystem:=','Global','MaterialValue:=','"'+m+'"','SolveInside:=',m!='copper']
    def box(n,x,y,z,dx,dy,dz,m):
        e.CreateBox(['NAME:BoxParameters','XPosition:=',mm(x),'YPosition:=',mm(y),'ZPosition:=',mm(z),'XSize:=',mm(dx),'YSize:=',mm(dy),'ZSize:=',mm(dz)],attr(n,m))
    def sheet(n,pts):
        points=['NAME:PolylinePoints']
        for x,y,z in pts+[pts[0]]: points.append(['NAME:PLPoint','X:=',mm(x),'Y:=',mm(y),'Z:=',mm(z)])
        seg=['NAME:PolylineSegments']
        for i in range(len(pts)): seg.append(['NAME:PLSegment','SegmentType:=','Line','StartIndex:=',i,'NoOfPoints:=',2])
        e.CreatePolyline(['NAME:PolylineParameters','IsPolylineCovered:=',True,'IsPolylineClosed:=',True,points,seg,['NAME:PolylineXSection','XSectionType:=','None','XSectionOrient:=','Auto','XSectionWidth:=','0mm','XSectionTopWidth:=','0mm','XSectionHeight:=','0mm','XSectionNumSegments:=','0','XSectionBendType:=','Corner']],attr(n,'vacuum'))
    h,t=1.53,.035
    w50,w35=3.0829414054,5.2493715248
    lx,ly=29.54780422,30.22884256
    bx,by=60.,50.
    box('Substrate',-bx/2,-by/2,0,bx,by,h,'FR4_Project')
    box('Ground',-bx/2+.25,-by/2+.25,-t,bx-.5,by-.5,t,'copper')
    traces=[]
    for label,y in [('Upper',ly/2),('Lower',-ly/2)]:
        n=label+'Arm'; box(n,-lx/2,y-w35/2,h,lx,w35,t,'copper'); traces.append(n)
        for side,x in [('Left',-bx/2),('Right',lx/2)]:
            n=label+side; box(n,x,y-w50/2,h,(bx-lx)/2,w50,t,'copper'); traces.append(n)
    for label,x in [('Left',-lx/2),('Right',lx/2)]:
        n=label+'Branch'; box(n,x-w50/2,-ly/2,h,w50,ly,t,'copper'); traces.append(n)
    e.Unite(['NAME:Selections','Selections:=',','.join(traces)],['NAME:UniteParameters','KeepOriginals:=',False])
    rf=traces[0]
    # SMA edge transition: 2.6 mm center pad, 4 mm long, then 2 mm taper.
    # Two 2 x 4.4 mm ground pads per connector, centers +/-2.85 mm.
    # Ground via outer diameter 0.57 mm; production drill diameter 0.5 mm.
    launch_ports = [(-bx/2,ly/2),(bx/2,ly/2),(bx/2,-ly/2),(-bx/2,-ly/2)]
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
    a=55.
    box('Air',-bx/2-a,-by/2-a,-a,bx+2*a,by+2*a,h+t+2*a,'vacuum')
    e.Subtract(['NAME:Selections','Blank Parts:=','Air','Tool Parts:=','Substrate,Ground,'+rf],['NAME:SubtractParameters','KeepOriginals:=',True])
    b=d.GetModule('BoundarySetup')
    faces=[]
    for x,y,z in [(-bx/2-a,0,h/2),(bx/2+a,0,h/2),(0,-by/2-a,h/2),(0,by/2+a,h/2),(0,0,-a),(0,0,h+t+a)]:
        faces.append(int(e.GetFaceByPosition(['NAME:FaceParameters','BodyName:=','Air','XPosition:=',mm(x),'YPosition:=',mm(y),'ZPosition:=',mm(z)])))
    b.AssignRadiation(['NAME:Radiation','Faces:=',faces,'IsFssReference:=',False,'IsForPML:=',False])
    pf=[]
    for i,(x,y) in enumerate([(-bx/2,ly/2),(bx/2,ly/2),(bx/2,-ly/2),(-bx/2,-ly/2)]):
        n='PortSheet'+str(i+1)
        x += .25 if x<0 else -.25
        sheet(n,[(x,y-1.3,0),(x,y+1.3,0),(x,y+1.3,h),(x,y-1.3,h)])
        face=int(e.GetFaceIDs(n)[0]); pf.append(face)
        b.AssignLumpedPort(['NAME:'+str(i+1),'Faces:=',[face],'RenormalizeAllTerminals:=',True,'DoDeembed:=',False,['NAME:Modes',['NAME:Mode1','ModeNum:=',1,'UseIntLine:=',True,['NAME:IntLine','Start:=',[mm(x),mm(y),'0mm'],'End:=',[mm(x),mm(y),mm(h)]],'CharImp:=','Zpi','AlignmentGroup:=',0,'RenormImp:=','50ohm']],'ShowReporterFilter:=',False,'ReporterFilter:=',[True],'Impedance:=','50ohm'])
    mesh=d.GetModule('MeshSetup')
    mesh.AssignLengthOp(['NAME:Ports','RefineInside:=',False,'Faces:=',pf,'RestrictElem:=',False,'RestrictLength:=',True,'MaxLength:=','0.5mm'])
    mesh.AssignLengthOp(['NAME:Traces','RefineInside:=',False,'Objects:=',[rf],'RestrictElem:=',False,'RestrictLength:=',True,'MaxLength:=','1.5mm'])
    an=d.GetModule('AnalysisSetup')
    an.InsertSetup('HfssDriven',['NAME:Setup1','Frequency:=','1.45GHz','MaxDeltaS:=',.005,'MaximumPasses:=',15,'MinimumPasses:=',3,'MinimumConvergedPasses:=',2,'PercentRefinement:=',25,'IsEnabled:=',True])
    an.InsertFrequencySweep('Setup1',['NAME:Sweep','IsEnabled:=',True,'RangeType:=','LinearCount','RangeStart:=','1.15GHz','RangeEnd:=','1.75GHz','RangeCount:=',601,'Type:=','Interpolating','SaveFields:=',False,'SaveRadFields:=',False,'InterpTolerance:=',.05,'InterpMaxSolns:=',100,'InterpMinSolns:=',5,'InterpMinSubranges:=',1,'InterpUseS:=',True])
    r=d.GetModule('ReportSetup')
    quantities=['dB(S(1,1))','dB(S(2,1))','dB(S(3,1))','dB(S(4,1))','ang_deg(S(2,1))','ang_deg(S(3,1))']
    r.CreateReport('Sparameters','Modal Solution Data','Data Table','Setup1 : Sweep',['Domain:=','Sweep'],['Freq:=',['All']],['X Component:=','Freq','Y Component:=',quantities],[])
    e.FitAll()
    p.SaveAs(os.path.join(ROOT,'Branchline1450_final.aedt'),True)
    status('BUILT: initial geometry; not yet qualified')
    d.ValidateDesign(os.path.join(ROOT,'branchline1450_final_validation.txt'))
    status('SOLVING')
    d.Analyze('Setup1')
    p.Save()
    r.ExportToFile('Sparameters',os.path.join(ROOT,'Branchline1450_final.csv'))
    d.ExportConvergence('Setup1', '', os.path.join(ROOT, 'Branchline1450_final.conv'))
    d.GetModule('Solutions').ExportNetworkData('', ['Setup1:Sweep'], 3, os.path.join(ROOT, 'Branchline1450_final.s4p'), ['All'], True, 50, 'S', -1, 1, 15)
    r.CreateReport('NominalCheck', 'Modal Solution Data', 'Data Table', 'Setup1 : LastAdaptive', ['Domain:=', 'Sweep'], ['Freq:=', ['All']], ['X Component:=', 'Freq', 'Y Component:=', quantities], [])
    r.ExportToFile('NominalCheck', os.path.join(ROOT, 'Branchline1450_final_adaptive.csv'))
    p.Save()
    status('AUDIT_EXPORTS_COMPLETE')
    oDesktop.CloseProject(p.GetName())

try:
    run()
except:
    status(traceback.format_exc())
    raise

