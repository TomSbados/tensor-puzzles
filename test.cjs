const { loadPyodide } = require('./dist/vendor/pyodide.js')
const fs = require('node:fs')
const assert = require('node:assert/strict')
const puzzles = require('./dist/puzzles.json')
const expressions = [
 'arange(i)*0+1','a@ones(a.shape[0])','a[:,None]*b','a[arange(a.shape[0]),arange(a.shape[0])]','arange(j)[:,None]==arange(j)','arange(j)[:,None]<=arange(j)','a@triu(a.shape[0])','a-(arange(i)>0)*a[arange(i)-1]','where(arange(2)[:,None]==0,a,b)','a[(arange(i)+1)%i]','a[::-1]','(arange(i)[:,None]==cumsum(g)-1)@(g*v)','a[arange(j)%i]*(arange(j)<i)','values*(arange(values.shape[1])<length[:,None])','ones(a.shape[0])@(a[:,None]==arange(j))','values@(link[:,None]==arange(j))','a[arange(i*j)//j,arange(i*j)%j]','i+(j-i)*arange(n)/(n-1+(n==1))','where(a==0,b,a>0)','a*ones(d[0])[:,None]','(v[:,None]>=boundaries)@ones(boundaries.shape[0])',
 '(lambda z:z.T@z)(R/np.where(np.linalg.norm(R,axis=0)==0,1,np.linalg.norm(R,axis=0)))',
 'np.where(R!=0,0,(R@S)/np.where((s:=(R!=0)@np.abs(S))==0,1,s))',
 '(lambda e:(U-lr*(e@V))@(V-lr*(e.T@U)).T)((U@V.T-R)*(R!=0))',
 'np.clip(X@W,0,None)@np.clip(Y@B,0,None).T',
 '(lambda h:(h-y)*(1-h*h)*x)(np.tanh(x@w+b))'
]
async function test(){
 const py=await loadPyodide({indexURL:__dirname+'/dist/vendor/'})
 await py.loadPackage('numpy')
 py.runPython(fs.readFileSync('dist/runner.py','utf8'))
 function check(i,body){
   const p=puzzles[i]
   const code='def '+p.name+'('+p.params.join(', ')+'):\n    '+body
   py.globals.set('submission',JSON.stringify({...p,available:puzzles.slice(0,i).map(x=>x.name),code}))
   return JSON.parse(py.runPython('check(submission)'))
 }
 puzzles.forEach((p,i)=>{
   const r=check(i,'return '+expressions[i])
   assert.ok(r.passed,p.name+JSON.stringify(r))
   assert.ok(!check(i,'return ...').passed)
 })
 assert.match(check(0,'return 1/0').cases[0].actual,/Line 2/)
 assert.match(check(0,'return (').text,/SyntaxError/)
 assert.match(check(0,'return np.ones((1,i))').cases[0].actual,/Shape/)
 const partial=check(0,'return np.ones(5)')
 assert.equal(partial.label,'1 of 4 tests passed')
 assert.equal(partial.cases[1].ok,false)
 assert.equal(partial.cases[1].expected,'[1]\nShape (1,)')
 const printed=check(2,'print(a)\n    return a[:,None]*b')
 assert.equal(printed.cases[0].logs,'[1 2 3]')
 assert.equal(printed.cases[0].actual,printed.cases[0].expected)
 assert.match(printed.cases[0].actual,/\n/)
 console.log(puzzles.length,'exercises verified')
}
test().catch(e=>{console.error(e);process.exitCode=1})
