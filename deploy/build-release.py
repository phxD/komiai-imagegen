"""Build the team installer and the standalone skill ZIPs from the checked-out release."""

import argparse
import json
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile

from setup import check_bundle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--commit', required=True)
    parser.add_argument('--out-dir', type=Path, required=True)
    args = parser.parse_args()
    if not re.fullmatch(r'[a-f0-9]{40}', args.commit):
        parser.error('--commit must be a complete Git SHA')

    deploy = Path(__file__).resolve().parent
    manifest = check_bundle(deploy)
    if not re.fullmatch(r'v\d+\.\d+\.\d+', manifest['upstream_version']):
        parser.error('upstream_version must be a stable release tag')
    manifest['source_commit'] = args.commit
    payload = deploy.parent / 'skills' / 'komiai-imagegen'
    args.out_dir.mkdir(parents=True, exist_ok=True)
    with ZipFile(args.out_dir / 'komiai-imagegen.zip', 'w', ZIP_DEFLATED) as skill, ZipFile(
        args.out_dir / 'komiai-imagegen-team.zip', 'w', ZIP_DEFLATED
    ) as team:
        for relative in sorted(manifest['files']):
            skill.write(payload / relative, f'komiai-imagegen/{relative}')
            team.write(payload / relative, f'skills/komiai-imagegen/{relative}')
        for name in ('Install-Mac.command', 'Install-Windows.cmd', 'install-windows.ps1', 'setup.py'):
            team.write(deploy / name, f'deploy/{name}')
        team.writestr('deploy/manifest.json', json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    main()
