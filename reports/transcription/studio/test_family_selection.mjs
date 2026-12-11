import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import {layoutKhipu,cordFamily} from './layout.mjs';
import {eligible,compile} from './engine.mjs';
const corpus=JSON.parse(await fs.readFile(new URL('../../../data/processed/khipus.json',import.meta.url),'utf8'));
const k=corpus.find(k=>k.id==='KH0275'),map=layoutKhipu(k.cords);
assert.deepEqual(cordFamily(map,'p7').map(n=>n.cordId),['p7','p7s1']);
const ids=cordFamily(map,'p7').filter(n=>eligible(k.cords[n.sourceIndex])).map(n=>n.cordId);assert.equal(ids.length,2);
const simple=[{id:'a',parent:'primary'},{id:'b',parent:'a'},{id:'c',parent:'b'},{id:'d',parent:'primary'}];
assert.deepEqual(cordFamily(layoutKhipu(simple),'a').map(n=>n.cordId),['a','b','c']);
assert.deepEqual(cordFamily(layoutKhipu(simple),'c').map(n=>n.cordId),['c']);
assert.deepEqual(cordFamily(layoutKhipu(simple),'missing'),[]);
const dup=layoutKhipu([{id:'a',parent:'primary',source_row:1},{id:'a',parent:'primary',source_row:2},{id:'b',parent:'a'}]);
assert.deepEqual(cordFamily(dup,'a#row1'),[]);
const cycle=layoutKhipu([{id:'a',parent:'b'},{id:'b',parent:'a'}]);assert.equal(cordFamily(cycle,'a').length,2);
let families=0;for(const specimen of corpus){const before=JSON.stringify(specimen),l=layoutKhipu(specimen.cords),roots=l.nodes.filter(n=>!n.parent&&!n.ambiguous);for(const root of roots){const family=cordFamily(l,root.id);assert.equal(new Set(family.map(n=>n.id)).size,family.length);assert.equal(family[0].id,root.id);assert.ok(family.every(n=>!n.ambiguous));families++;}assert.equal(JSON.stringify(specimen),before);}
const result={status:'passed',khipus:corpus.length,families_checked:families,KH0275_p7_family:ids,nested_descendants:true,leaf_selection:true,missing_and_ambiguous_roots_excluded:true,cycle_safe:true,source_unchanged:true};
await fs.writeFile(new URL('./family_selection_validation.json',import.meta.url),JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result));
