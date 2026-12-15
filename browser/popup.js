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
  out.textContent=JSON.stringify(data,null,2);
 }catch(e){out.textContent="Unavailable: "+e.message;}
});