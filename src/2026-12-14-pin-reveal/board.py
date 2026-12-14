"""Blender (Cycles) scene of the brass pin board at one resolution.
    python3 board.py <R> <out.png> [samples] [pct]     -> one still (R*R pins)
    import board; S = board.build(R, samples, pct)        -> scene handles for anim.py"""
import bpy, bmesh, math, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from relief import pooled

def build(R, SAMPLES=64, PCT=100):
    B = 2.0                      # board (pin bed) side
    CELL = B / R
    HMAX = 0.46                  # relief depth
    H = pooled(R)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.max_bounces = 6; sc.cycles.glossy_bounces = 3; sc.cycles.diffuse_bounces = 2
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, PCT
    sc.render.image_settings.file_format = "PNG"

    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.025, 0.019, 0.014, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6

    def mat(name, base, rough, metal=0., coat=0., aniso=0.):
        m = bpy.data.materials.new(name); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*base, 1); b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
        if aniso: b.inputs["Anisotropic"].default_value = aniso
        return m, b

    brass, _ = mat("brass", (0.92, 0.66, 0.34), 0.24, metal=1.0)
    plate, _ = mat("plate", (0.012, 0.011, 0.010), 0.42, coat=0.4)
    walnut, wb = mat("walnut", (0.08, 0.04, 0.02), 0.38, coat=0.6)
    nt = walnut.node_tree
    wave = nt.nodes.new("ShaderNodeTexWave"); wave.inputs["Scale"].default_value = 5.0; wave.inputs["Distortion"].default_value = 2.5
    wave.inputs["Detail"].default_value = 3.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.035, 0.016, 0.008, 1); ramp.color_ramp.elements[1].color = (0.10, 0.05, 0.025, 1)
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], wb.inputs["Base Color"])
    floor, _ = mat("floor", (0.018, 0.014, 0.011), 0.6)

    # floor, walnut frame, black pin bed
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -0.16)); bpy.context.object.data.materials.append(floor)
    FR = 0.16
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.08)); fr = bpy.context.object
    fr.scale = (B + 2 * FR, B + 2 * FR, 0.16); fr.data.materials.append(walnut)
    bev = fr.modifiers.new("b", "BEVEL"); bev.width = 0.025; bev.segments = 4
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.0)); bed = bpy.context.object
    bed.scale = (B, B, 0.02); bed.data.materials.append(plate)

    # one pin: a long shaft + a domed head, origin at the top of the dome
    r = CELL * 0.36
    import mathutils
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=28, radius1=r, radius2=r, depth=1.4,
                          matrix=mathutils.Matrix.Translation((0, 0, -0.7 - r * .12)))
    cap = bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=10, radius=r,
                                    matrix=mathutils.Matrix.Translation((0, 0, -r * .12)))
    for v in cap["verts"]:
        v.co.z = -r * .12 + max(0.0, v.co.z + r * .12) * .09          # a shallow polished cap on a flat-topped rod
    pin_me = bpy.data.meshes.new("pin"); bm.to_mesh(pin_me); bm.free()
    for p in pin_me.polygons: p.use_smooth = True
    pin = bpy.data.objects.new("pin", pin_me); sc.collection.objects.link(pin); pin_me.materials.append(brass)
    pin.hide_render = True; pin.location = (0, 0, -50)

    # point cloud of pin tops (height from the relief) + geometry nodes instancing
    xs = (np.arange(R) + .5) * CELL - B / 2
    verts = [(xs[i], -xs[j], 0.03 + HMAX * H[j, i]) for j in range(R) for i in range(R)]
    pts_me = bpy.data.meshes.new("pts"); pts_me.from_pydata(verts, [], [])
    pts = bpy.data.objects.new("pins", pts_me); sc.collection.objects.link(pts)
    gn = pts.modifiers.new("gn", "NODES")
    tree = bpy.data.node_groups.new("inst", "GeometryNodeTree")
    tree.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    tree.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gi = tree.nodes.new("NodeGroupInput"); go = tree.nodes.new("NodeGroupOutput")
    iop = tree.nodes.new("GeometryNodeInstanceOnPoints"); oi = tree.nodes.new("GeometryNodeObjectInfo")
    oi.inputs["Object"].default_value = pin
    tree.links.new(gi.outputs[0], iop.inputs["Points"]); tree.links.new(oi.outputs["Geometry"], iop.inputs["Instance"])
    tree.links.new(iop.outputs["Instances"], go.inputs[0])
    gn.node_group = tree

    # lights: warm key (area, upper left), cool-ish fill, warm rim from behind
    def area(loc, rot, size, power, col):
        bpy.ops.object.light_add(type="AREA", location=loc, rotation=rot)
        L = bpy.context.object.data; L.size = size; L.energy = power; L.color = col
    area((-3.6, -0.8, 1.7), (math.radians(68), math.radians(-62), math.radians(-12)), 1.6, 700, (1.0, .88, .74))   # low grazing key: raised pins throw shadows
    area((2.8, -2.2, 2.0), (math.radians(60), math.radians(45), math.radians(30)), 3.0, 90, (.78, .84, 1.0))
    area((0, -0.6, 4.2), (math.radians(8), 0, 0), 3.5, 160, (1.0, .9, .8))   # soft top fill
    area((0.6, 3.4, 1.6), (math.radians(-65), 0, math.radians(180)), 2.0, 260, (1.0, .70, .42))

    # camera: in front of the board, looking down ~48 degrees, portrait
    TH = math.radians(36); D = 7.0
    bpy.ops.object.camera_add(location=(0, -D * math.sin(TH), D * math.cos(TH)), rotation=(TH, 0, 0))
    cam = bpy.context.object; sc.camera = cam; cam.data.lens = 50; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 36
    cam.data.shift_y = 0.035
    cam.data.dof.use_dof = True; cam.data.dof.focus_distance = 7.0; cam.data.dof.aperture_fstop = 5.6
    return dict(sc=sc, pts_me=pts_me, cam=cam, H=H, xs=xs, HMAX=HMAX, CELL=CELL, r=r)

if __name__ == "__main__":
    S = build(int(sys.argv[1]), int(sys.argv[3]) if len(sys.argv) > 3 else 64, int(sys.argv[4]) if len(sys.argv) > 4 else 100)
    OUT = os.path.abspath(sys.argv[2]); S["sc"].render.filepath = OUT
    bpy.ops.render.render(write_still=True)
    print("wrote", OUT)
