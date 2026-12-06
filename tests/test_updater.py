from contextlib import chdir
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from map_oot_rando import updater


TAG = 'v0.10.0'
URL = f'{updater.RELEASE_PAGE}/download/{TAG}/Map-oot-rando-{TAG}-windows-x64.zip'
VERSION_PATH = Path('_internal/map_oot_rando/VERSION')


def release_for(content):
    return updater.Release(TAG, URL, len(content), hashlib.sha256(content).hexdigest())


def bundle_files(tag, executable=b'new executable'):
    return {updater.EXECUTABLE: executable, VERSION_PATH.as_posix(): tag,
            VERSION_PATH.with_name('apply_update.ps1').as_posix(): '# updater fixture',
            **{name: tag for name in updater.DOCUMENTS}}


class UpdaterTests(unittest.TestCase):
    def test_selects_only_a_newer_stable_release_with_a_verified_asset(self):
        payload = {
            'tag_name': TAG, 'draft': False, 'prerelease': False,
            'assets': [{'name': URL.rsplit('/', 1)[-1], 'browser_download_url': URL,
                        'size': 12, 'digest': 'sha256:' + 'f' * 64}],
        }
        with patch.object(updater, 'request', side_effect=lambda *_, **__: BytesIO(json.dumps(payload).encode())):
            self.assertEqual(updater.check_release('v0.9.9'), updater.Release(TAG, URL, 12, 'f' * 64))
            self.assertIsNone(updater.check_release(TAG))
            self.assertIsNone(updater.check_release('v0.11.0'))
            payload['prerelease'] = True
            self.assertIsNone(updater.check_release('v0.9.9'))
            payload['prerelease'] = False
            payload['assets'][0]['digest'] = None
            with self.assertRaises(updater.UpdateError):
                updater.check_release('v0.9.9')

    def test_stages_only_an_intact_archive_matching_the_release_tag(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            executable = folder / updater.EXECUTABLE
            executable.write_bytes(b'current executable')
            for extra, tag in ((None, TAG), (None, 'v0.9.9'), ('_internal/../../outside.txt', TAG),
                               ('_internal/NUL.txt', TAG), ('_internal/file:stream', TAG)):
                with self.subTest(path=extra, tag=tag):
                    archive = BytesIO()
                    with ZipFile(archive, 'w') as package:
                        for name, value in bundle_files(tag).items():
                            package.writestr(f'{updater.APP_NAME}/{name}', value)
                        if extra:
                            package.writestr(f'{updater.APP_NAME}/{extra}', 'bad entry')
                    content = archive.getvalue()
                    release = release_for(content)
                    with patch.object(updater, 'request', return_value=BytesIO(content)):
                        if extra or tag != TAG:
                            with self.assertRaises(updater.UpdateError):
                                updater.prepare_update(release, executable)
                        else:
                            stage = updater.prepare_update(release, executable)
                            self.assertEqual((stage / updater.APP_NAME / VERSION_PATH).read_text(), TAG)
                            shutil.rmtree(stage)
                    self.assertEqual(list(folder.iterdir()), [executable])
            for corrupted in (content[:-1], content + b'!', b'!' + content[1:]):
                with patch.object(updater, 'request', return_value=BytesIO(corrupted)):
                    with self.assertRaises(updater.UpdateError):
                        updater.prepare_update(release, executable)
                self.assertEqual(executable.read_bytes(), b'current executable')
                self.assertEqual(list(folder.iterdir()), [executable])

    @unittest.skipUnless(sys.platform == 'win32', 'requires Windows PowerShell and file locking')
    def test_windows_installer_waits_restarts_and_rolls_back_on_launch_failure(self):
        command = Path(os.environ['SystemRoot']) / 'System32' / 'cmd.exe'
        current = updater.installed_tag()
        for broken in (False, True):
            with self.subTest(broken=broken), TemporaryDirectory(prefix='Map Test ') as temp:
                folder = Path(temp)
                executable = folder / 'Renamed map.exe'
                stage = folder / '.map-update-test'
                bundle = stage / updater.APP_NAME
                for directory, files in ((folder, bundle_files(current, command.read_bytes())),
                                         (bundle, bundle_files(TAG, b'broken' if broken else command.read_bytes()))):
                    for name, value in files.items():
                        if directory == folder and name == updater.EXECUTABLE:
                            name = executable.name
                        target = directory / name
                        target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_bytes(value if isinstance(value, bytes) else value.encode('ascii'))
                personal = folder / 'my-map.json'
                personal.write_text('{}')
                with subprocess.Popen([sys.executable, '-c', 'import sys; sys.stdin.read()'],
                                      stdin=subprocess.PIPE) as previous:
                    with chdir(folder):
                        helper = updater.launch_installer(
                            stage, executable, pid=previous.pid, arguments=['/d', '/c', 'echo restarted>restart.txt'])
                    try:
                        with self.assertRaises(subprocess.TimeoutExpired):
                            helper.wait(timeout=2)
                        self.assertEqual((folder / VERSION_PATH).read_text(), current)
                        self.assertFalse((folder / 'restart.txt').exists())
                        previous.stdin.close()
                        self.assertEqual(helper.wait(timeout=30), int(broken))
                    finally:
                        if helper.poll() is None:
                            helper.kill()
                            helper.wait(timeout=10)
                        if not previous.stdin.closed:
                            previous.stdin.close()
                self.assertEqual((folder / VERSION_PATH).read_text(), current if broken else TAG)
                self.assertEqual(personal.read_text(), '{}')
                self.assertFalse(stage.exists())
                marker = folder / 'restart.txt'
                deadline = time.monotonic() + 5
                while not marker.exists() and time.monotonic() < deadline:
                    time.sleep(0.05)
                self.assertEqual(marker.read_text().strip(), 'restarted')
