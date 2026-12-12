from registry import *
R=load(out/'CANDIDATE_REGISTRY.json')
A={a['asset_id']:a for a in read(out/'AUDIO_FILE_REGISTRY.csv')}
G=read(out/'AUDIO_GROUPS.csv')
for r in R:
    ids=sum(r['local_assets_per_member'],[])
    r['rights']=' + '.join(sorted(set(A[i]['license'] for i in ids))) or 'No local file'
    r['speaker']=' / '.join(sorted(set(A[i]['voice'] for i in ids))) or 'Unknown'
    r['issue']='Held' if r['tier']!='V1' else 'Native checks'
    r['gap']='Pilot' if any(x['candidate_id']==r['candidate_id'] and x['new_pilot'].lower()=='true' for x in read(out/'volunteer/WORKSHEET_DELTA.csv')) else 'Outside pilot'
data=json.dumps([R,A,G,load(out/'COUNTS.json')],ensure_ascii=False).replace('<',r'\u003c')
(out/'index.html').write_text("""<!DOCTYPE html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Svarachanam · Listening archive</title>
<style>
*{box-sizing:border-box}body{color:#f5f7ff;background:#0b1220;font:17px/1.6 system-ui;margin:auto;padding:4vw;max-width:1300px;overflow-wrap:anywhere}h1{font-size:clamp(27px,5vw,50px);margin:0}h2,b{color:#ffdc93}a,small{color:#83e9df}button,select,input,textarea{font:inherit;color:inherit;background:#192943;border:1px solid #7089aa;border-radius:7px;padding:9px;max-width:100%}button{cursor:pointer;margin:4px}button:hover{background:#374967}:focus-visible{outline:3px solid #ffdb69;outline-offset:3px}section,article{background:#111e33;padding:18px;border-radius:12px;margin:14px 0;border:1px solid #324461}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(215px,100%),1fr));gap:14px}select,input,textarea,audio{display:block;width:100%}audio{max-width:390px;margin:12px 0}article strong{font-size:1.45rem}label{display:block}nav{margin:16px 0}
</style><small>SVARACHANAM &nbsp; / &nbsp; RESEARCH EDITION · 12 DEC 2026</small><h1>Listening archive</h1>
<nav><button id=blind>Blind review</button><button id=audit>Explore inventory</button><button id=download>Export responses ↓</button></nav>
<main id=main></main><script>
const [R,A,G,C]="""+data+r""";
const $=id=>document.getElementById(id),esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const player=(i,m)=>'<audio controls preload="none" aria-label="Play '+m+'" src="'+esc(A[i][m==='Original'?'local_rel_path':'review_path'])+'"></audio>'
const info=i=>{let a=A[i];return '<a href="'+esc(a.canonical_url)+'">'+esc(a.title)+'</a> · '+esc(a.speaker||'No explicit voice')+' · '+esc(a.record_date)+' · <a href="'+esc(a.license_url)+'">'+a.license+'</a> · QC '+esc(a.technical_flags||'no automated warning')+' · session unknown'}
const desc=r=>'<strong>'+[1,2,3].filter(i=>r['word'+i]).map(i=>esc(r['word'+i])+' ('+esc(r['sense'+i])+')').join(' / ')+'</strong><br><b>'+esc(r.phonemic_forms.concat(r.inferred_forms).join(' · '))+'</b> '+esc(r.ipa_evidence_kind)+'<br>'+esc([r.candidate_id,r.language,r.variety,r.tier,r.basis].join(' · '))+'<p>'+esc(r.decision_reason)+'</p>'
function audit(){
let fields={language:'Language',track_kind:'Track',contrast_family:'Contrast',tier:'Tier',rights:'Local rights',minimality_status:'Strictness',speaker:'Voice evidence',audio_status:'Audio',origin:'Origin',issue:'Open issue',gap:'Volunteer priority'}
$('main').innerHTML='<h2>From '+C.old+' to '+R.length+' lexical records</h2>'+C.oldV+' → '+C.V+' V1 validation sets · 66 → '+Object.keys(A).length+' decoded originals · 37 → '+C.edges+' shared-credit or uploader edges · 0 approved. <a href="CLAIM_EVIDENCE.csv">Evidence</a> · <a href="SOURCE_REGISTRY.csv">Sources</a> · <a href="FINAL_CLOSEOUT_REPORT.md">Report</a><section class=grid>'+Object.entries(fields).map(([k,v])=>'<label>'+v+'<select id="'+k+'"><option value="">All</option>'+[...new Set(R.map(r=>r[k]))].sort().map(x=>'<option>'+esc(x)+'</option>').join('')+'</select></label>').join('')+'</section><div id=n role=status></div><div id=cards></div>'
function show(){let rows=R.filter(r=>Object.keys(fields).every(k=>!$(k).value||$(k).value===r[k]));$('n').textContent=rows.length+' records';$('cards').innerHTML=rows.map(r=>'<article>'+desc(r)+esc(r.gap_action)+[...new Set(r.local_assets_per_member.flat())].map(i=>'<p>'+info(i)+'</p>'+player(i,'Original')).join('')+'</article>').join('')}
Object.keys(fields).forEach(k=>$(k).onchange=show);show()}
let historyRows=[],trial,fields=['Intended word','Place','Other differences','Naturalness','Artifacts','Confidence','Decision','Comments']
function shuffle(a){for(let i=a.length-1;i>0;i--){let j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a}
function blind(){
$('main').innerHTML='<p>Unscored. Use headphones at a comfortable level. Save a response per token before revealing. Switching modes clears unsaved text. Export before closing.</p><section class=grid><label>Pool<select id=pool><option>Individual</option><option>Within credit</option><option>Cross credit</option><option>Uploader only</option></select></label><label>Playback<select id=mode><option>Original</option><option>Gain review</option></select></label></section><button id=next>Next randomized trial</button><button id=reveal>Reveal evidence</button><span id=count role=status></span><div id=trial></div><div id=details></div>'
function next(){let pool=$('pool').selectedIndex,m=$('mode').value,g=shuffle(G.filter(x=>x.scope===(pool===1?'within_credit':'cross_credit')))[0],ids=pool===1||pool===2?shuffle(JSON.parse(g.asset_ids)):shuffle(Object.keys(A).filter(i=>!pool||!A[i].speaker)).slice(0,1)
trial=ids;$('details').innerHTML='';$('trial').innerHTML=ids.map((i,j)=>'<article><b>'+crypto.randomUUID().slice(0,8)+'</b> · '+m+player(i,m)+'<form><div class=grid>'+fields.map(f=>'<label>'+f+(f==='Decision'?'<select><option>Uncertain</option><option>Reject</option><option>Retain for review</option></select>':'<input autocomplete=off>')+'</label>').join('')+'</div><button>Save response</button></form></article>').join('')
document.querySelectorAll('form').forEach((f,j)=>f.onsubmit=e=>{e.preventDefault();historyRows.push([f.parentNode.querySelector('b').textContent,ids[j],m,$('pool').value,$('details').innerHTML?'after reveal':'blind',...Array.from(f.elements).slice(0,-1).map(x=>x.value)]);$('count').textContent=historyRows.length+' saved';f.querySelector('button').disabled=true})}
$('next').onclick=$('mode').onchange=$('pool').onchange=next;$('reveal').onclick=()=>{$('details').innerHTML=trial.map(i=>'<section>'+info(i)+R.filter(r=>r.local_assets_per_member.flat().includes(i)).map(desc).join('')+'</section>').join('')};next()}
$('download').onclick=()=>{let rows=[['trial','asset','mode','pool','state',...fields],...historyRows];let a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff'+rows.map(row=>row.map(v=>'"'+String(v).replace(/^[=+@-]/,"'$&").replaceAll('"','""')+'"').join(',')).join('\r\n')],{type:'text/csv'}));a.download='listening.csv';a.click()}
$('audit').onclick=audit;$('blind').onclick=blind;blind()
</script></html>""",encoding='utf8')
save(out/'PERCEPTUAL_REVIEW_TEMPLATE.csv',['trial','asset','mode','pool','state','Intended word','Place','Other differences','Naturalness','Artifacts','Confidence','Decision','Comments'],[])

