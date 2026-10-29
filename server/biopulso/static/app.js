'use strict';
const $ = s => document.querySelector(s);
let token = '', profiles = [], nodes = [], selected = null, trapImage = null, dragStart = null;
const trapThresholdLabel = document.createElement('label');
trapThresholdLabel.textContent='Revisar trampa a partir de ocupación (%)';
const trapThresholdInput=document.createElement('input');
trapThresholdInput.type='number';trapThresholdInput.name='trap_review_pct';trapThresholdInput.min='1';trapThresholdInput.max='60';trapThresholdInput.step='0.1';
trapThresholdLabel.append(trapThresholdInput);
$('#settings-form').insertBefore(trapThresholdLabel,$('#settings-form button'));
$('#detail-dialog').addEventListener('close',()=>{trapImage=null;dragStart=null;});
const statusNames = {no_data:'Sin datos',stale:'Sin conexión reciente',review:'Para revisar',observing:'Observando'};
function message(text) { $('#message').textContent=text; $('#message').hidden=!text; }
async function api(path, options={}) {
  const headers = {...options.headers, Authorization:`Bearer ${token}`};
  if(options.body && typeof options.body==='string') headers['Content-Type']='application/json';
  const r=await fetch(`/api/v1${path}`, {...options,headers});
  if(!r.ok) { const b=await r.json().catch(()=>({detail:r.statusText})); throw new Error(typeof b.detail==='string'?b.detail:JSON.stringify(b.detail)); }
  return options.raw?r.blob():r.json();
}
function el(tag,cls,text) { const e=document.createElement(tag); if(cls)e.className=cls; if(text!==undefined)e.textContent=text; return e; }
function metric(label,value,unit) { const box=el('div','metric');box.append(el('span','',label));const strong=el('strong','',value===null||value===undefined?'—':Number(value).toFixed(1));if(value!==null&&value!==undefined)strong.append(el('small','',unit));box.append(strong);return box; }
function ago(date) { if(!date)return 'Esperando primera lectura';const minutes=Math.max(0,Math.floor((Date.now()-Date.parse(date))/60000));return minutes<1?'Actualizado ahora':minutes<60?`Hace ${minutes} min`:`Hace ${Math.floor(minutes/60)} h`; }
function render() {
  $('#nodes').replaceChildren();$('#node-count').textContent=`/ ${nodes.length}`;$('#empty').hidden=!!nodes.length;
  $('#stat-nodes').textContent=nodes.length;$('#stat-recent').textContent=nodes.filter(n=>!['no_data','stale'].includes(n.observation.status)).length;$('#stat-review').textContent=nodes.filter(n=>n.observation.status!=='observing'||(n.trap&&n.trap.status!=='ok')).length;
  for(const n of nodes) {
    const card=el('article','card'),art=el('div',`plant-art ${n.kind}`);art.append(el('span','plant-symbol',n.kind==='camera'?'▧':'❧'));const meta=el('div');meta.append(el('p','kind',n.kind==='camera'?'CÁMARA DE TRAMPA':'SENSOR DE SUELO'));meta.append(el('span',`badge ${n.observation.status}`,statusNames[n.observation.status]));art.append(meta);card.append(art);
    const content=el('div','card-content');content.append(el('h3','',n.label));content.append(el('div','node-id',n.node_id));const metrics=el('div','metrics');
    if(n.kind==='sensor') {const r=n.latest||{};metrics.append(metric('HUMEDAD RELATIVA',r.soil_moisture_pct,'%'),metric('SUELO',r.soil_temp_c,'°C'),metric('LUZ VISIBLE',r.illuminance_lux,'lx'),metric('HUMEDAD DEL AIRE',r.air_humidity_pct,'%'));}
    else {metrics.append(metric('SUPERFICIE OCUPADA',n.trap?.coverage_pct,'%'));metrics.append(el('p','muted',n.trap?.status==='ok'?'Ocupación visual, incluye manchas.':n.trap?.reason||'Esperando fotografía de referencia.'));}
    content.append(metrics);content.append(el('p','card-message',n.observation.messages.join(' · ')));card.append(content);const bottom=el('div','card-bottom');bottom.append(el('span','',ago(n.latest?.received_at||n.trap?.received_at)));const btn=el('button','quiet','Ver detalle ↗');btn.addEventListener('click',()=>openDetail(n).catch(e=>message(e.message)));bottom.append(btn);card.append(bottom);$('#nodes').append(card);
  }
  $('#last-update').textContent=`Última consulta ${new Date().toLocaleTimeString('es-ES',{hour:'2-digit',minute:'2-digit'})}`;
}
async function refresh(){nodes=await api('/nodes');render();$('#connection').textContent='● Servidor conectado';}
$('#login-form').addEventListener('submit',async e=>{e.preventDefault();token=$('#token').value.trim();try{profiles=await api('/profiles');for(const id of ['create-profile','detail-profile']){$('#'+id).replaceChildren(...profiles.map(p=>{const o=el('option','',p.name);o.value=p.id;return o;}));}await refresh();$('#token').value='';$('#login').hidden=true;$('#workspace').hidden=false;$('#add-node').hidden=false;$('#logout').hidden=false;message('');}catch(err){token='';message(err.message);}});
$('#logout').addEventListener('click',()=>location.reload());
$('#refresh').addEventListener('click',()=>refresh().catch(e=>message(e.message)));
$('#add-node').addEventListener('click',()=>{$('#create-form').reset();$('#create-form').hidden=false;$('#new-token').hidden=true;$('#node-token').value='';$('#create-dialog').showModal();});
document.querySelectorAll('.close').forEach(b=>b.addEventListener('click',()=>b.closest('dialog').close()));
$('#create-form').addEventListener('submit',async e=>{e.preventDefault();const body=Object.fromEntries(new FormData(e.target));if(!body.parent_node_id)delete body.parent_node_id;try{const r=await api('/nodes',{method:'POST',body:JSON.stringify(body)});$('#create-form').hidden=true;$('#node-token').value=r.token;$('#new-token').hidden=false;await refresh();}catch(err){message(err.message);$('#create-dialog').close();}});
function drawHistory(readings) {
  const canvas=$('#history'),c=canvas.getContext('2d'),w=canvas.width,h=canvas.height;c.clearRect(0,0,w,h);c.fillStyle='#fff';c.fillRect(0,0,w,h);c.font='11px Segoe UI';
  for(let v=0;v<=100;v+=25){const y=15+(100-v)*(h-35)/100;c.strokeStyle='#e7ece2';c.beginPath();c.moveTo(35,y);c.lineTo(w-12,y);c.stroke();c.fillStyle='#819077';c.fillText(`${v}%`,2,y+3);}
  const data=[...readings].reverse();let active=false;c.strokeStyle='#4a7956';c.lineWidth=2;c.beginPath();data.forEach((r,i)=>{if(r.soil_moisture_pct===null){active=false;return;}const x=38+i*(w-55)/Math.max(1,data.length-1),y=15+(100-r.soil_moisture_pct)*(h-35)/100;if(active)c.lineTo(x,y);else c.moveTo(x,y);active=true;});c.stroke();
  if(data.length===1&&data[0].soil_moisture_pct!==null){c.fillStyle='#4a7956';c.beginPath();c.arc(38,15+(100-data[0].soil_moisture_pct)*(h-35)/100,3,0,Math.PI*2);c.fill();}
  $('#history-caption').textContent=data.length?`${data.length} lecturas por orden de recepción. De ${new Date(data[0].received_at).toLocaleString('es-ES')} a ${new Date(data.at(-1).received_at).toLocaleString('es-ES')}. Escala horizontal por muestra; los huecos indican datos ausentes.`:'Sin historial todavía.';
}
async function openDetail(n){
  selected=n;$('#detail-id').textContent=n.node_id;$('#detail-title').textContent=n.label;
  $('#profile-guidance').textContent=profiles.find(p=>p.id===n.profile_id)?.guidance||'';
  const f=$('#settings-form');
  for(const k of ['label','profile_id','moisture_low','moisture_high','trap_review_pct'])f.elements[k].value=n[k]??'';
  trapThresholdLabel.hidden=n.kind!=='camera';f.querySelector('.two').hidden=n.kind!=='sensor';
  $('#history-block').hidden=n.kind!=='sensor';$('#trap-block').hidden=n.kind!=='camera';$('#lab-form').hidden=n.kind!=='sensor';
  $('#lab-form').reset();const d=new Date();d.setMinutes(d.getMinutes()-d.getTimezoneOffset());
  $('#lab-form').elements.measured_at.value=d.toISOString().slice(0,16);
  $('#lab-latest').textContent=n.lab?`Última: pH ${n.lab.ph??'—'}, EC ${n.lab.ec_us_cm??'—'} µS/cm · ${n.lab.method} · ${n.lab.measured_at}`:'Sin medidas manuales.';
  $('#detail-dialog').showModal();
  if(n.kind==='sensor')drawHistory(await api(`/nodes/${n.node_id}/readings`));
  else {
    $('#roi-form').reset();trapImage=null;
    $('#trap-canvas').getContext('2d').clearRect(0,0,$('#trap-canvas').width,$('#trap-canvas').height);
    $('#trap-result').textContent=n.trap?`${n.trap.status}: ${n.trap.reason} · ${n.trap.coverage_pct??'—'} %`:'Sin imagen';
    if(n.trap)await loadTrap();
  }
}
$('#settings-form').addEventListener('submit',async e=>{
  e.preventDefault();const f=new FormData(e.target),body={label:f.get('label'),profile_id:f.get('profile_id')};
  if(selected.kind==='camera')body.trap_review_pct=Number(f.get('trap_review_pct'));
  else for(const k of ['moisture_low','moisture_high'])body[k]=f.get(k)===''?null:Number(f.get(k));
  try{await api(`/nodes/${selected.node_id}`,{method:'PATCH',body:JSON.stringify(body)});await refresh();$('#detail-dialog').close();message('Ajustes guardados.');}
  catch(err){message(err.message);$('#detail-dialog').close();}
});
$('#lab-form').addEventListener('submit',async e=>{e.preventDefault();const f=new FormData(e.target),body={method:f.get('method'),measured_at:new Date(f.get('measured_at')).toISOString(),ph:f.get('ph')===''?null:Number(f.get('ph')),ec_us_cm:f.get('ec_us_cm')===''?null:Number(f.get('ec_us_cm'))};try{await api(`/nodes/${selected.node_id}/lab`,{method:'POST',body:JSON.stringify(body)});await refresh();$('#detail-dialog').close();message('Medición puntual guardada.');}catch(err){message(err.message);$('#detail-dialog').close();}});
async function loadTrap(){const blob=await api(`/nodes/${selected.node_id}/trap/image`,{raw:true});const url=URL.createObjectURL(blob);try{trapImage=await new Promise((resolve,reject)=>{const img=new Image();img.onload=()=>resolve(img);img.onerror=reject;img.src=url;});const c=$('#trap-canvas');c.width=trapImage.naturalWidth;c.height=trapImage.naturalHeight;c.getContext('2d').drawImage(trapImage,0,0);}finally{URL.revokeObjectURL(url);}}
$('#trap-file').addEventListener('change',async e=>{const file=e.target.files[0];if(!file)return;if(file.size>2*1024*1024){message('El JPEG debe ocupar como máximo 2 MB.');return;}try{const r=await api(`/nodes/${selected.node_id}/trap/image`,{method:'POST',headers:{'Content-Type':'image/jpeg'},body:file});$('#trap-result').textContent=`${r.status}: ${r.reason} · ${r.coverage_pct??'—'} %`;await loadTrap();await refresh();}catch(err){message(err.message);$('#detail-dialog').close();}finally{e.target.value='';}});
function canvasPoint(e){const c=$('#trap-canvas'),r=c.getBoundingClientRect();return [Math.max(0,Math.min(c.width-1,Math.round((e.clientX-r.left)*c.width/r.width))),Math.max(0,Math.min(c.height-1,Math.round((e.clientY-r.top)*c.height/r.height)))];}
$('#trap-canvas').addEventListener('pointerdown',e=>{if(!trapImage)return;dragStart=canvasPoint(e);e.target.setPointerCapture(e.pointerId);});
$('#trap-canvas').addEventListener('pointermove',e=>{if(!dragStart)return;const end=canvasPoint(e),x=Math.min(end[0],dragStart[0]),y=Math.min(end[1],dragStart[1]),w=Math.abs(end[0]-dragStart[0]),h=Math.abs(end[1]-dragStart[1]);const c=e.target.getContext('2d');c.drawImage(trapImage,0,0);c.strokeStyle='#cf3243';c.lineWidth=3;c.strokeRect(x,y,w,h);const f=$('#roi-form');[x,y,w,h].forEach((v,i)=>f.elements[['x','y','width','height'][i]].value=v);});
$('#trap-canvas').addEventListener('pointerup',()=>{dragStart=null;});
$('#roi-form').addEventListener('submit',async e=>{e.preventDefault();const roi=['x','y','width','height'].map(k=>Number(e.target.elements[k].value));try{const r=await api(`/nodes/${selected.node_id}/trap/calibrate`,{method:'POST',body:JSON.stringify({roi})});$('#trap-result').textContent=`Referencia guardada · ${r.result.coverage_pct??'—'} %`;await refresh();}catch(err){message(err.message);$('#detail-dialog').close();}});
setInterval(()=>{if(token&&!$('#workspace').hidden)refresh().catch(()=>{$('#connection').textContent='Sin conexión al servidor';});},60000);
