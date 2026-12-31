'use strict'
const script = document.currentScript
const root = new URL('../',script.src)
const path = script.dataset.page
const form = document.querySelector('form')
const input = document.querySelector('#pass')
const button = document.querySelector('[type=submit]')
const notice = document.querySelector('#notice')
const reveal = document.querySelector('#reveal')
const encoder = new TextEncoder()
const slot = 'readdocs:'+root.pathname
const memory = {
  read() { try {return JSON.parse(sessionStorage.getItem(slot))} catch {return null} },
  reset() { try {sessionStorage.removeItem(slot)} catch {} },
  set(value) { try {sessionStorage.setItem(slot,JSON.stringify(value))} catch {} }
}
function fail(error) {
  button.disabled = false
  notice.textContent = error.message || '加载失败，请刷新重试。'
  input.focus()
}
reveal.onclick = () => {
  input.type = input.type === 'password' ? 'text' : 'password'
  reveal.textContent = input.type === 'password' ? '显示' : '隐藏'
  input.focus()
}

async function controlAssets(){
  const workerURL = new URL('reader-worker.js',root)
  await navigator.serviceWorker.register(workerURL, {scope:root.pathname, updateViaCache:'none'})
  await navigator.serviceWorker.ready
  if (navigator.serviceWorker.controller?.scriptURL === workerURL.href) return
  await new Promise((resolve,reject) => {
    const timeout = setTimeout(()=>reject(Error('资源加载超时，请刷新页面。')),8000)
    function ready(){
      if(navigator.serviceWorker.controller?.scriptURL !== workerURL.href)return
      clearTimeout(timeout)
      navigator.serviceWorker.removeEventListener('controllerchange',ready)
      resolve()
    }
    navigator.serviceWorker.addEventListener('controllerchange',ready)
    ready()
  })
}

async function openPage(config, savedKey){
  const raw = savedKey ? Uint8Array.from(atob(savedKey), c => c.charCodeAt(0)) :
    new Uint8Array(await crypto.subtle.deriveBits({
      name:'PBKDF2',hash:'SHA-256',iterations:config.rounds,
      salt:Uint8Array.from(atob(config.salt), c=>c.charCodeAt(0))
    }, await crypto.subtle.importKey('raw',encoder.encode(input.value),'PBKDF2',false,['deriveBits']),256))
  const key = await crypto.subtle.importKey('raw',raw,'AES-GCM',false,['decrypt'])
  let page
  try {
    page = await readEncrypted(root,path,key)
  } catch(error) {
    if (error.name === 'OperationError'){
      memory.reset()
      input.select()
      throw Error(savedKey?'密码已更新，请重新输入。':'密码不正确，请重新输入。')
    }
    throw error
  }
  await controlAssets()
  const session = {salt:config.salt, key:btoa(String.fromCharCode(...raw))}
  raw.fill(0)
  memory.set(session)
  input.value=''
  document.open()
  // document.open resets document/window listeners. Attach before loading any assets.
  navigator.serviceWorker.addEventListener('message',e=>{
    if(e.data==='reader-key' && e.source===navigator.serviceWorker.controller){
      e.ports[0]?.postMessage(key)
    }
  })
  document.write(new TextDecoder().decode(page))
  document.close()
  const lock = document.createElement('button')
  lock.type = 'button'
  lock.textContent='退出访问'
  lock.setAttribute('style','position:fixed;bottom:18px;right:18px;z-index:99999;background:#101216;color:#fff;border:none;border-radius:7px;padding:8px 14px;cursor:pointer;font:13px Microsoft YaHei, sans-serif')
  lock.onclick=()=>{
    memory.reset()
    location.reload()
  }
  const mount = () => document.body.appendChild(lock)
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded',mount,{once:true})
  else mount()
  window.addEventListener('pageshow',event=>{
    if(event.persisted && memory.read()?.key!==session.key) location.reload()
  })
  document.addEventListener('click',async event=>{
    const a=event.target.closest('a[href]')
    if (!a || a.origin!==root.origin || !a.pathname.startsWith(root.pathname) ||
        a.pathname.endsWith('/') || a.pathname.endsWith('.html')) return
    event.preventDefault()
    const response = await fetch(a.href)
    if(!response.ok){alert('无法加载附件，请重新验证访问密码。');return}
    const download = document.createElement('a')
    download.href=URL.createObjectURL(await response.blob())
    download.download=decodeURIComponent(a.pathname.split('/').pop())
    download.click()
    setTimeout(()=>URL.revokeObjectURL(download.href),60000)
  })
}

async function start(){
  button.disabled=true
  if(!window.isSecureContext || !crypto.subtle || !('serviceWorker' in navigator) || location.protocol==='file:'){
    notice.textContent='请用支持 Web Crypto 的浏览器，通过 HTTPS 或本机预览地址打开。'
    return
  }
  const config=await fetch(new URL('_access/site.json',root),{cache:'no-store'}).then(r=>r.json())
  form.onsubmit=async event=>{
    event.preventDefault()
    if(button.disabled)return
    button.disabled=true
    notice.textContent='正在验证…'
    try{await openPage(config)}catch(err){fail(err)}
  }
  const saved=memory.read()
  if(saved?.salt===config.salt)await openPage(config,saved.key)
  else {
    memory.reset()
    button.disabled=false
    input.focus()
  }
}
form.onsubmit=e=>e.preventDefault()
start().catch(fail)
