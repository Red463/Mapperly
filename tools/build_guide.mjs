// Original HUD artwork. Design in UI units, then sample into uncompressed
// BGRA textures at 2x so rotating the pointer keeps a clean silhouette.
import fs from 'node:fs'

function texture(name,w,h,sample) {
  const image=Buffer.alloc(18+4*w*h)
  image[2]=2
  image.writeUInt16LE(w,12)
  image.writeUInt16LE(h,14)
  image[16]=32
  image[17]=8
  for(let y=0;y<h;y++) for(let x=0;x<w;x++) {
    const rgb=[0,0,0]
    let alpha=0
    for(let j=0;j<4;j++) for(let i=0;i<4;i++) {
      const color=sample((x+(i+.5)/4-w/2)/2,(y+(j+.5)/4-h/2)/2)
      if(!color) continue
      const a=color[3]??1
      for(let k=0;k<3;k++) rgb[k]+=color[k]*a
      alpha+=a
    }
    const p=18+4*((h-1-y)*w+x)
    for(let k=0;k<3;k++) image[p+2-k]=alpha?Math.round(rgb[k]/alpha):0
    image[p+3]=Math.round(255*alpha/16)
  }
  fs.writeFileSync(new URL('../Media/'+name+'.tga',import.meta.url),image)
}

const ink=[22,18,17]
function pointer(x,y) {
  const u=Math.abs(x)
  // Each half is a swept wing. The long central crease points forward.
  const edge=Math.min((y+23-2.08*u)*.433,(7+.52*u-y)*.887)
  if(edge>=0) {
    if(edge<1.75) return ink
    if(edge<2.65) return [255,248,223]
    if(y>2.5+.52*u) return [209,142,50]
    if(x<0) return [255,252,239]
    const t=Math.max(0,(y+18)/34)
    return [255-43*t,244-57*t,207-62*t]
  }
  // Separate gold tail repeats the notch without competing with the tip.
  const tail=Math.min(y-9-.52*u,16+.33*u-y,11-u)
  if(tail<0) return
  if(tail<1.3) return ink
  return x<0?[255,202,91]:[227,151,44]
}

function compass(x,y) {
  const r=Math.hypot(x,y)
  if(r>31) return
  if(r>29) return [9,7,7,.55*(31-r)/2]
  if(r>27.8) return [19,16,14,.92]
  if(r>26.9) return [232,202,144,.93]
  const angle=Math.atan2(x,-y)
  const tick=Math.round(angle*6/Math.PI)
  const major=tick%3===0
  if(r>(major?23.7:25) && r*Math.abs(angle-tick*Math.PI/6)<(major?.94:.59))
    return major?[255,242,210]:[216,188,135,.92]
  return [20,18,18,.59+.34*(r/27)**3]
}

texture('GuidePointer',128,128,pointer)
texture('GuideCompass',128,128,compass)
// The map cue needs wider wings and a simpler silhouette than the HUD at
// 15–18 UI pixels. Leave the outer corners clear through a full rotation.
texture('RouteDart',32,32,(x,y)=>{
  const u=Math.abs(x)
  const edge=Math.min((y+6.9-1.98*u)*.45,(2.35+.54*u-y)*.88)
  if(edge<0) return
  if(edge<1.22) return [9,39,44]
  return x<0?[255,232,139]:[255,180,51]
})
// Soft falloff under the labels, stretching vertically for transport text.
texture('GuideShade',256,64,(x,y)=>{
  const d=(x/64)**2+(y/16)**4
  return [9,8,8,.69*Math.max(0,1-d)**1.55]
})
