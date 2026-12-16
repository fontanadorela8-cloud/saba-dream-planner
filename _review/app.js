'use strict';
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
setupPlanes();
for(const story of stories)$('story').add(new Option(story.name,story.id));
$('story').onchange=()=>{renderStyle(styleIndex);save()};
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
const galleryButtons=styles.map(([id,name,tone],i)=>{
 if(i%8===0){
  const heading=document.createElement('h3');
  heading.textContent=halls[i/8];
  $('gallery').append(heading);
 }
 $('styleChoice').add(new Option(name,i));
 const button=document.createElement('button');
 button.innerHTML='<div class="swatch" style="--tone:'+tone+'"><span>'+id+'</span></div>'+name;
 button.firstChild.textContent=id;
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
  if(images.size>=5)images.delete(images.keys().next().value);
  images.set(src,img.decode().then(()=>img).catch(error=>{images.delete(src);throw error}));
 }
 return images.get(src);
}
function loadArt(kind,pair){
 if(!inventory.art[pair])return Promise.resolve(null);
 const url=assetURL(kind+'/'+pair+'.webp');
 if(kind==='preview')return loadImage(url);
 const img=new Image();img.src=url;
 return img.decode().then(()=>img);
}
function syncThumbs(){
 galleryButtons.forEach((btn,i)=>{
  const id=styles[i][0], pair=pairId(id,$('story').value);
  const face=btn.firstChild;
  if(face.dataset.pair===pair)return;
  face.dataset.pair=pair;face.textContent=id;
  if(!inventory.art[pair])return;
  const img=new Image();img.loading='lazy';img.alt='';img.src=assetURL('thumb/'+pair+'.webp');
  face.append(img);
 });
}
function tile(c,img,index,columns,x,y,size){
 const w=img.width/columns,h=img.height/2;
 c.drawImage(img,index%columns*w+3,Math.floor(index/columns)*h+3,w-6,h-6,x,y,size,size);
}
let characters;
function ensureCharacters(){
 return loadImage(assetURL('demo/characters.webp')).then(img=>characters=img);
}
let request=0;
async function renderStyle(i){
 const ticket=++request;
 styleIndex=i;
 syncLayers();syncThumbs();
 $('styleChoice').value=i;
 galleryButtons.forEach((button,j)=>button.setAttribute('aria-pressed',i===j));
 preview=null;
 draw();
 try{
  const img=await loadArt('preview',currentPair());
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
 const items=[item(title+(monthly()?' ・ '+m+' 月':''),36,50,30),item('你的名字',462,60,16)];
 if(mode.selectedIndex===2)return [];
 const guided=mode.selectedIndex===0;
 function frame(x,y,w,h,label,rows=1,cols=1){
  items.push({...item('',x,y,100,'box'),w,h,rows,cols,theme:true,themeFrame:true});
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
 // Map the template body into the top portion, leaving the landscape unobstructed.
 const bodyTop=150, scaleY=.94;
 for(const o of items.slice(2)){
  o.x=30+(o.x-49)*560/520;
  o.y=103+(o.y-bodyTop)*scaleY;
  if(o.w)o.w*=560/520;
  if(o.h)o.h*=scaleY;
 }
 for(const o of items)if(o.type==='text')o.themeText=true;
 return items;
}
function save(){

 try{
  localStorage.setItem(key,JSON.stringify(state));
  localStorage.setItem('saba-style',styleIndex);
  localStorage.setItem('saba-story',$('story').value);
  $('status').textContent='已儲存於此裝置';
 }catch{$('status').textContent='無法儲存，請下載備份'}
}
function choose(i){
 const ready=renderStyle(i);
 save();return ready;
}
function openPage(){
 $('monthLabel').hidden=!monthly();
 key=['saba-four',template.value,mode.selectedIndex,monthly()?month.value:1].join('-');
 let draft;
 try{
  const saved=Number(localStorage.getItem('saba-style'));
  if(styles[saved])styleIndex=saved;
  const story=localStorage.getItem('saba-story');
  if(stories.some(s=>s.id===story))$('story').value=story;
  draft=JSON.parse(localStorage.getItem(key));
 }catch{}
 state=draft||{items:layout(),opacity:100,hiddenLayers:[]};
 if(state.items.some(o=>o.type==='sticker'))ensureCharacters().then(()=>draw()).catch(assetError);
 $('opacity').value=state.opacity;
 const ready=renderStyle(styleIndex);
 select(state.items.find(o=>o.type==='text'));
 return ready;
}
template.onchange=mode.onchange=month.onchange=openPage;
$('opacity').oninput=e=>{state.opacity=+e.target.value;draw();save()};
function assetError(){$('status').textContent='插畫或字型載入失敗，請重新整理'}
const layerList=()=>state.items;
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
  const o=item(button.textContent.slice(1),60+i*125,738,90,'sticker');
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
 $('color').hidden=o?.type==="sticker";
 $('remove').textContent='刪除';
 selected=o;
 $('tools').disabled=!o;
 const text=o?.type==='text';
 $('content').hidden=$('font').hidden=!text;
 $('size').max=text?100:o?.type==='decor'?250:Math.min(250,Math.floor(62000/(o?.w||270)),Math.floor(87700/(o?.h||150)));
 for(const name of fields) if(o) $(name).value=name==='color' && (o.theme||o.themeText)?(o.theme?theme().line:theme().ink):o[name];
 draw();
}
for(const name of fields) $(name).oninput=e=>{
 if(name==='color')selected.theme=selected.themeText=false;
 selected[name]=name==='size'?+e.target.value:e.target.value;
 if(name==='content')$('layers').selectedOptions[0].textContent=layerName(selected,$('layers').selectedIndex);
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
 if(o.type==="sticker")return [o.size,o.size,[]];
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
let brandLogo=null;
function draw(target=canvas,art=preview){
 const c=target.getContext('2d');
 c.setTransform(target.width/620,0,0,target.height/877,0,0);
 paintPage(c,art,brandLogo,target===canvas);
}
function point(e){
 const r=canvas.getBoundingClientRect();
 return [(e.clientX-r.left)*620/r.width,(e.clientY-r.top)*877/r.height];
}
canvas.onpointerdown=e=>{
 const [x,y]=point(e);
 const hit=ordered().reverse().find(o=>{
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
const logoReady=inventory.logo?loadImage(assetURL('brand/logo.png')).then(img=>{
 brandLogo=img;$('avatar').src=img.src;$('avatar').hidden=false;draw();
}):Promise.resolve();
const fontReady=inventory.font?new FontFace('F04','url('+assetURL('fonts/F04.woff2')+')').load().then(font=>{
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
  await logoReady;
  if(state.items.some(o=>o.type==='sticker'))await ensureCharacters();
  const version=request;
  const art=await loadArt('original',currentPair());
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
logoReady.catch(assetError);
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
