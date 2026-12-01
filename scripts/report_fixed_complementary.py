"""Readable report and supplementary third-cord audit for the fixed experiment."""
import json,csv,html
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'reports/fixed_complementary'
def load(name):return json.loads((OUT/name).read_text(encoding='utf8'))
def esc(value):return html.escape(str(value))
def table(headers,rows):
    return '<table><thead><tr>'+''.join(f'<th>{esc(h)}</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{esc(v)}</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table>'

def main():
    summary=load('summary.json');matches=load('matches.json');nulls=load('nulls.json');neighbors=load('KH0360_neighbors.json')
    audit=list(csv.DictReader((OUT/'all_pair_outcomes.csv').open(encoding='utf8')))
    seed=[r for r in matches if r['khipu']=='KH0360' and r['timing_cord']=='p49' and r['pitch_cord']=='p50']
    third=[]
    for c in neighbors:
        if c['id'] not in ['p47','p48','p51','p52']:continue
        values=[F(t['count_or_turns'] if t['type'] in ['S','L'] else 1) for t in c['knots']]
        hits=[];target=list(map(F,[1,1,1,2]))
        for start in range(len(values)-3):
            for reverse in [False,True]:
                x=values[start:start+4]
                if reverse:x=x[::-1]
                if all(a*target[0]==b*x[0] for a,b in zip(x,target)):hits.append(dict(start=start,reverse=reverse))
        third.append(dict(cord=c['id'],cord_twist=c['twist'],color=c['color'],thickness_cm=c['thickness_cm'],group_level_duration_counts=list(map(str,values)),
                          matches_seed_duration_1_1_1_2=hits,caveat='Supplementary group-count duration hypothesis; no group expanded into individually positioned notes'))
    (OUT/'third_cord_duration_check.json').write_text(json.dumps(third,indent=2),encoding='utf8')
    dedup={}
    for r in seed:dedup.setdefault((r['target']['part_id'],r['target']['start_index']),r)
    seedtable=table(['Voice','Measures','Target MIDI pitches','Onset gaps (beats)','Pitch direction'],
                    [(r['target']['voice'],f"{r['target']['events'][0]['measure']}–{r['target']['events'][-1]['measure']}",r['target']['pitches'],r['target']['onset_gaps_beats'],r['predicted_directions']) for r in dedup.values()])
    chance=table(['Null','Draws','Median matching sibling pairs','P(at least 1 sibling pair)','P(at least 3 pairs, both adjacency definitions)','P(longest ≥ 4)'],
                 [(f"joint bundles, block {r['block']}",r['draws'],float(np.median([v['sibling_matching_pairs'] for v in r['statistics']])),
                   f"{r['p_values']['sibling_matching_pairs']:.4f}",f"{r['p_values']['matching_pairs']:.4f}",f"{r['p_values']['longest']:.4f}") for r in nulls])
    bypair={}
    for r in matches:bypair.setdefault((r['khipu'],r['timing_cord'],r['pitch_cord']),[]).append(r)
    resulttable=table(['Khipu','Timing / pitch cord','Adjacency','Longest','Voices','Distinct target windows'],
                      [(key[0],key[1]+' / '+key[2],'; '.join(rows[0]['adjacency']),max(r['event_count'] for r in rows),', '.join(sorted({r['target']['voice'] for r in rows})),len({(r['target']['part_id'],r['target']['start_index'],r['timing_start'],r['pitch_start']) for r in rows})) for key,rows in bypair.items()])
    notes={
      'p47':'Four figure-eight knots; all recorded knot twists S. Can provide a nonuniform timing pattern, but no within-cord pitch changes under the fixed rule. Separated from p49 by p48; not silently paired across it.',
      'p48':'S CORD twist; no recorded knots; length 2 cm; color AB. Supplies no sequence of knot spacings or knot-twist transitions. Not evidence of a drum, rest or pitch without an additional rule.',
      'p49':'Four figure-eight knots, S knot twists. Positions 2.0, 2.4, 2.8, 3.2 cm. Equal relative timing.',
      'p50':'Four knots: E, 2-turn L, 2-turn L, E; knot twists S Z Z S. Predicts down, repeat, up. Both cord endpoints lack any additional recorded knot for extension.',
      'p51':'Five recorded groups: 4S, E, 4S, E, 2S. Internal positions of multiple S knots unknown. Group start gaps all 2 cm. Group counts 4,1,4,1,2 do not supply the seed holds 1,1,1,2 in either direction or available four-group window.',
      'p52':'Four 3S groups, all Z. Internal knot positions unknown. Group counts constant 3,3,3,3, so they cannot supply the unequal seed holds under one scale.'}
    neighborstable=table(['Cord','Cord twist','Color','Thickness field','Recorded knots','Finding'],
                         [(c['id'],c['twist'],c['color'],c['thickness_cm'],c['raw']['Knots'],notes[c['id']]) for c in neighbors])
    khrows=[r for r in audit if r['khipu']=='KH0360']
    failures=table(['KH0360 outcome','Adjacent relationships'],Counter(r['failure_or_result'] for r in khrows).items())
    balanced=load('balanced_unrelated.json')['statistics']
    balancecounts=Counter(v['matching_pairs'] for v in balanced)
    corpus=json.loads((ROOT/'data/processed/music.json').read_text(encoding='utf8'))
    coverage=table(['Work','Part','Sounded events','Pitched events','Coverage'],
                   [(p['song'],p['voice'],len(p['events']),sum(e.get('pitch_midi') is not None for e in p['events']),p['status']) for p in corpus])
    report=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Fixed complementary-cord experiment</title>
<style>body{{font:17px/1.55 system-ui,sans-serif;color:#182b30;background:#f8f6ef;margin:0}}main{{max-width:1180px;margin:auto;padding:32px}}h1,h2{{line-height:1.2}}h2{{margin-top:2.2em}}a{{color:#07656b}}table{{border-collapse:collapse;width:100%;font-size:14px;margin:20px 0}}th,td{{border:1px solid #b9c7c7;padding:9px;text-align:left;vertical-align:top;overflow-wrap:anywhere}}th{{background:#dfebea}}.notice{{padding:18px;border-left:6px solid #a76a2c;background:#fff1d7}}code{{background:#e5eae7;padding:2px 5px}}.scroll{{overflow-x:auto}}li{{margin:8px 0}}</style></head><body><main>
<p><a href="/">Research laboratory</a> / Fixed rules / No audio generated</p>
<h1>Complementary cords: fixed timing and twist rules</h1>
<p class="notice"><strong>No excess over the randomized-cord controls was detected.</strong> The longest nonconstant timing-and-direction match is four notes. The original sibling pair p49/p50 remains the only matching adjacent sibling pair. Two additional matches occur only when consecutive table rows, including parent–child relations, are also counted as adjacency. The twenty-score pitch corpus is unfinished; these results do not answer the full historical-score comparison.</p>
<h2>Rules held fixed</h2><ul><li>Adjacent physical knot differences give relative onset timing, using one positive tempo scale and exact ratios.</li><li>S→Z means descending pitch; Z→S means ascending pitch; unchanged knot twist means repeated pitch. No polarity reversal is selected per match.</li><li>Two neighboring cords may supply timing and pitch. Both roles, reading directions and source/score windows are searched; those same choices are searched in each null replicate.</li><li>Unknown twist, unlocated individual knots and untranscribed pitches are not filled in. Cord twist and knot twist remain separate variables.</li></ul>
<h2>Scope and longest matches</h2><p>Audited {summary['khipus']} khipus and {summary['cords']:,} cord records. There are {summary['all_adjacent_pairs']:,} labeled neighboring relationships across the two adjacency definitions; {summary['eligible_pairs']} have two usable four-knot runs, from {summary['eligible_khipus']} khipus. Search lengths are all integers from 4 through 13, the longest individually located source run. Constant-note matches are saved separately and do not count as evidence of a changing melody.</p>
<div class="scroll">{resulttable}</div><p>Repeated voices, target windows and reversed palindromic source readings are not independent discoveries. There are {summary['exact_historical_match_records']} alignment records, but only {summary['observed']['matching_pairs']} distinct cord relationships in two khipus; only one is an adjacent sibling pair. No ≥5-note match was found.</p>
<h2>KH0360 p49/p50 and the extension attempt</h2><p>Timing gaps <code>0.4, 0.4, 0.4 cm</code> correspond to <code>1, 1, 1 beats</code> at 2.5 beats/cm. Twists <code>S Z Z S</code> predict <code>down, repeat, up</code>. The original alto match is <code>62,60,60,65</code>, measures 2–3; its holds are <code>1,1,1,2 beats</code>.</p>
{seedtable}<p><strong>Soprano: no p49/p50 match under the fixed directional rule.</strong> Earlier change/repeat-only similarities are a weaker model and are not counted here. Both p49 and p50 contain exactly four individually located knots. Extension backward or forward stops at the physical record endpoints; knots on another cord are not concatenated to manufacture an extension. Music before/after the selected window is retained in the score, but has no additional paired source events to predict it.</p>
<h2>Every KH0360 pair, including failures</h2><p>There are {len(khrows)} distinct labeled neighboring relationships: {sum('adjacent_siblings' in r['adjacency'] for r in khrows)} sibling relationships and {sum('adjacent_source_rows' in r['adjacency'] for r in khrows)} consecutive-row relationships, with overlap. {sum(r['eligible']=='True' for r in khrows)} have the required source data.</p>{failures}
<p><a href="KH0360_pair_outcomes.csv">All KH0360 pair outcomes (CSV)</a> · <a href="all_pair_outcomes.csv">All archive outcomes, including unsuccessful and ineligible pairs (CSV)</a></p>
<h2>P47, p48, p51, p52 and the possible third duration cord</h2><div class="scroll">{neighborstable}</div>
<p>All six listed cords have thickness field 0.0, treated as unmeasured rather than an actual zero diameter. The supplementary duration-count test gives L/S their recorded turns/counts and other groups weight 1, with one duration scale. None of p47/p48/p51/p52 supplies <code>1,1,1,2</code>. This is a failed simple duration hypothesis, not a rejection of every possible three-cord system. <a href="third_cord_duration_check.json">Exact third-cord count audit</a>.</p>
<h2>Can type, turns, color or thickness give pitch-change magnitude?</h2><p>The seed requires a two-semitone descent and five-semitone ascent. On p50, destination count weights are <code>2,1</code> for those changes; source weights are <code>1,2</code>. Neither direct nor reciprocal counts, timing-cord counts, count differences, nor the previously declared type weights reproduce <code>2,5</code> with one shared scale. Some other matched passages have equal interval sizes; a constant feature can fit those after choosing a scale, but provides no independent magnitude information.</p><p>Knot type differs between the two change destinations (L and E); assigning an arbitrary value to each type could fit two observations by construction. No such fitted type code is accepted here. Color is constant along each source cord, so it cannot directly distinguish its unequal within-cord changes. Thickness is unmeasured for the focal cords. A general magnitude code remains unestablished. Per-alignment numerical failures and any trivial fits are retained in <a href="matches.json">matches.json</a>.</p>
<h2>Do matches occur more often than expected by chance?</h2><p>The primary frequency endpoint is the number of matching adjacent sibling pairs: observed <strong>1</strong>. A second definition counts adjacent recorded rows, including parent–child rows: observed <strong>3</strong>. Each of three preset nulls uses 1,999 replicates, preserving the physical span, knot counts, type/count/twist associations and gap inventory. Blocks of two or three preserve local structure. The complete eligible archive search is repeated in every replicate; the same randomized cord is shared by all overlapping pairs.</p>
{chance}<p>These are Monte Carlo tail probabilities, not probabilities that the hypothesis is true. The three-bundle null has little power for four-knot fragments because its first three gap/knot bundles can form one immovable block. Its P=1 is an uninformative conservative result. The ordinary bundle null also provides no support for excess matches. No longer match appears unusually often under any control.</p>
<h2>Unrelated music and accounting controls</h2><p>Bach BWV 269 produces {summary['bach']['matching_pairs']} matching sibling pairs, longest four notes. It offers more score windows, so raw musical-style frequencies are not directly comparable. In 999 draws matching the available historical target-window counts at every length, Bach gives this distribution of matching cord pairs: <code>{esc(dict(sorted(balancecounts.items())))}</code>. This is a descriptive opportunity-matched control, not evidence of Andean specificity.</p>
<p>The documented Puruchuco accounting hierarchy maps locally to {', '.join(summary['accounting_khipus'])}. Its six available members have <strong>zero eligible complementary pairs</strong> under these individual-knot requirements. Consequently no accounting-versus-other match-rate inference is possible; zero matches is not negative evidence when there were no eligible trials. The seventh historical sample #9 is unavailable in this mapped cohort. Accounting use does not prove that an object could never have had other uses. Source: <a href="https://repositoriodigital.bnp.gob.pe/bnp/recursos/2/html/el-imperio-inka/296/">Gary Urton, El imperio inka, p.296</a>.</p>
<h2>Historical-score coverage: requested comparison remains incomplete</h2><p>All machine-readable historical parts were inspected. Only Hanacpachap measures 1–6 contain pitches: 64 note events. The two Tupamaro excerpts supply rhythms but no pitches, so they cannot satisfy a pitch-direction test. All eighteen original Martínez Compañón plates containing twenty works are archived, but full transcriptions remain incomplete. Unknown pitches are never treated as successful or unsuccessful musical matches.</p><div class="scroll">{coverage}</div>
<p>The request to compare all twenty complete scores remains outstanding. These statistics are conditional on the small existing pitch corpus and the selected rules; they neither validate nor disprove an ancient musical encoding.</p>
<h2>Audit and reproduction</h2><ul><li><a href="protocol.json">Full fixed protocol and limitations</a></li><li><a href="summary.json">Summary</a>, <a href="nulls.json">all 5,997 null statistics</a>, <a href="balanced_unrelated.json">balanced unrelated controls</a></li><li><a href="matches.json">Successful alignments and magnitude tests</a>, <a href="unrelated_matches.json">unrelated alignments</a>, <a href="constant_matches.json">constant-note similarities</a></li><li><a href="input_hashes.json">Input hashes</a>; duplicate cord identifiers KH0521/p75 and KH0702/p87m1 are excluded from modeling and retained as source ambiguities.</li><li>Reproduce: <code>python scripts/fixed_complementary.py --draws 1999</code>, then <code>python scripts/report_fixed_complementary.py</code>, then <code>python scripts/verify_fixed_complementary.py</code>.</li></ul>
</main></body></html>'''
    (OUT/'report.html').write_text(report,encoding='utf8')
    marker='<!-- FIXED_COMPLEMENTARY_UPDATE -->';end='<!-- END_FIXED_COMPLEMENTARY_UPDATE -->'
    update=f'''{marker}
## Latest fixed complementary-cord experiment

[Read the full report](reports/fixed_complementary/report.html) and [all pair outcomes](reports/fixed_complementary/all_pair_outcomes.csv). The fixed S→Z down / Z→S up rule and exact spacing ratios were applied across 677 khipus. The longest nonconstant match remains four notes. One adjacent sibling pair matches (KH0360 p49/p50); two additional relationships match only under the separately labeled consecutive-row adjacency definition. All KH0360 failures and neighboring-cord records are included.

Across 5,997 joint-bundle/block randomizations, no excess match frequency was detected. The original alto match's two- and five-semitone changes remain unexplained by the tested turn/type features. P48 has S **cord** twist and no knots. The six documented Puruchuco accounting controls have zero eligible pairs, preventing a useful accounting-rate comparison. Only 64 historical note events have transcribed pitches; the full twenty-score comparison remains incomplete.

{end}

'''
    for name in ['README.md','FINDINGS.md','PROGRESS.md','RESEARCH.md','SOURCES.md']:
        path=ROOT/name;text=path.read_text(encoding='utf8')
        if marker in text:
            before,tail=text.split(marker,1);text=before+tail.split(end,1)[1].lstrip('\n')
        path.write_text(update+text,encoding='utf8')
    print('Wrote fixed-rule report and third-cord count audit')

if __name__=='__main__':main()
