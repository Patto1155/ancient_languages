// Orthographic +Z depth buffer in side A reading orientation.
// Input is the pinned INSCRIBE Nexus file, not an arbitrary mesh.
const fs = require('node:fs'), path = require('node:path'), crypto = require('node:crypto')
const dir = path.resolve(process.argv[2])
function pinned(name, digest) {
  const file = path.join(dir,name)
  const data = fs.readFileSync(file)
  if (crypto.createHash('sha256').update(data).digest('hex') !== digest) throw Error(name)
  return data
}
pinned('em.js','04b54942c91c510e882664ebccea4797f778651ac752a96a215fb7f66219c87f')
const decoder = require(path.join(dir,'em.js'))
const buf = pinned('d.nxz','95449a2a7e861ee68eaf46a3deded6c51650fdbf7734da80cb0980b385838188')
const back=process.argv[3]==='back'
const w=5000, h=2800, depth=new Float32Array(w*h).fill(-100)
function raster(p, idx) {
  for (let i=0;i<p.length;i+=3) {
    p[i]=2500+(back?20:-20)*p[i]; if(back) p[i+2]*=-1
    p[i+1]=1120+20*p[i+1]
  }
  for(let j=0;j<idx.length;j+=3) {
    const a=3*idx[j], b=3*idx[j+1], c=3*idx[j+2]
    const x=p[a], y=p[a+1], u=p[b]-x,v=p[b+1]-y, r=p[c]-x,s=p[c+1]-y
    const det=u*s-r*v
    if(!det) continue
    const xmax=Math.max(x,p[b],p[c]), ymax=Math.max(y,p[b+1],p[c+1])
    for(let yy=Math.ceil(Math.min(y,p[b+1],p[c+1]));yy<=ymax;yy++) {
      for(let xx=Math.ceil(Math.min(x,p[b],p[c]));xx<=xmax;xx++) {
        const f=((xx-x)*s-(yy-y)*r)/det,g=((yy-y)*u-(xx-x)*v)/det
        if(f<0||g<0||f+g>1)continue
        const k=yy*w+xx
        depth[k]=Math.max(depth[k],p[a+2]+f*(p[b+2]-p[a+2])+g*(p[c+2]-p[a+2]))
      }
    }
  }
}
decoder.ready.then(()=>{
  const n=buf.readUInt32LE(60),patch=88+44*n
  let faces=0,leaves=0
  for(let i=0;i<n-1;i++) {
    const k=88+i*44
    const first=buf.readUInt32LE(k+40),last=buf.readUInt32LE(k+84)
    if(buf.readUInt32LE(patch+first*12)!==n-1)continue
    if(last!==first+1)throw Error('mixed child patches')
    const block=buf.subarray(256*buf.readUInt32LE(k),256*buf.readUInt32LE(k+44))
    const m=decoder.decode(block,true,true,4)
    if(m.nface!==buf.readUInt16LE(k+6)||m.nvert!==buf.readUInt16LE(k+4))throw Error('size')
    raster(m.position,m.index)
    faces+=m.nface
    leaves++
  }
  if(faces!==19569346 || leaves!==917)throw Error('incomplete surface')
  fs.writeFileSync(path.join(dir,back?'back.f32':'depth.f32'),depth)
})
