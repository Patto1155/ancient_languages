// Input is one JSON path per line in the same order as index.csv.
const {createCanvas, Path2D} = require('@napi-rs/canvas')
const fs = require('node:fs')
const n = 192, canvas = createCanvas(n,n), ctx = canvas.getContext('2d')
const alpha = Buffer.alloc(n*n)
async function render() {
  for await (const line of require('node:readline').createInterface({input:process.stdin})) {
    const p = new Path2D(JSON.parse(line))
    const [l,t,r,b] = p.computeTightBounds()
    const stroke = l === r || b === t
    const scale = (n-12)/(Math.max(r-l,b-t)+(stroke ? .45 : 0))
    ctx.resetTransform()
    ctx.clearRect(0,0,n,n)
    ctx.setTransform(scale,0,0,scale,n/2-scale*(l+r)/2,n/2-scale*(t+b)/2)
    if (stroke) { ctx.lineWidth=.45; ctx.stroke(p) }
    else ctx.fill(p,'nonzero')
    const data = ctx.getImageData(0,0,n,n).data
    for(let i=0;i<alpha.length;i++) alpha[i]=data[i*4+3]
    fs.writeSync(1,alpha)
    fs.writeSync(2,JSON.stringify([l,t,r,b,scale,stroke])+'\n')
  }
}
render().catch(e=>{console.error(e);process.exitCode=1})
