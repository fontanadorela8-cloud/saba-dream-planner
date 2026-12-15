'use strict';
const config = { art: inventory.styles, font: inventory.font?'./assets/fonts/F04.woff2':'' };
const styles = [
 ['01','夢幻花園','#bb849d','❀'],['02','星空童話','#484874','☾'],
 ['03','法式浪漫','#ce9181','⚜'],['04','森林療癒','#64877b','♧'],
 ['11','復古金色藝術','#ad844d','✵'],['13','都會知性女子','#856580','◇'],
 ['09','北歐慢生活','#94acbe','❄'],['14','世界旅行手札','#99705e','✈'],
 ['A01','立體派拼貼','#32716d'],['A02','復古礦物色油畫','#945739'],
 ['A03','森林詩意繪本','#657947'],['A04','雨夜印象派','#485577'],
 ['A05','日系電影油畫','#c37782'],['A06','聲音與時間','#68427a'],
 ['A07','當代極簡藝術','#a34134'],['A08','韓系時尚網漫','#b4587f'],
 ['M01','兒童粗筆醜萌','#528a31'],['M02','厭世冷幽默','#555356'],
 ['M03','韓系怪可愛','#9771ab'],['M04','法式天真藝術','#bc6744'],
 ['M05','暴躁蠟筆','#e26326'],['M06','荒謬超現實','#866644'],
 ['M07','日系鬆弛感','#73764e'],['M08','怪萌黏土藝術','#35798f']
];
const templates = [
 ['年度願景','我的年度關鍵字','想成為的自己','夢想中的生活','給未來的自己'],
 ['年度目標','工作與學習','生活與健康','財務與儲蓄','關係與陪伴'],
 ['年度總覽'],['四季計畫','春 ・ 一月至三月','夏 ・ 四月至六月','秋 ・ 七月至九月','冬 ・ 十月至十二月'],
 ['月度計畫'],['習慣追蹤'],
 ['夢想清單','想完成的事','第一步','預計日期','達成紀錄'],
 ['年度回顧','這一年的關鍵字','最深刻的回憶','克服的挑戰','寫給 2028 的自己'],
 ['財富管理','日期','收支項目','金額','結餘'],
 ['心情日記','今天的天氣與心情','發生了什麼','心裡的感受','我可以如何照顧自己'],
 ['健康管理','日期','睡眠時數','運動紀錄','飲水量'],
 ['閱讀學習','書名／課程','進度','心得摘記','實踐方法'],
 ['旅行計畫','目的地與日期','交通與住宿','行李清單','每日行程與預算'],
 ['人際關係','姓名','上次聯絡','重要日子','下次邀約'],
 ['專案管理','任務','負責人','截止日期','進度'],
 ['感恩日記','今天值得感謝的小事','想感謝的人','想感謝的自己','明天想傳遞的善意']
];
const $ = id => document.getElementById(id);
const canvas = document.querySelector('canvas');
const template = $('template'), mode = $('mode'), month = $('month');
const fields = ['content','font','size','color'];
let styleIndex = 0, state, selected, key, preview, drag;
// Logical page coordinates are 620 × 877 in both preview and export.
const layerNames=['紙張與背景','場景裝飾','人物與動物','書寫區與框線','文字日期與表格','頭像與署名'];
const enabled=n=>!state.hiddenLayers.includes(n);
const proof=()=>styles[styleIndex][0]==='01' && template.value==='0';
const theme=()=>palettes[styles[styleIndex][0]];
const reviewArt=id=>id==='01' && template.value==='0' && !inventory.styles.includes(id);
function syncLayers(){
 $('proof').textContent=proof()?'01 夢幻花園 × P01 年度願景 ・ '+(reviewArt('01')?'生成試作圖，正式原畫待補':'已匯入原畫')+' ・ 美術待驗收':'既有試排版 ・ 尚未擴展美術樣板';
 $('planes').hidden=!proof();
 $('planes').querySelectorAll('input').forEach((el,i)=>el.checked=enabled(i+1));
}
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
function plane(o){
 if(o.type==='art')return 2;
 if(o.type==='sticker')return 3;
 return o.type==='box' && o.themeFrame && o.rows===1 && o.cols===1?4:5;
}
function ordered(){
 return layerList().filter(o=>enabled(plane(o))).sort((a,b)=>plane(a)-plane(b));
}
function background(c,art){
 const t=theme();
 c.fillStyle=t.paper;c.fillRect(0,0,620,877);
 if(!art)return;
 if(enabled(1))c.drawImage(art.bg,0,0,620,877);
 const {x,y,size,hidden}=state.art;
 if(enabled(2)&&!hidden){
  c.save();c.globalAlpha=state.opacity/100;
  c.drawImage(art.decor,x,y,size,size);c.restore();
 }
}
function framePath(c,x,y,w,h,r){
 r=Math.min(r,w/3,h/3);
 c.beginPath();c.moveTo(x+r,y);
 c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);
 c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath();
}
function panel(c,o,w,h){
 const {x,y}=o,t=theme();
 c.save();
 framePath(c,x,y,w,h,t.radius);
 c.fillStyle=t.paper;c.globalAlpha=t.opacity;c.fill();
 c.globalAlpha=1;c.strokeStyle=o.theme?t.line:o.color;c.lineWidth=t.weight;c.stroke();
 if(w>28 && h>28){
  framePath(c,x+4,y+4,w-8,h-8,t.radius-3);
  c.lineWidth=.45;c.stroke();
 }
 if(w>80 && h>70){
  c.strokeStyle=t.ink;c.globalAlpha=.28;c.lineWidth=.55;
  for(let dy=62;dy<h-13;dy+=26){
   c.beginPath();c.moveTo(x+19,y+dy);c.lineTo(x+w-19,y+dy);c.stroke();
  }
  c.globalAlpha=1;c.fillStyle=t.line;
  c.translate(x+w-28,y+27);
  for(let i=0;i<5;i++){
   c.rotate(2*Math.PI/5);c.beginPath();c.ellipse(0,-4,1.8,3,0,0,Math.PI*2);c.fill();
  }
 }
 c.restore();
}
function heading(c){
 const t=theme();
 c.save();c.fillStyle=t.ink;c.font='italic 23px Georgia';
 c.fillText('2027',85,47);
 c.fillStyle=t.line;c.font='13px serif';c.fillText('✦',153,53);
 c.strokeStyle=t.line;c.beginPath();c.moveTo(177,60);c.lineTo(239,60);c.stroke();
 c.restore();
}

const code = i => 'P'+String(i+1).padStart(2,'0');
templates.forEach(([name],i)=>template.add(new Option(code(i)+' '+name,i)));
for(let m=1;m<=12;m++) month.add(new Option('2027 年 '+m+' 月',m));
$('menu').onclick = () => {
 const open = document.querySelector('nav').classList.toggle('open');
 $('menu').setAttribute('aria-expanded',open);
};
document.querySelector('nav').onclick = () => {
 if($('menu').getAttribute('aria-expanded')==='true') $('menu').click();
};
const socialLinks=[
 ['Facebook','https://www.facebook.com/profile.php?id=61595338683645'],
 ['TikTok','https://www.tiktok.com/@yinyinshenji'],
 ['YouTube','https://www.youtube.com/@%E9%AF%96%E9%AD%9ASaba%E8%AA%AA%E8%AA%AA']
];
for(const group of document.querySelectorAll('.social')){
 for(const [name,url] of socialLinks){
  const link=document.createElement('a');
  link.href=url;
  link.textContent=name;
  link.target='_blank';
  link.rel='noopener noreferrer';
  group.append(link);
 }
}
const halls=['夢幻生活館','人文藝術館','醜萌怪物館'];
function artPath(kind,id){return './assets/'+kind+'/'+id+'.webp'}
const galleryButtons=styles.map(([id,name,tone],i)=>{
 if(i%8===0){
  const heading=document.createElement('h3');
  heading.textContent=halls[i/8];
  $('gallery').append(heading);
 }
 $('styleChoice').add(new Option(name,i));
 const button=document.createElement('button');
 button.innerHTML='<div class="swatch" style="--tone:'+tone+'"><span>'+id+'</span></div>'+name;
 const img=new Image();
 img.loading='lazy';
 img.alt='';
 if(config.art.includes(id))img.src=artPath('thumb',id);
 else if(id==='01')img.src='./assets/proof/01-thumb.webp';
 else{
  img.className='sheet';
  img.style.left=-(i%4)*100+'%';
  img.style.top=-Math.floor(i%8/4)*100+'%';
  img.src=artPath('thumb',Math.floor(i/8));
 }
 button.firstChild.append(img);
 button.onclick=()=>choose(i);
 $('gallery').append(button);
 return button;
});
$('styleChoice').onchange=e=>choose(+e.target.value);
const images=new Map();
function loadImage(src){
 if(!images.has(src)){
  const img=new Image();
  img.src=src;
  images.set(src,img.decode().then(()=>img).catch(error=>{images.delete(src);throw error}));
 }
 return images.get(src);
}
function loadArt(kind,id){
 if(proof()){
  const suffix=kind==='preview'?'-preview':'';
  const paths=reviewArt(id)?['./assets/proof/01'+suffix+'.webp','./assets/proof/01-decor'+suffix+'.webp']:
    [artPath(kind,id),artPath('decor',id+suffix)];
  return Promise.all(paths.map(loadImage)).then(([bg,decor])=>({bg,decor}));
 }
 const group=Math.floor(styles.findIndex(row=>row[0]===id)/8);
 return loadImage(artPath(kind==='original'?'demo':'thumb',group));
}
function tile(c,img,index,columns,x,y,size){
 const w=img.width/columns,h=img.height/2;
 c.drawImage(img,index%columns*w+3,Math.floor(index/columns)*h+3,w-6,h-6,x,y,size,size);
}
let characters;
function ensureCharacters(){
 return loadImage(artPath('demo','characters')).then(img=>characters=img);
}
let request=0;
async function renderStyle(i){
 const ticket=++request;
 styleIndex=i;
 syncLayers();
 $('styleChoice').value=i;
 galleryButtons.forEach((button,j)=>button.setAttribute('aria-pressed',i===j));
 preview=null;
 draw();
 try{
  const img=await loadArt('preview',styles[i][0]);
  if(ticket===request){preview=img;draw()}
 }catch{$('status').textContent='預覽插畫載入失敗'}
}
function item(content,x,y,size=17,type='text'){
 return {type,content,x,y,size,font:'F04',color:'#514256'};
}
function calendar(year,month){
 const start=new Date(Date.UTC(year,month-1,1)).getUTCDay();
 const days=new Date(Date.UTC(year,month,0)).getUTCDate();
 return Array.from({length:days},(_,i)=>[i+1,(start+i)%7,Math.floor((start+i)/7)]);
}
const monthly = ()=>[4,5].includes(+template.value);
function layout(){
 const [title,...labels] = templates[template.value];
 const n=+template.value,m=+month.value;
 const items = [item(title+(monthly()?' ・ '+m+' 月':''),55,92,31),item('你的名字',430,102,16)];
 if(mode.selectedIndex===2) return [];
 if(proof()){
  const t=theme();
  Object.assign(items[0],{x:81,y:78,size:t.titleSize,color:t.ink,font:t.font});
  Object.assign(items[1],{x:87,y:138,size:15,color:t.ink,font:t.font});
 }
 const guided=mode.selectedIndex===0;
 function frame(x,y,w,h,label,rows=1,cols=1){
  items.push({...item('',x,y,100,'box'),w,h,rows,cols,theme:true});
  if(guided && label)items.push(item(label,x+13,y+13,16));
 }
 function dates(mm,x,y,cell,row,mini){
  [...'日一二三四五六'].forEach((d,i)=>items.push(item(d,x+i*cell,y,mini?11:15)));
  for(const [d,col,r] of calendar(2027,mm)){
   items.push(item(String(d),x+col*cell,y+(mini?row:38)+r*row,mini?11:15));
  }
 }
 if(proof()){
  const t=theme();
  [[70,216,480,109],[70,344,230,188],[320,344,230,188],[70,551,480,164]].forEach(([x,y,w,h],i)=>{
   frame(x,y,w,h);
   Object.assign(items.at(-1),{themeFrame:true,color:t.line});
   if(guided)items.push({...item(labels[i],x+21,y+19,t.labelSize),font:t.font,color:t.ink});
  });
 }else if(n===2){
  for(let i=0;i<12;i++){
   const x=49+i%3*177,y=153+Math.floor(i/3)*168;
   frame(x,y,166,157);
   items.push(item(i+1+' 月',x+12,y+8,14));
   dates(i+1,x+12,y+35,21,16,true);
  }
 }else if(n===4){
  frame(51,190,518,492,'',6,7);
  dates(m,60,162,74,82,false);
  frame(51,705,518,108,'本月重點');
 }else if(n===5){
  const days=calendar(2027,m);
  frame(55,165,510,19*(days.length+1),'',days.length+1,6);
  days.forEach(([d,col])=>items.push(item(d+'　'+'日一二三四五六'[col],66,169+19*d,11)));
  if(guided)for(let i=0;i<5;i++)items.push(item('習慣 '+(i+1),153+i*85,168,11));
 }else if([6,8,10,11,13,14].includes(n)){
  frame(54,165,512,640,'',16,4);
  if(guided)labels.forEach((label,i)=>items.push(item(label,64+128*i,176,14)));
 }else if([1,3].includes(n)){
  labels.forEach((label,i)=>frame(55+i%2*267,165+Math.floor(i/2)*335,244,310,label));
 }else{
  const zones=[[55,163,510,126],[55,313,244,260],[321,313,244,260],[55,597,510,218]];
  zones.forEach((zone,i)=>frame(...zone,labels[i]));
 }
 return items;
}
function save(){

 try{
  localStorage.setItem(key,JSON.stringify(state));
  localStorage.setItem('saba-style',styleIndex);
  $('status').textContent='已儲存於此裝置';
 }catch{$('status').textContent='無法儲存，請下載備份'}
}
function choose(i){
 const old=proof();
 styleIndex=i;
 try{localStorage.setItem('saba-style',i)}catch{}
 const ready=old!==proof()?openPage(i):renderStyle(i);
 save();
 return ready;
}
function openPage(current){
 $('monthLabel').hidden = !monthly();
 key = ['saba2027',template.value,mode.selectedIndex,monthly()?month.value:1].join('-');
 let draft;
 try{
  styleIndex=Number.isInteger(current)?current:Number(localStorage.getItem('saba-style'))||0;
  if(proof())key+='-garden-review';
  draft=JSON.parse(localStorage.getItem(key));
 }catch{}
 state = draft || {items:layout(),opacity:75};
 state.hiddenLayers??=[];
 if(proof())state.art??=item('花園裝飾',7,712,157,'art');
 state.art ??= item('主插畫',310,40,94,'art');
 if(state.items.some(o=>o.type==='sticker'))ensureCharacters().then(()=>draw()).catch(assetError);
 $('opacity').value=state.opacity;
 const ready=renderStyle(styleIndex);
 select(state.items.find(o=>o.type==='text'));
 return ready;
}
template.onchange=mode.onchange=month.onchange=openPage;
$('opacity').oninput=e=>{state.opacity=+e.target.value;draw();save()};
function assetError(){$('status').textContent='插畫或字型載入失敗，請重新整理'}
const layerList=()=>[state.art,...state.items];
function layerName(o,i){
 const label=o.content || (o.type==='table'||o.rows>1?'表格':'框框');
 return (i+1)+' ・ '+label.slice(0,24);
}
$('layers').onchange=e=>select(layerList()[+e.target.value]);
for(const field of ['rows','cols']){
 $(field).onchange=e=>{
  selected[field]=Math.max(1,Math.min(50,Math.round(+e.target.value)));
  select(selected);save();
 };
}
[...$('stickers').children].forEach((button,i)=>button.onclick=async()=>{
 try{
  await ensureCharacters();
  const o=item(button.textContent.slice(1),60+i*125,proof()?722:192,90,'sticker');
  o.index=i;
  state.items.push(o);select(o);save();
 }catch{assetError()}
});
function select(o){
 const layers=layerList();
 $('layers').replaceChildren(...layers.map((obj,i)=>new Option(layerName(obj,i),i)));
 $('layers').selectedIndex=layers.indexOf(o);
 $('gridOptions').hidden=!['table','box'].includes(o?.type);
 for(const field of ['rows','cols'])$(field).value=o?.[field]||(o?.type==='table'?4:1);
 $('color').hidden=['art','sticker'].includes(o?.type);
 if(o===state.art)$('remove').textContent=o.hidden?'顯示插畫':'隱藏插畫';
 else $('remove').textContent='刪除';
 selected=o;
 $('tools').disabled=!o;
 const text=o?.type==='text';
 $('content').hidden=$('font').hidden=!text;
 $('size').max=text?100:o?.type==='decor'?250:Math.min(250,Math.floor(62000/(o?.w||270)),Math.floor(87700/(o?.h||150)));
 for(const name of fields) if(o) $(name).value=name==='color' && o.theme?(proof()?theme().line:styles[styleIndex][2]):o[name];
 draw();
}
for(const name of fields) $(name).oninput=e=>{
 if(name==='color') selected.theme=false;
 selected[name]=name==='size'?+e.target.value:e.target.value;
 if(name==='content')$('layers').selectedOptions[0].textContent=layerName(selected,$('layers').selectedIndex);
 const [w,h]=measure(canvas.getContext('2d'),selected);
 selected.x=Math.max(0,Math.min(selected.x,620-w));
 selected.y=Math.max(0,Math.min(selected.y,877-h));
 draw();save();
};
$('remove').onclick=()=>{
 if(selected===state.art){selected.hidden=!selected.hidden;select(selected);save();return}
 state.items.splice(state.items.indexOf(selected),1);
 select(null);save();
};
[...$('add').children].forEach((button,i)=>button.onclick=()=>{
 const o=item(['新增文字','','','✦'][i],170,360,[22,100,100,45][i],['text','box','table','decor'][i]);
 state.items.push(o);select(o);save();
 if(!i) $('content').select();
});
function measure(c,o){
 if(['box','table'].includes(o.type)) return [(o.w||270)*o.size/100,(o.h||150)*o.size/100,[]];
 if(['art','sticker'].includes(o.type))return [o.size,o.size,[]];
 c.font=o.size+'px '+(o.font==='F04'?'F04, "Kaiti TC", "DFKai-SB", "Noto Serif CJK TC", cursive':o.font);
 const lines=[];
 for(const row of o.content.split('\n')){
  let line='';
  for(const ch of row){
   if(line && c.measureText(line+ch).width>Math.max(o.size,580-o.x)){lines.push(line);line=''}
   line+=ch;
  }
  lines.push(line);
 }
 return [Math.max(20,...lines.map(l=>c.measureText(l).width)),lines.length*o.size*1.32,lines];
}
function draw(target=canvas,art=preview){
 const c=target.getContext('2d'), tone=styles[styleIndex][2];
 c.setTransform(target.width/620,0,0,target.height/877,0,0);
 c.fillStyle='#fffefa';c.fillRect(0,0,620,877);
 const layer=state.art;
 if(proof())background(c,art);
 else if(art && !layer.hidden){
  c.save();
  c.globalAlpha=state.opacity/100;
  const {x,y,size}=layer;
   c.beginPath();c.arc(x+size/2,y+size/2,size/2,0,Math.PI*2);c.clip();
   tile(c,art,styleIndex%8,4,x,y,size);
  c.restore();
  if(target===canvas && layer===selected){
   c.strokeStyle=tone;c.strokeRect(x,y,size,size);
  }
 }
 c.textBaseline='top';
 if(proof()){
  if(enabled(5)&&mode.selectedIndex!==2)heading(c);
 }else if(mode.selectedIndex!==2){
  c.strokeStyle=tone;c.lineWidth=.8;c.strokeRect(27,27,566,823);
  c.fillStyle=tone;c.font='15px Georgia';
  c.fillText('2 0 2 7    /    '+code(+template.value),55,54);
  c.fillText('✦   S A B A',480,54);
 }
 for(const o of proof()?ordered():state.items){
  const [w,h,lines]=measure(c,o);
  c.fillStyle=c.strokeStyle=o.theme?tone:o.color;
  c.lineWidth=1;
  if(o.type==='art'){
   if(o.hidden)continue;
  }else if(proof() && plane(o)===4)panel(c,o,w,h);
  else if(o.type==='sticker'){
   if(characters){
    c.save();c.globalCompositeOperation='multiply';
    tile(c,characters,o.index,2,o.x,o.y,w);
    c.restore();
   }
  }else if(lines.length) lines.forEach((line,i)=>c.fillText(line,o.x,o.y+i*o.size*1.32));
  else{
   c.strokeRect(o.x,o.y,w,h);
   const rows=o.rows|| (o.type==='table'?4:1);
   const cols=o.cols|| (o.type==='table'?4:1);
   for(let i=1;i<cols;i++)c.fillRect(o.x+w*i/cols,o.y,1,h);
   for(let i=1;i<rows;i++)c.fillRect(o.x,o.y+h*i/rows,w,1);
  }
  if(target===canvas && o===selected){
   c.setLineDash([4,3]);c.strokeStyle='#8762bf';
   c.strokeRect(o.x-4,o.y-4,w+8,h+8);c.setLineDash([]);
  }
 }
 if(proof()){
  if(!enabled(6))return;
  framePath(c,484,820,94,30,15);
  c.fillStyle='#fff9eff0';c.fill();
 }
 const avatar=$('avatar');
 if(avatar.naturalWidth){
  c.save();c.beginPath();c.arc(501,835,11,0,Math.PI*2);c.clip();
  c.drawImage(avatar,490,824,22,22);c.restore();
 }
 c.fillStyle='#514256';c.font='12px serif';c.fillText('鯖魚說囉',518,829);
}
function point(e){
 const r=canvas.getBoundingClientRect();
 return [(e.clientX-r.left)*620/r.width,(e.clientY-r.top)*877/r.height];
}
canvas.onpointerdown=e=>{
 const [x,y]=point(e);
 const hit=(proof()?ordered():layerList()).reverse().find(o=>{
  if(o.hidden)return false;
  const [w,h]=measure(canvas.getContext('2d'),o);
  const a=x-o.x,b=y-o.y;
  return a>=-7 && b>=-7 && a<=w+7 && b<=h+7 &&
    (o.type!=='box'||Math.min(a,b,w-a,h-b)<10);
 });
 select(hit);
 if(hit){canvas.setPointerCapture(e.pointerId);drag=[x-hit.x,y-hit.y]}
};
canvas.onpointermove=e=>{
 if(!drag)return;
 const [x,y]=point(e);
 selected.x=Math.max(0,Math.min(580,x-drag[0]));
 const [w,h]=measure(canvas.getContext('2d'),selected);
 selected.x=Math.max(0,Math.min(620-w,selected.x));
 selected.y=Math.max(0,Math.min(877-h,y-drag[1]));
 draw();
};
canvas.onpointerup=canvas.onpointercancel=()=>{drag=null;save()};
// Single A4 page with one embedded 300 dpi JPEG. Offsets count bytes.
function makePDF(jpeg){
 const parts=[], offsets=[0];
 let length=0;
 function write(chunk){parts.push(chunk);length+=typeof chunk==='string'?chunk.length:chunk.size}
 function object(id,body,stream){
  offsets[id]=length;
  write(id+' 0 obj\n<< '+body);
  if(stream){
   write(' /Length '+(stream.size||stream.length)+' >>\nstream\n');
   write(stream);write('\nendstream');
  }else write(' >>');
  write('\nendobj\n');
 }
 write('%PDF-1.4\n');
 object(1,'/Type /Catalog /Pages 2 0 R');
 object(2,'/Type /Pages /Kids [3 0 R] /Count 1');
 object(3,'/Type /Page /Parent 2 0 R /MediaBox [0 0 595.276 841.89] /Resources << /XObject << /Art 4 0 R >> >> /Contents 5 0 R');
 object(4,'/Type /XObject /Subtype /Image /Width 2480 /Height 3508 /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode',jpeg);
 object(5,'','q 595.276 0 0 841.89 0 0 cm /Art Do Q');
 const start=length;
 write('xref\n0 6\n0000000000 65535 f \n');
 offsets.slice(1).forEach(n=>write(String(n).padStart(10,'0')+' 00000 n \n'));
 write('trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n'+start+'\n%%EOF');
 return new Blob(parts,{type:'application/pdf'});
}
const fontReady=config.font?new FontFace('F04','url('+config.font+')').load().then(font=>{
 document.fonts.add(font);$('font').options[0].text='F04 童話手寫體';draw();
}):Promise.resolve();
async function output(kind){

 try{
  await fontReady;
  if(state.items.some(o=>{
   const [w,h]=measure(canvas.getContext('2d'),o);
   return o.x+w>620.01 || o.y+h>877.01;
  })){
   $('status').textContent='內容超出紙張，請縮小或分段後再輸出';
   return;
  }
  await $('avatar').decode();
  if(state.items.some(o=>o.type==='sticker'))await ensureCharacters();
  const version=request;
  const id=styles[styleIndex][0], art=await loadArt('original',id);
  if(version!==request)return;
  const page=document.createElement('canvas');
  page.width=2480;page.height=3508;
  draw(page,art);
  const blob=await new Promise(resolve=>page.toBlob(resolve,kind==='pdf'?'image/jpeg':'image/png',.97));
  if(!blob)throw Error();
  const url=URL.createObjectURL(kind==='pdf'?makePDF(blob):blob);
  setTimeout(()=>URL.revokeObjectURL(url),120000);
  if(kind==='print'){
   $('paper').src=url;await $('paper').decode();
   explicitPrint=true;
   window.print();
  }else{
   const link=document.createElement('a');
   link.download='Saba-2027-'+code(+template.value)+'.'+kind;
   link.href=url;document.body.append(link);link.click();link.remove();
  }
 }catch{$('status').textContent='輸出失敗，請檢查原圖或裝置記憶體'}
}
let reminded=false;
try{reminded=sessionStorage.getItem('saba-reminder')==='1'}catch{}
for(const kind of ['png','pdf','print']) $(kind).onclick=()=>{
 if(reminded || kind==='print')return output(kind);
 reminded=true;
 try{sessionStorage.setItem('saba-reminder','1')}catch{}
 $('continue').textContent='直接下載 '+kind.toUpperCase();
 $('continue').onclick=()=>{$('reminder').close();output(kind)};
 $('reminder').showModal();
};
$('cancel').onclick=()=>$('reminder').close();
openPage();
$('avatar').decode().then(()=>draw()).catch(assetError);
fontReady.catch(assetError);

let explicitPrint=false;
window.addEventListener('beforeprint',()=>{
 if(explicitPrint)return;
 const page=document.createElement('canvas');
 page.width=2480;page.height=3508;
 draw(page);
 $('paper').src=page.toDataURL();
});
window.addEventListener('afterprint',()=>{explicitPrint=false});
