// Signed fixed-point sums. Units use their full input scale; money rejects sub-cent data.
function exactText(rows,key,money=key!=='units_sold') {
  if(!rows.length || rows.some(r=>r[key]===null || r[key]===undefined)) return null;
  const parsed=rows.map(r=>{
    const m=/^([+-]?)(\d+)(?:\.(\d+))?$/.exec(String(r[key]));
    if(!m) throw new Error('Invalid decimal input');
    const fraction=m[3]||'';
    if(money && fraction.length>2 && /[1-9]/.test(fraction.slice(2))) throw new Error('Sub-cent money requires an explicit policy');
    return {negative:m[1]==='-',whole:m[2],fraction};
  });
  const scale=money?2:Math.max(0,...parsed.map(p=>p.fraction.length));
  const sum=parsed.reduce((a,p)=>a+(p.negative?-1n:1n)*BigInt(p.whole+p.fraction.slice(0,scale).padEnd(scale,'0')),0n);
  const digits=(sum<0n?-sum:sum).toString().padStart(scale+1,'0');
  return (sum<0n?'-':'')+(scale?digits.slice(0,-scale)+'.'+digits.slice(-scale):digits);
}
function amount(rows,key){const value=exactText(rows,key);return value===null?null:Number(value);}
function formatExact(value, minimum=2){
  if(value===null)return 'N/A';
  const [whole,fraction='']=value.split('.');
  return whole.replace(/\B(?=(\d{3})+(?!\d))/g,',')+'.'+fraction.padEnd(minimum,'0');
}
