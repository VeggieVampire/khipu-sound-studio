import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
import {layoutKhipu,knotSymbol,playbackColumns,attachmentDepthCm} from './layout.mjs';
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
const specimen=corpus.find(k=>k.id==='KH0275'),family=layoutKhipu(specimen.cords,{rowStep:450,pixelsPerCm:6}),parent=family.nodes.find(n=>n.id==='p7'),child=family.nodes.find(n=>n.id==='p7s1');
assert.ok(child.x>parent.x);assert.equal(child.parent,'p7');assert.equal(child.attachmentDepthCm,15.5);assert.equal(child.y-parent.y,15.5*6);
assert.equal(child.y+27+2.5*6,parent.y+27+18*6);
assert.equal(attachmentDepthCm({raw:{Position:'(1:8)(1:10)'},length_cm:30},2),null);
assert.equal(attachmentDepthCm({raw:{Position:'(2:10)'},length_cm:30},2),10);
for(const object of corpus){const l=layoutKhipu(object.cords,{rowStep:450,pixelsPerCm:6}),by=new Map(l.nodes.map(n=>[n.id,n]));for(const e of l.edges){assert.notEqual(e.parent,e.child);assert.ok(by.get(e.child).x>by.get(e.parent).x);if(e.attachmentDepthCm!==null)assert.ok(Math.abs((by.get(e.child).y-by.get(e.parent).y)/6-e.attachmentDepthCm)<1e-8);}}
const k=corpus.find(k=>k.id==='KH0517'),map=layoutKhipu(k.cords);
assert.ok(map.edges.some(e=>e.parent==='p181s1'&&e.child==='p181s1s1'));
const symbols=['E','L','S'].map(type=>knotSymbol({type,eligible:true,count_or_turns:4},0,0));
assert.equal(new Set(symbols).size,3);assert.ok(knotSymbol({eligible:false},0,0).includes('path'));
const many=corpus.find(k=>k.cords.filter(eligible).length>=30),tracks=many.cords.filter(eligible).slice(0,30).map(c=>({cord:c.id,offsetMs:0,muted:false}));
const p=compile(many,{tracks,secondsPerCm:.45,cycle:0,alignment:'first',mode:'drums',palette:{},control:{type:'original'}});
assert.equal(p.tracks.length,30);
const summary={status:'passed',khipus:corpus.length,source_cord_records:nodes,recorded_parent_links:edges,duplicate_name_records_preserved:duplicates,all_nodes_finite:true,known_KH0517_family_connected:true,knot_type_symbols_distinct:true,thirty_simultaneous_cords_compile:true,source_unchanged:true,no_self_edges:true,child_branches_sideways:true,unambiguous_attachment_depths_preserved:true,KH0275_p7_child_attachment_cm:15.5};
await fs.writeFile(new URL('layout_validation.json',here),JSON.stringify(summary,null,2)+'\n');console.log(JSON.stringify(summary));
