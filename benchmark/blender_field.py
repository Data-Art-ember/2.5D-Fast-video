"""Time a moving field of 4,200 stalks in Blender at 1920x1280. See README.md in this folder."""
import bpy,math,random,time,sys
eng,spp,frames,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; r=random.Random(3)
def mat(n,c,tr=0.):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=.6; b.inputs['Transmission Weight'].default_value=tr; return m
gold,earth,hill=mat('gold',(.75,.48,.07),.15),mat('earth',(.16,.1,.05)),mat('hill',(.12,.2,.14))
bpy.ops.mesh.primitive_grid_add(x_subdivisions=200,y_subdivisions=200,size=60); g=bpy.context.object; g.data.materials.append(earth)
for v in g.data.vertices: v.co.z=.25*math.floor((v.co.y+30)/4)*.6
for i in range(5): bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=9+2*i,location=(-24+12*i,34+3*i,0)); bpy.context.object.data.materials.append(hill)
cu=bpy.data.curves.new('rice','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.012; cu.bevel_resolution=1; roots=[]
for i in range(4200):
    x,y=r.uniform(-9,9),r.uniform(-14,4); z=.25*math.floor((y+30)/4)*.6; h=r.uniform(.6,1.1); roots.append((x,y,z,h,r.random()*6)); s=cu.splines.new('POLY'); s.points.add(8)
ob=bpy.data.objects.new('rice',cu); sc.collection.objects.link(ob); cu.materials.append(gold)
def pose(t):
    for (x,y,z,h,p),s in zip(roots,cu.splines):
        b=.25+.2*math.sin(1.7*t+x*.5+p*.3)
        for k,q in enumerate(s.points): u=k/8; q.co=(x+h*b*u*u,y,z+h*(u-.35*u**4),1)
L=bpy.data.lights.new('sun','SUN'); L.energy=4; L.angle=.02; o=bpy.data.objects.new('sun',L); o.rotation_euler=(.9,-.5,0); sc.collection.objects.link(o)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.82,.95,1)
c=bpy.data.cameras.new('c'); c.lens=32; o=bpy.data.objects.new('c',c); o.location=(0,-17,4.4); o.rotation_euler=(1.36,0,0); sc.collection.objects.link(o); sc.camera=o
R=sc.render; R.resolution_x,R.resolution_y,R.resolution_percentage=1920,1280,100; R.image_settings.file_format='PNG'; R.use_persistent_data=True; dev='-'
if eng=='CYCLES':
    R.engine='CYCLES'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; P=bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type='METAL'; P.get_devices()
    for d in P.devices: d.use=d.type=='METAL'
    sc.cycles.device='GPU'; dev=','.join(d.name for d in P.devices if d.use)
else:
    R.engine=next(e for e in ('BLENDER_EEVEE','BLENDER_EEVEE_NEXT') if e in [i.identifier for i in R.bl_rna.properties['engine'].enum_items]); sc.eevee.taa_render_samples=spp
T=[]
for i in range(frames+1):
    pose(i/60); R.filepath=f'{out}_{eng}.png'; s=time.time(); bpy.ops.render.render(write_still=True); T.append(time.time()-s)
print('RESULT Blender',bpy.app.version_string,R.engine,spp,'samples',dev,'first frame %.1f s, later frames %.2f s each'%(T[0],sum(T[1:])/frames),flush=True)
