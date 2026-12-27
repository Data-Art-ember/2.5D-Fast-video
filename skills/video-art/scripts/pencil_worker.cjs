// Workflow 3 sends each pose, including isolated joint and effect checks, to this worker.
const {createInterface}=require('node:readline')
const {once}=require('node:events')
const path=require('node:path')
process.env.PENCIL_ROOT=path.resolve(__dirname,'..')
console.log=console.error
async function main(){
  const scene=require(process.argv[2])
  const {W=1344,H=756}=scene
  if(![W,H].every(n=>Number.isInteger(n)&&n>=2&&n%2===0))throw Error('Expected even drawing size')
  const draw=scene.make()
  process.stdout.write(JSON.stringify([W,H])+'\n')
  for await(const line of createInterface({input:process.stdin})){
    const [t,poses,gain]=JSON.parse(line)
    const pixels=draw(t,poses,gain)
    if(!(pixels instanceof Uint8Array)||pixels.length!==W*H*3)throw Error('Expected packed RGB24')
    if(!process.stdout.write(pixels))await once(process.stdout,'drain')
  }
}
main().catch(e=>{console.error(e);process.exit(1)})
