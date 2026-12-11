const $ = selector => document.querySelector(selector)
const puzzles = await (await fetch('puzzles.json')).json()
const number = n => String(n+1).padStart(2,'0')
const group = n => n < 21 ? 'Tensor puzzles' : n < 25 ? 'Recommendations' : 'Gradients'
const title = p => p.name[0].toUpperCase()+p.name.slice(1).replaceAll('_',' ')
const starter = p => 'def '+p.name+'('+p.params.join(', ')+'):\n    return ...'
const drafts = puzzles.map(starter)
const results = []
const solved = new Set()
let index = 0, worker, ready = false, running = false, timer
const editor = CodeMirror.fromTextArea($('textarea'), {
  mode:'python', lineNumbers:true, indentUnit:4, tabSize:4, screenReaderLabel:'Python solution',
  extraKeys:{ Tab:cm => cm.somethingSelected()?cm.indentSelection('add'):cm.execCommand('insertSoftTab') }
})
if (/Mac|iPhone|iPad/.test(navigator.platform)) $('kbd').textContent='⌘ ↵'
function element(tag, parent, content, cls=''){
  const el = document.createElement(tag)
  el.className = cls
  el.textContent = content
  parent.append(el)
  return el
}
function example(label, value, target=false){
  const line = element('div',$('#example'),label,'exampleLine'+(target?' target':''))
  if(!Array.isArray(value)) return element('span',line,String(value))
  const grid = element('div',line,'','grid')
  const rows = Array.isArray(value[0])?value:[value]
  grid.style.gridTemplateColumns='repeat('+rows[0].length+', minmax(38px,auto))'
  for(const x of rows.flat()){
    element('span',grid,typeof x==='boolean'?(x?'True':'False'):Number(x.toFixed(4)))
  }
}
function progress(){
  $('#progress').textContent=solved.size+' / '+puzzles.length+' solved'
}
function output(r){
  const cases = r?.cases || []
  const picker = $('#cases')
  picker.replaceChildren()
  picker.hidden = cases.length < 2
  cases.forEach((item,i)=>picker.add(new Option('Case '+(i+1)+(item.ok?' ✓':' ×'),i)))
  picker.selectedIndex = Math.max(0,cases.findIndex(item=>!item.ok))
  function renderCase(){
    const item = cases[picker.selectedIndex]
    $('#comparison').hidden = !item
    $('#out').textContent = item?.actual ?? r?.text ?? '—'
    $('#expected').textContent = item?.expected || ''
    $('#args').textContent = item?.inputs || ''
    $('#logs').textContent = item?.logs || r?.logs || ''
    $('#prints').hidden = !$('#logs').textContent
  }
  picker.onchange = renderCase
  renderCase()
  $('#inputs').open = $('#prints').open = false
  $('#console').classList.toggle('pass',Boolean(r?.passed))
  $('#result').textContent = r?.label || ''
  $('#console').scrollTop=0
}
function select(n){
  if(running) stop()
  index=n
  const p=puzzles[n]
  $('#category').textContent=number(n)+' / '+puzzles.length
  $('h1').textContent=title(p)
  $('#prompt').textContent=p.prompt
  $('#hint').textContent=p.hint
  $('#rules').textContent=n<21?'Aim for one return line under 80 characters. Use arithmetic, comparisons, @, indexing, shape and earlier helpers. Avoid loops and library shortcuts. Tests check values and shapes only.':'Use any NumPy operations. Multiple lines are welcome. Tests check shapes and values with floating-point tolerance.'
  document.querySelectorAll('details').forEach(d=>d.open=false)
  $('#example').replaceChildren()
  p.params.forEach((key,i)=>example(key+' =',p.tests[0].args[i]))
  example('→',p.tests[0].want,true)
  $('#prev').disabled=n===0
  $('#next').disabled=n===puzzles.length-1
  editor.setValue(drafts[n])
  editor.clearHistory()
  output(results[n])
  window.scrollTo(0,0)
}
editor.on('change',()=>{
  if(editor.getValue()===drafts[index]) return
  drafts[index]=editor.getValue()
  results[index]=null
  solved.delete(index)
  progress()
  output()
})
$('#prev').onclick=()=>select(index-1)
$('#next').onclick=()=>select(index+1)
$('#menu').onclick=()=>{
  const list=$('#list')
  list.replaceChildren()
  puzzles.forEach((p,n)=>{
    if(n===0||group(n)!==group(n-1))element('h3',list,group(n))
    const item=element('button',list,'',n===index?'active':'')
    element('span',item,solved.has(n)?'✓':number(n))
    item.append(title(p))
    item.onclick=()=>{$('dialog').close();select(n)}
  })
  $('dialog').showModal()
  $('.active').scrollIntoView({block:'nearest'})
}
$('#close').onclick=()=>$('dialog').close()
$('#reset').onclick=()=>{
  if(drafts[index]!==starter(puzzles[index])&&!confirm('Reset this solution to its starter code?'))return
  if(running)stop()
  editor.setValue(starter(puzzles[index]))
  output()
  results[index]=null
}
const dark = $('#dark')
dark.checked = document.documentElement.dataset.theme === 'dark'
dark.onchange = () => {
  document.documentElement.dataset.theme = dark.checked ? 'dark' : 'light'
}
const vim = $('#vim')
vim.checked = false
vim.onchange = () => {
  if(!vim.checked) CodeMirror.Vim.handleKey(editor,"<Esc>")
  editor.setOption('keyMap',vim.checked?'vim':'default')
  if(!vim.checked) $('#mode').textContent = ''
  editor.focus()
}
editor.on('vim-mode-change', event => {
  $('#mode').textContent = vim.checked ? event.mode : ''
})
const runButton=$('#run'), original=runButton.innerHTML
function finish(){
  clearTimeout(timer)
  running=false
  runButton.innerHTML=original
  editor.setOption('readOnly',false)
}
function start(){
  ready=false
  $('#status').textContent='Loading Python…'
  worker=new Worker('worker.js')
  function fail(message){
    finish()
    worker.terminate()
    worker=null
    ready=false
    $('#status').textContent='Run to retry'
    output({label:'Could not load Python',text:message})
  }
  worker.onerror=e=>fail(e.message)
  worker.onmessage=({data})=>{
    if(data.error)return fail(data.error)
    if(data.ready){
      ready=true
      $('#status').textContent=''
      if(running)execute()
      return
    }
    finish()
    results[index]=data
    output(data)
    if(data.passed)solved.add(index)
    else solved.delete(index)
    progress()
  }
}
function stop(){
  worker.terminate()
  finish()
  output({label:'Stopped'})
  start()
}
function execute(){
  worker.postMessage({...puzzles[index],code:drafts[index],available:puzzles.slice(0,index).map(p=>p.name)})
  timer=setTimeout(()=>{stop();output({label:'Time limit reached',text:'Execution stopped after 8 seconds.'})},8000)
}
function run(){
  if(running)return stop()
  if(!worker)start()
  running=true
  editor.setOption('readOnly',true)
  runButton.textContent='Stop'
  output({label:ready?'Running…':'Starting Python…'})
  if(ready)execute()
}
runButton.onclick=run
document.addEventListener('keydown',e=>{
  if((e.ctrlKey||e.metaKey)&&e.key==='Enter'&&!$('dialog').open){
    e.preventDefault()
    e.stopPropagation()
    run()
  }
},true)
select(0)
progress()
start()
