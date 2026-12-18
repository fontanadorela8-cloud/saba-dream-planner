// Exactly one independent source per style and template.
const pairId = (style,index) => style+'--'+code(index);
const assetURL = path => window.embedded?.[path] || './assets/'+path;
const layerNames=['藝術原圖','功能表格','童話手寫文字','品牌 Logo'];
const enabled=n=>!state.hiddenLayers.includes(n);
const theme=()=>palettes[styles[styleIndex][0]];
const currentPair=()=>pairId(styles[styleIndex][0],+template.value);
function plane(o){
 if(o.type==='text')return 3;
 if(['box','table'].includes(o.type))return 2;
 return 1;
}
function ordered(){
 return state.items.filter(o=>enabled(plane(o))).sort((a,b)=>plane(a)-plane(b));
}
function syncLayers(){
 $('planes').querySelectorAll('input').forEach((el,i)=>el.checked=enabled(i+1));
 const missing=[];
 if(!inventory.art[currentPair()])missing.push('雙角色原圖');
 if(!inventory.font)missing.push('F04 字型');
 if(!inventory.logo)missing.push('金色雙角色 Logo');
 const label=inventory.art[currentPair()]?.review==='automatic'?'自動初篩通過，雙角色與美術待驗收':draftFor(currentPair())?'雙角色構圖試稿 '+draftFor(currentPair()).size:'審稿預覽';
 $('proof').textContent=currentPair()+' ・ '+label+(missing.length?' ・ 待提供'+missing.join('、'):' ・ 待驗收');
}
function setupPlanes(){
 layerNames.forEach((name,i)=>{
  const label=document.createElement('label');
  const el=document.createElement('input');
  el.type='checkbox';
  el.onchange=()=>{
   state.hiddenLayers=state.hiddenLayers.filter(n=>n!==i+1);
   if(!el.checked)state.hiddenLayers.push(i+1);
   select(null);save();
  };
  label.append(el,' L0'+(i+1)+' '+name);
  $('planes').append(label);
 });
}
// Fixed curves keep the same hand-drawn contour at every export resolution.
function panel(c,o,w,h){
 const t=theme(), r=Math.min(t.radius,w/5,h/5), a=Math.min(2.4,r/3);
 c.save();c.translate(o.x,o.y);
 c.beginPath();c.moveTo(r,0);
 c.bezierCurveTo(w*.32,a,w*.71,-a,w-r,0);
 c.quadraticCurveTo(w,0,w,r);
 c.bezierCurveTo(w-a,h*.42,w+a,h*.68,w,h-r);
 c.quadraticCurveTo(w,h,w-r,h);
 c.bezierCurveTo(w*.63,h+a,w*.28,h-a,r,h);
 c.quadraticCurveTo(0,h,0,h-r);
 c.bezierCurveTo(a,h*.67,-a,h*.24,0,r);
 c.quadraticCurveTo(0,0,r,0);c.closePath();
 c.globalAlpha=t.opacity;c.fillStyle=t.paper;c.fill();
 c.globalAlpha=.84;c.lineWidth=t.weight;c.strokeStyle=o.theme?t.line:o.color;c.stroke();
 const rows=o.rows||(o.type==='table'?4:1),cols=o.cols||(o.type==='table'?4:1);
 c.clip();c.beginPath();c.globalAlpha=.6;c.lineWidth=.85;
 for(let i=1;i<cols;i++){
  const x=w*i/cols;c.moveTo(x,0);c.bezierCurveTo(x-1,h*.3,x+1,h*.7,x,h);
 }
 for(let i=1;i<rows;i++){
  const y=h*i/rows;c.moveTo(0,y);c.bezierCurveTo(w*.3,y+1,w*.7,y-1,w,y);
 }
 if(o.themeFrame && rows===1 && cols===1 && w>100){
  c.globalAlpha=.35;c.lineWidth=.65;
  for(let y=55;y<h-9;y+=25){c.moveTo(16,y);c.lineTo(w-16,y)}
 }
 c.stroke();c.restore();
}
function paintPage(c,art,logo,editing){
 const t=theme();
 c.fillStyle=t.paper;c.fillRect(0,0,620,877);
 if(enabled(1)&&art){
  c.save();c.globalAlpha=state.opacity/100;
  c.drawImage(art,0,0,620,877);c.restore();
 }
 c.textBaseline='top';
 let headingDrawn=false;
 for(const o of ordered()){
  if(plane(o)===3&&!headingDrawn&&mode.selectedIndex!==2){
   c.fillStyle=t.ink;c.font='italic 17px Georgia';
   c.fillText('2027   /   '+code(+template.value),draftLayout()?.title ?? 38,25+(draftLayout()?.offset||0));
   headingDrawn=true;
  }
  const [w,h,lines]=measure(c,o);
  c.save();
  if(plane(o)===2)panel(c,o,w,h);
  else if(o.type==='sticker'){
   if(characters)tile(c,characters,o.index,2,o.x,o.y,w);
  }else{
   c.fillStyle=o.themeText?t.ink:o.color;
   c.shadowColor=t.paper;c.shadowBlur=c.canvas.width/310;
   lines.forEach((line,i)=>c.fillText(line,o.x,o.y+i*o.size*1.32));
  }
  if(editing && o===selected){
   c.setLineDash([4,3]);c.strokeStyle='#8762bf';
   c.strokeRect(o.x-4,o.y-4,w+8,h+8);
  }
  c.restore();
 }
 if(enabled(4)){
  if(logo){
   const scale=Math.min(94/logo.width,40/logo.height);
   const w=logo.width*scale,h=logo.height*scale;
   c.drawImage(logo,590-w,854-h,w,h);
  }else if(editing){
   c.save();c.fillStyle='#715d66';c.font='12px sans-serif';
   c.shadowColor=t.paper;c.shadowBlur=5;c.fillText('Logo 待補',512,839);c.restore();
  }
 }
 if(!inventory.art[currentPair()]){
  c.fillStyle=t.ink;c.font='13px sans-serif';
  if(art){c.fillStyle='#fff9efd9';c.beginPath();c.roundRect(24,832,215,30,13);c.fill();c.fillStyle=t.ink}
  c.fillText(art?'構圖試稿  ·  '+draftFor(currentPair()).size+'  ·  未驗收':'排版測試  ·  '+t.name+'  /  '+currentPair()+'  ·  原畫待補',32,art?842:785);
  c.shadowBlur=0;
 }
}
