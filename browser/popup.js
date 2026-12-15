document.getElementById("load").addEventListener("click",async()=>{
 const out=document.getElementById("result");
 out.textContent="Loading...";
 try{
  const asset=document.getElementById("asset").value.trim().toUpperCase();
  const tf=document.getElementById("tf").value;
  if(!/^[A-Z0-9]{2,15}$/.test(asset)) throw new Error("Invalid asset");
  const response=await fetch("http://127.0.0.1:8765/analysis?"+new URLSearchParams({asset,tf}),{signal:AbortSignal.timeout(45000)});
  const data=await response.json();
  if(!response.ok) throw new Error(data.error||"API error");
  const lines=[data.asset+" / "+data.timeframe,"Last close: "+(data.last_close??"Unavailable")];
  for(const p of data.plans??[]){
   lines.push("",p.direction==="bullish"?"LONG":"SHORT","Score: "+p.score+"/100","Signal: "+new Date(p.timestamp).toISOString(),"Entry: "+p.entry,"SL: "+p.stop,...p.targets.map((t,i)=>"TP"+(i+1)+": "+t));
  }
  if(!data.plans?.length) lines.push("No historical candidates");
  out.textContent=lines.join("\n");
 }catch(e){out.textContent="Unavailable: "+e.message;}
});