// 편집기 탭에서 실행. __make(제목, id?) : 새로 만들거나(id 없음) 화면 전체를 갈아 끼우고 발행. share=false면 비공개
window.__make = async (file, title, id, share) => {
  const steps = await (await fetch('http://127.0.0.1:8765/file?p=' + encodeURIComponent(file) + '&v=' + Date.now())).json();
  const H = {method:'POST', credentials:'include', headers:{'Content-Type':'application/json'}};
  if (!id) { const r = await fetch('/activity/new', {...H, body: JSON.stringify({meta:{permissionToShare:false}, doc:{title, blurb:'', themeId:'default', disableFallbackAudio:false, customMetadata:{}, grades:[]}})}); id = (await r.json()).customId; }
  window.__id = id;
  const fr = document.createElement('iframe'); fr.style.cssText = 'position:fixed;left:0;top:0;width:1600px;height:900px;opacity:0.01;z-index:-1'; fr.src = '/activity/' + id + '/edit?lang=ko'; document.body.appendChild(fr);
  await new Promise(r => fr.onload = r); const w = fr.contentWindow; let k = 0; while (!w.document.querySelector('[role=option]') && k++ < 60) await new Promise(r => setTimeout(r, 500));
  const X = w.XMLHttpRequest.prototype, sv = X.send, op = X.open; w.__save = null; X.open = function(m,u){ this.__u3 = String(u); return op.apply(this, arguments); }; X.send = function(b){ try { if (/\/save$/.test(this.__u3)) w.__save = JSON.parse(b); } catch(e){} return sv.apply(this, arguments); };
  const blank = {version:3, stepConfig:{version:1, steps:[steps[0]]}, licenses:[], retailAssetIds:[], copyType:'screen'};
  const dt = new w.DataTransfer(); dt.setData('vnd.desmos.ab.screen', JSON.stringify(blank)); w.document.dispatchEvent(new w.ClipboardEvent('paste', {clipboardData: dt, bubbles: true, cancelable: true}));
  k = 0; while (!w.__save && k++ < 40) await new Promise(r => setTimeout(r, 500)); const s = w.__save; if (!s) { fr.remove(); return 'no token ' + id; }
  fr.remove(); await new Promise(r => setTimeout(r, 4000));
  const r1 = await fetch('/activity/' + id + '/save', {...H, body: JSON.stringify({finish:true, editToken:s.editToken, data:{...s.data, steps, permissionToShare: !!share}})});
  const r2 = await fetch('/activity/' + id + '/publish', {...H, body:'{}'});
  return [id, r1.status, r2.status, steps.length, r1.status===200?'':(await r1.text()).slice(0,300)];
};
