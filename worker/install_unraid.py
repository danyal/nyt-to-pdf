"""Install/update this worker in Unraid User Scripts without replacing other jobs.

Requires root, the User Scripts plugin, and a private worker config on persistent
storage. Run this after validating the installed runtimes and a supervised run.
"""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import shlex
import shutil
import subprocess


def install(config_path):
    config_path = Path(config_path).resolve(strict=True)
    config = json.loads(config_path.read_text())
    repo = Path(config['repo']).resolve(strict=True)
    home = Path(config['home']).resolve(strict=True)
    plugin = Path('/boot/config/plugins/user.scripts')
    schedule_path = plugin / 'schedule.json'
    schedules = json.loads(schedule_path.read_text())
    script_dir = plugin / 'scripts/closer-look-daily'
    script_path = script_dir / 'script'
    backups = home / 'scheduler-backups' / datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    backups.mkdir(parents=True)
    for path in (schedule_path, plugin / 'customSchedule.cron', script_path, config_path):
        if path.exists():
            shutil.copy2(path, backups / path.name)
    script_dir.mkdir(exist_ok=True)
    script = ('#!/bin/bash\n#backgroundOnly=true\n# A Closer Look: trusted coordinator, no generation in HTTP requests.\n'
              'set -eu\nexport TZ=America/Los_Angeles\n'
              f'cd {shlex.quote(str(repo))}\n'
              f'exec /usr/bin/python3 -m frame.daily --config {shlex.quote(str(config_path))} >> {shlex.quote(str(home / "scheduled.log"))} 2>&1\n')
    script_path.write_text(script)
    script_path.chmod(0o755)
    (script_dir / 'name').write_text('A Closer Look Daily')
    (script_dir / 'description').write_text('Prepare checked daily editions and a two-day reserve using Codex on Unraid. Never alters Visionect settings.')
    schedules[str(script_path)] = {'script': str(script_path), 'frequency': 'custom',
                                   'id': 'schedulecloser-look-daily', 'custom': '*/15 * * * *'}
    encoded = json.dumps(schedules, indent=4) + '\n'
    temporary = schedule_path.with_suffix('.json.tmp')
    temporary.write_text(encoded)
    temporary.replace(schedule_path)
    runtime = Path('/tmp/user.scripts/schedule.json')
    runtime.parent.mkdir(parents=True, exist_ok=True)
    runtime.write_text(encoded)
    cron = '# Generated cron schedule for user.scripts\n'
    for row in schedules.values():
        if row['frequency'] == 'custom' and row.get('custom'):
            cron += (row['custom'].strip() + ' /usr/local/emhttp/plugins/user.scripts/startCustom.php '
                     + row['script'] + ' > /dev/null 2>&1\n')
    (plugin / 'customSchedule.cron').write_text(cron + '\n')
    # Some Unraid versions ship this shell helper without a valid #! line.
    subprocess.run(['/bin/bash', '/usr/local/sbin/update_cron'], check=True)
    config['enabled'] = True
    temporary = config_path.with_suffix('.json.tmp')
    temporary.write_text(json.dumps(config, indent=2) + '\n')
    temporary.chmod(0o600)
    temporary.replace(config_path)
    # Verify the live crontab, not merely the saved JSON.
    live = subprocess.check_output(['crontab', '-c', '/etc/cron.d', '-l'], text=True)
    if str(script_path) not in live:
        raise RuntimeError('Persistent schedule saved but not present in the running crontab')
    print(json.dumps({'scheduler': 'enabled', 'frequency': '*/15 * * * *',
                      'timezone': 'America/Los_Angeles', 'backup': str(backups)}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, required=True)
    install(parser.parse_args().config)
