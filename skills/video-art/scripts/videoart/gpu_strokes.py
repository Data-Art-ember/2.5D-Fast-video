import moderngl as gl, numpy as np


class Grass:
    def __init__(self, size, ctx=None):
        self.c = c = ctx or gl.create_standalone_context()
        self.p = p = c.program(
            vertex_shader="""#version 330
in vec4 seg;
uniform vec2 halfSize;
uniform float radius;
out vec2 pos;
flat out float len;
void main(){
 vec2 d=seg.zw-seg.xy;
 len=length(d);
 d=len<.001?vec2(1,0):d/len;
 vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1);
 pos=mix(vec2(-radius-1.),vec2(len+radius+1.,radius+1.),q);
 vec2 v=seg.xy+pos.x*d+pos.y*vec2(-d.y,d.x);
 gl_Position=vec4((v+.5)/halfSize-1.,0,1);
}""",
            fragment_shader="""#version 330
in vec2 pos;
flat in float len;
uniform float radius;
uniform vec3 color;
out vec4 f;
void main(){
 float d=length(pos-vec2(clamp(pos.x,0.,len),0.));
 f=vec4(color,1.-smoothstep(radius-.78,radius+.78,d));
}""",
        )
        self.b = c.buffer(reserve=1600000)
        self.va = c.vertex_array(p, [(self.b, "4f/i", "seg")])
        p["halfSize"] = tuple(v / 2 for v in size)
        self.tex = c.texture(size, 3)
        self.out = c.framebuffer([self.tex])

    def begin(self, roi):
        c = self.c
        c.enable(gl.BLEND)
        c.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
        self.out.use()
        self.tex.write(np.ascontiguousarray(roi), alignment=1)
        self.lines = []
        self.calls = []

    def line(self, buf, pts, closed, color, w, aa, shift):
        if closed or shift != 3 or w not in (1, 2):
            raise ValueError("Open strokes only, width 1/2 and shift 3")
        if len(pts) == 0:
            return
        data = np.concatenate((pts[:, :-1], pts[:, 1:]), 2).reshape(-1, 4)
        self.lines.append(data)
        self.calls.append((len(data), color, w))

    def end(self):

        for pts, (n, col, w) in zip(self.lines, self.calls):
            self.b.orphan(max(self.b.size, pts.size * 4))
            self.b.write(pts.astype("f") * 0.125)
            self.p["color"] = tuple(i / 255 for i in col)
            self.p["radius"] = 0.58 if w == 1 else 1.45
            self.va.render(gl.TRIANGLE_STRIP, 4, instances=n)
        self.c.disable(gl.BLEND)
        return np.frombuffer(
            self.out.read(components=3, alignment=1), np.uint8
        ).reshape(*self.out.size[::-1], 3)

    def draw(self, rgb, groups, opacity=0.73):
        import cv2 as cv

        self.begin(rgb)
        for points, color, width in groups:
            self.line(None, np.rint(points * 8), False, color, width, cv.LINE_AA, 3)
        return cv.addWeighted(self.end(), opacity, rgb, 1 - opacity, 0)
