"""Optional GPU compositor. One context per render worker, RGB bytes in/out."""

import numpy as np
import moderngl as gl

quad = """#version 330
out vec2 uv;
void main(){
uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
gl_Position=vec4(2.*uv-1.,0,1);
}"""


class Light:
    """Static RGB plate, dynamic float32 shade/scattering/bounce at any resolution."""

    def __init__(self, base, shape, ctx=None):
        self.ctx = c = ctx or gl.create_standalone_context()
        h, w, _ = base.shape
        self.out = c.simple_framebuffer((w, h), components=3)
        self.src = c.texture((w, h), 3, base.tobytes(), alignment=1)
        self.params = c.texture(tuple(shape[::-1]), 3, dtype="f4")
        self.params.repeat_x = self.params.repeat_y = False
        self.p = c.program(
            vertex_shader=quad,
            fragment_shader="""#version 330
in vec2 uv;
uniform sampler2D plate,params;
uniform vec3 cold,warm;
out vec4 color;
void main(){
vec3 l=texture(params,uv).rgb;
vec3 a=texture(plate,uv).rgb*(1.-l.x);
vec3 rgb=a+(1.-a)*(cold*l.y+warm*l.z)+warm*l.z*a*.66;
color=vec4(floor(rgb*255.)/255.,1);
}""",
        )
        self.p["params"] = 1
        self.va = c.vertex_array(self.p, [])

    def apply(self, params, cold=(1, 0.988, 0.954), warm=(1, 0.55, 0.16)):
        self.out.use()
        self.src.use(0)
        self.params.write(np.ascontiguousarray(params, dtype="f4"))
        self.params.use(1)
        self.p["cold"] = cold
        self.p["warm"] = warm
        self.va.render(vertices=3)
        return (
            np.frombuffer(self.out.read(components=3, alignment=1), np.uint8)
            .reshape(*self.out.size[::-1], 3)
            .copy()
        )
