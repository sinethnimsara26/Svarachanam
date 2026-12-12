const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('path'),{pathToFileURL}=require('url')
;(async()=>{
const browser=await chromium.launch({channel:'chrome',headless:true})
try{
const p=await browser.newPage(),errors=[]
p.on('pageerror',e=>errors.push(String(e)))
p.on('request',r=>{if(/^http/.test(r.url()))errors.push(r.url())})
await p.goto(pathToFileURL(path.resolve(__dirname,'../index.html')).href)
await p.keyboard.press('Tab')
assert(await p.evaluate(()=>document.activeElement.matches(':focus-visible')))
for(let i=0;i<4;i++){
await p.selectOption('#pool',{index:i})
assert(!(await p.innerText('main')).includes('SV-'))
assert.equal(await p.locator('audio[autoplay]').count(),0)
await p.locator('audio').first().evaluate(async a=>{await a.play();a.pause()})
await p.locator('input').first().fill('test response')
await p.locator('form button').first().click()
await p.click('#reveal')
assert((await p.innerText('#details')).includes('QC'))
}
await p.selectOption('#mode',{index:1})
assert.equal(await p.innerText('#details'),'')
const wait=p.waitForEvent('download')
await p.click('#download')
const download=await wait
assert.equal(require('fs').readFileSync(await download.path(),'utf8').split('test response').length,5)
await p.click('#audit')
assert.equal(await p.locator('article').count(),302)
await p.selectOption('#language','Malayalam')
await p.selectOption('#tier','V1')
await p.selectOption('#track_kind','primary_nasal')
assert.equal(await p.locator('article').count(),20)
for(const width of [360,1280]){
await p.setViewportSize({width,height:800})
assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
}
let n=await p.evaluate(async()=>{let n=0;for(let a of Object.values(A))for(let f of [a.local_rel_path,a.review_path]){await new Promise((ok,no)=>{let x=new Audio();x.onloadedmetadata=()=>x.duration>0?ok():no(f);x.onerror=()=>no(f);x.src=f});n++}return n})
assert.equal(n,200)
assert.deepEqual(errors,[])
console.log(browser.version(),n,'media loads, playback, pools, filter intersection, focus, export, widths passed')
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

