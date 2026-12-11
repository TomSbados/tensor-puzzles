async function start() {
  importScripts('vendor/pyodide.js')
  const py = await loadPyodide({indexURL: new URL('vendor/', location.href).href})
  await py.loadPackage('numpy')
  py.runPython(await (await fetch('runner.py')).text())
  self.onmessage = ({data}) => {
    try {
      py.globals.set('submission', JSON.stringify(data))
      postMessage(JSON.parse(py.runPython('check(submission)')))
    } catch (e) {
      postMessage({label:'Python error', text:String(e)})
    }
  }
  postMessage({ready:true})
}
start().catch(e => postMessage({error:String(e)}))
