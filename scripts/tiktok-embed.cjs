const http = require('node:http');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { spawnSync } = require('node:child_process');
const delay = ms => new Promise(resolve => setTimeout(resolve, ms));
const [input, mode, question] = process.argv.slice(2);
const explain = mode === '--explain';
let address;
try { address = new URL(input); } catch { throw new Error('Supply a full TikTok post URL.'); }
const allowedHosts = new Set(['www.tiktok.com', 'tiktok.com']);
const match = /^\/@[\w.]+\/video\/(\d{8,24})\/?$/.exec(address.pathname);
if (address.protocol !== 'https:' || !allowedHosts.has(address.hostname) || address.port ||
    address.username || address.password || !match || !mode) {
 throw new Error('Use node tiktok-embed.cjs TIKTOK_POST --explain or supply a new capture directory.');
}
const target = 'https://www.tiktok.com' + address.pathname.replace(/\/$/, '');
const id = match[1];
const runtimeModule = path.join(os.homedir(), '.cache', 'codex-runtimes', 'codex-primary-runtime',
                                'dependencies', 'node', 'node_modules', 'playwright-core');
const moduleName = process.env.UNSKIM_PLAYWRIGHT_MODULE ||
                   (fs.existsSync(runtimeModule) ? runtimeModule : 'playwright-core');
const { chromium } = require(moduleName);
const scratch = explain ? fs.mkdtempSync(path.join(os.tmpdir(), 'unskim-tiktok-')) : null;
const output = scratch ? path.join(scratch, 'capture') : mode;
const embed = 'https://www.tiktok.com/player/v1/' + id + '?force_muted=1&controls=1&closed_caption=1';
const gate = /log in to tiktok|sign up for tiktok|when.s your birthday|enter your date of birth|this account is private|this video is (private|unavailable)|age.restricted|verify (to continue|you are)|time limit|too many requests/i;
const html = `<!doctype html><meta charset=utf-8><title>TikTok player probe</title>
<iframe id="player" title="TikTok official video player" width="435" height="655" allow="fullscreen" src="${embed}"></iframe>
<script>
const player = document.getElementById('player');
window.events = [];
window.addEventListener('message', ({origin, source, data}) => {
 if (origin !== 'https://www.tiktok.com' || source !== player.contentWindow || data?.['x-tiktok-player'] !== true) return;
 if (['onPlayerReady','onStateChange','onCurrentTime','onPlayerError'].includes(data.type))
  window.events.push({type: data.type, value: data.value});
});
window.control = (type, value) => player.contentWindow.postMessage({type,value,'x-tiktok-player':true},'https://www.tiktok.com');
</script>`;
const local = http.createServer((req,res) => {
 res.writeHead(200, {'Content-Type':'text/html; charset=utf-8'});
 res.end(html);
});
async function visibleGate(surface) {
 const content = await surface.locator('body').innerText({timeout:2200});
 return content.match(gate)?.[0] || null;
}
async function playback(surface) {
 const clips = surface.locator('video:visible');
 if (await clips.count() !== 1) return null;
 return clips.evaluate(v=>({time:v.currentTime, duration:Number.isFinite(v.duration)?v.duration:null,
  ready:v.readyState, paused:v.paused, hasDimensions:v.videoWidth>0}));
}
let stage = 'Chrome launch';
async function run() {
 const b = await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio']});
 try {
  const ctx = await b.newContext({viewport:{width:1130,height:830}});
  const p = await ctx.newPage();
  stage = 'ordinary player navigation';
  const result = await p.goto(target,{waitUntil:'domcontentloaded',timeout:15000});
  const active = new URL(p.url());
  const targetMatches = active.protocol === 'https:' && allowedHosts.has(active.hostname) &&
                        active.pathname.replace(/\/$/, '').endsWith('/video/' + id);
  console.log('ordinary page', result?.status(), targetMatches);
  if (result?.status() !== 200 || !targetMatches) return;
  await delay(3000);
  let skipped = false;
  const first = await visibleGate(p);
  if (first && /^log in to tiktok$/i.test(first)) {
   const skip = p.getByText('Skip',{exact:true});
   if (await skip.count() === 1 && await skip.isVisible()) {
    await skip.click({timeout:1800});
    skipped = true;
    await delay(1000);
   }
  }
  const after = await visibleGate(p);
  if (after) { console.log('ordinary access gate:',after); return; }
  let a = await playback(p);
  if (a?.paused) {
   const play=p.getByRole('button',{name:/^play( video)?$/i}).first();
   if (await play.isVisible()) await play.click({timeout:1600});
  }
  a=await playback(p);
  await delay(4700);
  let blocked = await visibleGate(p);
  if (!skipped && blocked && /^log in to tiktok$/i.test(blocked)) {
   const skip = p.getByText('Skip',{exact:true});
   if (await skip.count() === 1 && await skip.isVisible()) {
    await skip.click({timeout:1800});
    await delay(1800);
    blocked = await visibleGate(p);
   }
  }
  if (!a && !blocked) { a = await playback(p); await delay(2000); blocked = await visibleGate(p); }
  const c = await playback(p);
  if (blocked) { console.log('ordinary access gate:',blocked); return; }
  if (!a || !c || !c.hasDimensions || c.time <= a.time || c.ready < 2) {
   console.log('ordinary playback not verified:',blocked,{a,c});return;
  }
  console.log('ordinary playback verified',a,c);
  stage = 'embedding page startup';
  await new Promise(resolve=>local.listen(0,'127.0.0.1',resolve));
  const wrapper=await ctx.newPage();
  await wrapper.goto('http://127.0.0.1:'+local.address().port,{waitUntil:'domcontentloaded',timeout:12000});
  stage = 'embed playback';
  const frame = wrapper.frameLocator('#player');
  await delay(2700);
  const block = await visibleGate(frame);
  if (block) { console.log('embed access gate:',block);return; }
  const play = frame.getByRole('button',{name:/^play video$/i}).first();
  const secondary = frame.getByRole('button',{name:/^play$/i}).first();
  if (await play.isVisible()) await play.click({timeout:2100});
  else if (await secondary.isVisible()) await secondary.click({timeout:2100});
  else { console.log('embed play control unavailable'); return; }
  const samples = [];
  await wrapper.evaluate(()=>window.control('play'));
  for (const n of [1,2,3]) {
   await delay(1750);
   const block = await visibleGate(frame);
   if (block) { console.log('embed access gate:',block);return; }
   const events=await wrapper.evaluate(()=>window.events.slice(-8));
   const state = await playback(frame);
   const clock = events.filter(e => e.type === 'onCurrentTime').pop()?.value;
   if (!state?.hasDimensions || state.ready < 2 || !Number.isFinite(clock?.currentTime) ||
       Math.abs(state.time - clock.currentTime) > 2 || state.time <= (samples.at(-1)?.seconds ?? 0)) {
    console.log('embed lacks a progressing rendered clock', JSON.stringify(events));
    return;
   }
   const image = await wrapper.locator('#player').screenshot({type:'jpeg',timeout:3000});
   samples.push({seconds:state.time,file:'frame-'+n+'.jpg',image});

  }
  const ordinaryGate = await visibleGate(p);
  if (ordinaryGate) { console.log('ordinary access gate:',ordinaryGate);return; }
  stage = 'evidence export';
  fs.mkdirSync(output,{mode:0o700});
  for (const {file,image} of samples) fs.writeFileSync(path.join(output,file),image,{flag:'wx',mode:0o600});
  const receipt = {schema:1,adapter:'tiktok-embed',status:'authorized',source:target,
                   frames:samples.map(({seconds,file})=>({seconds,file}))};
  fs.writeFileSync(path.join(output,'receipt.json'),JSON.stringify(receipt),{flag:'wx',mode:0o600});
  console.log(JSON.stringify({status:'exported',frames:receipt.frames.length}));
 } finally {
  local.close();
  await b.close();
 }
}
function runLocal(command, args, input) {
 const result = spawnSync(command, args, {cwd:scratch, input,
                                          stdio:[input ? 'pipe' : 'inherit', 'inherit', 'inherit']});
 if (result.error) {
  console.log(command + ' could not start. Check that it is available in Terminal.');
  return false;
 }
 return result.status === 0;
}

run().then(()=>{
 const receipt = path.resolve(output, 'receipt.json');
 if (!fs.existsSync(receipt)) { process.exitCode = 1; return; }
 if (!explain) return;
 stage = 'indexing evidence';
 const evidence = path.join(scratch, 'evidence');
 const python = process.env.UNSKIM_PYTHON_BIN || 'python3';
 const watcher = path.join(__dirname, 'watch.py');
 if (!runLocal(python, ['-B', watcher, 'acquire', target, '--via', 'host',
                        '--handoff', receipt, '--out', evidence])) { process.exitCode = 1; return; }
 stage = 'Codex explanation';
 const bundledCodex = '/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex';
 const codex = process.env.UNSKIM_CODEX_BIN || (fs.existsSync(bundledCodex) ? bundledCodex : 'codex');
 const prompt = '$unskim ' + target + '\nUse only this newly captured evidence folder: ' + evidence +
  '. Read the manifest and frame index, then open the JPEGs. Explain what the inspected moments show, ' +
  'using their approximate timestamps. State the limits. Source audio and separate captions were not captured. ' +
  'Do not open the URL or use outside sources.' + (question ? '\nMy question: ' + question : '');
 if (!runLocal(codex, ['exec', '--ephemeral', '--skip-git-repo-check', '--sandbox', 'read-only', '-'], prompt)) { process.exitCode = 1; }
}).catch(error=>{
 const hint = /operation not permitted|permission denied|sandbox/i.test(error.message) ? ' (permission or sandbox restriction)' : '';
 console.log('TikTok adapter stopped during ' + stage + hint + '.');
 process.exitCode=1;
}).finally(()=>{
 if (scratch) fs.rmSync(scratch,{recursive:true,force:true});
});
