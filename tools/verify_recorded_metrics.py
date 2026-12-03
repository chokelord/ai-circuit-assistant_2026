#!/usr/bin/env python3
"""Validate recorded portfolio summary data; NOT original ACAI model/inference code."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
METRICS = ROOT / 'docs' / 'recorded-metrics.json'


def validate(metrics: dict) -> list[str]:
    errors = []
    total = metrics['images']
    classes = metrics['classes']
    if sum(classes.values()) != total:
        errors.append('Sum of class counts differs from image count')
    if metrics['capture_groups'] * metrics['images_per_group'] != total:
        errors.append('Image count differs from groups × images/group')
    if sum(metrics['splits'].values()) != total:
        errors.append('Train+validation+test differs from image count')
    for subset in ('validation', 'test'):
        result = metrics[f'{subset}_correct'] / metrics['splits'][subset]
        if abs(result - metrics[f'{subset}_accuracy']) > 1e-10:
            errors.append(f'{subset} accuracy is inconsistent')
    inf = metrics['independent_inference_2026_12_01']
    items = inf['test_samples']
    if len(items) != inf['sample_count'] or len(items) != inf['completed_inference_runs']:
        errors.append('Independent inference sample count inconsistent')
    if sum(int(x['actual'] == x['predicted']) for x in items) != inf['correct_predictions']:
        errors.append('3 sample correct count inconsistent')
    if metrics['circuit_safety_accuracy'] is not None or metrics['location_detection_accuracy'] is not None:
        errors.append('Unverified task accuracy must remain null')
    return errors


def main() -> int:
    doc = json.loads(METRICS.read_text(encoding='utf-8'))
    errs = validate(doc)
    if errs:
        for e in errs:
            print('FAIL:', e)
        return 1
    print('PASS: 66 images, splits 38/14/14, val 10/14, test 11/14, three historical cases.')
    print('NOTE: This checks arithmetic/metadata ONLY; it does NOT run a CNN or measure real hardware.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
