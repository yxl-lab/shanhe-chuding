'use strict';
const $ = selector => document.querySelector(selector);
const icon = name => '<svg aria-hidden="true"><use href="#' + name + '"/></svg>';
const pad = n => String(n).padStart(2,'0');
const clock = s => pad(Math.floor(s / 60)) + ':' + pad(Math.floor(s % 60));
const releases = 'https://github.com/yxl-lab/shanhe-chuding/releases/download/v8.0.0/';
const viewer = $('#viewer'), sky = $('#sky'), stage = $('#stage'), controls = $('#controls');
const shots = [
  [684,'东掖门石道'],[1070,'券洞'],[1210,'内金水桥'],[1308,'桥下水光'],
  [1464,'莲瓣望柱'],[1980,'奉天殿'],[2748,'三殿屋脊'],[3216,'山脊与林冠']
];
const passes = [['solid','灰模'],['normal','法线'],['shine','高光 ×4'],['sun','直射光']];
const chapters = [[0,'石础与木柱'],[20,'应天府的清晨'],[44,'内金水桥'],[64,'入朝'],[78,'奉天殿'],[109,'三殿与御道'],[127,'六百年后的南京']];
const groups = [['概念图',1,6],['概念与定版',7,12],['制作手记',13,20]];
const titles = ['山河初定','银杏与石础','沿石道入朝','门内见五桥','奉天殿檐下','宫城与远山','今日明故宫','一片银杏叶','走进东掖门','门内见五桥','从彩画到斗拱','从午门望向钟山','中山东路穿过殿庭','石道上的冷与暖','奉天殿迎光','三殿的屋脊','桥下的碎金','石础变朱柱','第一次看见整座大殿','同一座城的两个清晨','从灰模到定版'];
const files = n => 'album/' + pad(n) + (n <= 6 ? '.png' : '.jpg');
let animated = !matchMedia('(prefers-reduced-motion: reduce)').matches && !navigator.connection?.saveData;
let onScreen = true;
function animate() {
  if (!animated || !onScreen || viewer.open || document.hidden) { sky.pause(); return; }
  if (!sky.getAttribute('src')) sky.src = 'media/reveal.mp4';
  sky.muted = true;
  sky.play().catch(() => {});
}
function playState() {
  $('#motion').innerHTML = icon(sky.paused ? 'play' : 'pause');
  $('#motion').setAttribute('aria-label',(sky.paused ? '播放' : '暂停') + '背景动画');
}
sky.onplay = sky.onpause = playState;
sky.ontimeupdate = () => { $('.track i').style.transform = 'scaleX(' + sky.currentTime / (sky.duration || 10) + ')'; };
$('#motion').onclick = () => { animated = sky.paused; animate(); };
document.addEventListener('visibilitychange',animate);
new IntersectionObserver(([event]) => { onScreen = event.isIntersecting; animate(); }).observe($('#home'));
function menu(open) {
  $('#nav').classList.toggle('open',open);
  $('#hamburger').setAttribute('aria-expanded',open);
  $('#hamburger').innerHTML = icon(open ? 'x' : 'menu');
}
$('#hamburger').onclick = () => menu(!$('#nav').classList.contains('open'));
document.addEventListener('click', e => { if (!e.composedPath().includes($('#hamburger')) && $('#nav').classList.contains('open')) menu(false); });

function buttons(container,labels,select) {
  const parent = $(container);
  labels.forEach((label,i) => {
    const button = document.createElement('button');
    button.innerHTML = label;
    button.onclick = () => select(i);
    parent.append(button);
  });
}
function pressed(container,active) {
  [...$(container).children].forEach((b,i) => b.setAttribute('aria-pressed',i===active));
}
let angle = 5, mode = 0;
function compare() {
  const [frame,name] = shots[angle], [pass,label] = passes[mode];
  const suffix = '_' + pad(angle+1) + '.jpg';
  $('#finished').src = 'stills/film' + suffix;
  $('#finished').alt = name+'成片';
  $('#before').src = 'stills/' + pass + suffix;
  $('#before').alt = name+label;
  $('#mode').textContent = label;
  $('#at').textContent = clock(frame / 24) + ':' + pad(frame % 24);
  $('#view').textContent = name;
  $('#jump').href = '#watch-' + frame/24;
  $('#divider').setAttribute('aria-label',name+'，调整'+label+'与成片的分界线');
  pressed('#angles',angle);
  pressed('#passes',mode);
}
buttons('#passes',passes.map(p=>p[1]),i=>{mode=i;compare();});
buttons('#angles',shots.map((s,i)=>'<img loading="lazy" alt="'+s[1]+'" title="'+s[1]+'" src="stills/film_'+pad(i+1)+'.jpg">'),i=>{angle=i;compare();});
$('#divider').oninput = e => {
  $('#split').style.setProperty('--cut',e.target.value+'%');
  $('#mode').hidden = e.target.value < 24;
  $('.tag.right').hidden = e.target.value > 80;
};
compare();

function gallery(i) {
  pressed('#groups',i);
  const [,start,end] = groups[i];
  const grid = $('#grid');
  grid.classList.toggle('vertical',i>0);
  grid.replaceChildren();
  for (let n=start;n<=end;n++) {
    const a = document.createElement('a');
    a.className = 'card';
    a.href = '#album-'+pad(n);
    a.innerHTML = '<div><img loading="lazy" src="thumb/'+pad(n)+'.jpg" alt="'+titles[n]+'">'+(n===20?icon('play'):'')+'</div>'+
        '<span><small>'+pad(n)+'</small>'+titles[n]+icon('go')+'</span>';
    grid.append(a);
  }
}
buttons('#groups',groups.map(([name,start,end])=>name+' <small>'+pad(end-start+1)+'</small>'),gallery);
gallery(0);

let item = 0, originHash = '', originButton, localEntry = false;
const route = /^#(?:watch(?:-([0-9.]+))?|album-(0[1-9]|1\d|20))$/;
function clearStage() {
  const movie = stage.querySelector('video');
  if (movie) { movie.pause(); movie.removeAttribute('src'); movie.load(); }
  stage.replaceChildren();
  controls.replaceChildren();
  stage.scrollTo(0,0);
}
function screen(n,seconds) {
  const movie = document.createElement('video');
  movie.playsInline = movie.controls = true;
  movie.preload = 'metadata';
  movie.setAttribute('aria-label',titles[n]);
  movie.poster = n ? 'thumb/20.jpg' : 'media/poster.jpg';
  movie.src = n ? 'media/study.mp4' : 'media/film.mp4';
  stage.append(movie);
  if (!n) {
    const row = document.createElement('div');
    row.className = 'chapters';
    controls.append(row);
    chapters.forEach(([t,title])=>{
      const button = document.createElement('button');
      button.innerHTML = '<small>'+clock(t)+'</small>'+title;
      button.onclick = () => {
        movie.currentTime = t;
        movie.play().catch(()=>{});
        history.replaceState(history.state,'','#watch-'+t);
      };
      row.append(button);
    });
    let active = -1;
    movie.ontimeupdate = () => {
      const current = chapters.filter(([t])=>t<=movie.currentTime).length-1;
      if (current===active) return;
      active=current;
      [...row.children].forEach((button,i)=>button.setAttribute('aria-current',i===current));
      const button = row.children[current];
      if(button) row.scrollLeft = button.offsetLeft-row.offsetLeft-row.clientWidth/2+button.offsetWidth/2;
    };
    if(seconds) movie.currentTime = Math.min(149.95,seconds);
  }
  movie.play().catch(()=>{ /* Native controls remain available on mobile. */ });
}
function browse(direction) {
  if(!item) return;
  const next = (item-1+direction+20)%20+1;
  history.replaceState(history.state,'','#album-'+pad(next));
  show();
}
function show() {
  const matched = location.hash.match(route);
  if(!matched) {
    if(viewer.open) {
      clearStage();
      viewer.close();
      originButton?.focus({preventScroll:true});
      animate();
    }
    localEntry=false;
    return;
  }
  clearStage();
  if(!viewer.open) viewer.showModal();
  sky.pause();
  item=Number(matched[2])||0;
  const video = item===0 || item===20;
  $('#caption').textContent = (item?pad(item)+'　':'')+titles[item];
  const link = $('#save');
  link.href = video ? releases+(item ? 'shanhe-study.mp4' : 'shanhe-4k-zh.mp4') : files(item);
  $('#save span').textContent = video ? (item ? '下载原片' : '下载 4K') : '下载原图';
  link.setAttribute('aria-label',$('#save span').textContent);
  if(video) link.removeAttribute('download');
  else link.download=pad(item)+'_'+titles[item]+(item<=6?'.png':'.jpg');
  if(video) screen(item,Number(matched[1])||0);
  else {
    const image = new Image();
    image.src=link.href;
    image.alt=titles[item];
    image.title='点击放大或缩小';
    image.onclick = () => {image.classList.toggle('zoom');stage.scrollTo((stage.scrollWidth-stage.clientWidth)/2,0);};
    stage.append(image);
  }
  if(item) {
    controls.innerHTML='<button class="circle previous" aria-label="上一件">'+icon('arr')+'</button><span>'+pad(item)+' / 20</span><button class="circle" aria-label="下一件">'+icon('arr')+'</button>';
    controls.firstElementChild.onclick=()=>browse(-1);
    controls.lastElementChild.onclick=()=>browse(1);
  }
}
function closeViewer() {
  if(localEntry) { history.back(); return; }
  const target=originHash || (item ? '#album' : '#home');
  if(item) gallery(item<=6?0:item<=12?1:2);
  history.replaceState(null,'',target);
  show();
  if(target==='#album') $('#album').scrollIntoView({behavior:'instant'});
}
document.addEventListener('click', e => {
  const anchor=e.target.closest('a');
  if(!anchor || !route.test(anchor.getAttribute('href')) || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  e.preventDefault();
  originButton=anchor;
  originHash=location.hash;
  localEntry=true;
  history.pushState({viewer:true},'',anchor.hash);
  show();
});
$('.close').onclick=closeViewer;
viewer.oncancel=e=>{e.preventDefault();closeViewer();};
document.addEventListener('keydown',e=>{
  if(e.key==='Escape') menu(false);
  if(!viewer.open||!item||e.target.tagName==='VIDEO') return;
  if(e.key==='ArrowRight') browse(1);
  if(e.key==='ArrowLeft') browse(-1);
});
window.addEventListener('hashchange',show);
show();
