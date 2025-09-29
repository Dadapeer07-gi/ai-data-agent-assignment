import React from 'react'
import UploadChat from './components/UploadChat'

export default function App(){
  return (
    <div style={{padding:20,fontFamily:'Arial'}}>
      <div style={{maxWidth:900,margin:'0 auto',background:'#fff',padding:20,borderRadius:8,boxShadow:'0 2px 10px rgba(0,0,0,0.05)'}}>
        <h1>AI Data Agent — Starter</h1>
        <UploadChat />
      </div>
    </div>
  )
}
