import moderngl as gl, numpy as np


class Mesh:
    def __init__(self, c, source, size, grid):
        W, H = size
        w, h = grid
        self.grid = grid
        self.out = c.simple_framebuffer(size, components=3)
        self.src = c.texture(source, 3)
        self.src.repeat_x = self.src.repeat_y = False
        self.src.filter = (gl.NEAREST, gl.NEAREST)
        p = c.program(
            vertex_shader="""#version 330
uniform vec2 halfSize,scale;
in vec2 xy,d;
out vec2 src;
void main(){gl_Position=vec4(xy/halfSize-1.,0,1);src=(xy-.5)*scale+d;}""",
            fragment_shader="""#version 330
in vec2 src;
out vec4 col;
uniform sampler2D im;
vec4 cubic(float x){
float y=1.-x;
float a=-.75*x*y*y,b=-.75*y*x*x;
float m=1.+x*x*(1.25*x-2.25);
return vec4(a,m,1.-a-b-m,b);}
void main(){
vec2 s=round(src*32.)/32.;
vec4 a=cubic(fract(s.x)),b=cubic(fract(s.y));
vec3 v=vec3(0);
for(int i=0;i<4;i++)for(int j=0;j<4;j++){
ivec2 t=ivec2(floor(s))+ivec2(i-1,j-1);
t=(textureSize(im,0)-1)-abs((textureSize(im,0)-1)-abs(t));
v+=texelFetch(im,t,0).rgb*a[i]*b[j];}
col=vec4(v,1);}""",
        )
        p["halfSize"] = (W / 2, H / 2)
        p["scale"] = (source[0] / W, source[1] / H)
        y, x = np.mgrid[: h + 2, : w + 2].astype("f")
        xy = np.stack([(x - 0.5) * W / w, (y - 0.5) * H / h], 2)
        idx = np.arange(x.size, dtype="i").reshape(x.shape)[:-1, :-1]
        ix = (idx[:, :, None] + np.int32([0, 1, w + 2, w + 2, 1, w + 3])).copy()
        self.d = c.buffer(reserve=xy.nbytes)
        self.va = c.vertex_array(
            p, [(c.buffer(xy), "2f", "xy"), (self.d, "2f", "d")], c.buffer(ix)
        )

    def draw(self, img, dx, dy):
        if (
            dx.shape != self.grid[::-1]
            or dy.shape != dx.shape
            or dx.dtype != np.float32
            or dy.dtype != np.float32
        ):
            raise ValueError("Expected float32 displacement grid")
        self.out.use()
        self.src.write(np.ascontiguousarray(img), alignment=1)
        self.src.use(0)
        self.d.write(
            np.pad(np.stack([dx, dy], 2), ((1, 1), (1, 1), (0, 0)), mode="edge")
        )
        self.va.render()
        return (
            np.frombuffer(self.out.read(components=3), np.uint8)
            .reshape(*self.out.size[::-1], 3)
            .copy()
        )
