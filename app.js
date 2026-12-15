'use strict';
const config = { art: [], sponsor: '', qr: '', showQR: false };
const styles = [
 ['01','夢幻花園','#bb849d','❀'],['02','星空童話','#484874','☾'],
 ['03','法式浪漫','#ce9181','⚜'],['04','森林療癒','#64877b','♧'],
 ['11','復古金色藝術','#ad844d','✵'],['13','都會知性女子','#856580','◇'],
 ['09','北歐慢生活','#94acbe','❄'],['14','世界旅行手札','#99705e','✈']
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
if(config.sponsor){
 const link = document.createElement('a');
 link.href = config.sponsor;
 link.textContent = '前往方格子贊助 →';
 $('donate').replaceChildren(link);
 if(config.showQR && config.qr){
  const qr = new Image();
  qr.src = config.qr;
  qr.alt = '方格子贊助 QR Code';
  $('donate').append(qr);
 }
}
function artPath(kind,id){return './assets/'+kind+'/'+id+'.webp'}
styles.forEach(([id,name,tone,icon],i)=>{
 const button = document.createElement('button');
 button.innerHTML = '<div class="swatch" style="--tone:'+tone+'">'+icon+'<span>'+id+'</span></div>'+name;
 if(config.art.includes(id)){
  const img = new Image();
  img.loading = 'lazy';
  img.src = artPath('thumb',id);
  img.alt = id;
  button.firstChild.append(img);
 }
 button.onclick = ()=>{choose(i); save()};
 $('gallery').append(button);
});
async function loadArt(kind,id){
 if(!config.art.includes(id)) return null;
 const img = new Image();
 img.src = artPath(kind,id);
 await img.decode();
 return img;
}
async function choose(i){
 styleIndex = i;
 [...$('gallery').children].forEach((button,j)=>button.setAttribute('aria-pressed',i===j));
 preview = null;
 draw();
 try{
  const img = await loadArt('preview',styles[i][0]);
  if(styleIndex===i){preview=img; draw()}
 }catch{$('status').textContent='預覽插畫載入失敗'}
}
function item(content,x,y,size=17,type='text'){
 return {type,content,x,y,size,font:'serif',color:'#514256'};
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
 if(n===2){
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
function openPage(){
 $('monthLabel').hidden = !monthly();
 key = ['saba2027',template.value,mode.selectedIndex,monthly()?month.value:1].join('-');
 let draft;
 try{
  draft=JSON.parse(localStorage.getItem(key));
  styleIndex=Number(localStorage.getItem('saba-style'))||0;
 }catch{}
 state = draft || {items:layout(),opacity:75};
 $('opacity').value=state.opacity;
 choose(styleIndex);
 select(state.items.find(o=>o.type==='text'));
}
template.onchange=mode.onchange=month.onchange=openPage;
$('opacity').oninput=e=>{state.opacity=+e.target.value;draw();save()};
function select(o){
 selected=o;
 $('tools').disabled=!o;
 const text=o?.type==='text';
 $('content').hidden=$('font').hidden=!text;
 $('size').max=text?100:o?.type==='decor'?250:Math.min(250,Math.floor(62000/(o?.w||270)),Math.floor(87700/(o?.h||150)));
 for(const name of fields) if(o) $(name).value=name==='color' && o.theme?styles[styleIndex][2]:o[name];
 draw();
}
for(const name of fields) $(name).oninput=e=>{
 if(name==='color') selected.theme=false;
 selected[name]=name==='size'?+e.target.value:e.target.value;
 const [w,h]=measure(canvas.getContext('2d'),selected);
 selected.x=Math.max(0,Math.min(selected.x,620-w));
 selected.y=Math.max(0,Math.min(selected.y,877-h));
 draw();save();
};
$('remove').onclick=()=>{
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
 c.font=o.size+'px '+o.font;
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
 if(art){
  c.globalAlpha=state.opacity/100;
  c.drawImage(art,0,0,620,877);
  c.globalAlpha=1;
 }
 c.textBaseline='top';
 if(mode.selectedIndex!==2){
  c.strokeStyle=tone;c.lineWidth=.8;c.strokeRect(27,27,566,823);
  c.fillStyle=tone;c.font='15px Georgia';
  c.fillText('2 0 2 7    /    '+code(+template.value),55,54);
  c.fillText('✦   S A B A',480,54);
 }
 for(const o of state.items){
  const [w,h,lines]=measure(c,o);
  c.fillStyle=c.strokeStyle=o.theme?tone:o.color;
  c.lineWidth=1;
  if(lines.length) lines.forEach((line,i)=>c.fillText(line,o.x,o.y+i*o.size*1.32));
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
}
function point(e){
 const r=canvas.getBoundingClientRect();
 return [(e.clientX-r.left)*620/r.width,(e.clientY-r.top)*877/r.height];
}
canvas.onpointerdown=e=>{
 const [x,y]=point(e);
 const hit=[...state.items].reverse().find(o=>{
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
async function output(kind){
 try{
  if(state.items.some(o=>{
   const [w,h]=measure(canvas.getContext('2d'),o);
   return o.x+w>620.01 || o.y+h>877.01;
  })){
   $('status').textContent='內容超出紙張，請縮小或分段後再輸出';
   return;
  }
  const id=styles[styleIndex][0], art=await loadArt('original',id);
  if(id!==styles[styleIndex][0])return;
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
for(const kind of ['png','pdf','print']) $(kind).onclick=()=>output(kind);
openPage();

let explicitPrint=false;
window.addEventListener('beforeprint',()=>{
 if(explicitPrint)return;
 const page=document.createElement('canvas');
 page.width=2480;page.height=3508;
 draw(page);
 $('paper').src=page.toDataURL();
});
window.addEventListener('afterprint',()=>{explicitPrint=false});
