import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import unittest
from unittest.mock import patch

from frame import daily
from worker import shared_client


@unittest.skipUnless(shutil.which('node'), 'Node is required for shared worker integration')
class SharedWorkerTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.inputs = self.root / 'source'
        self.inputs.mkdir()
        (self.inputs / 'reference.txt').write_text('original')
        self.fake = self.root / 'fake-codex'
        self.fake.write_text('''#!/usr/bin/env node
const fs = require('node:fs');
const args = process.argv.slice(2);
let input = '';
process.stdin.on('data', data => input += data);
process.stdin.on('end', () => {
 console.log(JSON.stringify({type:'thread.started',thread_id:'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa'}));
 if (input.startsWith('slow')) { setTimeout(() => {}, 60000); return; }
 fs.writeFileSync(args[args.indexOf('-o')+1], JSON.stringify({ok:true,cwd:process.cwd()}));
 fs.writeFileSync('reference.txt','modified only in this job');
});
''')
        self.fake.chmod(0o755)
        self.runner = Path(__file__).resolve().parents[1] / 'worker/shared_runner.mjs'

    def node(self, code, **kwargs):
        return subprocess.run(['node', '--input-type=module', '-e',
            f'import {{Runner}} from {json.dumps(self.runner.as_uri())};\n' + code],
            check=True, capture_output=True, text=True, **kwargs)

    def test_projects_have_distinct_durable_outputs_and_unchanged_inputs(self):
        jobs = [shared_client.submit(self.root, project, self.inputs, 'test', schema={'type':'object'})
                for project in ('closer-look', 'second-project')]
        self.node(f'const r = new Runner({json.dumps(str(self.root))}, {json.dumps(str(self.fake))}); '
                  'for (const job of r.jobs()) await r.execute(job);')
        for job in jobs:
            status = shared_client.wait(job, deadline=1)
            self.assertEqual(status['state'], 'succeeded')
            result = json.loads((job / 'outputs/result.json').read_text())
            self.assertEqual(result['cwd'], str(job / 'outputs/files'))
            self.assertEqual((job / 'inputs/reference.txt').read_text(), 'original')
            self.assertEqual((job / 'outputs/files/reference.txt').read_text(), 'modified only in this job')
        self.assertNotEqual(jobs[0].parent, jobs[1].parent)
        # A fresh process does not replay completed jobs or lose their outputs.
        self.node(f'const r = new Runner({json.dumps(str(self.root))}); r.recover();')
        self.assertTrue(all(json.loads((job / 'status.json').read_text())['state'] == 'succeeded' for job in jobs))

    def test_restart_marks_running_job_interrupted_without_replaying_it(self):
        job = shared_client.submit(self.root, 'test-project', self.inputs, 'test')
        shared_client.atomic(job / 'status.json', {'state':'running'})
        self.node(f'new Runner({json.dumps(str(self.root))}).recover();')
        with self.assertRaisesRegex(RuntimeError, 'restarted'):
            shared_client.wait(job, deadline=1)
        self.assertFalse((job / 'outputs').exists())

    def test_queued_job_survives_restart_and_daily_client_collects_result_and_logs(self):
        config = {'home': str(self.root / 'pipeline'), 'published': str(self.root / 'published'),
                  'codex_state': str(self.root / 'state'), 'render_image': 'sha256:' + 'a' * 64,
                  'shared_worker_root': str(self.root), 'project': 'closer-look', 'model': 'test'}
        worker = daily.Worker(config)
        def execute_after_restart(job, **kwargs):
            # A new runner finds the committed queue entry without any client memory.
            self.node(f'const r = new Runner({json.dumps(str(self.root))}, {json.dumps(str(self.fake))}); '
                      'r.recover(); for (const job of r.jobs()) await r.execute(job);')
        with patch.object(worker, 'status'), patch.object(shared_client, 'wait', side_effect=execute_after_restart):
            result = worker.codex(self.inputs, 'review', 'test', schema={'type':'object'}, images=('reference.txt',))
        self.assertTrue(result['ok'])
        receipt = json.loads((self.inputs / 'review.shared-job.json').read_text())
        job = Path(receipt['job'])
        self.assertEqual(receipt['project'], 'closer-look')
        self.assertEqual(json.loads((job / 'status.json').read_text())['state'], 'succeeded')
        self.assertTrue((self.inputs / 'review.events.jsonl').exists())
        self.assertEqual((self.inputs / 'reference.txt').read_text(), 'original')

    def test_timeout_kills_job_and_next_project_can_run(self):
        slow = shared_client.submit(self.root, 'first-project', self.inputs, 'slow', timeout=1)
        fast = shared_client.submit(self.root, 'second-project', self.inputs, 'test')
        self.node(f'const r = new Runner({json.dumps(str(self.root))}, {json.dumps(str(self.fake))}); '
                  'for (const job of r.jobs()) await r.execute(job);', timeout=10)
        with self.assertRaisesRegex(RuntimeError, 'timed out'):
            shared_client.wait(slow, deadline=1)
        self.assertEqual(shared_client.wait(fast, deadline=1)['state'], 'succeeded')

    def test_rejects_path_traversal_symlinks_and_forged_request_identity(self):
        for project in ('../outside', '/tmp/a', 'UPPER', 'a/b', 'a\\b', ''):
            with self.assertRaises(ValueError):
                shared_client.submit(self.root, project, self.inputs, 'test')
        (self.inputs / 'link').symlink_to('/etc/passwd')
        with self.assertRaises(ValueError):
            shared_client.submit(self.root, 'test', self.inputs, 'test')
        (self.inputs / 'link').unlink()
        job = shared_client.submit(self.root, 'test', self.inputs, 'test')
        request = json.loads((job / 'request.json').read_text())
        request['project'] = 'different-project'
        shared_client.atomic(job / 'request.json', request)
        self.node(f'const r = new Runner({json.dumps(str(self.root))}, {json.dumps(str(self.fake))}); '
                  'await r.execute(r.jobs()[0]);')
        with self.assertRaisesRegex(RuntimeError, 'identity'):
            shared_client.wait(job, deadline=1)


if __name__ == '__main__':
    unittest.main()
