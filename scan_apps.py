#!/usr/bin/env python3
"""Pindai APK yang tercantum di apps.js dengan ClamAV, lalu tulis hasilnya ke scan.json.
Dijalankan otomatis oleh GitHub Actions (.github/workflows/scan.yml)."""
import datetime, hashlib, json, os, re, subprocess, tempfile, urllib.error, urllib.parse, urllib.request, zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
MAX = 100 * 1048576
UA = {'User-Agent': 'appora-scan'}
REPO = os.environ.get('GITHUB_REPOSITORY', 'kingkaff13-boop/appora')
SITE = 'https://%s.github.io/%s/' % (REPO.split('/')[0].lower(), REPO.split('/')[1])

def load_apps():
    js = "global.window={};eval(require('fs').readFileSync('apps.js','utf8'));console.log(JSON.stringify(window.APPORA_APPS||[]))"
    return json.loads(subprocess.check_output(['node', '-e', js], cwd=ROOT, text=True))

def gh_api(path):
    h = dict(UA, Accept='application/vnd.github+json')
    if os.environ.get('GITHUB_TOKEN'):
        h['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    with urllib.request.urlopen(urllib.request.Request('https://api.github.com' + path, headers=h), timeout=30) as r:
        return json.load(r)

def resolve(url):
    """Halaman rilis GitHub diubah jadi link langsung ke file .apk. Mengembalikan (url, catatan)."""
    m = re.match(r'^https://github\.com/([^/]+)/([^/]+)/releases/(?:tag/([^/?#]+)|latest)/?$', url)
    if not m:
        return url, ''
    o, r, t = m.groups()
    rel = gh_api('/repos/%s/%s/releases/%s' % (o, r, 'tags/' + t if t else 'latest'))
    for a in rel.get('assets', []):
        if a['name'].lower().endswith('.apk'):
            return a['browser_download_url'], 'Tautan rilis diubah ke file ' + a['name']
    raise ValueError('Rilis ini tidak punya file .apk')

def local_path(url):
    """Kalau file ada di situs Appora sendiri, baca langsung dari repo (belum tentu sudah tayang)."""
    if url.startswith(SITE):
        return os.path.join(ROOT, urllib.parse.unquote(url[len(SITE):].split('?')[0]))
    if not re.match(r'^[a-z]+://', url):
        return os.path.join(ROOT, url)
    return None

def download(url, dest):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r, open(dest, 'wb') as f:
        if 'text/html' in r.headers.get('Content-Type', ''):
            raise ValueError('Tautan ini halaman web, bukan file APK. Pakai link langsung ke file .apk')
        n = 0
        for chunk in iter(lambda: r.read(1 << 20), b''):
            n += len(chunk)
            if n > MAX:
                raise ValueError('File lebih dari 100 MB')
            f.write(chunk)

def clam(path):
    r = subprocess.run(['clamscan', '--no-summary', path], capture_output=True, text=True)
    hits = [{'n': l[:-6].rsplit(': ', 1)[1], 'sev': 'ClamAV'} for l in r.stdout.splitlines() if l.endswith(' FOUND')]
    return hits, r.returncode in (0, 1)

def virustotal(digest):
    key = os.environ.get('VT_API_KEY')
    if not key:
        return None
    try:
        req = urllib.request.Request('https://www.virustotal.com/api/v3/files/' + digest, headers={'x-apikey': key})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)['data']['attributes']['last_analysis_stats']
    except Exception:
        return None

def level(threats, vt):
    vt = vt or {}
    mal, sus = vt.get('malicious', 0), vt.get('suspicious', 0)
    if threats or mal >= 5: return 'red'
    if mal >= 1: return 'yellow'
    if sus >= 1: return 'green'
    return 'blue'

def scan_one(a, today, ver):
    url = a['url']
    rec = {'src': url, 'at': today}
    try:
        file_url, note = (url, '') if local_path(url) else resolve(url)
        if note: rec['note'] = note
        if file_url != url: rec['file'] = file_url
        path = local_path(file_url)
        tmp = None
        if path is None:
            fd, tmp = tempfile.mkstemp(suffix='.apk'); os.close(fd)
            download(file_url, tmp); path = tmp
        elif not os.path.isfile(path):
            raise ValueError('File belum ada di repo (tunggu unggahan selesai)')
        size = os.path.getsize(path)
        h = hashlib.sha256(open(path, 'rb').read()).hexdigest()
        apk = zipfile.is_zipfile(path) and 'AndroidManifest.xml' in zipfile.ZipFile(path).namelist()
        threats, ok = clam(path)
        vt = virustotal(h)
        if tmp: os.remove(tmp)
        if not ok:
            raise ValueError('ClamAV gagal memindai')
        by = ver + (' + VirusTotal' if vt else '')
        threats = list(threats)
        if vt and vt.get('malicious'): threats.append({'n': '%d mesin antivirus menandai berbahaya' % vt['malicious'], 'sev': 'VirusTotal'})
        if vt and vt.get('suspicious'): threats.append({'n': '%d mesin menandai mencurigakan' % vt['suspicious'], 'sev': 'VirusTotal'})
        lv = level([t for t in threats if t['sev'] == 'ClamAV'], vt)
        if not apk:
            threats.append({'n': 'Isi file bukan APK Android yang valid', 'sev': 'Pemeriksaan'})
            if lv in ('blue', 'green'): lv = 'yellow'
        rec.update(status='ok', level=lv, threats=threats, mb=round(size / 1048576, 2), sha256=h, apk=bool(apk), by=by)
    except urllib.error.HTTPError as e:
        rec.update(status='gagal', reason='Tautan tidak bisa diunduh (HTTP %d). Cek alamatnya.' % e.code)
    except Exception as e:
        rec.update(status='gagal', reason=str(e) or 'Pemindaian gagal')
    return rec

def main():
    today = datetime.date.today().isoformat()
    ver = subprocess.run(['clamscan', '--version'], capture_output=True, text=True).stdout.strip() or 'ClamAV'
    out = {}
    for a in load_apps():
        if a.get('kind') == 'situs' or not str(a.get('url') or '').strip():
            continue
        out[a['slug']] = scan_one(a, today, ver)
        r = out[a['slug']]
        print(a['slug'], r['status'], r.get('level', r.get('reason', '')))
    json.dump({'generated': today, 'apps': out}, open(os.path.join(ROOT, 'scan.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
