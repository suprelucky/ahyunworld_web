const byId=id=>document.getElementById(id)
if(new URLSearchParams(location.search).has('welcome')){
  history.replaceState(null,'',location.pathname+location.hash)
  if(byId('mummu')){
    byId('welcome').textContent='안녕하세요! 환영합니다.'
    setTimeout(()=>{byId('welcome').textContent=''},4000)
  }
}
const puppy = document.querySelector('.puppy')
puppy.addEventListener('click', () => {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) {
    puppy.classList.toggle('resting')
  }
})

const puppyPlayer = byId('puppy-player')
const musicButton = byId('puppy-music')
function stopPuppySong(){
  puppyPlayer.replaceChildren()
  musicButton.setAttribute('aria-pressed','false')
  musicButton.setAttribute('aria-label','우리집 강아지 동요 재생')
  musicButton.querySelector('span').textContent='동요'
}
function togglePuppySong(){
  if(puppyPlayer.firstChild)return stopPuppySong()
  const frame=document.createElement('iframe')
  frame.title='우리집 강아지 동요'
  frame.allow='autoplay; encrypted-media; picture-in-picture'
  frame.referrerPolicy='strict-origin-when-cross-origin'
  frame.src='https://www.youtube-nocookie.com/embed/t5PIifNR9ts?autoplay=1&playsinline=1'
  puppyPlayer.replaceChildren(frame)
  musicButton.setAttribute('aria-pressed','true')
  musicButton.setAttribute('aria-label','우리집 강아지 동요 멈춤')
  musicButton.querySelector('span').textContent='멈춤'
}
musicButton.onclick=togglePuppySong
puppy.addEventListener('click',togglePuppySong)
window.addEventListener('keydown',event=>{
  if(event.key==='Escape')stopPuppySong()
})
window.addEventListener('pagehide',stopPuppySong)

// The two cubic curves run midway between the edges of the forest path.
// Position the paws and shadow together, keeping the head free to bounce.
const route = [
  [[30,0],[94,12],[0,26],[50,41]],
  [[50,41],[80,54],[65,69],[50,82]]
]
function trailPoint(progress){
  const segment=progress<.5?0:1
  const u=progress*2-segment, v=1-u
  const weights=[v**3,3*v*v*u,3*v*u*u,u**3]
  return [0,1].map(axis=>route[segment].reduce((sum,point,i)=>sum+weights[i]*point[axis],0))
}
function runPuppy(){
  if(matchMedia('(prefers-reduced-motion: reduce)').matches)return
  puppy.getAnimations({subtree:true}).forEach(animation=>animation.cancel())
  const frameCount=64
  const timing={duration:4000, easing:`steps(${frameCount-1}, end)`}
  const {width,height}=puppy.closest('.trail').getBoundingClientRect()
  if(!width || !height)return
  // Measure the centerline in screen pixels for equal strides through bends.
  const distances=[0]
  let [lastX,lastY]=trailPoint(0)
  const samples=1024
  for(let i=1;i<=samples;i++){
    const [x,y]=trailPoint(i/samples)
    distances.push(distances[i-1]+Math.hypot((x-lastX)*width,(y-lastY)*height))
    lastX=x
    lastY=y
  }
  let next=1
  const poses=Array.from({length:frameCount},(_,i)=>{
    const t=i/(frameCount-1)
    const target=t*distances[samples]
    while(next<samples && distances[next]<target)next++
    const fraction=(target-distances[next-1])/(distances[next]-distances[next-1])
    const depth=(next-1+fraction)/samples
    const [x,y]=trailPoint(depth)
    return {t,x,y,scale:.065+.935*depth**1.45,phase:Math.PI*16*t}
  })
  // Face the next footprint. Keep the final pose aligned with the resting SVG.
  poses.forEach((pose,i)=>{
    const ahead=poses[i+1]
    const dx=ahead?(ahead.x-pose.x)*width:-1
    const dy=ahead?(ahead.y-pose.y)*height:0
    pose.direction=dx<0?-1:1
    pose.incline=Math.min(18,Math.atan2(dy,Math.abs(dx))*180/Math.PI)
  })
  puppy.animate(poses.map(({x,y,scale})=>({
    left:x+'%',top:y+'%',transform:'scale('+scale+')'
  })),timing)
  // Switch sides in one step so the dog never flattens during a turn.
  puppy.querySelector('.facing').animate(poses.map(({direction})=>({
    transform:'scaleX('+direction+')'
  })),timing)
  puppy.querySelector('.runner').animate(poses.map(({incline})=>({
    transform:'rotate('+incline+'deg)'
  })),timing)
  const pose=(selector,transform)=>{
    const frames=poses.map(({t,phase})=>({transform:transform(t,phase)}))
    puppy.querySelectorAll(selector).forEach(node=>node.animate(frames,timing))
  }
  pose('.bounce',(t,p)=>'translateY('+(-36*Math.sin(p/2)**2)+'px)')
  pose('.shade',(t,p)=>'scaleX('+(1-.22*Math.sin(p/2)**2)+')')
  for(const [part,angle] of [['paw',36],['hind',-34]]){
    for(const side of ['near','far']){
      pose('.'+part+'.'+side,(t,p)=>'rotate('+(angle*(side==='near'?1:-1)*Math.sin(p))+'deg)')
    }
  }
  pose('.head',(t,p)=>'rotate('+(4*Math.sin(p))+'deg)')
  pose('.flop',(t,p)=>'rotate('+(-18*Math.sin(p))+'deg)')
  pose('.tail',t=>'rotate('+(16*Math.sin(32*Math.PI*t))+'deg)')
}
puppy.addEventListener('click',runPuppy)
runPuppy()

const access = byId('member-access')
const membership = byId('membership')
const memberForm = byId('member-form')
const submitMember = memberForm.querySelector('[type=submit]')
const switchMember = byId('member-switch')
const feedback = memberForm.querySelector('[role=status]')
let signedIn = false

const session = document.querySelector('meta[name=session]')?.content
async function authRequest(route, data = {}) {
  if(!session) throw Error('회원센터에서 진행해 주세요.')
  const response = await fetch('/auth/'+route, {
    method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)
  }).catch(()=>null)
  if(!response) throw Error('회원 서버가 응답하지 않습니다. 잠시 후 다시 시도해 주세요.')
  if([404,405,501].includes(response.status)) throw Error('회원 서버에 연결할 수 없습니다. 페이지를 새로고침해 주세요.')
  const result = await response.json().catch(()=>null)
  if(!response?.ok || !result) throw Error(result?.message || '로그인 서버에 연결할 수 없습니다.')
  return result
}
// Share only an in-flight check. Never cache a completed authorization result.
let pendingSession
function checkSession(){
  return pendingSession ??= authRequest('me').finally(()=>{pendingSession=undefined})
}
const quickLogin=byId('quick-login')
const loginError=byId('login-error')
const joinButton=byId('member-join')
const memberPages=['#mummu','#animal','#ghibli']
const offlineLogin='현재 이 사이트에서는 로그인할 수 없습니다. 회원 서버 연결이 필요합니다.'
const loginOnly=document.querySelector('meta[name="login-only"]')!==null
if(session)quickLogin.elements.uid.placeholder='회원 아이디'
async function finishLogin(expectedId){
  quickLogin.reset()
  const state=await authRequest('me')
  if(!state.loggedIn || (!loginOnly && expectedId && state.center!==expectedId)){
    loginError.textContent='로그인이 유지되지 않았습니다. 브라우저의 쿠키 설정을 확인하고 다시 시도하세요.'
    return false
  }
  location.replace('index.html?welcome'+loginTarget)
  return true
}
let loginTarget='#home'
function focusLandingLogin(message=''){
  quickLogin.elements.uid.focus()
  loginError.textContent=session?message:offlineLogin
}
async function findLocalLanding(){
  const joining=location.hash==='#join'
  if(location.protocol!=='http:' || !['localhost','127.0.0.1','[::1]'].includes(location.hostname))return
  for(const port of [8000,8001,8002]){
    const base='http://127.0.0.1:'+port
    if(location.origin===base)continue
    try{
      const response=await fetch(base+'/auth/ready',{method:'HEAD',credentials:'omit',redirect:'error',referrerPolicy:'no-referrer',signal:AbortSignal.timeout(1200)})
      if(response.status===204 && response.headers.get('X-Ahyun-App')==='ahyunworld_web'){
        location.replace(base+'/'+(joining?'#join':loginTarget==='#home'?'#login':loginTarget))
        return
      }
    }catch{}
  }
}
for(const input of quickLogin.querySelectorAll('input')){
  input.readOnly=!session
  if(!session){
    input.setAttribute('aria-describedby','login-error')
    input.onfocus=input.onclick=()=>{loginError.textContent=offlineLogin}
  }
}

document.addEventListener('pointerdown',event=>{
  if(!quickLogin.contains(event.target))loginError.textContent=''
})
quickLogin.addEventListener('keydown',event=>{
  if(event.key==='Escape')loginError.textContent=''
})
let centerAdmin=false
function showSession(active, admin=false, center=null, canManage=false) {
  centerAdmin=canManage
  byId('open-directory').hidden = !admin
  signedIn = active
  quickLogin.classList.toggle('authenticated',active)
  for(const input of quickLogin.querySelectorAll('input'))input.disabled=active
  access.textContent = active ? '로그아웃' : '로그인'
  joinButton.hidden = active && !center
  joinButton.textContent = active ? (canManage?'회원관리':'내 정보') : '회원가입'
}
const accountDialog=byId('account-dialog')
const accountContent=byId('account-content')
function openAccount(){
  if(loginOnly)return focusLandingLogin()
  if(accountDialog.open)return
  const title=signedIn?(centerAdmin?'회원관리':'내 정보'):'회원가입'
  byId('account-heading').textContent=title
  const frame=document.createElement('iframe')
  frame.title=title
  frame.src=(centerAdmin?'admin.html':'auth.html')+'?panel=1'+(signedIn?'':'&join')
  accountContent.replaceChildren(frame)
  accountDialog.showModal()
  stopPuppySong()
}
joinButton.onclick=openAccount
byId('account-close').onclick=()=>accountDialog.close()
accountDialog.onclose=()=>{if(!accountDialog.open)accountContent.replaceChildren()}
window.addEventListener('message',event=>{
  if(event.origin!==location.origin || !accountDialog.open ||
     event.source!==accountContent.firstElementChild?.contentWindow)return
  if(event.data?.type==='ahyun-close')return accountDialog.close()
  if(event.data?.type!=='ahyun-return')return
  accountDialog.close()
  if(signedIn)return location.replace('index.html#login')
  focusLandingLogin(event.data.notice || '')
})
function openLinkedAccount(){
  if(location.hash!=='#join' && location.hash!=='#profile')return
  const profile=location.hash==='#profile'
  history.replaceState(null,'',location.pathname+'#home')
  if(profile && !signedIn)return focusLandingLogin()
  openAccount()
}
if(!session){
  findLocalLanding()
  openLinkedAccount()
}
function requireLogin(){
  if(location.hash==='#home')loginTarget='#home'
  const requested=memberPages.includes(location.hash)
  const resetDone=location.hash==='#reset-done'
  if(!requested && !resetDone && location.hash!=='#login')return
  loginTarget=requested?location.hash:'#home'
  history.replaceState(null,'',location.pathname+location.search+'#home')
  focusLandingLogin(resetDone?'새 비밀번호로 로그인하세요.':requested?'로그인하면 선택한 페이지가 열립니다.':'')
}
if(!byId('mummu')){
  window.addEventListener('hashchange',requireLogin)
  requireLogin()
}
window.addEventListener('pageshow',event=>{if(event.persisted)location.reload()})
const passwordInput = byId('login-password')
const reveal = memberForm.querySelector('.reveal')
function revealPassword(visible){
  passwordInput.type = visible ? 'text' : 'password'
  reveal.textContent = visible ? '숨기기' : '보기'
  reveal.setAttribute('aria-label','비밀번호 '+reveal.textContent)
}
reveal.onclick = ()=>revealPassword(passwordInput.type==='password')
function showLegacyLogin(){
  revealPassword(false)
  membership.scrollTop=0
  feedback.classList.remove('success')
  passwordInput.value=''
  feedback.textContent=''
}
quickLogin.oninput=()=>{loginError.textContent=''}
quickLogin.onsubmit = async event => {
  event.preventDefault()
  if(!signedIn){
    if(!session)return focusLandingLogin()
    if(access.disabled)return
    const id=quickLogin.elements.uid.value.trim().toLowerCase()
    if(id.includes('@')){
      loginError.textContent='가입할 때 정한 회원 아이디를 입력하세요.'
      quickLogin.elements.uid.select()
      return
    }
    const password=quickLogin.elements.current.value
    const post=async body=>{
      const response=await fetch('/auth/center',{method:'POST',redirect:'error',headers:{'Content-Type':'application/json','X-Session':session},body:JSON.stringify(body)})
      if(response.status===403)return {error:'회원 서버가 재시작됐거나 세션이 만료됐습니다. 새로고침 후 다시 로그인하세요.'}
      if(response.status===503)return {error:'회원 저장소에 연결하지 못했습니다. 잠시 후 다시 시도하세요.'}
      if(!response.ok)throw Error()
      return response.json()
    }
    loginError.textContent=''
    access.disabled=true
    try{
      const result=await post({action:'signin',id,password})
      if(!result.error && typeof result.centerAdmin==='boolean'){
        return await finishLogin(id)
      }
      loginError.textContent=result.error || '로그인 결과를 확인하지 못했습니다. 새로고침 후 다시 시도해 주세요.'
      quickLogin.elements.current.select()
    }catch{loginError.textContent='서버 연결을 확인하고 새로고침해 주세요.'}
    finally{access.disabled=false}
    return
  }
  try {
    await authRequest('logout')
    location.replace('index.html')
  } catch(error){ loginError.textContent=error.message }
}
byId('member-close').onclick = ()=>membership.close()
membership.onclose = ()=>memberForm.reset()
switchMember.onclick = ()=>{membership.close();openAccount()}
memberForm.onsubmit = async event => {
  event.preventDefault()
  const data = Object.fromEntries(new FormData(memberForm))
  data.id = data.id.trim()
  feedback.classList.remove('success')
  submitMember.disabled = switchMember.disabled = true
  feedback.textContent = '처리 중입니다…'
  try {
    await authRequest('login',data)
    location.replace('index.html?welcome#home')
  } catch(error) {
    feedback.textContent = error.message
  } finally {
    submitMember.disabled = switchMember.disabled = false
  }
}
if(session){
  access.disabled = true
  checkSession().then(result=>showSession(result.loggedIn,result.admin,result.center,result.centerAdmin))
    .catch(()=>{showSession(false);loginError.textContent='로그인 상태 확인에 실패했습니다. 새로고침해 주세요.'}).finally(()=>{
      access.disabled=false
      if(loginOnly)return
      openLinkedAccount()
      if(location.hash==='#legacy-login'){
        history.replaceState(null,'',location.pathname+'#home')
        if(!signedIn){
          showLegacyLogin()
          membership.showModal()
          memberForm.elements.id.focus()
        }
      }
    })
}

const recovery = byId('recovery')
const changePassword = byId('change-password')
byId('forgot').onclick = () => {
  membership.close()
  changePassword.querySelector('p').textContent = ''
  recovery.showModal()
}
recovery.onclose = () => changePassword.reset()
changePassword.onsubmit = async event => {
  event.preventDefault()
  try {
    const result = await authRequest('change',Object.fromEntries(new FormData(changePassword)))
    recovery.close()
    showLegacyLogin()
    membership.showModal()
    feedback.classList.add('success')
    feedback.textContent = result.message
  } catch(error){ changePassword.querySelector('p').textContent = error.message }
}

const directory = byId('directory')
const list = byId('member-list')
const issued = byId('issued')
const memberSearch = byId('member-search')
function filterMembers(){
  const query = memberSearch.value.trim().toLowerCase()
  let count = 0
  for(const row of list.children){
    row.hidden = !row.dataset.search.includes(query)
    if(!row.hidden)count++
  }
  byId('member-count').textContent = query
    ? (count ? '검색 결과 '+count+'명' : '일치하는 회원이 없습니다.')
    : '전체 회원 '+count+'명'
}
memberSearch.oninput = filterMembers
let refreshTimer, lastMembers, directoryVersion = 0
async function refreshMembers(version){
  try {
    const {members} = await authRequest('members')
    if(!directory.open || version!==directoryVersion)return
    const snapshot = JSON.stringify(members)
    if(snapshot !== lastMembers){
      lastMembers = snapshot
      list.replaceChildren()
      if(!members.length)list.textContent = '가입한 회원이 없습니다.'
      for(const member of members){
        const row = document.createElement('article')
        row.dataset.search = [member.id].join(' ').toLowerCase()
        const title = document.createElement('strong')
        title.textContent = [member.id,member.approved?'승인':'제한'].filter(Boolean).join(' · ')
        const issue = document.createElement('button')
        issue.textContent = '재설정 코드 발급'
        issue.onclick = async () => {
          if(!confirm(member.id+' 회원의 본인을 확인했나요? 기존 코드는 무효가 됩니다.'))return
          try {
            const result = await authRequest('issue',{id:member.id})
            if(directory.open && version===directoryVersion)issued.textContent = member.id+' · 10분간 1회 사용 · '+result.code
          } catch(error){ issued.textContent = error.message }
        }
        row.append(title,issue)
        list.append(row)
      }
      filterMembers()
    }
    refreshTimer = setTimeout(refreshMembers,2000,version)
  } catch(error){
    if(version!==directoryVersion)return
    directory.close()
    showSession(false)
    alert(error.message)
  }
}
byId('open-directory').onclick = () => {
  directory.showModal()
  refreshMembers(++directoryVersion)
}
directory.onclose = () => {
  directoryVersion++
  memberSearch.value=''
  byId('member-count').textContent=''
  clearTimeout(refreshTimer)
  lastMembers = null
  list.replaceChildren()
  issued.textContent = ''
}
