"""Trusted local submission to the shared disk-backed Codex worker (no API key).

python3 -m worker.shared_client --root /persistent/codex-worker --project example \
    --inputs /path/to/files --prompt-file /path/to/prompt.txt
"""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
import time
import uuid


def name(value):
    if not isinstance(value, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', value) or len(value) > 80:
        raise ValueError('Invalid project/job name')
    return value


def safe_tree(folder):
    for file in (folder, *folder.rglob('*')):
        if file.is_symlink() or not (file.is_dir() or file.is_file()):
            raise ValueError('Only regular files and directories are accepted')


def atomic(path, value):
    with tempfile.NamedTemporaryFile(mode='w', dir=path.parent, delete=False) as file:
        json.dump(value, file, indent=2)
        file.write('\n')
        file.flush()
        os.fsync(file.fileno())
    os.chmod(file.name, 0o600)
    if os.geteuid() == 0:
        os.chown(file.name, 1000, 1000)
    Path(file.name).replace(path)


def submit(root, project, inputs, prompt, *, model='gpt-6.2-sol', effort='high',
           images=(), schema=None, search=False, art=False, timeout=900):
    name(project)
    root = Path(root)
    if root.is_symlink():
        raise ValueError('Worker root must not be a symlink')
    root = root.resolve(strict=True)
    inputs = Path(inputs)
    safe_tree(inputs)
    project_root = root / 'projects' / project
    for folder in (root / 'projects', project_root, project_root / 'jobs'):
        if folder.is_symlink():
            raise ValueError('Project paths must not contain symlinks')
        folder.mkdir(exist_ok=True)
    job = project_root / 'jobs' / (time.strftime('%Y%m%d%H%M%S', time.gmtime()) + '-' + uuid.uuid4().hex[:12])
    job.mkdir()
    # Snapshot inputs before the atomic request commit makes this job visible.
    shutil.copytree(inputs, job / 'inputs', ignore=shutil.ignore_patterns('*.events.jsonl', '*.stderr.log', '*.request.json'))
    for folder in (root, root / 'projects', project_root, project_root / 'jobs', job, *job.rglob('*')):
        folder.chmod(0o700 if folder.is_dir() else 0o600)
        if os.geteuid() == 0:
            os.chown(folder, 1000, 1000)
    request = {'version': 1, 'project': project, 'id': job.name, 'prompt': prompt, 'model': model,
               'effort': effort, 'images': list(images), 'schema': schema, 'search': search, 'art': art, 'timeout': timeout}
    atomic(job / 'request.json', request)
    return job


def wait(job, *, deadline=3600, heartbeat=None):
    start = time.monotonic()
    while True:
        status_path = job / 'status.json'
        status = json.loads(status_path.read_text()) if status_path.exists() else {'state': 'queued'}
        if status['state'] == 'succeeded':
            return status
        if status['state'] in ('failed', 'interrupted'):
            raise RuntimeError(f'Shared Codex job {job.name}: {status.get("error", status["state"])}')
        if time.monotonic() - start > deadline:
            (job / 'cancel').touch()
            raise TimeoutError(f'Shared Codex job {job.name} exceeded caller deadline')
        if heartbeat:
            heartbeat()
        time.sleep(2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--project', required=True)
    parser.add_argument('--inputs', type=Path, required=True)
    parser.add_argument('--prompt-file', type=Path, required=True)
    parser.add_argument('--model', default='gpt-6.2-sol')
    parser.add_argument('--effort', default='high')
    parser.add_argument('--schema', type=Path)
    parser.add_argument('--image', action='append', default=[])
    parser.add_argument('--search', action='store_true')
    parser.add_argument('--art', action='store_true')
    parser.add_argument('--timeout', type=int, default=900)
    parser.add_argument('--no-wait', action='store_true')
    args = parser.parse_args()
    job = submit(args.root, args.project, args.inputs, args.prompt_file.read_text(), model=args.model, effort=args.effort,
                 schema=json.loads(args.schema.read_text()) if args.schema else None, images=args.image,
                 search=args.search, art=args.art, timeout=args.timeout)
    print(json.dumps({'job': str(job)}), flush=True)
    if not args.no_wait:
        print(json.dumps(wait(job, deadline=args.timeout + 3600)))


if __name__ == '__main__':
    main()
