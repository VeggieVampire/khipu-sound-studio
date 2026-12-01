"""Audit saved best-per-rule comparisons without generating audio or new p-values."""
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]

def main():
    records = json.loads((ROOT/'reports/sound_patterns/matches.json').read_text())
    checked = []
    for record in records:
        for candidate in record['best_by_rule']:
            x = np.asarray(candidate['feature_values'], float)
            y = np.asarray(candidate['target_values'], float)
            row = {key: record[key] for key in ['sequence_id', 'khipu', 'cord', 'note_count', 'source', 'source_row']}
            row.update({key: candidate[key] for key in ['rule', 'transform', 'song', 'voice', 'measure_start', 'measure_end', 'feature_values', 'target_values']})
            if candidate['rule'] == 'knot_twist_to_pitch_direction':
                mapping = candidate['twist_mapping']
                predicted = np.array([mapping['S'] if v == -1 else mapping['Z'] for v in x])
                row.update(mapping=mapping, mapped_values=predicted.tolist(), exact_mapped_categories=bool(np.array_equal(predicted, y)))
            else:
                # Direct and proportional equality concern raw features, regardless
                # of the transform that originally selected this comparison.
                scale = float(x@y/(x@x))
                slope, intercept = np.linalg.lstsq(np.column_stack([x, np.ones(len(x))]), y, rcond=None)[0]
                row.update(exact_raw_values=bool(np.allclose(x, y, atol=1e-10, rtol=0)),
                           exact_one_scale=bool(np.allclose(scale*x, y, atol=1e-10, rtol=0)),
                           scale=scale,
                           exact_affine=bool(np.allclose(slope*x+intercept, y, atol=1e-10, rtol=0)),
                           slope=float(slope), intercept=float(intercept))
            checked.append(row)
    eight = [row for row in checked if row['note_count'] == 8]
    summary = dict(scope='Saved best-per-rule candidates from the existing 389 tests; not an exhaustive new search of every music window.',
                   candidates_checked=len(checked), eight_event_candidates_checked=len(eight),
                   eight_event_exact_categories=sum(row.get('exact_mapped_categories', False) for row in eight),
                   eight_event_exact_raw=sum(row.get('exact_raw_values', False) for row in eight),
                   eight_event_exact_scale=sum(row.get('exact_one_scale', False) for row in eight),
                   eight_event_exact_affine=sum(row.get('exact_affine', False) for row in eight),
                   caveat='Exact category matches use selected mappings and passages. Existing selection-corrected controls found none significant. Physical cm and musical pitch/duration have different units.')
    output = ROOT/'reports/sound_patterns/value_matches.json'
    output.write_text(json.dumps(dict(summary=summary, comparisons=checked), indent=2), encoding='utf8')
    print(json.dumps(summary, indent=2))
    for row in eight:
        if row.get('exact_mapped_categories') or row.get('exact_affine'):
            print(json.dumps(row))

if __name__ == '__main__':
    main()
