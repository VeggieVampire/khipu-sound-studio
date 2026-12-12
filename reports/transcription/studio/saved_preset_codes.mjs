// Assign once; keep codes with saved records rather than deriving them from array order.
export function assignSavedCodes(records,nextNumber=1){
 const valid=code=>typeof code==='string'&&/^SAVED-[0-9]{3,}$/.test(code)&&Number.isSafeInteger(Number(code.slice(6)))&&Number(code.slice(6))>0;
 let next=Number.isSafeInteger(nextNumber)&&nextNumber>0?nextNumber:1;
 for(const p of records)if(valid(p.code))next=Math.max(next,Number(p.code.slice(6))+1);
 const used=new Set();const saved=records.map(p=>{let code=p.code;if(!valid(code)||used.has(code)){code='SAVED-'+String(next++).padStart(3,'0');}used.add(code);return {...p,code};});
 return {saved,nextNumber:next};
}
