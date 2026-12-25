"""First Light | Dawn Rise. Shot-space inspection of the animated visual prop."""
import bpy, csv, json, sys, math
import numpy as np
from pathlib import Path
from math import degrees,cos,radians
out=Path(sys.argv[sys.argv.index('--')+1]).resolve();out.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene;d=bpy.data;objects=d.objects
bpy.ops.file.report_missing_files()
assert not d.libraries and not [x for x in d.images if x.source=='FILE' and not x.packed_file]
assert len(d.cameras)==1
cam=s.camera;root=objects['Lift | Dawn Rise']
s.frame_set(1);deps=bpy.context.evaluated_depsgraph_get()
# Cache the evaluated local vertices per rigid piece in the coordinates of its animated parent.
def groupof(obj):
    while obj and obj.type not in {'EMPTY','ARMATURE'}:obj=obj.parent
    return obj
parts={}
for c in d.collections:
    if not c.name.startswith(('01 |','02 |','03 |','04 |','05 |')):continue
    for o in c.objects:
        if o.type not in {'MESH','CURVE'}:continue
        ev=o.evaluated_get(deps);m=ev.to_mesh();x=np.empty(3*len(m.vertices),np.float32);m.vertices.foreach_get('co',x)
        group=groupof(o);assert group
        p=np.column_stack((x.reshape(-1,3),np.ones(len(m.vertices))))@np.array(group.matrix_world.inverted()@ev.matrix_world).T
        parts.setdefault(group.name,[]).append(p);ev.to_mesh_clear()
groups={k:np.concatenate(v) for k,v in parts.items()}
angles=[];points=[];margins=[];lows=[];sweeps=[];travel=[]
def phase(name):return degrees(objects[name].rotation_euler.z)
baked={}
for ob in list(objects)+list(d.cameras)+list(d.lights)+[x.node_tree for x in d.materials if x.use_nodes]:
    if ob.animation_data and ob.animation_data.nla_tracks:
        tr=ob.animation_data.nla_tracks[0];assert tr.mute
        curves=tr.strips[0].action.fcurves
        assert min(len(cv.keyframe_points) for cv in curves)==240
        baked[tr.strips[0].action.name]=len(curves)
assert len(baked)>=24
with (out/'motion.csv').open('w',encoding='utf8',newline='') as fd:
    wr=csv.writer(fd);wr.writerow(['frame','sec','orbit_deg','up_deg','sweep_u','sweep_energy','camera_x','camera_y','camera_z','lens_mm','left','right','bottom','top','lift_z','prop_bottom_z','prop_top_z','arm_A_deg','arm_B_deg','arm_C_deg','arm_D_deg','turn_A_deg','turn_B_deg','turn_C_deg','turn_D_deg','tuck_deg'])
    for f in range(1,241):
        s.frame_set(f)
        world=np.concatenate([v@np.array(objects[k].matrix_world).T for k,v in groups.items()])
        clip=world@np.array(cam.calc_matrix_camera(deps,x=1920,y=1080)@cam.matrix_world.inverted()).T
        pp=clip[:,:2]/clip[:,3:4]*.5+.5
        m=[pp[:,0].min(),1-pp[:,0].max(),pp[:,1].min(),1-pp[:,1].max()]
        az=phase('Orbit');a=-degrees(objects['Rig | Optical cradle'].pose.bones['Gimbal'].rotation_euler.x);u=objects['Sweep'].location.x/cos(radians(29))
        energy=objects['Sweep | champagne softbox'].data.energy
        pt=tuple(cam.matrix_world.translation);low=world[:,2].min();top=world[:,2].max()
        yaw=[phase('Shoulder '+v) for v in 'ABCD'];spin=[phase('Turn '+v) for v in 'ABCD']
        tuck=degrees(objects['Fin fold A'].rotation_euler.y)
        wr.writerow([f]+[round(v,7) for v in [(f-1)/24,az,a,u,energy,*pt,cam.data.lens,*m,root.location.z,low,top,*yaw,*spin,tuck]])
        margins.append(m);points.append(pt);angles.append(az);lows.append(low);sweeps.append(u);travel.append(float(root.location.z))
        if f in [1,41,61,121,132,160,181,224,240]:print('POSE',f,'az',round(az,3),'bottom',round(low,4),'margin',round(min(m),4),flush=True)
assert np.all(np.diff(angles)>0) and np.allclose(np.array(angles)[[0,60,120,180,239]],[0,90,180,270,360],atol=.001)
assert np.all(np.diff(sweeps[60:121])>0) and len(set(points))==240
assert max(travel[:131])<.0001 and max(travel)>4 and min(lows)>-.011
m=np.array(margins)
print('FRAME_MARGIN_55_240',m[54:].min(axis=0),54+np.argmin(m[54:],axis=0)+1)
print('MARGIN_61_240',m[60:].min(axis=0),60+np.argmin(m[60:],axis=0)+1)
q=dict(edition='Dawn Rise',version=bpy.app.version_string,scene=s.name,frames=240,engine=s.render.engine,samples=s.cycles.samples,motion_blur_shutter=s.render.motion_blur_shutter,materials=len(d.materials),objects=len(s.objects),camera_positions=len(set(points)),views_degrees=[round(angles[f-1],3) for f in (1,61,121,181,240)],min_margin_full_reveal=float(m[60:].min()),min_margin_from_55=float(m[54:].min()),max_lift_scene_units=max(travel),bottom_at_rest=float(lows[0]),first_lift_frame=next(f+1 for f,x in enumerate(travel) if x>1e-5),lift_at_end=travel[-1],sweep_f61_121='monotonic',baked_curves=baked,external_files=list(bpy.utils.blend_paths(absolute=False)))
(out/'shot.json').write_text(json.dumps(q,ensure_ascii=False,indent=2),'utf8')
print('RISE_CHECK_OK',len(points),'frames',len(baked),'baked clips')
