"""Extract only the three reach tests from Bark's non-confidential generic example.
Run with the path to reports/generic-remote-centre-robot/1.0.0-draft.1/report.json.
The map stores one bit per direction because all successful rays have the same end depth.
"""
import json
from pathlib import Path
import sys


def extract(report):
    model = report['model']
    assert model['id'] == 'generic-remote-centre-robot' and model['maker_supplied'] is False
    assert report['benchmark']['version'] == '1.0.0-draft.1'
    tests = {test['id']: test for test in report['tests']}
    scores = {s['key']:s['value'] for name in ('A1','A2','A3') for s in tests[name]['scores']}
    cone = tests['A1']['details']
    grid = cone['reach_map']
    insertion = tests['A2']['details']
    assert grid['max_depth_mm'][0] and grid['tilt_step_deg'] == 2 and grid['azimuth_step_deg'] == 5
    assert insertion['directions_with_gaps'] == 0 and insertion['standard_cone_share_reachable'] == 1
    assert scores['min_depth'] == 0 and insertion['standard_cone_half_angle_deg'] == 30
    assert all(x is None or abs(x-scores['max_depth']) < .01 for x in grid['max_depth_mm'])
    cells = ''.join('0' if x is None else '1' for x in grid['max_depth_mm'][1:])
    cols = int(360 / grid['azimuth_step_deg'])
    return dict(version=report['benchmark']['version'], model=model['version'],
                directions=cone['directions'], found=cone['directions_reachable'],
                standard=insertion['standard_cone_directions'], halfAngle=insertion['standard_cone_half_angle_deg'],
                pitch=round(scores['pitch_range']), depth=round(scores['max_depth'],3),
                volume=round(scores['volume']), tiltStep=grid['tilt_step_deg'], azimuthStep=grid['azimuth_step_deg'],
                rings=[cells[i:i+cols] for i in range(0,len(cells),cols)])


if __name__ == '__main__':
    out = Path(__file__).parent/'evidence/bark.json'
    out.write_text(json.dumps(extract(json.loads(Path(sys.argv[1]).read_text())), indent=2)+'\n')
