"""First Light | BB-0477/2730. Original fictional studio prop. Blender 4.5.17 LTS.
Nonfunctional visual forms in abstract scene units. No live simulation, controller or electronics.
Run with blender -b --factory-startup --python-exit-code 1 -P build.py -- new_directory
"""
import bpy, sys, math, random, os, json
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix
from math import sin,cos,sqrt,pi,radians,exp
from mathutils.geometry import tessellate_polygon
from itertools import chain
rng=random.Random(477)
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
if (out/'01_project/SH010.blend').exists():raise Exception('Please choose a new output directory')
(out/'01_project').mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
C=bpy.context; D=bpy.data
s=C.scene;s.name='SH010 | First Light'
s.unit_settings.system='NONE'
s.render.engine='CYCLES';s.cycles.samples=22;s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=2
s.cycles.transmission_bounces=2;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.035;s.cycles.adaptive_min_samples=6
s.cycles.sample_clamp_indirect=3
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.frame_start=1;s.frame_end=240;s.render.fps=24;s.render.fps_base=1
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='16';s.render.image_settings.compression=26
s.render.filepath='//../04_render/SH010/'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.1
s.render.film_transparent=False;s.render.use_persistent_data=True
s.render.use_motion_blur=True;s.render.motion_blur_shutter=.446
s['Title']='天亮之前  |  First Light';s['Brief']='First Light | Dawn Rise | stylized exhibition animation. The illuminated body rises from the lake.'
def group(name):
    g=D.collections.new(name);s.collection.children.link(g);return g
ctrl=group('00 | Controls');hull=group('01 | Porcelain shell');arms=group('02 | Silver shoulders')
vanes=group('03 | Stilled silhouettes');front=group('04 | Optical cradle');eye=group('05 | Iris and horizon')
stage=group('06 | Midnight plinth');lights=group('07 | Light atelier');camcol=group('08 | One camera')
def empty(name,loc,col,parent=None,kind='PLAIN_AXES',size=.15):
    ob=D.objects.new(name,None);col.objects.link(ob);ob.empty_display_type=kind;ob.empty_display_size=size;ob.parent=parent;ob.location=loc;return ob
def key(ob,path,f,val):
    setattr(ob,path,val);ob.keyframe_insert(data_path=path,frame=f)
def addnode(t,typ,x,y,name=''):
    a=t.nodes.new('ShaderNode'+typ);a.location=x,y
    if name:a.name=a.label=name
    return a
def link(t,u,ou,v,iv):t.links.new(u.outputs[ou],v.inputs[iv])
def rgb(c):return tuple(c)+(1,)
def tint(k,c):return tuple(x*k for x in c)
def mat(name,c,metal=0,rough=.35,coat=.14,bump=0):
    m=D.materials.new(name);m.use_nodes=True;t=m.node_tree;bs=t.nodes.get('Principled BSDF');m.diffuse_color=rgb(c)
    for n,v in [('Base Color',rgb(c)),('Metallic',metal),('Roughness',rough),('Coat Weight',coat),('Coat Roughness',.16),('IOR',1.48)]:bs.inputs[n].default_value=v
    if bump:
        tex=addnode(t,'TexCoord',-890,220);noise=addnode(t,'TexNoise',-650,220,'Micro grain')
        noise.inputs['Scale'].default_value=135;noise.inputs['Detail'].default_value=2;link(t,tex,'Object',noise,'Vector')
        bn=addnode(t,'Bump',-320,260);bn.inputs['Strength'].default_value=bump;bn.inputs['Distance'].default_value=.0023
        link(t,noise,'Fac',bn,'Height');link(t,bn,0,bs,'Normal')
        mul=addnode(t,'MapRange',-320,-50,'Satin finish')
        mul.inputs[3].default_value=rough-.043;mul.inputs[4].default_value=rough+.043
        link(t,noise,'Fac',mul,0);link(t,mul,0,bs,'Roughness')
    return m
def glow(name,c,power=1):
    m=D.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear()
    b=addnode(t,'Emission',220,0);b.inputs[0].default_value=rgb(c);b.inputs[1].default_value=power
    link(t,b,0,addnode(t,'OutputMaterial',480,0),0);m.diffuse_color=rgb(c);return m,b
def ramp(t,loc,colors,mode='EASE'):
    a=addnode(t,'ValToRGB',*loc);cr=a.color_ramp;cr.interpolation=mode
    cr.elements.remove(cr.elements[1])
    for i,(v,c) in enumerate(colors):
        e=cr.elements.new(v) if i else cr.elements[0];e.position=v;e.color=rgb(c)
    return a
por=mat('01 | Pearl mist ceramic',(.19,.263,.331),.58,.314,.21,.213)
white=mat('02 | Satin chalk',(.76,.81,.83),.22,.32,.1,.09)
smoke=mat('03 | Graphite titanium',(.057,.083,.115),.8,.285,.18,.105)
navy=mat('04 | Ink blue mineral',(.015,.027,.039),.42,.31,.14,.085)
steel=mat('05 | Blue steel',(.25,.317,.398),.92,.243,.16,.085)
rim=mat('06 | Palladium mirror',(.72,.81,.91),.96,.16,.12)
gold=mat('07 | Sunrise anodizing',(.83,.365,.084),.88,.235,.21,.045)
lightgold=mat('08 | Amber aperture scale',(.96,.61,.26),.81,.255,.1)
black=mat('09 | Elastomer',(.005,.007,.012),.035,.51,.035)
cut=mat('10 | Recess',(.002,.003,.006),.16,.44,.03)
carbon=mat('11 | Satin carbon',(.026,.041,.059),.49,.32,.12,.14)
glass=mat('12 | Midnight glass',(.0045,.012,.024),.44,.119,.62)
ice=mat('13 | Spectral coating',(.014,.078,.145),.65,.146,.56)
azure=mat('14 | Edge bloom',(.056,.104,.235),.725,.18,.4)
flame,_=glow('15 | Pilot amber',(1,.285,.047),2.9)
frost,_=glow('16 | Pearl light',(.61,.88,1),1.65)
def mesh(name,v,faces,ma,col,parent=None,loc=(0,0,0),smooth=True):
    m=D.meshes.new(name);m.from_pydata(v,[],faces);m.update();o=D.objects.new('SM_'+name,m);col.objects.link(o)
    if ma:m.materials.append(ma)
    o.parent=parent;o.location=loc
    if smooth:m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    return o
def bevel(o,b,seg=3,angle=.43):
    if b:
        m=o.modifiers.new('Polished edge','BEVEL');m.width=b;m.segments=seg;m.limit_method='ANGLE';m.angle_limit=angle;m.harden_normals=True
        w=o.modifiers.new('Face normals','WEIGHTED_NORMAL');w.keep_sharp=True
    return o
def box(name,loc,size,ma,col,parent=None,b=.035,rot=None):
    x,y,z=(a*.5 for a in size);v=[(i*x,j*y,k*z) for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    ob=mesh(name,v,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],ma,col,parent,loc)
    bevel(ob,min(b,x*.98,y*.98,z*.98),5 if b>.05 else 3)
    if rot:ob.rotation_euler=rot
    return ob
def lathe(name,loc,profile,ma,col,parent=None,axis='Z',n=72,closed=False,b=0):
    v=[];f=[]
    for z,r in profile:
        for i in range(n):
            a=2*pi*i/n;v.append((r*cos(a),r*sin(a),z))
    for j in range(len(profile) if closed else len(profile)-1):
        for i in range(n):
            k=j*n;l=((j+1)%len(profile))*n;ii=(i+1)%n
            f.append((k+i,k+ii,l+ii,l+i))
    if not closed:f.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
    ob=mesh(name,v,f,ma,col,parent,loc)
    if not closed:
        for poly in ob.data.polygons[-2:]:poly.use_smooth=False
    if axis=='Y':ob.rotation_euler.x=pi/2
    if axis=='X':ob.rotation_euler.y=pi/2
    return bevel(ob,b)
def disc(name,loc,r,h,ma,col,parent=None,axis='Z',b=.007,n=72):
    return lathe(name,loc,[(-h/2,r),(h/2,r)],ma,col,parent,axis,n,b=min(b,.45*h))
def ann(name,loc,r,t,h,ma,col,parent=None,axis='Z',b=.002,n=96):
    return lathe(name,loc,[(-h/2,r),(h/2,r),(h/2,r-t),(-h/2,r-t)],ma,col,parent,axis,n,True,min(b,t*.38,h*.38))
def line(name,points,r,ma,col,parent=None,loop=False):
    g=D.curves.new(name,'CURVE');g.dimensions='3D';g.bevel_depth=r;g.bevel_resolution=3;g.resolution_u=1;g.use_fill_caps=True
    sp=g.splines.new('POLY');sp.points.add(len(points)-1);sp.points.foreach_set('co',list(chain.from_iterable(tuple(pt)+(1,) for pt in points)));sp.use_cyclic_u=loop
    ob=D.objects.new('SM_'+name,g);col.objects.link(ob);ob.parent=parent;g.materials.append(ma);return ob
def spow(v,p):return math.copysign(abs(v)**p,v)
def sections(name,rings,ma,col,parent=None,sub=1):
    N=len(rings[0]);v=list(chain.from_iterable(rings))
    f=[(k+i,k+(i+1)%N,k+N+(i+1)%N,k+N+i) for k in range(0,len(v)-N,N) for i in range(N)]
    f.extend([tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))])
    o=mesh(name,v,f,ma,col,parent)
    if sub:
        m=o.modifiers.new('Silhouette','SUBSURF');m.levels=sub;m.render_levels=sub
    return o
def loft(name,profile,ma,col,parent=None,pow=.55,n=48):
    return sections(name,[[(rx*spow(cos(2*pi*i/n),pow),cy+ry*spow(sin(2*pi*i/n),pow),z) for i in range(n)] for z,rx,ry,cy in profile],ma,col,parent)
def beam(name,a,b,wx,depth,ma,col,parent=None,be=.02):
    a=Vector(a);b=Vector(b);v=b-a;ob=box(name,(a+b)/2,(wx,depth,v.length),ma,col,parent,be)
    ob.rotation_euler=v.to_track_quat('Z','Y').to_euler();return ob
root=empty('Lift | Dawn Rise',(0,0,0),ctrl)
base=[(.32,.38,.88,.22),(.334,.44,.95,.21),(.38,.525,1.045,.20),(.71,.705,1.22,.155),(.85,.755,1.35,.04),(.91,.78,1.49,-.02),(.935,.78,1.50,-.03)]
loft('Keel',base,navy,hull,root)
loft('Shadow band',[(.915,.777,1.496,-.03),(.92,.792,1.504,-.027),(1.07,.797,1.518,-.025),(1.091,.795,1.51,-.025)],smoke,hull,root)
loft('Waterline',[(1.071,.798,1.516,-.025),(1.078,.809,1.525,-.025),(1.091,.808,1.526,-.025),(1.095,.803,1.52,-.025)],gold,hull,root)
loft('Shell | hand loft',[(1.095,.797,1.514,-.025),(1.101,.819,1.536,-.025),(1.168,.83,1.545,-.026),(1.315,.8,1.5,-.02),(1.414,.73,1.402,.003),(1.505,.592,1.218,.024),(1.53,.477,1.055,.03),(1.544,.34,.887,.033),(1.545,.055,.122,.033)],por,hull,root)
# dorsal slip and an unlettered sunrise motif
loft('Dorsal inlay gasket',[(1.461,.394,.96,.374),(1.52,.382,.945,.374),(1.548,.349,.889,.373),(1.55,.3,.827,.37)],smoke,hull,root,.64)
loft('Dorsal inlay',[(1.528,.365,.911,.373),(1.558,.341,.886,.373),(1.578,.298,.837,.373),(1.581,.18,.49,.373)],por,hull,root,.64)
for j in range(5):
    box('Porcelain etching',(0,.66+.072*j,1.573-j*.002),(.48-.03*j,.022,.012),gold,hull,root,.005)

line('Arc of first light',[(.099*cos(pi*i/44),-.12+.099*sin(pi*i/44),1.577) for i in range(45)],.009,lightgold,hull,root)
for j in range(3):
    box('Reflected dawn',(0,-.13-j*.032,1.577-j*.0006),(.306-.067*j,.01,.012),gold,hull,root,.004)
shoeRig=empty('Keel | tucked',(0,0,.32),hull,root)
for side in (-1,1):
    x=side
    box('Inset | waist',(.787*x,.12,1.01),(.025,1.114,.10),black,hull,root,.012)
    for j in range(13):box('Waist flute',(.804*x,-.33+.078*j,1.008),(.016,.019,.083),steel,hull,root,.007,(.27,0,0))
    for j in range(2):
        box('Cheek seam',(.73*x,.36+.28*j,.855),(.016,.168,.023),black,hull,root,.006)
    # low ground contact under central body
    box('Shoe',(.34*x,.63,-.142),(.186,.71,.335),smoke,hull,shoeRig,.086)
    box('Shoe sole',(.34*x,.63,-.291),(.2,.724,.056),black,hull,shoeRig,.024)
box('Tail bezel',(0,1.478,1.01),(.912,.088,.134),black,hull,root,.043)
for j in range(18):box('Tail brightwork',((j-8.5)*.046,1.527,1.012),(.018,.024,.088),steel,hull,root,.008,(0,-.24,0))
box('Tail dash',(0,1.503,1.243),(.277,.034,.036),gold,hull,root,.014)
box('Tail ember',(0,1.526,1.243),(.192,.012,.011),flame,hull,root,.004)

# Sculptural spans. All blades are frozen, with decorative painted tips.
hubs=[];shoulderKeys=[];spinKeys=[];folds=[]
for j,(sx,sy) in enumerate([(1,-1),(1,1),(-1,1),(-1,-1)]):
    name='ABCD'[j]
    z=1.025 if sy<0 else 1.155
    X=sx*(2.18 if sy<0 else 2.04);Y=sy*(1.58 if sy<0 else 1.64);hubs.append((X,Y,z))
    c=empty('Shoulder '+name,(.558*sx,.83*sy,z),arms,root)
    dx,dy=X-.558*sx,Y-.83*sy;L=math.hypot(dx,dy);c.rotation_euler.z=math.atan2(dy,dx)
    shoulderKeys.append((c,c.rotation_euler.z,sx*sy))
    def span(title,ma,sections0):
        return sections(title, [[(x*L,w*spow(cos(k*pi/12),.56),off+h*spow(sin(k*pi/12),.56)) for k in range(24)] for x,w,off,h in sections0],ma,arms,c)
    span('Spar '+name,por,[(0,.283,0,.177),(.04,.298,0,.184),(.16,.275,0,.176),(.48,.191,.008,.14),(.75,.164,.046,.109),(.89,.173,.078,.095),(.99,.172,.11,.082)])
    span('Spar sole '+name,navy,[(0,.263,-.119,.094),(.11,.247,-.125,.088),(.35,.185,-.126,.066),(.74,.148,-.062,.045),(.94,.127,.019,.041)])
    for x,w,h,off,m,wd in [(.145,.291,.187,0,smoke,.04),(.194,.268,.176,0,gold,.011),(.815,.178,.108,.063,steel,.024)]:
        span('Band '+name,m,[(a,w*q,off,h*q) for a,q in ((x,1),(x+.001,1.02),(x+wd-.001,1.02),(x+wd,1))])
    for sign in (-1,1):
        line('Arm glint',[(u*L,sign*yy,zz) for u,yy,zz in ((.195,.265,.002),(.4,.215,.009),(.54,.189,.018),(.72,.173,.04),(.82,.169,.062))],.008,steel,arms,c)
    box('Inlet ornament',(.49*L,0,.153),(.457,.109,.02),smoke,arms,c,.009,(0,.017,0))
    for n in range(6):box('Cutline',(.49*L-.13+.05*n,0,.164),(.012,.081,.007),rim,arms,c,.003,(0,0,.29))
    # static contact feet sculpted as tapered dropped fins
    h=empty('Hub '+name,(L,0,0),vanes,c)
    mark=math.atan2(dy,dx)
    if sy<0:
        fin=empty('Fin fold '+name,(0,0,0),vanes,h);folds.append(fin)
        sections('Front fin', [[(cx+r1*spow(cos(k*pi/10),.54),r2*spow(sin(k*pi/10),.54),zz-z) for k in range(20)] for zz,cx,r1,r2 in ((.033,.174,.09,.081),(.07,.172,.089,.08),(.23,.128,.07,.067),(.82,.046,.108,.089),(.984,.005,.155,.124),(.995,0,.155,.124))],navy,vanes,fin)
        box('Toe',(.17,0,.03-z),(.221,.196,.058),black,vanes,fin,.025)
        beam('Toe glint',(.249,0,.122-z),(.145,0,.85-z),.014,.023,steel,vanes,fin,.006)
    lathe('Cup '+name,(0,0,0),[(-.148,.093),(-.133,.161),(-.091,.201),(-.03,.225),(.04,.239),(.154,.235),(.189,.214)],por,vanes,h,b=.008)
    disc('Buffer',(0,0,.184),.227,.039,black,vanes,h)
    disc('Fluted sleeve',(0,0,.245),.211,.104,smoke,vanes,h)
    ann('Heel bright',(0,0,.204),.224,.031,.019,rim,vanes,h)
    for k in range(24):
        a=k*pi/12
        box('Knurl '+name,(.211*cos(a),.211*sin(a),.249),(.011,.023,.068),steel,vanes,h,.004,(.17,0,a))
    ann('Dawn cut '+name,(0,0,.291),.224,.042,.018,gold,vanes,h)
    lathe('Crown '+name,(0,0,0),[(.299,.221),(.325,.22),(.34,.209),(.354,.182),(.355,.127),(.368,.114)],steel,vanes,h,b=.004)
    ann('Top lip',(0,0,.339),.212,.031,.012,rim,vanes,h)
    ann('Top hairline',(0,0,.356),.167,.022,.007,black,vanes,h)
    spin=empty('Turn '+name,(0,0,.404),vanes,h,'CIRCLE',.21)
    spinKeys.append((spin,j))
    disc('Fixed pin',(0,0,.389),.096,.088,black,vanes,h)
    disc('Eyelid',(0,0,.443),.117,.045,smoke,vanes,h)
    ann('Copper pin',(0,0,.467),.076,.009,.008,gold,vanes,h)
    disc('Pin inset',(0,0,.467),.05,.009,navy,vanes,h,b=.003)
    box('Flat mark',(0,0,.475),(.043,.008,.004),steel,vanes,h,.002)
    if sy>0:
        disc('Rest',(0,0,-.15),.132,.036,smoke,vanes,h)
        disc('Rest line',(0,0,-.175),.091,.024,flame,vanes,h)
    for u in (0,pi):
        leaf=empty('Blade '+name,(0,0,0),vanes,spin)
        leaf.rotation_euler.z=u-mark+radians([24,-41,-24,42][j])
        profile=[(.022,0,.062,0),(.044,0,.066,0),(.16,-.013,.067,.005),(.29,-.033,.10,.013),(.56,-.029,.144,.043),(.73,-.01,.145,.053),(.92,.033,.119,.047),(1.08,.074,.103,.027),(1.154,.104,.089,.021),(1.17,.109,.086,.018),(1.217,.127,.075,.012),(1.232,.135,.071,.009),(1.288,.162,.043,.006),(1.301,.169,.028,.002),(1.307,.174,.006,0)]
        leafmesh=sections('Graphite feather '+name, [[(xx,yy+ww*cos(k*pi/9),zz+sin(k*pi/9)*(.028 if xx<.15 else .014)+cos(k*pi/9)*ww*.14) for k in range(18)] for xx,yy,ww,zz in profile],carbon,vanes,leaf)
        leafmesh.data.materials.append(gold);leafmesh.data.materials.append(por)
        for fa in leafmesh.data.polygons:
            band=fa.index//18
            if band in [8,9]:fa.material_index=1
            if band in [11,12,13]:fa.material_index=2

# A decorative camera cradle. The single pose bone moves only the glass housing.
rigdata=D.armatures.new('First Light | Decorative tilt')
rig=D.objects.new('Rig | Optical cradle',rigdata);ctrl.objects.link(rig);rig.parent=root;rig.location=(0,-1.331,.685);rig.scale=(.492,.492,.492)
C.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
bn=rigdata.edit_bones.new('Gimbal');bn.head=(0,0,0);bn.tail=(0,.48,0);bn.roll=0
bpy.ops.object.mode_set(mode='POSE')
bone=rig.pose.bones['Gimbal'];bone.rotation_mode='XYZ'
bpy.ops.object.mode_set(mode='OBJECT');rig.select_set(False);rig.show_in_front=False
g=empty('Gimbal',(0,-.48,0),ctrl,rig,'CIRCLE',.43);g.parent_type='BONE';g.parent_bone='Gimbal'
C.view_layer.update()
print('OPTICS pivot',g.matrix_world.translation[:])
hinge=empty('Visor | pivot',(0,-1.331,.685),front,root);hinge.scale=(.492,)*3
h0=empty('Hood | trim mount',(0,1.428,-.596),front,hinge)
for i in (-1,1):
    box('Outer cradle',(.52*i,-1.345,.74),(.142,.4,.548),smoke,front,h0,.07,(.185,0,0))
    box('Inner cradle',(.486*i,-1.44,.785),(.093,.22,.378),steel,front,h0,.045,(.29,0,0))
    for j,(x,r,h,m) in enumerate(((.535,.205,.134,navy),(.61,.162,.032,rim),(.63,.145,.025,smoke),(.649,.111,.018,gold),(.665,.096,.022,navy))):
        disc('Yoke', (x*i,-1.44,.604),r,h,m,front,h0,'X')
    ann('Yoke outline',(.68*i,-1.44,.604),.071,.006,.008,steel,front,h0,'X')
box('Optical bridge',(0,-1.35,.985),(1.102,.338,.134),black,front,h0,.062)
box('Camera | graphite pillow',(0,0,0),(.888,.724,.805),navy,front,g,.171)
box('Camera | cheek line',(0,-.128,0),(.891,.151,.808),steel,front,g,.074)
box('Camera | front shoulder',(0,-.198,0),(.884,.324,.799),smoke,front,g,.149)

# Recessed graphite strip and a shallow optical window replace the oversize exposed glass.
for rad,depth,yy,ma in ((.298,.062,-.36,black),(.263,.021,-.397,steel),(.244,.025,-.41,glass),(.166,.018,-.426,ice),(.13,.016,-.439,glass)):
    disc('Recess | smoked optic',(0,yy,0),rad,depth,ma,eye,g,'Y',.004)
ann('Lens | fine line',(0,-.428,0),.211,.009,.007,gold,eye,g,'Y')
ann('Lens | edge',(0,-.451,0),.121,.009,.005,azure,eye,g,'Y')
box('Visor | brow',(0,-1.326,.912),(.858,.423,.172),navy,front,root,.079)
box('Visor | side lip',(0,-1.541,.941),(.81,.046,.085),smoke,front,root,.02)
for j in (-1,1):
    beam('Socket edge',(.407*j,-1.386,.676),(.505*j,-1.264,.981),.123,.257,navy,front,root,.046)
    beam('Edge inlay',(.408*j,-1.516,.714),(.481*j,-1.42,.934),.018,.014,steel,front,root,.006)
for j in (-1,1):
    for m in range(4):
        box('Vent | return',(.46*j,-1.492,.974+m*.021),(.092,.057,.011),navy,hull,root,.005,(0,0,.24*j))
box('Forward blade',(0,-1.541,1.189),(1.112,.104,.158),smoke,hull,root,.051)
box('Obsidian strip',(0,-1.598,1.183),(1.028,.029,.091),glass,hull,root,.014)
box('Piping',(0,-1.574,1.236),(1.05,.054,.012),gold,hull,root,.004)
for i in (-1,1):
    ann('Visor fastening',(.446*i,-1.616,1.181),.029,.007,.004,steel,hull,root,'Y',n=28)
    box('Fastening inset',(.446*i,-1.617,1.181),(.026,.003,.005),steel,hull,root,.001,(0,i*.72,0))
for i in range(11):
    box('Sunburst',(0.023*(i-5),-1.532,1.32),(.009,.038,.052-.007*abs(5-i)),gold,hull,root,.004)
def illuminate(strip,power,phases):
    em=strip.node_tree.nodes.get('Emission')
    for f,v in phases:
        em.inputs[1].default_value=power*v
        em.inputs[1].keyframe_insert(data_path='default_value',frame=f)
illum=[]
def illuminate_at(name,on,c=(1,.377,.093),level=5):
    m,em=glow(name,c,.001);illuminate(m,level,[(1,.003),(on,.012),(on+3,1.64),(on+10,.68),(119,.68),(159,.93),(221,.31),(240,.45)]);illum.append(m.node_tree);return m
signal=illuminate_at('Awake | power',7,level=3.2)
irislight=illuminate_at('Awake | cabin',13,(.21,.715,1),1.68)
for i in range(9):
    yy=-1.622;cx=.042*(i-4)
    box('Spark inlay',(cx,yy,1.183),(.027,.009,.026 if i==4 else .014),signal,hull,root,.003)
bars=[]
for side in (-1,1):
    bar=box('Sunline | front',(.194*side,-1.617,1.183),(.769,.009,.017),signal,hull,root,.003)
    bar.location.x=.194*side
    for f,fac in [(1,.006),(8,.009),(21,1),(240,1)]:
        key(bar,'scale',f,(fac*.5,1,1));key(bar,'location',f,(.194*fac*side,-1.617,1.183))
    bars.append(bar)
    # brass studs and trim on the shoulder pivot
    for idx,yy in enumerate([-.83,.83]):
        xx=side*.726
        disc('Axle | cheek trim',(xx,yy,1.179+.137*idx),.186,.089,smoke,hull,root,b=.012)
        ann('Axle | bright edge',(xx,yy,1.225+.137*idx),.159,.023,.021,gold,hull,root)
        disc('Axle | finish',(xx,yy,1.232+.137*idx),.121,.047,navy,hull,root,b=.006)
        for a in range(8):
            al=a*pi/4
            disc('Axle | jewel',(xx+.084*cos(al),yy+.084*sin(al),1.258+.137*idx),.012,.005,lightgold,hull,root,n=16)
    for row in range(2):
        pts=[]
        for i in range(46):
            y=-1.19+i*.045
            z=1.336+.034*row
            x=.781*max(.001,1-abs((y+.005)/1.462)**3.636)**.275
            pts.append(((x-row*.022+.001)*side,y,z))
        line('Etch | streamline',pts,.0034,gold if row==0 else steel,hull,root)
    for k in range(4):
        box('Tail slat',(.346*side,.50+.12*k,1.552),(.065,.039,.013),navy,hull,root,.004,(0,0,.21*side))
for j,((c,baseangle,sign),(X,Y,Z)) in enumerate(zip(shoulderKeys,hubs)):
    L=math.hypot(X-c.location.x,Y-c.location.y)
    path=illuminate_at('Running beam '+str(j),29+(j%2)*10,level=2.15)
    for side in (-1,1):
        line('Shoulder | edge light',[(u*L,side*yy,zz+.024) for u,yy,zz in ((.195,.265,.002),(.4,.215,.009),(.54,.191,.018),(.72,.172,.04),(.82,.169,.062))],.0057,path,arms,c)
    h=D.objects['Hub '+'ABCD'[j]]
    ann('Hub | status',(0,0,.174),.238,.021,.014,irislight if j%2 else path,vanes,h)
    ann('Hub | gasket',(0,0,.141),.237,.01,.011,smoke,vanes,h)
    for i in range(2):
        side=(-1)**i
        box('Shoulder | fine lines',(L*.474,.043*side,.167),(.263,.006,.004),lightgold,arms,c,.001)
    for v in range(4):
        box('Arm apertures',(L*(.59+.034*v),0,.151+.003*v),(.022,.079,.022),smoke,arms,c,.004,(0,0,.38))
for j in range(4):
    lmat=illuminate_at('Charge marker '+str(j),16+3*j,level=1.8)
    box('Charge bar',((j-1.5)*.072,.36,1.583),(.048,.022,.007),lmat,hull,root,.003)

# Underside highlights, decorative cut-outs, carved rails.
for i in (-1,1):
    line('Keel chamfer',[(i*xx,y,z) for xx,y,z in [(.48,-.85,.609),(.59,-.65,.565),(.622,-.28,.55),(.634,.26,.558),(.612,.72,.571),(.554,.99,.604),(.40,1.23,.651)]],.016,steel,hull,root)
    for k in range(6):
        box('Return | heel',(.555*i,.722+k*.083,.676+k*.01),(.077,.036,.119),smoke,hull,root,.011,(.25,0,-.46*i))
    for k in range(3):
        line('Hull | returns',[(i*xx,y,z+k*.042) for xx,y,z in [(.412,1.195,.686),(.32,1.279,.686),(.19,1.311,.686),(.031,1.316,.686)]],.01,steel if k<2 else gold,hull,root)
    box('Windshield | eyebrow',(.304*i,1.419,.875),(.166,.062,.024),irislight,hull,root,.01)
for k in range(6):
    box('Underside | detail',(0,.28+k*.123,.318),(.421-.016*k,.044,.031),steel,hull,root,.011)
for i,fin in enumerate(folds):
    for k in range(3):
        box('Shoe | stripe '+str(i),(.208-.006*k,0,-.583-.039*k),(.038,.124,.013),gold,vanes,fin,.003)
    for f,w in [(1,0),(149,0),(177,1.22),(189,1.464),(240,1.464)]:
        key(fin,'rotation_euler',f,(0,w,0))
for f,v in [(1,0),(147,0),(179,.274),(185,.269),(240,.269)]:key(shoeRig,'location',f,(0,0,.32+v))


def ease(series,f):
    if f<=series[0][0]:return series[0][1]
    if f>=series[-1][0]:return series[-1][1]
    for i,((a,u),(b,v)) in enumerate(zip(series,series[1:])):
        if f<=b:
            def slope(i):
                if i<=0 or i>=len(series)-1:return 0.
                p,q=series[i-1];x,y=series[i];r,z=series[i+1]
                s0=(y-q)/(x-p);s1=(z-y)/(r-x)
                return 0 if s0*s1<=0 else 2*s0*s1/(s0+s1)
            t=(f-a)/(b-a)
            return u+(v-u)*t*t*(3-2*t)+(b-a)*t*(1-t)*((1-t)*slope(i)-t*slope(i+1))
def look(ob,target):
    ob.rotation_euler=(Vector(target)-Vector(ob.location)).to_track_quat('-Z','Y').to_euler()
def area(name,pos,target,power,color,w,h,parent=None,spread=150):
    data=D.lights.new(name,'AREA');data.shape='RECTANGLE';data.energy=power;data.color=color;data.size=w;data.size_y=h;data.spread=radians(spread)
    ob=D.objects.new(name,data);lights.objects.link(ob);ob.parent=parent;ob.location=pos;look(ob,target);return ob
cool=(.53,.766,1.0);sunlight=(1,.502,.204)

from mathutils import noise
def keysock(socket,seq):
    for f,v in seq:socket.default_value=v;socket.keyframe_insert(data_path='default_value',frame=f)
def op(t,k,x,y,v0=0,v1=0,n=''):
    w=addnode(t,'Math',x,y,n);w.operation=k;w.inputs[0].default_value=v0;w.inputs[1].default_value=v1;return w
def scaler(t,base,which,pos,k,b):
    add=op(t,'MULTIPLY_ADD',pos[0],pos[1],0,k);add.inputs[2].default_value=b;link(t,base,which,add,0);return add
def ring_wall(title,r,h0,h1,material,n=1320):
    vs=[];faces=[]
    for i in range(n):
        a=2*pi*i/n
        for z in (h0,h1):vs.append((r*sin(a),r*cos(a),z))
    for k in range(n):
        i=k*2;j=(i+2)%(2*n);faces.append((i,j,j+1,i+1))
    o=mesh(title,vs,faces,material,stage);o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=True
    return o
# Weather painting is a collection of editable sky nodes and actual, separate ridge meshes.
s.world=D.worlds.new('Blue hour');s.world.use_nodes=True
wr=s.world.node_tree.nodes.get('Background');wr.inputs[0].default_value=(.16,.302,.484,1);wr.inputs[1].default_value=.24
sky,em=glow('Sky | gold seam',(1,1,1));t=sky.node_tree;em.location=(1070,240);t.nodes.get('Material Output').location=(1270,240)
geo=addnode(t,'NewGeometry',-1580,350);sep=addnode(t,'SeparateXYZ',-1320,410);link(t,geo,'Position',sep,0)
alt=scaler(t,sep,'Z',(-1090,523),.018,.208)
night=ramp(t,(-686,587),[(0,(.008,.02,.039)),(.24,(.163,.256,.397)),(.37,(.053,.112,.209)),(.63,(.013,.028,.087)),(1,(.002,.01,.024))]);link(t,alt,0,night,0)
morn=ramp(t,(-686,284),[(0,(.05,.111,.22)),(.215,(.41,.224,.18)),(.268,(1.65,.494,.191)),(.344,(1.34,.437,.228)),(.437,(.448,.209,.213)),(.572,(.134,.177,.27)),(.786,(.036,.092,.16)),(1,(.007,.029,.079))]);link(t,alt,0,morn,0)
hue=addnode(t,'MixRGB',-288,434,'Sunrise mix');link(t,night,0,hue,1);link(t,morn,0,hue,2)
timekeys=[(1,.016),(75,.048),(125,.17),(165,.382),(202,.8),(230,1),(240,1)]
keysock(hue.inputs[0],timekeys)
cloud=addnode(t,'TexNoise',-943,-456,'Fine streaks')
stretch=addnode(t,'VectorMath',-1190,-456);stretch.operation='MULTIPLY';stretch.inputs[1].default_value=(.049,.058,.602)
link(t,geo,0,stretch,0);link(t,stretch,0,cloud,0)
cloud.inputs['Scale'].default_value=1.4;cloud.inputs['Detail'].default_value=8;cloud.inputs['Roughness'].default_value=.62
veil=ramp(t,(-633,-423),[(.18,(.246,.328,.43)),(.37,(.603,.613,.637)),(.52,(.964,.90,.868)),(.62,(1.04,1.04,1.04)),(.723,(1.43,1.15,1.014)),(1,(1,1,1))])
link(t,cloud,0,veil,0)
cumulus=addnode(t,'MixRGB',-42,357,'Cloud strata');cumulus.blend_type='MULTIPLY';cumulus.inputs[0].default_value=.79;link(t,hue,0,cumulus,1);link(t,veil,0,cumulus,2)
halo=addnode(t,'VectorMath',-979,-16,'Far sun');halo.operation='DISTANCE';link(t,geo,0,halo,0)
solar=[(1,-3.2),(100,-2.6),(145,-1.1),(173,.006),(195,1.04),(212,2.48),(229,3.90),(240,4.52)]
keysock(halo.inputs[1],[(f,(-17.65,94.38,z)) for f,z in solar])
rh=scaler(t,halo,'Value',(-722,12),1/44.,0)
haze=ramp(t,(-409,-53),[(0,(21,10,3.4)),(.043,(17,6,1.6)),(.072,(5.52,2.01,.674)),(.19,(2.31,.731,.147)),(.47,(.453,.131,.015)),(1,(0,0,0))]);link(t,rh,0,haze,0)
warm=addnode(t,'MixRGB',301,216);warm.blend_type='ADD';link(t,cumulus,0,warm,1);link(t,haze,0,warm,2);keysock(warm.inputs[0],timekeys)
link(t,warm,0,em,0)
ring_wall('Open sky',96,-24,129,sky,512)
sunmat,se=glow('Dawn | solar disc',(1,.757,.401),16)
sun=disc('Dawn | solar disc',(-15.4,82.45,0),1.73,.08,sunmat,stage,None,'Y',0,160)
sun.visible_shadow=False;sun.visible_diffuse=False
for f,z in solar:key(sun,'location',f,(-15.4,82.45,z*.885+.28))
ridges=[];atmos=[]
for layer,(rad,h,baseCol,morningCol) in enumerate([
    (73,6.9,(.089,.147,.244),(.883,.321,.11)),
    (59,5.23,(.053,.098,.174),(.517,.195,.097)),
    (48,3.84,(.032,.064,.111),(.295,.126,.083)),
    (39,3.09,(.013,.038,.076),(.119,.076,.072)),
    (29,2.02,(.004,.017,.037),(.045,.045,.061)),
    (20,1.12,(.002,.009,.022),(.023,.028,.049))]):
    m,shader=glow('Ridge | atmospheric '+str(layer),baseCol)
    t=m.node_tree;atmos.append(t)
    coords=addnode(t,'TexCoord',-922,170);xyz=addnode(t,'SeparateXYZ',-716,214);link(t,coords,'Generated',xyz,0)
    valley=ramp(t,(-484,188),[(0,(.88,.89,.91)),(.356,(1.81,1.62,1.48)),(.47,(1.22,1.14,1.03)),(1,(.61,.65,.85))])
    link(t,xyz,'Z',valley,0)
    dusk=addnode(t,'MixRGB',-146,0,'High haze');dusk.blend_type='MULTIPLY';dusk.inputs[0].default_value=.95;link(t,valley,0,dusk,2)
    keysock(dusk.inputs[1],[(f,rgb(tuple((1-v)*c+v*u for c,u in zip(baseCol,morningCol)))) for f,v in timekeys])
    link(t,dusk,0,shader,0)
    vs=[];faces=[];N=2200
    for i in range(N):
        a=2*pi*i/N;xx,yy=sin(a),cos(a)
        # A deep V of receding foothills opens in the direction of first light.
        delta=math.atan2(sin(a+.184),cos(a+.184))
        valley=.17+.89*(1-exp(-.5*(delta/(.128+layer*.015))**2))
        ridge=noise.fractal(Vector((xx*3.4+layer*23.1,yy*3.4,11.11+layer)),.92,2.17,7)
        micro=noise.fractal(Vector((xx*23.,yy*23.+7.7*layer,13.7)),.76,2.11,5)
        top=h*valley*max(.11,.83+.65*ridge+.22*micro+.167*sin(12*a+layer*.61))
        r=rad*(1+.035*sin(7*a+layer)+.006*micro)
        vs.extend(((xx*r,yy*r,-h*.44-.1),(xx*r,yy*r,top)))
    for k in range(N):
        i=2*k;j=(i+2)%(N*2);faces.append((i,j,j+1,i+1))
    o=mesh('Layer | '+str(layer),vs,faces,m,stage);o.visible_shadow=False;o.visible_diffuse=False;ridges.append(o)
# The water is a reflective surface with expanding, animated relief. All waves are graphic motifs.
lake=mat('Lake | wake',(.007,.023,.038),.69,.165,.227)
t=lake.node_tree;bs=t.nodes.get('Principled BSDF')
tc=addnode(t,'TexCoord',-1302,123)
wnoise=addnode(t,'TexNoise',-912,304);wnoise.inputs['Scale'].default_value=6.4;wnoise.inputs['Detail'].default_value=4.3;wnoise.inputs['Roughness'].default_value=.58
stretch=addnode(t,'VectorMath',-1121,288);stretch.operation='MULTIPLY';stretch.inputs[1].default_value=(.43,1.54,1)
link(t,tc,'Object',stretch,0);link(t,stretch,0,wnoise,0)
rlen=addnode(t,'VectorMath',-912,-155);rlen.operation='LENGTH';link(t,tc,'Object',rlen,0)
wpos=scaler(t,rlen,'Value',(-671,-192),12.7,0)
keysock(wpos.inputs[2],[(1,0),(91,-1.1),(135,-13),(165,-31),(203,-44),(240,-50)])
wn=op(t,'SINE',-462,-195);link(t,wpos,0,wn,0)
wav=op(t,'MULTIPLY',-267,-167);link(t,wn,0,wav,0)
keysock(wav.inputs[1],[(1,.003),(86,.005),(112,.051),(133,.136),(169,.231),(202,.09),(240,.016)])
mixw=op(t,'ADD',-75,54);link(t,wav,0,mixw,0);link(t,wnoise,0,mixw,1)
riseB=addnode(t,'Bump',141,57);riseB.inputs['Strength'].default_value=.41;riseB.inputs['Distance'].default_value=.035
link(t,mixw,0,riseB,'Height');link(t,riseB,0,bs,'Normal');bs.location=(413,254);t.nodes.get('Material Output').location=(788,247)
plane=mesh('Lake | obsidian mirror',[(-93,-93,-.135),(93,-93,-.135),(93,93,-.135),(-93,93,-.135)],[(0,1,2,3)],lake,stage)
# Broken slate. Deliberately flat landing surface, weathered perimeter.
slate=mat('Black stone | mica',(.021,.032,.04),.31,.332,.064,.11)
t=slate.node_tree;bs=t.nodes.get('Principled BSDF')
tc=addnode(t,'TexCoord',-1175,-230)
stone=addnode(t,'TexNoise',-941,-292,'Mineral trace');stone.inputs['Scale'].default_value=4.2;stone.inputs['Detail'].default_value=7;stone.inputs['Roughness'].default_value=.78
link(t,tc,'Object',stone,0)
stal=ramp(t,(-657,-480),[(0,(.002,.007,.012)),(.385,(.009,.023,.034)),(.566,(.029,.051,.068)),(.744,(.11,.145,.171)),(.93,(.233,.21,.194))]);link(t,stone,0,stal,0);link(t,stal,0,bs,0)
bump=addnode(t,'Bump',-355,-352);bump.inputs['Strength'].default_value=.37;bump.inputs['Distance'].default_value=.054;link(t,stone,0,bump,'Height');link(t,bump,0,bs,'Normal')
rings=[]
for row,(r,z) in enumerate([(3.33,-.235),(3.31,-.14),(3.306,-.034),(3.18,0),(2.902,0),(.108,0)]):
    verts=[]
    for k in range(336):
        a=2*pi*k/336
        n=noise.fractal(Vector((sin(a)*4.13,cos(a)*4.13,2)),.8,2.5,4)
        dr=r+(.18*n+.082*sin(9*a) if row<4 else 0)
        verts.append((dr*cos(a),dr*sin(a),z+(.025*n if row<3 else 0)))
    rings.append(verts)
slab=sections('Shale | landing stone',rings,slate,stage,sub=0)
for face in slab.data.polygons:face.use_smooth=False
# Concentric lines of sunrise travelling outward over the surface, no solver.
crests=[];crestmats=[]
for i in range(4):
    m,me=glow('Wake | copper '+str(i),(1,.34,.091),0);crest=ann('Wake | dawn '+str(i),(0,0,-.128),1,.003,.004,m,stage,None,'Z',0,220)
    crest.visible_shadow=False;crest.visible_diffuse=False;crest.visible_glossy=False
    k=93+i*10
    for f,rad0 in [(1,.11),(k,2.8),(k+13,3.42),(k+43,5.84),(k+82,8.64),(240,10.6)]:
        key(crest,'scale',f,(rad0,rad0,1))
    for f,z in [(1,-.18),(k,-.18),(k+10,-.129),(k+43,-.129),(k+53,-.149),(240,-.188)]:key(crest,'location',f,(0,0,z))
    keysock(me.inputs[1],[(1,0),(k,.046),(k+11,.932),(k+25,.665),(k+49,.108),(k+69,0),(240,0)])
    crests.append(crest);crestmats.append(m.node_tree)

# Bright water beads form a fleeting luminous crown at liftoff.
spray=group('09 | Lake spray')
droplet=mat('Flecks | chrome',(.45,.66,.78),.75,.122,.48)
goldfleck,_=glow('Flecks | golden hour',(1,.435,.082),3.2)
pearl,_=glow('Flecks | blue spark',(.49,.785,1),1.59)
beads=[]
for j in range(212):
    a=rng.uniform(0,2*pi)
    begin=rng.randint(123,167);after=rng.randint(14,35);r0=rng.uniform(3.375,4.35);end=rng.uniform(1.,2.84)
    heightD=rng.uniform(.1,.95)*(1 if j%7 else 1.7)
    rad=rng.uniform(.003,.021)
    cyl=lathe('Bead', (0,0,0),[(-1,.10),(-.54,.78),(0,1),(.58,.77),(1,.10)],rng.choice([goldfleck,goldfleck,pearl,droplet,droplet]),spray,n=6)
    cyl.visible_shadow=False;cyl.visible_diffuse=False
    for u in (0,.18,.45,.71,1):
        r=r0+u*end;z=4*heightD*u*(1-u)-.128
        f=begin+round(after*u)
        key(cyl,'location',f,(cos(a)*r,sin(a)*r,z))
        sc=max(.00001,rad*(sin(u*pi)**.5))
        key(cyl,'scale',f,(sc,sc,sc*1.17))
    beads.append(cyl)

keysoft=area('Window | northern silk',(-4,-3,6),(0,0,1),430,cool,4.7,3.1)
knife=area('Rim | cold knife',(3.89,2.35,3.64),(0,0,1),195,(.326,.648,1),4.95,.32)
west=area('Rim | west edge',(-3.8,3.25,1.9),(0,0,.98),166,(1,.42,.18),3.6,.355)
chin=area('Bounce | under chin',(2,-4.9,1.35),(0,-1.54,.71),24,(.573,.784,1),1.9,2.4)
hair=area('Hairline | ice',(-2.4,-3.4,.92),(0,-1.94,.68),29,(.412,.744,1),.087,2.2)
brass=area('Thread | brass',(3.9,-2.7,1.62),(0,-1.48,.655),52,(1,.473,.205),.145,3.8)
fill=area('Skylight',(0,.62,7.5),(0,0,0),175,(.692,.795,1),5.7,2.4)
for f,v in [(1,21),(50,192),(115,224),(184,477),(240,374)]:key(keysoft.data,'energy',f,v)
for f,v in [(1,12),(45,87),(135,52),(198,244),(240,192)]:key(fill.data,'energy',f,v)
# Glints on decorative cut edges appear as the same highlight passes each shoulder.
accents=[]
for j,(X,Y,Z) in enumerate(hubs):
    L=area('Rake | '+('ABCD'[j]),(X+.34*(1 if X>0 else -1),Y-.17,Z+.72),(X,Y,Z+.29),0.0,(1,.511,.152),.317,.133,None,76)
    u=X*cos(radians(29))+Y*sin(radians(29))
    accents.append((u,L))
# A warm luminous strip, moving laterally across an oblique plane.
sweep=empty('Sweep',(0,0,0),ctrl,None,'ARROWS',.68)
sweep.rotation_euler.z=radians(29)
wake=area('Sweep | champagne softbox',(0,0,3.92),(0,0,0),620,(1,.478,.138),.326,8.25,sweep,18)
wake.rotation_euler=(0,0,0)
for f,v in [(1,0),(38,52),(59,310),(76,508),(98,547),(117,461),(136,96),(183,168),(219,557),(240,418)]:key(wake.data,'energy',f,v)
rise=area('Sunrise | raking bar',(-1.2,4.35,2.90),(0,0,.89),160,(1,.482,.217),5.8,.235)
for f,v in [(1,66),(76,134),(138,196),(192,394),(240,586)]:key(rise.data,'energy',f,v)
# Animated specular-only glass card. Its viewer-side face is invisible to the camera.
cardmat,ce=glow('34 | Reflection card',(1,.482,.231),2.1)
card=box('Optical card',(-1,-3.15,1.27),(1.12,.009,.067),cardmat,lights,None,.003)
card.visible_camera=False;card.visible_shadow=False;card.visible_diffuse=False;card.visible_transmission=False
for f,v in [(1,(-.78,-3.56,1.32)),(53,(-2.8,-2.5,1.83)),(145,(-2.65,-2.5,1.99)),(206,(-1.16,-3.01,1.68)),(240,(.84,-3.14,1.25))]:key(card,'location',f,v)
# Camera revolves around the fixed origin. The focus target remains on the lens for close-ups.
orb=empty('Orbit',(0,0,0),ctrl,None,'CIRCLE',.94)
focus=empty('Aim | optical axis',(0,0,.6),camcol,None,'SPHERE',.072)
cd=D.cameras.new('SH010 | 36 mm gate');camera=D.objects.new('CAM_SH010 | Orbit',cd);camcol.objects.link(camera);camera.parent=orb;s.camera=camera
cd.sensor_width=36;cd.clip_start=.045;cd.clip_end=180;cd.dof.use_dof=True;cd.dof.focus_object=focus;cd.dof.aperture_blades=9
con=camera.constraints.new('TRACK_TO');con.name='Aim | inner glass';con.target=focus;con.track_axis='TRACK_NEGATIVE_Z';con.up_axis='UP_Y'

# Independent camera, movement, light and glint tracks. Angles and timing are hand-animated art direction.
area('Lake | graduated bounce',(0,4.1,-.65),(0,.69,.54),46,(.46,.72,1),4.14,1.27)
reflector=area('Sky | amber return',(-2.4,-4.15,1.62),(0,-.36,.885),92,(1,.465,.192),3.15,.76)
for f,power in [(1,5),(81,34),(127,28),(188,60),(217,155),(240,118)]:key(reflector.data,'energy',f,power)
rail=empty('Light rig | vertical follow',(0,0,0),ctrl)
for li in lights.objects:
    if not li.parent:li.parent=rail
sweep.parent=rail
az=[(1,0),(15,5.25),(32,29.5),(61,90),(89,132),(121,180),(148,216),(181,270),(199,310),(217,347),(230,358),(240,360)]
rad=[(1,4.34),(17,4.57),(29,4.97),(45,7.26),(61,10.54),(81,11.45),(94,11.72),(121,12.68),(146,12.98),(163,12.32),(181,11.67),(203,11.31),(223,10.91),(240,10.44)]
el=[(1,1.445),(12,1.696),(30,3.332),(49,7.26),(65,8.3),(88,8.92),(121,3.39),(142,1.47),(157,1.75),(182,4.966),(200,6.51),(222,6.773),(240,6.84)]
ax=[(1,0),(12,.074),(28,1.014),(37,1.15),(53,.176),(66,0),(121,0),(240,0)]
ay=[(1,-1.505),(14,-1.495),(29,-1.285),(43,-.78),(60,0),(121,0),(181,0),(240,0)]
height=[(1,1.218),(12,1.235),(30,1.195),(45,1.022),(62,.979),(90,1.04),(115,.993),(131,.941),(145,.975),(160,1.513),(171,2.69),(181,3.885),(200,4.998),(218,5.09),(240,5.066)]
foc=[(1,73),(16,61),(30,49),(46,41),(62,42),(90,48),(121,47.5),(139,44),(159,41),(180,43),(204,43),(219,40.8),(240,40)]
dia=[(1,1.13),(15,1.89),(27,3.1),(43,4.15),(56,5.6),(99,6.1),(121,5.7),(148,4.3),(181,4.8),(228,5.6),(240,6.2)]
sw=[(1,-2.5),(37,-4.12),(61,-3.18),(81,-1.3),(105,1.59),(121,3.14),(145,4.45),(176,3.86),(221,.94),(240,.27)]
pitch=[(1,14),(18,14),(60,8),(172,8),(197,6.5),(223,-4.51),(240,-3.975)]
lift=[(1,0),(131,0),(141,.156),(150,.605),(161,1.51),(174,2.902),(183,3.63),(198,4.272),(210,4.399),(224,4.29),(240,4.36)]
slant=[(1,0),(131,0),(148,-3.8),(167,2.34),(183,1.15),(212,-3.25),(228,-.79),(240,0)]
bank=[(1,0),(131,0),(150,1.91),(179,-3.45),(208,2.786),(225,-.97),(240,0)]
yaw=[(1,0),(132,0),(166,-5.3),(181,0),(208,7.8),(225,5.1),(240,0)]
factor=[(1,1),(45,1),(240,1)]
offsetY=[(1,0),(18,0),(31,-.017),(46,-.039),(60,-.023),(79,-.008),(109,-.027),(125,-.019),(148,0),(172,.007),(191,.015),(240,0)]
offsetX=[(1,0),(40,0),(65,.04),(94,.015),(121,0),(150,.045),(180,.02),(206,-.015),(240,0)]
def pose(f):
    a=radians(ease(az,f))
    orb.rotation_euler.z=a
    camera.location=(0,-ease(rad,f),ease(el,f))
    focus.location=(ease(ax,f),ease(ay,f),ease(height,f))
    cd.lens=ease(foc,f)*ease(factor,f);cd.shift_y=ease(offsetY,f);cd.shift_x=ease(offsetX,f);cd.dof.aperture_fstop=ease(dia,f)
    bone.rotation_euler.x=radians(ease(pitch,f))
    u=ease(sw,f)
    sweep.location=(cos(radians(29))*u,sin(radians(29))*u,0)
    z=ease(lift,f)
    root.location=(0.,0.,z);rail.location.z=z
    root.rotation_euler=(radians(ease(slant,f)),radians(ease(bank,f)),radians(ease(yaw,f)))
    key(root,'location',f,root.location);key(root,'rotation_euler',f,root.rotation_euler);key(rail,'location',f,rail.location)
    for j,(joint,ori,sgn) in enumerate(shoulderKeys):
        dt=4 if j in (1,2) else 0
        movement=ease([(1,39.7),(21+dt,39.7),(46+dt,7.62),(55+dt,0),(240,0)],f)
        joint.rotation_euler.z=ori+sgn*radians(movement)
        key(joint,'rotation_euler',f,joint.rotation_euler)
    for spin,j in spinKeys:
        # Studio sweep, exaggerated trailing highlights. These are artistic phase offsets.
        early=[-51,54,9,39][j]
        first=92+[0,3,2,1][j]
        start=ease([(1,early),(23,early),(60,0),(240,0)],f)
        a0=max(0.,f-first)
        u0=min(a0/40.,1.)
        phase=(u0**3-.5*u0**4)*40+max(0,a0-40)
        spin.rotation_euler.z=radians(start+phase*[103,-102,107,-104][j])
        key(spin,'rotation_euler',f,spin.rotation_euler)
for u,L in accents:
    for f in [1]+list(range(58,126))+[240]:
        key(L.data,'energy',f,8.15*exp(-((ease(sw,f)-u)/.335)**2) if f>1 and f<240 else 0.)
def savekeys(f):
    for ob,path in [(orb,'rotation_euler'),(camera,'location'),(focus,'location'),(cd,'lens'),(cd,'shift_y'),(cd,'shift_x'),(cd,'dof.aperture_fstop'),(bone,'rotation_euler'),(sweep,'location')]:
        ob.keyframe_insert(data_path=path,frame=f)

for f in range(1,241):
    pose(f);savekeys(f)
for ob in (orb,camera,focus,cd,rig,sweep,rail,root,*[c[0] for c in shoulderKeys],*[v[0] for v in spinKeys]):
    a=ob.animation_data.action;a.name='Editable | '+ob.name
    for curve in a.fcurves:
        for k in curve.keyframe_points:k.interpolation='LINEAR'
# Keep an isolated 24 fps backup for each action. Single-user action IDs preserve editing.
allclips=folds+[shoeRig,reflector.data,orb,camera,focus,cd,rig,sweep,card,wake.data,rise.data,keysoft.data,fill.data,rail,root,sky.node_tree,lake.node_tree,sun]+bars+atmos+crests+crestmats+illum+[c[0] for c in shoulderKeys]+[v[0] for v in spinKeys]+[it[1].data for it in accents]
for ob in allclips:
    a=ob.animation_data.action
    b=a.copy();b.name='Baked 24 | '+ob.name
    for cv in b.fcurves:
        data=[cv.evaluate(f) for f in range(1,241)]
        cv.keyframe_points.clear();cv.keyframe_points.add(240)
        cv.keyframe_points.foreach_set('co',list(chain.from_iterable((i+1,v) for i,v in enumerate(data))))
        for k in cv.keyframe_points:k.interpolation='LINEAR'
        cv.update()
    tr=ob.animation_data.nla_tracks.new();tr.name='Baked 1–240 | muted';tr.mute=True
    tr.strips.new('Baked 24',1,b)

for f,n in [(1,'Quiet'),(9,'Pulse'),(22,'Open'),(61,'Gleam'),(92,'Turn'),(121,'Wake'),(132,'Rise'),(181,'Cross the ridge'),(204,'Sunrise'),(240,'Day')]:s.timeline_markers.new(n,frame=f)
s.use_nodes=True;t=s.node_tree;t.nodes.clear()
inputnode=t.nodes.new('CompositorNodeRLayers');inputnode.location=(-390,0)
bloom=t.nodes.new('CompositorNodeGlare');bloom.glare_type='FOG_GLOW';bloom.quality='MEDIUM';bloom.location=(-90,0)
if 'Threshold' in bloom.inputs:bloom.inputs['Threshold'].default_value=1.45
if 'Strength' in bloom.inputs:bloom.inputs['Strength'].default_value=.215
if 'Size' in bloom.inputs:bloom.inputs['Size'].default_value=.413
outputnode=t.nodes.new('CompositorNodeComposite');outputnode.location=(235,0)
link(t,inputnode,0,bloom,0);link(t,bloom,0,outputnode,0)
for ob in C.selected_objects:ob.select_set(False)
camera.select_set(True);C.view_layer.objects.active=camera
for screen in D.screens:
    for ar in screen.areas:
        if ar.type=='VIEW_3D':
            v=ar.spaces.active;v.region_3d.view_perspective='CAMERA';v.overlay.show_overlays=False;v.shading.color_type='MATERIAL';v.clip_end=120
s.frame_set(210);C.view_layer.update()
print('EXP',len(D.objects),[tuple(round(v,4) for v in a.matrix_world.translation) for a in [camera,g]])
bpy.context.preferences.filepaths.save_version=0
for scr in D.screens:
    for a in scr.areas:
        for space in a.spaces:
            if space.type=='FILE_BROWSER' and space.params:
                space.params.directory=b' '*767
                space.params.directory=b'//'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'01_project/SH010.blend'),compress=True)
