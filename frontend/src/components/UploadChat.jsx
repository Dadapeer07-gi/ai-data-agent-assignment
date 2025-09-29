import React, {useState} from 'react'
import axios from 'axios'

export default function UploadChat(){
  const [file, setFile] = useState(null)
  const [fileId, setFileId] = useState(null)
  const [sheets, setSheets] = useState([])
  const [selectedSheet, setSelectedSheet] = useState(null)
  const [query, setQuery] = useState("")
  const [messages, setMessages] = useState([])
  const [chartUrl, setChartUrl] = useState(null)

  const upload = async ()=>{
    if(!file) return alert('pick a file')
    const fd = new FormData()
    fd.append('file', file)
    const res = await axios.post('/upload', fd)
    setFileId(res.data.file_id)
    setSheets(res.data.sheets)
    setSelectedSheet(res.data.sheets[0])
    setMessages(prev=>[...prev, {from:'system', text:'File uploaded'}])
  }

  const ask = async ()=>{
    if(!fileId) return alert('upload first')
    setMessages(prev=>[...prev,{from:'user', text:query}])
    const res = await axios.post('/query', {file_id: fileId, sheet: selectedSheet, query})
    if(res.data.table) setMessages(prev=>[...prev, {from:'ai', text:JSON.stringify(res.data.table,null,2)}])
    if(res.data.chart) setChartUrl(res.data.chart)
    setQuery("")
  }

  return (
    <div>
      <div style={{marginBottom:12}}>
        <input type="file" onChange={e=>setFile(e.target.files[0])} />
        <button onClick={upload} style={{marginLeft:8}}>Upload</button>
      </div>

      {sheets.length>0 && (
        <div style={{marginBottom:12}}>
          <label>Sheet:</label>
          <select value={selectedSheet} onChange={e=>setSelectedSheet(e.target.value)}>
            {sheets.map(s=> <option key={s} value={s}>{s}</option>)}
          </select>
        </div>
      )}

      <div style={{marginBottom:12}}>
        <input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Ask about your data..." style={{width:'60%'}} />
        <button onClick={ask} style={{marginLeft:8}}>Ask</button>
      </div>

      <div style={{whiteSpace:'pre-wrap', background:'#f7f7f7', padding:10, minHeight:120}}>
        {messages.map((m,i)=> <div key={i}><strong>{m.from}:</strong> {m.text}</div>)}
      </div>

      {chartUrl && (
        <div style={{marginTop:12}}>
          <h3>Chart</h3>
          <img src={chartUrl} alt="chart" style={{maxWidth:'100%'}} />
        </div>
      )}
    </div>
  )
}
