// Package generated poses; no synthesized artwork. Preserve source PNGs untouched.
import {createRequire} from 'node:module';
import fs from 'node:fs';import path from 'node:path';
const require=createRequire(import.meta.url);
let sharp;try{sharp=require('sharp');}catch{if(!process.env.SHARP_PATH)throw Error('Install sharp or set SHARP_PATH to its module directory before packaging artwork.');sharp=require(process.env.SHARP_PATH);}
const [id,input]=process.argv.slice(2);if(!id||!input)throw Error('Usage: node tools/pack-mech-animation.mjs frame-id source.png');
const root='assets/frames/animated';fs.mkdirSync(root,{recursive:true});
const sourceFile=`${root}/${id}-source-v1.png`;if(path.resolve(input)!==path.resolve(sourceFile))fs.copyFileSync(input,sourceFile);
const {data,info}=await sharp(input).ensureAlpha().raw().toBuffer({resolveWithObject:true});
if(info.width%3||info.height%2)throw Error('Expected exact 3 × 2 sheet');
const cw=info.width/3,ch=info.height/2,poses=[];
for(let f=0;f<6;f++){
 const left=(f%3)*cw,top=Math.floor(f/3)*ch;
 const pixels=Buffer.alloc(cw*ch*4);for(let y=0;y<ch;y++)data.copy(pixels,y*cw*4,((top+y)*info.width+left)*4,((top+y)*info.width+left+cw)*4);
 let x0=cw,y0=ch,x1=0,y1=0;for(let y=0;y<ch;y++)for(let x=0;x<cw;x++)if(pixels[(y*cw+x)*4+3]>128){x0=Math.min(x0,x);y0=Math.min(y0,y);x1=Math.max(x1,x);y1=Math.max(y1,y);}
 const seen=new Uint8Array(cw*ch),holes=[];
 for(let seed=0;seed<seen.length;seed++){
  if(seen[seed]||pixels[seed*4+3]>=32)continue;
  const queue=[seed];seen[seed]=1;let edge=false,hx0=cw,hy0=ch,hx1=0,hy1=0;
  for(let h=0;h<queue.length;h++){const pos=queue[h],x=pos%cw,y=Math.floor(pos/cw);if(x===0||y===0||x===cw-1||y===ch-1)edge=true;hx0=Math.min(hx0,x);hx1=Math.max(hx1,x);hy0=Math.min(hy0,y);hy1=Math.max(hy1,y);
   for(const n of [x?pos-1:-1,x<cw-1?pos+1:-1,y?pos-cw:-1,y<ch-1?pos+cw:-1])if(n>=0&&!seen[n]&&pixels[n*4+3]<32){seen[n]=1;queue.push(n);}
  }
  const cx=(hx0+hx1)/2/cw,cy=(hy0+hy1)/2/ch;
  if(!edge&&queue.length>150&&cx>.25&&cx<.75&&cy>.12&&cy<.60)holes.push({x:hx0,y:hy0,w:hx1-hx0+1,h:hy1-hy0+1,area:queue.length});
 }
 holes.sort((a,b)=>b.area-a.area);const cockpit=holes[0];if(!cockpit)throw Error(`No enclosed transparent cockpit in pose ${f}`);
 poses.push({pixels,bounds:{x0,y0,x1,y1},cockpit,dx:0,dy:0});
}
// One scale for all poses. Register cockpit X and the foot baseline; keep real Y compression.
const targetX=poses[0].cockpit.x+poses[0].cockpit.w/2,baseline=Math.max(...poses.map(p=>p.bounds.y1));
for(const p of poses){p.dx=Math.round(targetX-p.cockpit.x-p.cockpit.w/2);p.dy=baseline-p.bounds.y1;}
const minX=Math.min(...poses.map(p=>p.bounds.x0+p.dx))-6,minY=Math.min(...poses.map(p=>p.bounds.y0+p.dy))-6;
const maxX=Math.max(...poses.map(p=>p.bounds.x1+p.dx))+7,maxY=baseline+7;
const width=Math.ceil((maxX-minX)/2)*2,height=Math.ceil((maxY-minY)/2)*2;
const orientation={
 'bulwark-bastion':[.98,.47],'bulwark-furnace':[.96,.49],'bulwark-breacher':[.97,.49],
 'nightwing-razor':[.91,.47],'nightwing-signal':[.98,.54],'nightwing-shade':[.86,.56],
 'tidewalker-mender':[.18,.39],'tidewalker-condenser':[.19,.39],'tidewalker-splicer':[.97,.78]
}[id];if(!orientation)throw Error('Unknown variant');
const frames=[],composites=[];
for(let f=0;f<6;f++){
 const p=poses[f],out=Buffer.alloc(width*height*4),ox=p.dx-minX,oy=p.dy-minY;
 for(let y=0;y<ch;y++)for(let x=0;x<cw;x++){const tx=x+ox,ty=y+oy;if(tx>=0&&tx<width&&ty>=0&&ty<height){const src=(y*cw+x)*4,dst=(ty*width+tx)*4;p.pixels.copy(out,dst,src,src+4);}}
 const encoded=await sharp(out,{raw:{width,height,channels:4}}).png().toBuffer();
 composites.push({input:encoded,left:(f%3)*width,top:Math.floor(f/3)*height});
 const c=p.cockpit,b=p.bounds;
 frames.push({cockpit:[(c.x+ox)/width,(c.y+oy)/height,c.w/width,c.h/height],muzzle:[(b.x0+(b.x1-b.x0)*orientation[0]+ox)/width,(b.y0+(b.y1-b.y0)*orientation[1]+oy)/height]});
}
const atlas=await sharp({create:{width:width*3,height:height*2,channels:4,background:{r:0,g:0,b:0,alpha:0}}}).composite(composites).png().toBuffer();
fs.writeFileSync(`${root}/${id}-atlas-v1.png`,atlas);
await sharp(atlas).webp({lossless:true,effort:6}).toFile(`${root}/${id}-atlas-v1.webp`);
const manifestPath=`${root}/manifest.json`,manifest=fs.existsSync(manifestPath)?JSON.parse(fs.readFileSync(manifestPath)):{};
manifest[id]={src:`${root}/${id}-atlas-v1.webp`,width,height,columns:3,frames,durations:[160,120,100,120,120,160]};
fs.writeFileSync(manifestPath,JSON.stringify(manifest,null,2)+'\n');
console.log(JSON.stringify({id,width,height,cockpits:frames.map(f=>f.cockpit)}));
