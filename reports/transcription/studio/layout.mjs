// Exact attachment depths are used only where the parent Position field is unambiguous.
export function attachmentDepthCm(parent,childCount){
 const raw=String(parent.raw?.Position??'').replace(/\s/g,''),groups=[...raw.matchAll(/\((\d+):(\d*\.?\d+)\)/g)];
 if(!groups.length||groups.map(m=>m[0]).join('')!==raw||groups.reduce((n,m)=>n+Number(m[1]),0)!==childCount||childCount<1)return null;
 const depths=groups.map(m=>Number(m[2])),depth=depths[0];if(depths.some(d=>d!==depth)||!Number.isFinite(depth)||depth<0||(Number.isFinite(parent.length_cm)&&depth>parent.length_cm))return null;
 return depth;
}
export function layoutKhipu(cords,{rowStep=225,pixelsPerCm=null}={}){
 const counts=new Map();cords.forEach(c=>counts.set(c.id,(counts.get(c.id)||0)+1));
 const records=cords.map((c,i)=>({id:counts.get(c.id)>1?c.id+'#row'+(c.source_row??i):c.id,cordId:c.id,sourceIndex:i,ambiguous:counts.get(c.id)>1,parent:c.parent}));
 const byId=new Map(records.map(c=>[c.id,c])),children=new Map(records.map(c=>[c.id,[]])),roots=[];
 for(const c of records){if(c.parent!==c.id&&counts.get(c.parent)===1&&byId.has(c.parent))children.get(c.parent).push(c.id);else roots.push(c.id);}
 const visited=new Set(),nodes=[],edges=[];let slot=0,maxDepth=0;
 function place(id,depth,parent=null,y=80,attachment=null){
  if(visited.has(id))return;visited.add(id);maxDepth=Math.max(maxDepth,depth);
  const record=byId.get(id),x=70+slot++*82,node={...record,x,y,depth,parent,attachmentDepthCm:attachment};nodes.push(node);
  if(parent)edges.push({parent,child:id,attachmentDepthCm:attachment});
  const kids=children.get(id),at=attachmentDepthCm(cords[record.sourceIndex],kids.length);
  for(const child of kids)place(child,depth+1,id,at!==null&&pixelsPerCm!==null?y+at*pixelsPerCm:y+rowStep,at);
 }
 roots.forEach(id=>place(id,0));for(const c of records)if(!visited.has(c.id))place(c.id,0);
 return {nodes,edges,width:Math.max(700,slot*82+70),height:Math.max(330,(maxDepth+1)*rowStep+100,...nodes.map(n=>n.y+rowStep+40))};
}
export function knotSymbol(n,x,y,color='#6c4a32',showCount=false){
 if(showCount){const value=Number(n.count_or_turns),known=n.count_or_turns!==null&&n.count_or_turns!==''&&Number.isFinite(value)&&value>0,label=known?String(value):'?',kind=n.type==='L'?'turns':'count';return knotSymbol(n,x,y,color)+`<text class="knot-count" data-knot-count="${known?value:''}" x="${x+11}" y="${y+3}" font-size="10" font-weight="600" fill="#324d3d" stroke="#fffdf7" stroke-width="3" paint-order="stroke" pointer-events="none"><title>Recorded ${kind}: ${label}${!n.eligible?' · uncertain source entry':''}</title>${label}</text>`;}
 const base=`fill="${color}" stroke="#392e24" stroke-width="1"`;
 if(!n.eligible)return `<path d="M${x},${y-7}l7,7l-7,7l-7,-7z" fill="#fff9ef" stroke="#a23f32" stroke-width="2"/>`;
 if(n.type==='E')return `<path d="M${x},${y}c-11,-12 -11,12 0,0c11,-12 11,12 0,0" fill="none" stroke="${color}" stroke-width="4"/>`;
 if(n.type==='L'){const turns=Math.max(2,Math.min(9,Number(n.count_or_turns)||2));return Array.from({length:turns},(_,i)=>`<rect x="${x-6}" y="${y+(i-(turns-1)/2)*3-1}" width="12" height="2.6" rx="1" ${base}/>`).join('');}
 if(n.type==='S')return `<circle cx="${x}" cy="${y}" r="5" ${base}/>`;
 return `<rect x="${x-5}" y="${y-5}" width="10" height="10" ${base}/>`;
}

export function playbackColumns(count){const width=Math.max(460,70+count*110);return {width,x:Array.from({length:count},(_,i)=>count===1?width/2:100+i*(width-160)/Math.max(1,count-1))};}

// Follow the displayed, unambiguous source relationships; never infer names.
export function cordFamily(map,rootId){
 const byId=new Map(map.nodes.map(n=>[n.id,n])),children=new Map();
 for(const e of map.edges){if(!children.has(e.parent))children.set(e.parent,[]);children.get(e.parent).push(e.child);}
 const result=[],seen=new Set();
 function visit(id){if(seen.has(id))return;seen.add(id);const n=byId.get(id);if(!n||n.ambiguous)return;result.push(n);for(const child of children.get(id)||[])visit(child);}
 visit(rootId);return result;
}

export function recordedOrigins(cords){
 const by=new Map(),children=new Map(),out=new Map(),visiting=new Set();
 for(const c of cords){if(!by.has(c.id))by.set(c.id,[]);by.get(c.id).push(c);if(!children.has(c.parent))children.set(c.parent,[]);children.get(c.parent).push(c);}
 function origin(id){if(out.has(id))return out.get(id);const records=by.get(id);if(!records||records.length!==1||visiting.has(id))return null;visiting.add(id);const c=records[0];let depth=null;
 if(c.parent==='primary')depth=0;else {const parents=by.get(c.parent);if(parents?.length===1){const base=origin(c.parent),at=attachmentDepthCm(parents[0],(children.get(c.parent)||[]).length);if(base!==null&&at!==null)depth=base+at;}}
 visiting.delete(id);out.set(id,depth);return depth;}
 for(const id of by.keys())origin(id);return out;
}
