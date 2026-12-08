"""Install a new shared Codex container and its saved Unraid DockerMan template.

Build worker/Dockerfile against a verified installed Codex base first. Never
include credentials in the image. This installer refuses to replace containers.
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET


def install(root, image, state):
    root = Path(root).resolve(strict=True)
    state = Path(state).resolve(strict=True)
    image_id = subprocess.check_output(['docker', 'image', 'inspect', image, '--format', '{{.Id}}'], text=True).strip()
    if not re.fullmatch(r'sha256:[a-f0-9]{64}', image_id):
        raise ValueError('Image did not resolve to a pinned installed ID')
    existing = subprocess.run(['docker', 'inspect', 'codex-worker'], capture_output=True)
    if existing.returncode == 0:
        raise RuntimeError('codex-worker already exists; inspect diff, back up and retain rollback before replacement')
    for folder in (root, root / 'projects'):
        folder.mkdir(exist_ok=True)
        os.chown(folder, 1000, 1000)
        folder.chmod(0o700)
    extras = ('--init --read-only --cap-drop=ALL --security-opt=no-new-privileges '
              '--pids-limit=256 --memory=3g --cpus=2 --tmpfs=/tmp:rw,nosuid,nodev,size=512m')
    command = ['docker', 'create', '--name', 'codex-worker', '--init', '--read-only', '--cap-drop', 'ALL',
               '--security-opt', 'no-new-privileges', '--pids-limit', '256', '--memory', '3g', '--cpus', '2',
               '--tmpfs', '/tmp:rw,nosuid,nodev,size=512m', '--restart', 'unless-stopped',
               '--log-driver', 'json-file', '--log-opt', 'max-size=10m', '--log-opt', 'max-file=3',
               '--mount', f'type=bind,src={root},dst=/data',
               '--mount', f'type=bind,src={state},dst=/home/node/.codex',
               '--label', 'net.unraid.docker.managed=dockerman', image_id]
    template = ET.Element('Container', {'version': '2'})
    for key, value in {'Name': 'codex-worker', 'Repository': image, 'Registry': '', 'Network': 'bridge',
                       'MyIP': '', 'Shell': 'sh', 'Privileged': 'false', 'Support': '',
                       'Project': 'https://github.com/danyal/nyt-to-pdf',
                       'Overview': 'Shared serial Codex jobs with persistent project inputs, outputs and logs. No listening port.',
                       'Category': 'Tools:', 'WebUI': '', 'ExtraParams': extras + ' --restart=unless-stopped --log-driver=json-file --log-opt=max-size=10m --log-opt=max-file=3',
                       'PostArgs': '', 'CPUset': ''}.items():
        ET.SubElement(template, key).text = value
    for label, target, source in [('Persistent worker data', '/data', root), ('Private Codex state', '/home/node/.codex', state)]:
        element = ET.SubElement(template, 'Config', {'Name': label, 'Target': target, 'Default': str(source),
                    'Mode': 'rw', 'Description': label, 'Type': 'Path', 'Display': 'always', 'Required': 'true', 'Mask': 'false'})
        element.text = str(source)
    saved = Path('/boot/config/plugins/dockerMan/templates-user/my-codex-worker.xml')
    autostart = Path('/var/lib/docker/unraid-autostart')
    backup = root / 'install-backups' / datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    backup.mkdir(parents=True)
    for file in (saved, autostart):
        if file.exists():
            (backup / file.name).write_bytes(file.read_bytes())
    subprocess.run(command, check=True, capture_output=True)
    saved.write_bytes(ET.tostring(template, encoding='utf-8', xml_declaration=True))
    current = autostart.read_text() if autostart.exists() else ''
    if not any(line.split()[0:1] == ['codex-worker'] for line in current.splitlines()):
        autostart.write_text(current.rstrip('\n') + '\ncodex-worker\n')
    subprocess.run(['docker', 'start', 'codex-worker'], check=True, capture_output=True)
    receipt = {'container': 'codex-worker', 'image_id': image_id, 'image_reference': image,
               'root': str(root), 'template': str(saved), 'autostart': True}
    (root / 'installed.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--state', type=Path, required=True)
    parser.add_argument('--image', required=True)
    args = parser.parse_args()
    install(args.root, args.image, args.state)
