import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
import {layoutKhipu,knotSymbol,playbackColumns} from './layout.mjs';
import {compile,eligible} from './engine.mjs';
const root=new URL('../../../',import.meta.url),here=new URL('./',import.meta.url);
const corpus=JSON.parse(await fs.readFile(new URL('data/processed/khipus.json',root),'utf8'));
let nodes=0,edges=0,duplicates=0;
for(const k of corpus){
 const before=JSON.stringify(k),l=layoutKhipu(k.cords),by=new Map(l.nodes.map(n=>[n.id,n]));
 assert.equal(l.nodes.length,k.cords.length);assert.equal(by.size,k.cords.length);
 for(const n of l.nodes){assert.ok(Number.isFinite(n.x)&&Number.isFinite(n.y));assert.equal(k.cords[n.sourceIndex].id,n.cordId);}
 for(const e of l.edges)assert.equal(k.cords[by.get(e.child).sourceIndex].parent,by.get(e.parent).cordId);
 assert.equal(JSON.stringify(k),before);nodes+=l.nodes.length;edges+=l.edges.length;duplicates+=l.nodes.filter(n=>n.ambiguous).length;
}
for(const count of [1,3,4,30,300]){const columns=playbackColumns(count);assert.equal(columns.x.length,count);assert.ok(columns.x.every(x=>x>0&&x<columns.width));assert.ok(columns.x.every((x,i)=>!i||x>columns.x[i-1]));}
const k=corpus.find(k=>k.id==='KH0517'),map=layoutKhipu(k.cords);
assert.ok(map.edges.some(e=>e.parent==='p181s1'&&e.child==='p181s1s1'));
const symbols=['E','L','S'].map(type=>knotSymbol({type,eligible:true,count_or_turns:4},0,0));
assert.equal(new Set(symbols).size,3);assert.ok(knotSymbol({eligible:false},0,0).includes('path'));
const many=corpus.find(k=>k.cords.filter(eligible).length>=30),tracks=many.cords.filter(eligible).slice(0,30).map(c=>({cord:c.id,offsetMs:0,muted:false}));
const p=compile(many,{tracks,secondsPerCm:.45,cycle:0,alignment:'first',mode:'drums',palette:{},control:{type:'original'}});
assert.equal(p.tracks.length,30);
const summary={status:'passed',khipus:corpus.length,source_cord_records:nodes,recorded_parent_links:edges,duplicate_name_records_preserved:duplicates,all_nodes_finite:true,known_KH0517_family_connected:true,knot_type_symbols_distinct:true,thirty_simultaneous_cords_compile:true,source_unchanged:true};
await fs.writeFile(new URL('layout_validation.json',here),JSON.stringify(summary,null,2)+'\n');console.log(JSON.stringify(summary));
