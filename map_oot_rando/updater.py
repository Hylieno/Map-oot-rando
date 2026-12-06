"""Check the official releases and stage a Windows portable update."""
import base64
import ctypes
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path, PureWindowsPath
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from urllib.request import Request, urlopen
from zipfile import ZipFile


APP_NAME = 'Map-oot-rando'
EXECUTABLE = f'{APP_NAME}.exe'
RELEASE_PAGE = f'https://github.com/Hylieno/{APP_NAME}/releases'
LATEST_RELEASE = f'https://api.github.com/repos/Hylieno/{APP_NAME}/releases/latest'
VERSION_FILE = Path(__file__).with_name('VERSION')
DOCUMENTS = ('README.md', 'TESTING.md', 'OotrR-LICENSE.txt')
MAX_DOWNLOAD = 256 * 1024**2
MAX_EXTRACTED = 1024**3
TIMEOUT = 8


class UpdateError(Exception):
    pass


@dataclass(frozen=True)
class Release:
    tag: str
    url: str
    size: int
    digest: str


def version(tag):
    if not isinstance(tag, str) or not re.fullmatch(r'v[0-9]{1,6}\.[0-9]{1,6}\.[0-9]{1,6}', tag):
        raise UpdateError('Le numéro de version est invalide.')
    return tuple(map(int, tag[1:].split('.')))


def installed_tag():
    return VERSION_FILE.read_text(encoding='ascii').strip()


def portable_executable():
    if os.name == 'nt' and getattr(sys, 'frozen', False):
        return Path(sys.executable).resolve()
    return None


def request(url, *, accept):
    return urlopen(Request(url, headers={'Accept': accept, 'User-Agent': APP_NAME}), timeout=TIMEOUT)


def check_release(current_tag):
    with request(LATEST_RELEASE, accept='application/vnd.github+json') as response:
        payload = json.loads(response.read(2 * 1024**2))
    tag = payload['tag_name']
    if payload['draft'] or payload['prerelease'] or version(tag) <= version(current_tag):
        return None

    name = f'{APP_NAME}-{tag}-windows-x64.zip'
    url = f'{RELEASE_PAGE}/download/{tag}/{name}'
    for asset in payload['assets']:
        if asset['name'] == name and asset['browser_download_url'] == url:
            size = asset.get('size')
            digest = asset.get('digest') or ''
            if type(size) is int and 0 < size <= MAX_DOWNLOAD and re.fullmatch(r'sha256:[0-9a-f]{64}', digest):
                return Release(tag, url, size, digest.removeprefix('sha256:'))
    raise UpdateError('Le téléchargement Windows vérifiable est introuvable pour cette version.')


def download(release, archive):
    digest = hashlib.sha256()
    received = 0
    with request(release.url, accept='application/octet-stream') as response, archive.open('wb') as stream:
        while chunk := response.read(256 * 1024):
            received += len(chunk)
            if received > release.size:
                break
            digest.update(chunk)
            stream.write(chunk)
    if received != release.size or digest.hexdigest() != release.digest:
        raise UpdateError('Le téléchargement est incomplet ou son empreinte ne correspond pas.')


def extract_release(archive, stage, release):
    """Extract only the portable distribution, with Windows-safe relative paths."""
    with ZipFile(archive) as package:
        if sum(entry.file_size for entry in package.infolist()) > MAX_EXTRACTED:
            raise UpdateError('L’archive de mise à jour est trop volumineuse.')
        for entry in package.infolist():
            parts = entry.filename.removesuffix('/').split('/')
            if (parts[0] != APP_NAME
                    or any(not part or part.endswith(('.', ' ')) or PureWindowsPath(part).is_reserved()
                           or re.search(r'[<>:"\\|?*\x00-\x1f]', part) for part in parts)
                    or stat.S_ISLNK(entry.external_attr >> 16)):
                raise UpdateError('L’archive contient un chemin de fichier non valide.')
            if len(parts) == 1 and entry.is_dir():
                continue
            if (len(parts) < 2 or
                    (parts[1] != '_internal' and (len(parts) != 2 or parts[1] not in (EXECUTABLE, *DOCUMENTS)))):
                raise UpdateError('Le contenu de l’archive Windows est inattendu.')
            target = stage.joinpath(*parts)
            if entry.is_dir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                with package.open(entry) as source, target.open('xb') as destination:
                    shutil.copyfileobj(source, destination)

    bundle = stage / APP_NAME
    runtime = bundle / '_internal' / 'map_oot_rando'
    if (not all((bundle / name).is_file() for name in (EXECUTABLE, *DOCUMENTS)) or
            not (runtime / 'apply_update.ps1').is_file() or
            not (runtime / 'VERSION').is_file() or
            (runtime / 'VERSION').read_text(encoding='ascii').strip() != release.tag):
        raise UpdateError('L’archive Windows est incomplète ou contient une version différente.')


def prepare_update(release, executable):
    # Keep the staged files on the installation volume so the installer can rename them.
    stage = Path(tempfile.mkdtemp(prefix='.map-update-', dir=executable.parent))
    try:
        archive = stage / 'release.zip'
        download(release, archive)
        extract_release(archive, stage, release)
        archive.unlink()
        return stage
    except Exception:
        shutil.rmtree(stage, ignore_errors=True)
        raise


def launch_installer(stage, executable, *, pid, arguments):
    """Start a helper outside the frozen runtime so Windows can unlock its files."""
    plan = {
        'stage': str(stage),
        'executable': str(executable),
        'currentTag': installed_tag(),
        'pid': pid,
        'arguments': subprocess.list2cmdline(arguments),
        'cwd': os.getcwd(),
        'documents': DOCUMENTS,
    }
    env = {key: value for key, value in os.environ.items() if not key.startswith('_PYI_')}
    env['MAP_OOT_UPDATE_PLAN'] = json.dumps(plan)
    script = Path(__file__).with_name('apply_update.ps1').read_text(encoding='utf-8')
    encoded = base64.b64encode(script.encode('utf-16le')).decode('ascii')
    powershell = Path(os.environ['SystemRoot']) / 'System32' / 'WindowsPowerShell' / 'v1.0' / 'powershell.exe'
    # Do not pass the bundled DLL search path to the system helper.
    set_dll_directory = ctypes.windll.kernel32.SetDllDirectoryW
    set_dll_directory.argtypes = [ctypes.c_wchar_p]
    frozen = getattr(sys, 'frozen', False)
    if frozen and not set_dll_directory(None):
        raise ctypes.WinError()
    try:
        return subprocess.Popen([str(powershell), '-NoProfile', '-NonInteractive', '-EncodedCommand', encoded],
                                env=env, creationflags=subprocess.CREATE_NO_WINDOW, cwd=powershell.parent)
    finally:
        if frozen:
            set_dll_directory(str(sys._MEIPASS))
