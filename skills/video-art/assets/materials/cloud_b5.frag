#version 330
// B5 adapted from Synth-6K. Copyright 2026 Ian Cadle. See LICENSE.
vec3 ar_hash3(ivec2 cell, uint seed) {
    uint hx = uint(cell.x * 374761393) ^ uint(cell.y * 668265263) ^ (seed * 2246822519u);
    hx = (hx ^ (hx >> 13u)) * 1274126177u;
    uint hy = (hx ^ (hx >> 16u)) * 2246822519u;
    uint hz = (hy ^ (hy >> 15u)) * 3266489917u;
    return vec3(
        float(hx & 0xFFFFu) / 65536.0,
        float(hy & 0xFFFFu) / 65536.0,
        float(hz & 0xFFFFu) / 65536.0
    );
}


    in vec2 uv0in;
    uniform sampler2D pattern;
    out vec4 rgba;
    void main(){
    vec2 uv=uv0in*vec2(5.0,10.0);
    const float hexScale=1.74;
    const uint seed=73u;
    const float heightSharp=.55;
    const float contrastAmt=.89;
    vec2 p = uv * hexScale;
    vec2 skewed = vec2(p.x - 0.5 * p.y, p.y);
    ivec2 vBase = ivec2(floor(skewed));
    vec2 f = skewed - floor(skewed);

    ivec2 v0 = vBase;
    ivec2 v1 = (f.x > f.y) ? (vBase + ivec2(1, 0)) : (vBase + ivec2(0, 1));
    ivec2 v2 = vBase + ivec2(1, 1);

    float w0 = 1.0 - max(f.x, f.y);
    float w1 = abs(f.x - f.y);
    float w2 = min(f.x, f.y);

    vec3 h0 = ar_hash3(v0, seed);
    vec3 h1 = ar_hash3(v1, seed);
    vec3 h2 = ar_hash3(v2, seed);


    vec4 n0=textureLod(pattern,uv+h0.xy,0.);
    vec4 n1=textureLod(pattern,uv+h1.xy,0.);
    vec4 n2=textureLod(pattern,uv+h2.xy,0.);
    float s0 = max(w0 + heightSharp * 0.42 * (n0.a - 0.5), 1e-4);
    float s1 = max(w1 + heightSharp * 0.42 * (n1.a - 0.5), 1e-4);
    float s2 = max(w2 + heightSharp * 0.42 * (n2.a - 0.5), 1e-4);
    float p0 = s0 * s0 * s0;
    float p1 = s1 * s1 * s1;
    float p2 = s2 * s2 * s2;
    float invSum = 1.0 / max(p0 + p1 + p2, 1e-6);
    float W0 = p0 * invSum;
    float W1 = p1 * invSum;
    float W2 = p2 * invSum;

    // Heitz-Neyret variance-preserving linear blend (preserves local micro-contrast across transitions!)
    float wNorm = sqrt(max(W0 * W0 + W1 * W1 + W2 * W2, 0.34));
    float invVar = mix(1.0, min(1.0 / wNorm, 1.55), contrastAmt);


    float detail=dot(vec3(n0.r,n1.r,n2.r),vec3(W0,W1,W2));
    rgba=vec4(vec3(.5+(detail-.5)*invVar),1.);
    }
