import assert from 'node:assert/strict'
import {river,wingMotion,voyage,blade} from '../scripts/videoart/webgl/index.mjs'
for(const scale of [1,3]){
 const p=river([[0,0,6],[40,80,14],[120,100,23]].map(row=>row.map(x=>x*scale)),.61)
 const v=voyage(p,{seconds:6,start:2,phase:scale})
 const expected=v.at(2.3)
 v.at(6)
 assert.deepEqual(v.at(2.3),expected)
 assert.ok(v.hits.some(h=>h.time>0&&h.time<6))
 assert.equal(p.at(-1).inside,false)
 assert.ok(v.at(6).inside)
 assert.equal(voyage(p,{seconds:3,pace:0}).at(2).x,p.at(0).x)
 assert.equal(blade(1.57,1,0).wet,1)
 const flap=wingMotion([[0,.45,.9],[1,.4,1]],{offset:scale})
 assert.ok(flap(scale+.11).shoulder>.75)
 assert.equal(flap(scale+.8).fold,0)
 assert.equal(flap(scale+.11,1,1,1).shoulder,-.08)
}
assert.throws(()=>river([[1,1,0],[1,2,1]]))
assert.throws(()=>wingMotion([[0,.5,.4],[.2,.1,.2]]))
console.log('Two scales, seek, boundaries, contacts, idle and wing timing OK')
