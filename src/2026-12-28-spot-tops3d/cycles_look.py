"""Look test: the same frame (t=1.3 s) in Blender Cycles, to compare against the three.js render. python3 cycles_look.py OUT.png"""
import bpy, bmesh, json, math, os, sys
from mathutils import Vector, Quaternion, Matrix
P=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/params.json')); S=0.01; t=1.3
W,H=1080,1920; COLS,ROWS=P['COLS'],P['ROWS']; R=P['R']; e=math.radians(P['EL'])
cw=(P['X1']-P['X0'])/(COLS-1); rh=(P['Y1']-P['Y0'])/(ROWS-1)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=48; sc.cycles.use_denoising=True; sc.render.resolution_x=540; sc.render.resolution_y=960
sc.view_settings.view_transform='AgX'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.012,.01,.009,1); w.node_tree.nodes['Background'].inputs[1].default_value=1
def T(x,y,z): return Vector((x*S,-z*S,y*S))
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=H*S; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
co.location=T(0,math.sin(e)*5000,math.cos(e)*5000); co.rotation_euler=(math.pi/2-e,0,0)
def mat(name,col,metal=0,rough=.3,coat=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=col; b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.06; return m
hexc=lambda h:tuple(pow(int(h[k:k+2],16)/255,2.2) for k in (1,3,5))+(1,)
brass=mat('brass',(.80,.52,.18,1),1,.22); steel=mat('steel',(.8,.82,.85,1),1,.2)
lac=mat('lac',hexc(P['LAC']),0,.3,1); nt=lac.node_tree; N=nt.nodes; L=nt.links
tc=N.new('ShaderNodeTexCoord'); sep=N.new('ShaderNodeSeparateXYZ'); at=N.new('ShaderNodeMath'); at.operation='ARCTAN2'
L.new(tc.outputs['Object'],sep.inputs[0]); L.new(sep.outputs['Y'],at.inputs[0]); L.new(sep.outputs['X'],at.inputs[1])
mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=P['NSTR']/2; L.new(at.outputs[0],mu.inputs[0])
sn=N.new('ShaderNodeMath'); sn.operation='SINE'; L.new(mu.outputs[0],sn.inputs[0])
mr=N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=-.15; mr.inputs['From Max'].default_value=.15; L.new(sn.outputs[0],mr.inputs['Value'])
mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs['A'].default_value=hexc(P['IVORY']); mx.inputs['B'].default_value=hexc(P['LAC'])
L.new(mr.outputs[0],mx.inputs['Factor']); L.new(mx.outputs['Result'],N['Principled BSDF'].inputs['Base Color'])
fl=mat('floor',(.035,.025,.025,1),0,.6)
bpy.ops.mesh.primitive_plane_add(size=200); bpy.context.object.data.materials.append(fl)
prof=[[0,0],[.06,.03],[.12,.1],[.45,.48],[.8,.8],[.97,.95],[1,1.01],[.96,1.09],[.82,1.17],[.55,1.24],[.24,1.28],[.13,1.3]]
me=bpy.data.meshes.new('top'); bm=bmesh.new(); vs=[bm.verts.new((p[0]*R*S,0,p[1]*R*S)) for p in prof]
ed=[bm.edges.new((vs[k],vs[k+1])) for k in range(len(vs)-1)]
bmesh.ops.spin(bm,geom=vs+ed,cent=(0,0,0),axis=(0,0,1),angle=2*math.pi,steps=128); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
bm.to_mesh(me); me.materials.append(lac)
for pgn in me.polygons: pgn.use_smooth=True
def add(objdata,parent,loc=(0,0,0),rot=None,scale=None):
    o=bpy.data.objects.new('o',objdata); sc.collection.objects.link(o); o.parent=parent; o.location=loc
    if rot: o.rotation_euler=rot
    if scale: o.scale=scale
    return o
def prim(fn,**k):
    fn(**k); o=bpy.context.object; d=o.data; bpy.data.objects.remove(o); return d
band=prim(bpy.ops.mesh.primitive_torus_add,major_radius=R*.995*S,minor_radius=R*.035*S,major_segments=128,minor_segments=12); band.materials.append(brass)
hand=prim(bpy.ops.mesh.primitive_cylinder_add,radius=R*.1*S,depth=R*.42*S,vertices=24); hand.materials.append(brass)
knob=prim(bpy.ops.mesh.primitive_uv_sphere_add,radius=R*.12*S); knob.materials.append(brass)
for d in (band,hand,knob):
    for pgn in d.polygons: pgn.use_smooth=True
seed=11
def rnd():
    global seed; seed=(seed*16807)%2147483647; return seed/2147483647
cc,cr=(COLS-1)/2,(ROWS-1)/2; CH=P['CH']*R
for j in range(ROWS):
    for i in range(COLS):
        sx=P['X0']+i*cw-W/2; sy=H/2-(P['Y0']+j*rh); dx=i-cc; dy=(j-cr)*rh/cw
        ang=math.atan2(dy,dx); rad=math.hypot(dx,dy); ph=P['ARMS']*ang+P['TWIST']*rad; p0=rnd()
        odd=(i==P['ODD'][0] and j==P['ODD'][1])
        q=2*math.pi*t/P['PERIOD']+ph; TL=P['TILT']
        n3=(math.sin(TL)*math.cos(q),math.cos(TL),math.sin(TL)*math.sin(q)); n=Vector((n3[0],-n3[2],n3[1]))
        spin=(1 if odd else -1)*2*math.pi*P['SPINS']*t/P['PERIOD']+p0*6.283
        piv=bpy.data.objects.new('p',None); sc.collection.objects.link(piv); piv.location=T(sx,0,-(sy-CH*math.cos(e))/math.sin(e))
        piv.matrix_world=Matrix.Translation(piv.location)@Vector((0,0,1)).rotation_difference(n).to_matrix().to_4x4()@Matrix.Rotation(spin,4,'Z')
        add(me,piv); add(band,piv,(0,0,R*.98*S)); add(hand,piv,(0,0,R*1.48*S)); add(knob,piv,(0,0,R*1.71*S),scale=(1,1,.7))
sun=bpy.data.lights.new('k','SUN'); sun.energy=3.2; sun.color=(1,.89,.74); sun.angle=math.radians(6); so=bpy.data.objects.new('k',sun); sc.collection.objects.link(so)
so.rotation_euler=Vector(T(-1300,2300,1200)).to_track_quat('Z','Y').to_euler()
rim=bpy.data.lights.new('r','SUN'); rim.energy=1.0; rim.color=(.62,.72,1); ro=bpy.data.objects.new('r',rim); sc.collection.objects.link(ro); ro.rotation_euler=Vector(T(1200,700,-1800)).to_track_quat('Z','Y').to_euler()
ar=bpy.data.lights.new('a','AREA'); ar.energy=9000; ar.size=12; ar.shape='RECTANGLE'; ar.size_y=4; ao=bpy.data.objects.new('a',ar); sc.collection.objects.link(ao)
ao.location=T(-300,2600,2600); ao.rotation_euler=(-ao.location).to_track_quat('-Z','Y').to_euler()
sc.render.filepath=sys.argv[-1]; bpy.ops.render.render(write_still=True)
