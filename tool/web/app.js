/* 硬盘休眠排查工具 —— 前端交互 */

let api = null;          // pywebview 注入的后端 API
let isMock = false;      // 浏览器预览模式（无 pywebview 时用假数据看界面）
let connected = false;

/* ---------- 浏览器预览用的假数据（仅调试界面，不影响真实运行） ---------- */
const DEMO = {
  sleep_status:
`===== 硬盘休眠状态一览 2026-12-21 13:45:02 =====
设备  当前状态        最近休眠         最近唤醒         判定
sda   standby         12-21 03:12      12-21 09:30      已休眠 [OK]
sdb   standby         12-21 03:12      12-21 09:30      已休眠 [OK]
sdc   standby         12-21 03:12      12-21 09:30      已休眠 [OK]
sdd   active/idle     12-21 08:05      12-21 13:40      醒着(会休眠,被唤醒)

===== diskidle 唤醒事件(最近20条,按时间) =====
Dec 21 13:40:11 dev/sdd Wakeup
Dec 21 12:18:03 dev/sdd Standby
Dec 21 11:02:47 dev/sdd Wakeup
Dec 21 09:30:22 dev/sdd Standby

===== 各盘历史唤醒次数(累计) =====
     38 dev/sdd`,
  find_hog:
`===== 各盘当前状态 =====
  sda : standby
  sdb : standby
  sdc : standby
  sdd : active/idle

不休眠的盘:  sdd
对应挂载点:  /volume1

===== 10秒内占用这些盘的进程(按读取量排序,KB) =====
PID    读取KB   写入KB   进程
31204  4820     120      postgres
9081   2310     40       aria2c
4472   1180     12       cameramgr

===== TOP进程打开的存储池文件(具体证据) =====
--- [PID 31204] /usr/lib/postgresql/bin/postgres
    /volume1/@appdata/postgresql/base/16384/...
--- [PID 9081] aria2c
    /volume1/downloads/task.file

===== 挂载点常驻进程全列表(参考) =====
--- /volume1 ---
  31204   postgres
  9081    aria2c
  4472    cameramgr
  6610    onlyoffice`,
  wakeup_read:
`===== 监听状态 =====
运行中 (PID 20431)

===== 已抓到唤醒次数 =====
2

===== 抓取记录(最近120行) =====
===== WAKEUP 2026-12-21 13:40:11 =====
Dec 21 13:40:11 dev/sdd Wakeup
4820 31204 postgres
2310 9081 aria2c
1180 4472 cameramgr

===== WAKEUP 2026-12-21 11:02:47 =====
Dec 21 11:02:47 dev/sdd Wakeup
4600 31204 postgres
2050 9081 aria2c`
};

const mockApi = {
  async connect(){ return {ok:true, host:'demo', user:'root', sysinfo:'PRETTY_NAME="UGOS Pro"\nLinux nas 6.1.84 x86_64', demo:true}; },
  async disconnect(){ return {ok:true, text:'已断开'}; },
  async status(){ return {connected:connected, info:{}}; },
  async load_config(){ return {name:'客户测试机', host:'192.168.1.100', port:22, user:'root'}; },
  async clear_config(){ return {ok:true}; },
  async get_config_path(){ return 'C:\\Users\\...\\AppData\\Roaming\\ugreen-sleep-monitor\\config.json（演示路径）'; },
  async run_sleep_status(){ await wait(500); return {ok:true, text:DEMO.sleep_status}; },
  async run_find_hog(){ await wait(1200); return {ok:true, text:DEMO.find_hog}; },
  async run_force_sleep(){ await wait(600); return {ok:true, text:'===== 强制休眠前状态 =====\n  sda : standby\n  sdb : active/idle\n  sdc : standby\n  sdd : active/idle\n\n===== 执行强制休眠（hdparm -y）=====\n  sdb : 已发送休眠指令\n  sdd : 已发送休眠指令\n\n===== 强制休眠后状态（2秒后复查）=====\n  sdb : standby  已休眠 [OK]\n  sdd : active/idle  又被唤醒 <<< 有进程正在访问\n\n说明：强制休眠后若有进程读取，盘会被立即唤醒（正常保护，不丢数据）。'}; },
  async start_catch_wakeup(){ await wait(400); return {ok:true, text:'监听已启动 (PID 20431)\n日志：/tmp/ug_sm_wakeup_catch.log'}; },
  async read_catch_wakeup(){ await wait(500); return {ok:true, text:DEMO.wakeup_read}; },
  async stop_catch_wakeup(){ await wait(400); return {ok:true, text:'已停止监听 (PID 20431)'}; },
  async copy_text(text){
    try { await navigator.clipboard.writeText(text); return {ok:true}; }
    catch(e){ return {ok:false, error:String(e)}; }
  }
};
const wait = ms => new Promise(r => setTimeout(r, ms));

/* ---------- 初始化 ---------- */
window.addEventListener('pywebviewready', () => {
  api = window.pywebview.api;
  isMock = false;
  postInit();
});

window.addEventListener('DOMContentLoaded', () => {
  bindUI();
  // 浏览器直接打开时没有 pywebview，1 秒后切到演示模式
  setTimeout(() => {
    if (!api) { api = mockApi; isMock = true; postInit(); }
  }, 1000);
});

async function postInit(){
  try {
    const cfg = await api.load_config();
    if (cfg && cfg.host) {
      setVal('fName', cfg.name); setVal('fHost', cfg.host);
      setVal('fPort', cfg.port || 22); setVal('fUser', cfg.user);
      setChk('fRemember', true);
    }
    const p = await api.get_config_path();
    document.getElementById('cfgPath').textContent = '配置位置：' + p;
  } catch(e) { console.warn(e); }
}

/* ---------- UI 绑定 ---------- */
function bindUI(){
  // 标签切换
  document.querySelectorAll('.tab').forEach(t => {
    t.addEventListener('click', () => {
      document.querySelectorAll('.tab').forEach(x => x.classList.remove('active'));
      document.querySelectorAll('.tab-page').forEach(x => x.classList.remove('active'));
      t.classList.add('active');
      document.getElementById(t.dataset.tab).classList.add('active');
    });
  });

  // 连接
  document.getElementById('btnConnect').addEventListener('click', doConnect);
  document.getElementById('btnDisconnect').addEventListener('click', doDisconnect);
  document.getElementById('btnClear').addEventListener('click', doClear);

  // 功能按钮（统一按 data-run 分发）
  document.querySelectorAll('[data-run]').forEach(b => {
    b.addEventListener('click', () => runFeature(b.dataset.run, b));
  });

  // 复制结果按钮
  document.querySelectorAll('[data-copy]').forEach(b => {
    b.addEventListener('click', () => copyResult(b));
  });

  // 快速粘贴识别
  document.getElementById('btnParse').addEventListener('click', parseQuickPaste);
  document.getElementById('qpInput').addEventListener('keydown', e => {
    if (e.key === 'Enter') parseQuickPaste();
  });
}

/* 快速粘贴：解析 ssh 命令 / JSON / user@ip:port 三种格式，填入连接栏 */
function parseQuickPaste(){
  const raw = getVal('qpInput');
  const tip = document.getElementById('qpTip');
  if (!raw) { tip.className='qp-tip err'; tip.textContent='请先粘贴内容'; return; }

  let user='', host='', port='';

  // 格式2：JSON {"ip":"...","port":...}（兼容 "host"/"addr" 键、单引号）
  try {
    const norm = raw.replace(/'/g, '"');
    const m = norm.match(/\{.*\}/);
    if (m) {
      const o = JSON.parse(m[0]);
      host = o.ip || o.host || o.addr || '';
      port = o.port || '';
      user = o.user || '';
    }
  } catch(e) {}

  // 格式1：ssh [-p PORT] [user@]HOST  或  ssh [user@]HOST -p PORT
  if (!host) {
    const pm = raw.match(/-p\s+(\d+)/i);
    const hm = raw.match(/(?:ssh\s+)?(?:[-\w]+\s+)*?([\w.-]+@)?(\d{1,3}(?:\.\d{1,3}){3}|[\w-]+(?:\.[\w-]+)+)(?:\s|$)/i);
    if (hm) {
      if (pm) port = pm[1];
      if (hm[1]) user = hm[1].replace('@','');
      host = hm[2];
    }
  }

  // 格式3：user@ip:port 或 ip:port
  if (!host) {
    const cm = raw.match(/^(?:([\w.-]+)@)?(\d{1,3}(?:\.\d{1,3}){3}|[\w-]+(?:\.[\w-]+)+):(\d+)$/);
    if (cm) { user = cm[1] || ''; host = cm[2]; port = cm[3]; }
  }

  if (!host) {
    tip.className='qp-tip err';
    tip.textContent='没识别出来，请确认格式（ssh 命令 / JSON / user@ip:port）';
    return;
  }

  setVal('fHost', host);
  if (port) setVal('fPort', port);
  if (user) setVal('fUser', user);
  const parts = ['IP ' + host];
  if (port) parts.push('端口 ' + port);
  if (user) parts.push('账号 ' + user);
  tip.className='qp-tip ok';
  tip.textContent='已填入：' + parts.join(' · ') + (user ? '' : '（账号请手动填）');
}

async function copyResult(btn){
  const text = document.getElementById(btn.dataset.copy).textContent;
  if (!text || text.indexOf('连接 NAS 后') === 0) return;
  let ok = false, err = '';

  // 方式1：浏览器原生 execCommand（点击触发，WebView2/Chromium 里最可靠，不需权限）
  try {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.style.position = 'fixed'; ta.style.left = '-9999px'; ta.style.top = '0';
    document.body.appendChild(ta);
    ta.focus(); ta.select();
    ok = document.execCommand('copy');
    document.body.removeChild(ta);
  } catch(e) { err = String(e); }

  // 方式2：Python 后端写系统剪贴板
  if (!ok) {
    try {
      if (api && api.copy_text) { const r = await api.copy_text(text); ok = !!r.ok; if (!ok) err = r.error || ''; }
    } catch(e) { err = String(e); }
  }

  // 方式3：现代 clipboard API
  if (!ok) {
    try { await navigator.clipboard.writeText(text); ok = true; } catch(e) { err = String(e); }
  }

  const old = btn.textContent;
  btn.textContent = ok ? '已复制 ✓' : '复制失败';
  btn.classList.toggle('done', ok);
  if (!ok && err) console.warn('复制失败:', err);
  setTimeout(() => { btn.textContent = old; btn.classList.remove('done'); }, 1800);
}

async function doConnect(){
  const host = getVal('fHost'), port = getVal('fPort') || 22;
  const user = getVal('fUser'), pass = getVal('fPass');
  const remember = getChk('fRemember');
  if (!host || !user || (!pass && !isMock)) {
    showMsg('请填写 IP 地址、账号和密码。', true); return;
  }
  const btn = document.getElementById('btnConnect');
  btn.disabled = true; btn.textContent = '连接中…';
  showMsg('正在连接 ' + host + ':' + port + ' …');
  try {
    const r = await api.connect(host, port, user, pass, remember);
    if (r.ok) {
      connected = true; setConn(true, host + ' · ' + user);
      showMsg('连接成功' + (r.sysinfo ? '\n' + r.sysinfo : '') + (r.demo ? '\n（当前为界面演示模式）' : ''), false);
    } else {
      showMsg('连接失败：' + (r.error || '未知错误'), true);
    }
  } catch(e) { showMsg('连接异常：' + e, true); }
  btn.disabled = false; btn.textContent = '连接';
}

async function doDisconnect(){
  try { await api.disconnect(); } catch(e){}
  connected = false; setConn(false); setWatchState(false);
  showMsg('已断开连接。');
}

async function doClear(){
  try { await api.clear_config(); } catch(e){}
  ['fName','fHost','fUser','fPass'].forEach(id => setVal(id, ''));
  setVal('fPort', 22); setChk('fRemember', false);
  showMsg('已清除保存的地址与账号（密码从未保存）。');
}

const FEATURE_MAP = {
  run_sleep_status:   {out:'out1', st:'t1status', label:'休眠状态一览'},
  run_find_hog:       {out:'out2', st:'t2status', label:'不休眠元凶'},
  run_force_sleep:    {out:'out3', st:'t3status', label:'强制休眠'},
  start_catch_wakeup: {out:'out3', st:'t3status', label:'启动监听'},
  read_catch_wakeup:  {out:'out3', st:'t3status', label:'读取结果'},
  stop_catch_wakeup:  {out:'out3', st:'t3status', label:'停止监听'}
};

async function runFeature(method, btn){
  const m = FEATURE_MAP[method];
  if (!m) return;
  if (!connected && !isMock) {
    document.getElementById(m.out).textContent = '请先连接 NAS。';
    document.getElementById(m.st).textContent = '未连接';
    return;
  }
  const out = document.getElementById(m.out), st = document.getElementById(m.st);
  const old = btn.textContent;
  btn.disabled = true; st.textContent = '执行中…';
  out.textContent = '正在执行 ' + m.label + '，请稍候' + (method==='run_find_hog' ? '（约10秒采样）' : '') + ' …';
  try {
    const r = await api[method]();
    out.textContent = r.text || '(无输出)';
    st.textContent = (r.ok ? '完成' : '失败') + ' · ' + new Date().toLocaleTimeString('zh-CN');
    // 监听状态联动：根据结果文本里是否含"运行中"判断
    if (method === 'read_catch_wakeup') {
      const running = /运行中\s*\(PID/.test(r.text || '');
      setWatchState(running);
    } else if (method === 'start_catch_wakeup' && r.ok) {
      setWatchState(true);
    } else if (method === 'stop_catch_wakeup' && r.ok) {
      setWatchState(false);
    }
  } catch(e) {
    out.textContent = '执行出错：' + e;
    st.textContent = '出错';
  }
  btn.disabled = false; btn.textContent = old;
}

// 监听运行中：启动按钮置灰，停止按钮高亮可用
function setWatchState(running){
  const s = document.getElementById('btnStart');
  const p = document.getElementById('btnStop');
  if (s) s.disabled = running;
  if (p) {
    p.classList.toggle('btn-ghost', !running);
    p.classList.toggle('btn-danger', running);
  }
}

/* ---------- 小工具 ---------- */
function getVal(id){ return document.getElementById(id).value.trim(); }
function setVal(id, v){ document.getElementById(id).value = (v===undefined||v===null)?'':v; }
function getChk(id){ return document.getElementById(id).checked; }
function setChk(id, v){ document.getElementById(id).checked = !!v; }
function setConn(on, text){
  const b = document.getElementById('connBadge');
  b.classList.toggle('on', on);
  document.getElementById('connLabel').textContent = on ? ('已连接 · ' + (text||'')) : '未连接';
}
function showMsg(text, isErr){
  const el = document.getElementById('sysinfo');
  el.hidden = false; el.textContent = text;
  el.style.color = isErr ? '#b91c1c' : '#6b7280';
  el.style.background = isErr ? '#fef2f2' : '#f8fafc';
  el.style.borderColor = isErr ? '#fecaca' : '#e3e7ee';
}
