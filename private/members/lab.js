const games = [
  ['🍎 사과의 ‘사’는 어디 있지?', '사','과','나'],
  ['🍓🍓🍓 딸기가 몇 개야?', '3','2','4'],
  ['🐶 멍멍! 영어로는?', 'Dog','Cat','Pig'],
  ['동그라미를 콕!', '●','▲','■']
]
const dialog = document.querySelector('dialog[aria-labelledby=question]')
const next = document.querySelector('#next')
let first, round
function showQuestion() {
  const [title, correct, ...others] = games[(first + round) % games.length]
  document.querySelector('#step').textContent = '멈무의 퀴즈　' + (round+1) + ' / ' + games.length
  document.querySelector('#question').textContent = title
  const result = document.querySelector('#result')
  result.textContent = ''
  next.hidden = true
  const answers = document.querySelector('#answers')
  answers.replaceChildren()
  others.splice(Math.floor(Math.random()*3),0,correct)
  for (const answer of others) {
    const button = document.createElement('button')
    button.textContent = answer
    button.onclick = () => {
      if (answer !== correct) {
        result.textContent = '다시 해 볼까?'
        return
      }
      const last = round === games.length-1
      result.textContent = last ? '모두 맞혔어요! 참 잘했어요!' : '딩동댕! 잘했어!'
      for (const item of answers.children) item.disabled = true
      next.textContent = last ? '놀이 마치기' : '다음 문제 →'
      next.hidden = false
      next.focus()
    }
    answers.append(button)
  }
  answers.firstChild.focus()
}
document.querySelectorAll('[data-game]').forEach(button => {
  button.onclick = () => {
    document.getElementById('play').close()
    first = Number(button.dataset.game || 0)
    round = 0
    dialog.showModal()
    showQuestion()
  }
})
next.onclick = () => ++round === games.length ? dialog.close() : showQuestion()
dialog.querySelector('.close').onclick = () => dialog.close()
const animalGroups = [
  ['반려동물','Pets','#ffe2cf',
    ['1f436','강아지','Puppy'], ['1f431','고양이','Cat'], ['1f430','토끼','Rabbit'], ['1f439','햄스터','Hamster'], ['1f429','푸들','Poodle'], ['1f422', '거북이', 'Turtle'], ['1f41f', '물고기', 'Fish']],
  ['농장','Farm','#fff1b8',
    ['1f42e','소','Cow'], ['1f437','돼지','Pig'], ['1f434','말','Horse'], ['1f411','양','Sheep'], ['1f410','염소','Goat'], ['1f413', '수탉', 'Rooster'], ['1f983', '칠면조', 'Turkey']],
  ['숲','Forest','#d5f3d5',
    ['1f98a','여우','Fox'], ['1f43b','곰','Bear'], ['1f43f','다람쥐','Chipmunk'], ['1f98c','사슴','Deer'], ['1f994','고슴도치','Hedgehog'], ['1f99d', '라쿤', 'Raccoon'], ['1f9a8', '스컹크', 'Skunk']],
  ['초원','Savanna','#ffdfae',
    ['1f981','사자','Lion'], ['1f418','코끼리','Elephant'], ['1f992','기린','Giraffe'], ['1f993','얼룩말','Zebra'], ['1f98f','코뿔소','Rhino'], ['1f99b', '하마', 'Hippo'], ['1f406', '표범', 'Leopard']],
  ['바다','Ocean','#caf0ff',
    ['1f42c','돌고래','Dolphin'], ['1f433','고래','Whale'], ['1f419','문어','Octopus'], ['1f988','상어','Shark'], ['1f420','열대어','Tropical fish'], ['1f980', '게', 'Crab'], ['1f421', '복어', 'Pufferfish']],
  ['정글','Jungle','#c5f2e6',
    ['1f435','원숭이','Monkey'], ['1f42f','호랑이','Tiger'], ['1f98d','고릴라','Gorilla'], ['1f9a5','나무늘보','Sloth'], ['1f40d','뱀','Snake'], ['1f9a7', '오랑우탄', 'Orangutan'], ['1f40a', '악어', 'Crocodile']],
  ['새','Birds','#e6e1ff',
    ['1f427','펭귄','Penguin'], ['1f425','병아리','Chick'], ['1f986','오리','Duck'], ['1f989','부엉이','Owl'], ['1f99c','앵무새','Parrot'], ['1f9a2', '백조', 'Swan'], ['1f9a9', '홍학', 'Flamingo']],
  ['곤충','Insects','#ffdbea',
    ['1f98b','나비','Butterfly'], ['1f41d','꿀벌','Honeybee'], ['1f41e','무당벌레','Ladybug'], ['1f41c','개미','Ant'], ['1f997','귀뚜라미','Cricket'], ['1f41b', '애벌레', 'Caterpillar'], ['1fab2', '딱정벌레', 'Beetle']]
]
function showNames(element,ko,en){
  const left=document.createElement('span')
  const right=document.createElement('span')
  left.textContent=ko
  right.lang='en'
  right.textContent=en
  element.replaceChildren(left,right)
}
const filmColors = {
  totoro:'#23634f', majo:'#963e53', ponyo:'#08748a',
  laputa:'#305e91', howl:'#534881', karigurashi:'#53652f'
}
const films = [
  ['totoro','이웃집 토토로','1988 Hayao Miyazaki/Studio Ghibli',
    ['019','나무 터널 안에 토토로가 몇 마리 보이니?'],
    ['001','집 앞에 핀 꽃은 무슨 색일까?'],
    ['005','두 자매가 계단에서 뭘 봤을까?'],
    ['009','상자 속에 어떤 맛있는 간식이 있을까?'],
    ['015','도시락에 무엇을 담을까?'],
    ['025','초록 잎 사이에 누가 보이니?'],
    ['022','토토로의 배는 얼마나 푹신할까?']],
  ['majo','마녀 배달부 키키','1989 Eiko Kadono/Hayao Miyazaki/Studio Ghibli, N',
    ['001','키키가 풀밭에 누워 무슨 생각을 할까?'],
    ['005','키키의 리본은 무슨 색일까?'],
    ['009','빗자루가 몇 개 보이니?'],
    ['015','키키 앞에 있는 아저씨는 무엇을 쓰고 있니?'],
    ['019','걸레로 쓱싹! 어디를 닦고 있을까?'],
    ['022','자동차 안에 누가 타고 있을까?'],
    ['040','커다란 모자를 쓴 친구를 찾아봐.']],
  ['ponyo','벼랑 위의 포뇨','2008 Hayao Miyazaki/Studio Ghibli, NDHDMT',
    ['040','물고기와 눈을 마주친 두 친구를 찾아봐.'],
    ['005','파란 바다에 둥둥 뜬 건 뭘까?'],
    ['009','투명한 병 속에 누가 있니?'],
    ['013','바닷가 집 지붕은 무슨 색일까?'],
    ['015','할머니들이 누구를 바라보는지 볼까?'],
    ['035','달걀이 몇 개 보이니?'],
    ['045','웃으며 달리는 할머니들을 따라 해 볼까?']],
  ['laputa','천공의 성 라퓨타','1986 Hayao Miyazaki/Studio Ghibli',
    ['005','하얀 새들이 누구에게 날아왔을까?'],
    ['009','두 친구가 함께 보는 건 뭘까?'],
    ['013','작은 빛이 어디에서 반짝일까?'],
    ['015','빵 위에 무엇이 올라가 있니?'],
    ['019','두 친구가 꼭 붙어서 어디로 갈까?'],
    ['035','커다란 안경을 쓴 사람을 찾아봐.'],
    ['040','풀밭 위에 서 있는 로봇을 찾아봐.']],
  ['howl','하울의 움직이는 성','2004 Diana Wynne Jones/Hayao Miyazaki/Studio Ghibli, NDDMT',
    ['035','푸른 하늘 아래 누가 두 팔을 벌렸을까?'],
    ['001','모자 가게에서 제일 예쁜 모자를 골라 봐.'],
    ['005','밀짚모자의 띠는 무슨 색이니?'],
    ['009','수레에 실린 짐이 얼마나 클까?'],
    ['015','벽난로에 빨갛게 빛나는 건 뭘까?'],
    ['025','방 안에서 반짝이는 물건을 찾아봐.'],
    ['030','두 사람 뒤로 어떤 마을이 보이니?']],
  ['karigurashi','마루 밑 아리에티','2010 Mary Norton/Keiko Niwa/Studio Ghibli, NDHDMTW',
    ['022','아리에티보다 커다란 나뭇잎을 찾아봐.'],
    ['001','숲속 오솔길을 따라가면 무엇이 있을까?'],
    ['005','아리에티가 들고 가는 잎은 무슨 색일까?'],
    ['009','동그란 테두리 안을 들여다볼까?'],
    ['015','두 사람은 어디로 걸어가고 있을까?'],
    ['019','작은 집 안에서 식탁을 찾아봐.'],
    ['045','아리에티가 누구의 코를 만지고 있니?']]
]
const filmSongs = {
  totoro: ['바람이 지나는 길', 'https://audio-ssl.itunes.apple.com/itunes-assets/AudioPreview211/v4/76/4a/6f/764a6f43-7eaa-10bc-a6ed-d853063b6f85/mzaf_6175905369415098548.plus.aac.p.m4a'],
  majo: ['바다가 보이는 마을', 'https://audio-ssl.itunes.apple.com/itunes-assets/AudioPreview211/v4/03/24/90/03249016-685d-8492-dfaa-134d02f33596/mzaf_16025017632247792728.plus.aac.p.m4a'],
  ponyo: ['벼랑 위의 포뇨', 'https://audio-ssl.itunes.apple.com/itunes-assets/AudioPreview211/v4/ce/37/66/ce3766fd-534e-bd62-a081-d469328375c4/mzaf_11809419271691888549.plus.aac.p.m4a'],
  laputa: ['너를 태우고', 'https://audio-ssl.itunes.apple.com/itunes-assets/AudioPreview211/v4/14/db/97/14db97d2-c0c4-2b31-e277-1fe1033fbd20/mzaf_17465722550029332608.plus.aac.p.m4a'],
  howl: ['인생의 회전목마', 'https://audio-ssl.itunes.apple.com/itunes-assets/AudioPreview221/v4/5c/a0/52/5ca05240-eed3-fdd4-56c5-11e8f0b76f58/mzaf_5105263415815891951.plus.aac.p.m4a'],
  karigurashi: ["Arrietty's Song · 아리에티의 노래", 'https://audio-ssl.itunes.apple.com/itunes-assets/AudioPreview221/v4/53/d9/ff/53d9ff89-cb59-9ad5-4a60-67a3349486ce/mzaf_10347386610736985305.plus.aac.p.m4a']
}
const get = id => document.getElementById(id)
function speakKorean(text, onError) {
  const synth = window.speechSynthesis
  if (!synth) return false
  synth.cancel()
  const utterance = new SpeechSynthesisUtterance(text)
  utterance.lang = 'ko-KR'
  utterance.rate = .75
  utterance.onerror = event => {
    if (!['canceled', 'interrupted'].includes(event.error)) onError?.(event.error)
  }
  let completed = false
  let waiting
  const stopWaiting = () => {
    completed = true
    clearTimeout(waiting)
    synth.removeEventListener('voiceschanged', start)
  }
  const fail = () => {
    stopWaiting()
    onError?.('korean-voice-unavailable')
  }
  const start = () => {
    if (completed) return
    const koreanVoice = synth.getVoices()
      .filter(voice => /^ko([-_]|$)/i.test(voice.lang))
      .sort((a, b) => Number(b.localService) - Number(a.localService))[0]
    if (!koreanVoice) return
    stopWaiting()
    utterance.voice = koreanVoice
    utterance.lang = koreanVoice.lang || 'ko-KR'
    setTimeout(() => {
      if (location.hash === '#animal' || location.hash === '#ghibli' || location.hash === '#mummu') {
        synth.resume()
        synth.speak(utterance)
      }
    }, 60)
  }
  synth.addEventListener('voiceschanged', start)
  waiting = setTimeout(fail, 1500)
  start()
  return true
}
const viewer = get('viewer')
let slides, current, timer
const play = get('animal-play')
function setPlaying(active){
  clearTimeout(timer)
  viewer.classList.toggle('playing',active)
  play.textContent = active ? 'Ⅱ' : '▶'
  play.setAttribute('aria-label',active ? '일시정지' : '재생')
  if(active) timer=setTimeout(()=>{
    if(current===slides.length-1) setPlaying(false)
    else {
      display(1)
      setPlaying(true)
    }
  },4000)
}
play.onclick=()=>{
  const start=!viewer.classList.contains('playing')
  if(start && current===slides.length-1) display(1)
  setPlaying(start)
}
const thumbnail = src => src.replace('images/', 'images/thumbs/')
const nextImage = new Image()
nextImage.fetchPriority='low'
function preloadNext(src){
  if(document.hidden || navigator.connection?.saveData || nextImage.getAttribute('src')===src)return
  nextImage.src=src
}
get('photo').addEventListener('load',()=>{
  if(viewer.open && slides && current+1<slides.length)
    preloadNext(slides[current+1][0])
})
function display(offset=0) {
  window.speechSynthesis?.cancel()
  setPlaying(false)
  current = (current + offset + slides.length) % slides.length
  const [src,name,hint] = slides[current]
  get('reel').querySelectorAll('button').forEach((b,n)=>b.setAttribute('aria-pressed',n===current))
  get('photo').src = src
  get('photo').alt = name + ' ' + hint
  if(viewer.classList.contains('animal-view')) showNames(get('caption'),name,hint)
  else get('caption').textContent = name
  get('hint').textContent = hint
  get('position').textContent = (current+1)+' / '+slides.length
}
// Retry a failed image once, unless the viewer has moved to another slide.
document.addEventListener('error',event=>{
  const img=event.target
  if(!(img instanceof HTMLImageElement) || !img.closest('.album,#viewer,#mummu,#shelf'))return
  const src=img.getAttribute('src')
  if(!src || src.includes('?retry='))return
  setTimeout(()=>{
    if(img.isConnected && img.getAttribute('src')===src && !img.naturalWidth)
      img.src=src+'?retry=1'
  },600)
},true)
get('photo').fetchPriority='high'
function card(parent,items,index,title,label,color) {
  const button = document.createElement('button')
  if(parent==='animals'){
    const image=new Image()
    image.loading='lazy'
    image.src=items[index][0]
    image.alt=title
    const names=document.createElement('b')
    showNames(names,title,label)
    button.append(image,names)
  } else button.innerHTML = '<img loading="lazy" alt="" src="'+thumbnail(items[index][0])+'"><b>'+title+'</b><small>'+label+'</small>'
  if(color)button.style.setProperty('--film',color)
  button.onclick = () => {
    if(color)viewer.style.setProperty('--film',color)
    else viewer.style.removeProperty('--film')
    const gallery = parent==='films'
    if(gallery){
      viewer.dataset.film=films.find(film=>film[1]===title)?.[0]
      const audio=get('film-audio')
      audio.pause()
      audio.removeAttribute('src')
      audio.src=filmSongs[viewer.dataset.film][1]
    }
    viewer.classList.toggle('animal-view',!gallery)
    get('listen').hidden=!gallery&&!window.speechSynthesis
    get('listen').setAttribute('aria-label',gallery?'대표곡 재생':'이름 듣기')
    get('listen').innerHTML = gallery ? '♪ 대표곡 재생' : '<svg width="26" height="26" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M2 9H6L12 4V20L6 15H2Z"/><path d="M15 8q4 4 0 8m3 -11q7 7 0 14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'
    get('reel').hidden = false
    get('reel').replaceChildren()
    items.forEach(([src,name,hint],n)=>{
      const thumb=document.createElement('button')
      thumb.setAttribute('aria-label',(n+1)+'번째 장면 · '+(gallery?hint:name+' '+hint))
      const img=new Image()
      img.loading='lazy'
      img.fetchPriority='low'
      img.src=gallery ? thumbnail(src) : src
      img.alt=''
      thumb.append(img)
      thumb.onclick=()=>display(n-current)
      get('reel').append(thumb)
    })
    slides = items
    current = index
    display()
    play.hidden=gallery
    viewer.dataset.group=label
    viewer.showModal()
    if(!gallery && !matchMedia('(prefers-reduced-motion: reduce)').matches) setPlaying(true)
  }
  get(parent).append(button)
}
animalGroups.forEach(([title,label,tint,...animals])=>{
  const items=animals.map(([id,ko,en])=>['images/noto/emoji_u'+id+'.png',ko,en])
  card('animals',items,0,title,label,tint)
})
films.forEach(([key,title,credit,...scenes])=>{
  const items = scenes.map(([n,hint])=>['images/'+key+n+'.jpg',title,hint])
  card('films',items,0,title,scenes.length+'컷 보기 →',filmColors[key])
  const link = document.createElement('a')
  link.href = 'https://www.ghibli.jp/works/'+key+'/'
  link.textContent = title+' ↗ © '+credit
  get('studio').append(link)
})
get('prev').onclick = () => display(-1)
get('forward').onclick = () => display(1)
viewer.querySelector('.close').onclick = () => viewer.close()
viewer.onclose = () => { setPlaying(false); window.speechSynthesis?.cancel() }
viewer.onkeydown = e => {
  if (e.key==='ArrowLeft') display(-1)
  if (e.key==='ArrowRight') display(1)
}
get('listen').hidden = !window.speechSynthesis
get('listen').onclick = () => {
  if(!viewer.classList.contains('animal-view')){
    const audio=get('film-audio')
    if(audio.paused){
      audio.play().catch(()=>{get('listen').textContent='재생할 수 없어요'})
      get('listen').textContent='Ⅱ 일시정지'
    }else{
      audio.pause()
      get('listen').textContent='♪ 대표곡 재생'
    }
    return
  }
  setPlaying(false)
  speakKorean(slides[current][viewer.classList.contains('animal-view') ? 1 : 2], () => {
    get('position').textContent='한국어 음성을 찾지 못했어요. 기기의 한국어 음성 설정을 확인해 주세요.'
  })
}
const bgButton=get('totoro-music')
const filmAudio=get('film-audio')
const bgHost=document.createElement('div')
bgHost.hidden=true
get('ghibli').append(bgHost)
const bgVideo='Dsl_uppR0Zo'
let backgroundEnabled=false
let bgPlayer=null
let bgReady=false
let bgScript=null
function bgStatus(playing,label){
  bgButton.setAttribute('aria-pressed',String(playing))
  bgButton.textContent=label || (playing?'Ⅱ 멈춤':'♪ 재생')
}
function stopBackground(){
  backgroundEnabled=false
  bgReady=false
  bgPlayer?.destroy()
  bgPlayer=null
  bgHost.replaceChildren()
  bgStatus(false)
}
function syncBackground(){
  if(!backgroundEnabled || !filmAudio.paused){
    if(bgReady)bgPlayer.pauseVideo()
    bgStatus(false)
    return
  }
  if(bgReady)return bgPlayer.playVideo()
  bgStatus(false,'♪ 준비 중')
  if(!window.YT?.Player){
    if(bgScript)return
    bgScript=document.createElement('script')
    bgScript.src='https://www.youtube.com/iframe_api'
    window.onYouTubeIframeAPIReady=syncBackground
    bgScript.onerror=()=>{
      bgScript.remove()
      bgScript=null
      stopBackground()
      bgStatus(false,'♪ 재시도')
    }
    document.head.append(bgScript)
    return
  }
  if(bgPlayer)return
  const mount=document.createElement('div')
  bgHost.append(mount)
  bgPlayer=new YT.Player(mount,{
    host:'https://www.youtube-nocookie.com',
    videoId:bgVideo,
    playerVars:{playsinline:1,loop:1,playlist:bgVideo,origin:location.origin},
    events:{
      onReady:({target})=>{
        if(target!==bgPlayer)return
        bgReady=true
        target.setVolume(30)
        syncBackground()
      },
      onStateChange:({target,data})=>{
        if(target!==bgPlayer)return
        if(data===YT.PlayerState.PLAYING){
          if(!backgroundEnabled || !filmAudio.paused)return target.pauseVideo()
          bgStatus(true)
        }else if(data===YT.PlayerState.PAUSED || data===YT.PlayerState.ENDED){
          bgStatus(false)
        }
      },
      onAutoplayBlocked:({target})=>{
        if(target!==bgPlayer)return
        backgroundEnabled=false
        bgStatus(false)
      },
      onError:({target})=>{
        if(target!==bgPlayer)return
        stopBackground()
        bgStatus(false,'♪ 재시도')
      }
    }
  })
}
bgButton.onclick=()=>{
  backgroundEnabled=bgButton.getAttribute('aria-pressed')!=='true'
  syncBackground()
}
for(const event of ['play','pause','ended'])filmAudio.addEventListener(event,syncBackground)
window.addEventListener('pagehide',stopBackground)
get('film-audio').addEventListener('ended',()=>{get('listen').textContent='♪ 대표곡 재생'})
viewer.addEventListener('close',()=>{get('film-audio').pause();get('listen').textContent='♪ 대표곡 재생'})
let navigationId=0
async function navigate(){
  const id=++navigationId
  for(const link of document.querySelectorAll('a[data-pending]'))link.removeAttribute('data-pending')
  if(memberPages.includes(location.hash)){
    const links=document.querySelectorAll('a[href="'+location.hash+'"]')
    links.forEach(link=>link.setAttribute('data-pending',''))
    const result=await checkSession().catch(()=>null)
    if(id===navigationId)links.forEach(link=>link.removeAttribute('data-pending'))
    if(id!==navigationId)return
    if(!result?.loggedIn)return requireLogin()
  }
  const page = [...document.querySelectorAll('.page')].find(el=>'#'+el.id===location.hash) || get('home')
  document.querySelectorAll('.page').forEach(el=>el.hidden=el!==page)
  document.querySelectorAll('.tabs a').forEach(el=>{
    if(el.hash==='#'+page.id) el.setAttribute('aria-current','page')
    else el.removeAttribute('aria-current')
  })
  if(page===get('mummu'))requestAnimationFrame(warmBook)
  get('bear-song').pause()
  if(page!==get('home'))stopPuppySong()
  backgroundEnabled=page===get('ghibli')
  if(backgroundEnabled)syncBackground()
  else stopBackground()
  document.querySelectorAll('dialog[open]').forEach(el=>el.close())
  document.title = document.querySelector('.tabs [aria-current]').textContent+" | Ahyun's World"
  window.scrollTo(0,0)
}
async function verifyAccess(){
  if(document.hidden)return
  const result=await checkSession().catch(()=>null)
  if(!result?.loggedIn)location.replace('index.html')
}
document.addEventListener('visibilitychange',verifyAccess)
setInterval(verifyAccess,30000)
window.addEventListener('hashchange',navigate)
navigate()

// Positions within each PDF sheet, expressed at a reference width of 600.
const chapters = ['좋은 아침','친구 만나기','소풍 가자','춤추자','사랑해','잘 자요']
const story = [
  [1,155,297,56,'쿨쿨, 멈무야!','이불 속에 누가 숨었지?'],
  [3,61,292,62,'일어나, 아침이야!','친구가 멈무를 깨워요. 같이 불러 볼까?'],
  [4,440,133,62,'번쩍! 눈을 떴어.','두 팔을 쭉 펴고 기지개를 켜 봐.'],
  [4,442,215,61,'쏴아, 물방울 톡톡!','머리부터 발끝까지 깨끗하게 씻어요.'],
  [1,155,133,52,'냠냠, 맛있는 아침!','멈무는 뭘 먹고 있을까?'],

  [1,61,133,62,'빼꼼! 누구세요?','벽 뒤에 조그만 하트가 있어.'],
  [3,58,134,61,'나야, 하얀 강아지!','우리 손을 흔들며 인사해 볼까?'],
  [6,349,50,65,'나랑 놀 사람!','멈무가 두 팔을 활짝 벌렸어요.'],
  [6,443,50,62,'저요, 저요!','너도 한 손을 번쩍 들어 봐.'],
  [2,441,52,72,'좋아, 같이 가자!','까만 친구랑 하얀 친구도 왔어.'],

  [1,536,60,73,'따르릉, 출발!','둘이 자전거를 타고 어디로 갈까?'],
  [2,158,136,75,'둥실둥실 풍선!','풍선은 모두 몇 개일까?'],
  [3,540,58,74,'짜잔, 꽃밭이야!','노란 돗자리에 나란히 앉았어.'],
  [3,154,134,48,'꼬르륵, 배고파!','맛있는 도시락을 열어 볼까?'],
  [1,249,134,56,'꿀꺽, 시원해!','노란 컵을 들고 짠!'],

  [2,251,56,74,'어? 노래가 들려!','귀를 쫑긋 세우고 들어 봐.'],
  [2,346,298,72,'콩콩, 발을 굴러!','멈무랑 하나, 둘!'],
  [4,251,212,68,'랄라, 빙글빙글!','어깨를 왼쪽, 오른쪽으로 흔들어 봐.'],
  [6,64,134,70,'폴짝! 신나는 춤!','알록달록 꽃가루가 날려요.'],
  [2,253,212,74,'짝짝짝, 참 잘했어!','우리도 손뼉을 세 번 쳐 볼까?'],

  [6,73,59,70,'커다란 하트야!','친구에게 줄 선물을 만들었어.'],
  [4,63,54,74,'하트가 퐁퐁!','입으로 후~ 불어 볼까?'],
  [2,160,60,58,'내가 받았어!','분홍 하트를 꼭 안아 봐.'],
  [4,250,56,63,'하트 속에 쏙!','하얀 얼굴이 보여?'],
  [6,159,220,62,'꼬옥, 사랑해!','친구들이 서로 안아 줬어.'],

  [6,443,216,58,'하암, 졸려라.','신나게 놀았더니 눈이 감겨.'],
  [6,162,300,56,'폭신한 베개야.','머리를 살짝 기대 봐.'],
  [6,443,295,70,'무슨 꿈을 꿀까?','멈무가 폭신한 방석에서 생각에 잠겼어.'],
  [6,541,295,64,'토닥토닥, 잘 자.','친구가 살며시 안아 줬어요.'],
  [4,537,296,73,'우리 꿈에서 만나!','오늘 가장 재미있었던 놀이는 뭐야?']
]
let frame = 0
function picture(i) {
  const [sheet,x,y,size,title] = story[i]
  const box = document.createElement('span')
  box.className = 'still'
  const img = new Image()
  img.loading='lazy'
  img.alt = title
  img.src = 'images/mummu-'+sheet+'.png'
  img.style.width = 60000/size+'%'
  img.style.left = 50-x*100/size+'%'
  img.style.top = 50-y*100/size+'%'
  box.append(img)
  return box
}
function warmBook(){
  if(get('mummu').hidden || frame+1>=story.length)return
  const sheet=story[frame+1][0]
  if(!frame || sheet!==story[frame][0])preloadNext('images/mummu-'+sheet+'.png')
}
function turn(i) {
  window.speechSynthesis?.cancel()
  frame = (i+story.length)%story.length
  get('book-link').textContent = frame ? '이어 읽기 · '+(frame+1)+'쪽' : '그림책 보기'
  try { localStorage.setItem('ahyun.book.page',String(frame)) } catch {}
  const chapter = Math.floor(frame/5)
  const [,,,,title,phrase] = story[frame]
  get('mummu').dataset.theme = chapter
  const art = picture(frame)
  if(frame===0) art.replaceChildren(get('sleep').content.cloneNode(true))
  else art.querySelector('img').fetchPriority='high'
  get('scene').replaceChildren(art)
  warmBook()
  get('line').textContent = title
  get('counter').textContent = (frame+1)+' / '+story.length
  ;[...get('chapters').children].forEach((button,n)=>button.setAttribute('aria-pressed',n===chapter))
  if(get('strip').dataset.group!==String(chapter)){
    get('strip').dataset.group=chapter
    get('strip').replaceChildren()
    for(let n=chapter*5;n<chapter*5+5;n++){
      const button=document.createElement('button')
      button.append(picture(n))
      button.setAttribute('aria-label',(n+1)+'번째 장면 '+story[n][4])
      button.onclick=()=>{turn(n);get("shelf").close()}
      get('strip').append(button)
    }
  }
  ;[...get('strip').children].forEach((button,n)=>button.setAttribute('aria-pressed',n===frame%5))
}
chapters.forEach((name,i)=>{
  const button=document.createElement('button')
  button.append(picture(i*5),name)
  button.onclick=()=>turn(i*5)
  get('chapters').append(button)
})
get('ahead').onclick=get('scene').onclick=()=>turn(frame+1)
get('back').onclick=()=>turn(frame-1)
get('book').addEventListener('keydown',e=>{
  if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
    e.preventDefault()
    turn(frame+(e.key==='ArrowLeft'?-1:1))
  }
})
get('library').onclick=get('counter').onclick=()=>get('shelf').showModal()
get('quiz').onclick=()=>get('play').showModal()
for(const panel of [get('shelf'),get('play')]){
  panel.querySelector('.close').onclick=()=>panel.close()
}
const song = get('bear-song')
get('music').onclick=async()=>{
  if(!song.paused) return song.pause()
  try { await song.play() } catch { get('music').querySelector('span').textContent='재생 오류' }
}
for (const event of ['play','pause','ended']) song.addEventListener(event,()=>{
  get('music').setAttribute('aria-pressed',!song.paused)
  get('music').querySelector('span').textContent=song.paused?'동요':'멈춤'
})
get('read').disabled=!window.speechSynthesis
get('read').onclick=()=>{
  get('bear-song').pause()
  const page=frame
  speakKorean(story[frame].slice(4).join(' '), () => {
    if(page===frame) get('read').setAttribute('aria-label','한국어 음성을 찾지 못했어요. 기기 음성 설정을 확인해 주세요.')
  })
}
window.addEventListener('hashchange',()=>window.speechSynthesis?.cancel())
get('bear-song').onplay=()=>window.speechSynthesis?.cancel()
let bookmark = 0
try { bookmark = Number(localStorage.getItem('ahyun.book.page')) } catch {}
turn(Number.isInteger(bookmark) && bookmark>=0 && bookmark<story.length ? bookmark : 0)
const sceneButton = get('scene')
let gesture
sceneButton.addEventListener('touchstart',event=>{
  gesture = event.touches.length===1 ? event.touches[0] : null
},{passive:true})
sceneButton.addEventListener('touchcancel',()=>{gesture=null})
sceneButton.addEventListener('touchend',event=>{
  if(!gesture)return
  const dx = event.changedTouches[0].clientX-gesture.clientX
  const dy = event.changedTouches[0].clientY-gesture.clientY
  gesture=null
  if(Math.abs(dx)>45 && Math.abs(dx)>Math.abs(dy)*1.5){
    event.preventDefault()
    turn(frame+(dx<0 ? 1 : -1))
  }
},{passive:false})
document.querySelectorAll('.source').forEach(button=>{
  const panel=button.nextElementSibling
  button.onclick=()=>panel.showModal()
  panel.querySelector('.close').onclick=()=>panel.close()
})
