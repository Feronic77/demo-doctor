import argparse
import json
from pathlib import Path
import sys


def inspect(manifest):
    config = json.loads(manifest.read_text(encoding='utf-8'))
    root = manifest.resolve().parent
    minimum = config['python_min']
    if not isinstance(minimum, list) or len(minimum) != 2 or any(
        type(part) is not int or part < 0 for part in minimum
    ):
        raise ValueError('python_min must contain a major and minor version')
    paths = config['required_paths']
    if not isinstance(paths, list) or any(not isinstance(entry, str) for entry in paths):
        raise ValueError('required_paths must list relative paths')
    findings = []
    if sys.version_info[:2] < tuple(minimum):
        findings.append(f'Install Python {minimum[0]}.{minimum[1]} or later.')
    for entry in paths:
        relative = Path(entry)
        path = (root / relative).resolve()
        if relative.anchor or not path.is_relative_to(root):
            findings.append(f'Invalid relative path: {entry}')
        elif not path.exists():
            findings.append(f'Missing {entry}. Add it or correct the manifest.')
    return findings


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Check a project demo setup')
    parser.add_argument('manifest', type=Path)
    args = parser.parse_args()
    try:
        findings = inspect(args.manifest)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, f'Invalid manifest: {error}\n')
    if findings:
        for finding in findings:
            print(f'FAIL: {finding}')
        raise SystemExit(1)
    print('PASS: demo requirements are present.')
