"""Add-from-link parsing and downloading for the local companion (spec 284).

Declared metadata (HEAD headers here, yt-dlp format estimates for YouTube) is only a
preview for the modal; the binding gates stay downstream — the streamed 200 MB cap in
this module and `detect_family`/`import_stream` in the library. Nothing here imports
the library: `fetch_link_file` stages bytes to a temporary file and the transfer
worker imports them, exactly like an upload.
"""

import json
import os
import re
import shutil
import socket
import subprocess
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from ipaddress import ip_address
from pathlib import Path

MAX_BYTES = 200_000_000

YOUTUBE_HOSTS = frozenset({
    'youtube.com', 'www.youtube.com', 'm.youtube.com', 'music.youtube.com', 'youtu.be',
    'youtube-nocookie.com', 'www.youtube-nocookie.com',
})
DRIVE_HOSTS = frozenset({'drive.google.com', 'drive.usercontent.google.com'})

MIME_EXTENSIONS = {
    'video/mp4': '.mp4', 'video/webm': '.webm', 'video/quicktime': '.mov',
    'audio/mpeg': '.mp3', 'audio/mp4': '.m4a', 'audio/x-m4a': '.m4a', 'audio/ogg': '.ogg',
    'audio/webm': '.webm', 'audio/wav': '.wav', 'audio/x-wav': '.wav',
    'application/pdf': '.pdf', 'image/jpeg': '.jpg', 'image/png': '.png',
    'image/webp': '.webp', 'image/gif': '.gif',
    'application/vnd.openxmlformats-officedocument.presentationml.presentation': '.pptx',
    'application/vnd.ms-powerpoint': '.ppt',
}


class InvalidLink(ValueError):
    """A pasted link the operator must be told about, in those words."""


class LinkDownloadError(Exception):
    pass


class LinkCancelled(Exception):
    pass


def _split(url):
    if not isinstance(url, str) or not url.strip():
        raise InvalidLink('Paste a link first.')
    parsed = urllib.parse.urlsplit(url.strip())
    try:
        parsed.port  # accessing it validates the port
    except ValueError as exc:
        raise InvalidLink('This link is malformed.') from exc
    if parsed.scheme != 'https':
        raise InvalidLink('Only public HTTPS links can be downloaded.')
    if parsed.username or parsed.password:
        raise InvalidLink('Links with embedded credentials cannot be downloaded.')
    if not parsed.hostname:
        raise InvalidLink('This link is malformed.')
    return parsed


def _resolve_host(host):
    infos = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
    return sorted({info[4][0] for info in infos})


def validate_public_https(url, resolver=None):
    """Refuse anything that is not a public HTTPS destination (SSRF guard, FR-009)."""
    parsed = _split(url)
    host = parsed.hostname.lower().rstrip('.')
    if host == 'localhost' or host.endswith('.local'):
        raise InvalidLink('Only public HTTPS links can be downloaded.')
    try:
        literal = ip_address(host)
    except ValueError:
        literal = None
    if literal is not None:
        addresses = [str(literal)]
    else:
        try:
            addresses = list((resolver or _resolve_host)(host))
        except Exception as exc:
            raise InvalidLink('This link host could not be resolved.') from exc
    if not addresses:
        raise InvalidLink('This link host could not be resolved.')
    for address in addresses:
        try:
            ip = ip_address(address)
        except ValueError as exc:
            raise InvalidLink('Only public HTTPS links can be downloaded.') from exc
        if not ip.is_global:
            raise InvalidLink('Only public HTTPS links can be downloaded.')
    return parsed


NATIVE_DOCS_HOSTS = frozenset({'docs.google.com'})
NATIVE_DOC_FORMATS = {'presentation': 'pptx', 'document': 'pdf', 'spreadsheets': 'pdf'}


def classify_link(url):
    parsed = _split(url)
    host = parsed.hostname.lower().rstrip('.')
    if host in DRIVE_HOSTS and '/folders/' in parsed.path:
        raise InvalidLink('This is a Google Drive folder link. Open the file in the folder and copy a link to the file itself.')
    if host in YOUTUBE_HOSTS:
        return {'service': 'youtube', 'label': 'YouTube'}
    if host in DRIVE_HOSTS:
        return {'service': 'google-drive', 'label': 'Google Drive'}
    if host in NATIVE_DOCS_HOSTS and re.match(r'/(presentation|document|spreadsheets)/d/[^/]+', parsed.path):
        return {'service': 'google-drive', 'label': 'Google Drive'}
    return {'service': 'direct', 'label': 'Direct link'}


def google_download_url(url, classified):
    """The fetchable URL for a Google link: uc-download for Drive files, /export for native Docs files."""
    if classified['service'] != 'google-drive':
        return url.strip()
    parsed = _split(url)
    if parsed.hostname.lower().rstrip('.') in NATIVE_DOCS_HOSTS:
        match = re.match(r'/(presentation|document|spreadsheets)/d/([^/]+)', parsed.path)
        kind, file_id = match.group(1), match.group(2)
        if not re.fullmatch(r'[A-Za-z0-9_-]{5,}', file_id or ''):
            raise InvalidLink('This Google link does not name a file.')
        return (f'https://docs.google.com/{kind}/d/{urllib.parse.quote(file_id, safe="")}'
                f'/export?format={NATIVE_DOC_FORMATS[kind]}')
    return drive_download_url(url)


def drive_download_url(url):
    parsed = _split(url)
    if '/folders/' in parsed.path:
        raise InvalidLink('This is a Google Drive folder link. Open the file in the folder and copy a link to the file itself.')
    match = re.search(r'/file/d/([^/?#]+)', parsed.path) or re.search(r'/d/([^/?#]+)', parsed.path)
    file_id = match.group(1) if match else (urllib.parse.parse_qs(parsed.query).get('id') or [''])[0]
    if not re.fullmatch(r'[A-Za-z0-9_-]{5,}', file_id or ''):
        raise InvalidLink('This Google Drive link does not name a file.')
    return 'https://drive.google.com/uc?export=download&id=' + urllib.parse.quote(file_id, safe='')


def plain_filename(name, fallback='download'):
    """A plain library filename: last path segment, no controls, at most 255 chars."""
    text = urllib.parse.unquote(str(name or ''))
    text = text.replace('\\', '/').rsplit('/', 1)[-1]
    text = ''.join(character for character in text if ord(character) >= 32 and ord(character) != 127)
    text = text.strip(' .')
    if not text or text in ('.', '..'):
        return fallback
    if len(text) > 255:
        stem, dot, ext = text.rpartition('.')
        if dot and stem and 0 < len(ext) <= 10:
            text = stem[:255 - len(ext) - 1].rstrip(' .') + '.' + ext
        else:
            text = text[:255].rstrip(' .')
    return text or fallback


class _GuardedRedirectHandler(urllib.request.HTTPRedirectHandler):
    def __init__(self, resolver=None):
        super().__init__()
        self._resolver = resolver

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        validate_public_https(newurl, resolver=self._resolver)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def build_opener(resolver=None):
    return urllib.request.build_opener(_GuardedRedirectHandler(resolver))


def _header_filename(disposition):
    if not disposition:
        return ''
    match = re.search(r"filename\*\s*=\s*[^']*'[^']*'([^;]+)", disposition, re.I)
    if match:
        return match.group(1).strip().strip('"')
    match = re.search(r'filename\s*=\s*"([^"]+)"', disposition, re.I) or \
        re.search(r'filename\s*=\s*([^;]+)', disposition, re.I)
    return match.group(1).strip() if match else ''


def _head_headers(url, resolver=None):
    validate_public_https(url, resolver=resolver)
    opener = build_opener(resolver)
    for method in ('HEAD', 'GET'):
        request = urllib.request.Request(
            url, method=method,
            headers={'User-Agent': 'GKPS-Klender-Media/1.0', 'Accept': '*/*'})
        try:
            response = opener.open(request, timeout=30)
        except urllib.error.HTTPError as exc:
            if method == 'HEAD' and exc.code in (405, 501):
                continue
            raise InvalidLink(f'The link host answered HTTP {exc.code}.') from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise InvalidLink('This link could not be reached.') from exc
        with response:
            headers = response.headers
            length = headers.get('Content-Length')
            try:
                size = int(length) if length else None
            except ValueError:
                size = None
            return {
                'filename': _header_filename(headers.get('Content-Disposition')),
                'content_type': (headers.get('Content-Type') or '').split(';')[0].strip().lower(),
                'size': size,
                'final_url': response.geturl(),
            }
    raise InvalidLink('This link could not be reached.')


DRIVE_HTML_MESSAGE = ('Google Drive returned a web page instead of the file. This file usually is not shared '
                      'with "anyone with the link" yet — open it in Drive, choose Share, set General access '
                      'to "Anyone with the link", copy the link again, and retry.')


def _reject_drive_html(headers):
    """A Drive download landing on HTML means sign-in/sharing, never a media file (FR-002)."""
    final_url = headers.get('final_url') or ''
    if 'accounts.google.com' in final_url or (headers.get('content_type') or '').startswith('text/html'):
        raise InvalidLink(DRIVE_HTML_MESSAGE)


SUPPORTED_DECLARED_TYPES = frozenset({
    'application/pdf',
    'application/vnd.ms-powerpoint',
    'application/vnd.openxmlformats-officedocument.presentationml.presentation',
    'audio/aac', 'audio/flac', 'audio/mp4', 'audio/mpeg', 'audio/ogg', 'audio/wav',
    'audio/webm', 'audio/x-aac', 'audio/x-flac', 'audio/x-m4a', 'audio/x-wav',
    'image/avif', 'image/bmp', 'image/gif', 'image/jpeg', 'image/png', 'image/tiff',
    'image/webp', 'image/x-ms-bmp',
    'video/mp4', 'video/mpeg', 'video/ogg', 'video/quicktime', 'video/webm',
    'video/x-msvideo',
})


def declared_supported(content_type):
    """Preview verdict for a declared type: True supported, False known-unsupported, None unknown.

    Mirrors what `detect_family` can accept; `application/octet-stream` and a missing
    type are unknown rather than unsupported, and the signature check still decides.
    """
    declared = (content_type or '').split(';')[0].strip().lower()
    if not declared or declared in ('application/octet-stream', 'application/binary',
                                     'binary/octet-stream'):
        return None
    return declared in SUPPORTED_DECLARED_TYPES


def _declared_filename(headers, source_url):
    name = plain_filename(headers.get('filename'), fallback='')
    if not name:
        segment = urllib.parse.unquote(urllib.parse.urlsplit(source_url).path.rsplit('/', 1)[-1])
        if segment.lower() not in ('', 'view', 'edit', 'download', 'uc', 'open', 'watch'):
            name = plain_filename(segment, fallback='')
    if name:
        return name
    return 'download' + MIME_EXTENSIONS.get(headers.get('content_type') or '', '')


# -- YouTube (yt-dlp) ---------------------------------------------------------

def _run_yt_dlp_extract(args, timeout):
    return subprocess.run(args, capture_output=True, text=True, timeout=timeout)


def extract_youtube_info(url, runner=None):
    _split(url)
    binary = shutil.which('yt-dlp') if runner is None else 'yt-dlp'
    if runner is None and not binary:
        raise InvalidLink('YouTube downloads are not available on this companion yet (yt-dlp is missing). Rebuild the companion image to enable them.')
    args = [binary or 'yt-dlp', '--dump-single-json', '--no-playlist', '--no-warnings',
            '--socket-timeout', '15', '--', url]
    try:
        result = (runner or _run_yt_dlp_extract)(args, 120)
    except FileNotFoundError as exc:
        raise InvalidLink('YouTube downloads are not available on this companion yet (yt-dlp is missing). Rebuild the companion image to enable them.') from exc
    except subprocess.TimeoutExpired as exc:
        raise InvalidLink('YouTube took too long to answer. Try again.') from exc
    if getattr(result, 'returncode', 1) != 0:
        lines = [line.strip() for line in (getattr(result, 'stderr', '') or '').splitlines() if line.strip()]
        detail = lines[-1][:240] if lines else ''
        raise InvalidLink(f'YouTube could not be read: {detail}' if detail else 'YouTube could not be read.')
    try:
        info = json.loads(result.stdout)
    except (TypeError, ValueError) as exc:
        raise InvalidLink('YouTube answered in an unexpected format.') from exc
    entries = info.get('entries') or []
    if entries and isinstance(entries[0], dict) and entries[0].get('formats'):
        info = entries[0]
    return info


def _estimate_size(fmt, duration):
    for key in ('filesize', 'filesize_approx'):
        if fmt.get(key):
            return int(fmt[key])
    tbr = fmt.get('tbr') or ((fmt.get('vbr') or 0) + (fmt.get('abr') or 0))
    if tbr and duration:
        return int(tbr * 1000 * duration / 8)
    return None


def _codec_score(fmt):
    vcodec = (fmt.get('vcodec') or '').lower()
    if vcodec.startswith(('avc1', 'avc', 'h264')):
        return 3
    if vcodec.startswith(('vp09', 'vp9')):
        return 2
    if vcodec.startswith(('av01', 'av1')):
        return 1
    return 0


def _has_video(fmt):
    return bool(fmt.get('vcodec')) and fmt['vcodec'] != 'none'


def _has_audio(fmt):
    return bool(fmt.get('acodec')) and fmt['acodec'] != 'none'


def _pair_container(video_ext, audio_ext):
    if video_ext == 'mp4' and audio_ext in ('m4a', 'mp4'):
        return 'mp4'
    if video_ext == 'webm' and audio_ext == 'webm':
        return 'webm'
    return None


def choose_format(info):
    """Best candidate estimating ≤ MAX_BYTES: height, fps, codec suitability, then size."""
    formats = [fmt for fmt in (info.get('formats') or []) if fmt.get('url')]
    duration = info.get('duration') or 0
    candidates = []

    def consider(kind, formats, ext, size):
        lead = formats[0]
        score = (lead.get('height') or 0, lead.get('fps') or 0, _codec_score(lead),
                 1 if ext == 'mp4' else 0, size)
        candidates.append({'kind': kind, 'formats': list(formats), 'ext': ext, 'size': size,
                           'height': lead.get('height'), 'fps': lead.get('fps'), 'score': score})

    def downloadable(fmt):
        return fmt.get('protocol') in (None, 'https')

    for fmt in formats:
        if not downloadable(fmt) or not (_has_video(fmt) and _has_audio(fmt)) or fmt.get('ext') not in ('mp4', 'webm'):
            continue
        size = _estimate_size(fmt, duration)
        if size is not None and size <= MAX_BYTES:
            consider('single', [fmt], fmt['ext'], size)

    audios = [fmt for fmt in formats if downloadable(fmt) and _has_audio(fmt) and not _has_video(fmt)]
    for video in formats:
        if not downloadable(video) or not _has_video(video) or _has_audio(video) or video.get('ext') not in ('mp4', 'webm'):
            continue
        video_size = _estimate_size(video, duration)
        if video_size is None:
            continue
        compatible = []
        for audio in audios:
            container = _pair_container(video['ext'], audio.get('ext'))
            audio_size = _estimate_size(audio, duration)
            if container and audio_size is not None:
                compatible.append((container, audio, audio_size))
        if not compatible:
            continue
        compatible.sort(key=lambda item: ((item[1].get('abr') or 0), item[2]), reverse=True)
        container, audio, audio_size = compatible[0]
        total = video_size + audio_size
        if total <= MAX_BYTES:
            consider('merged', [video, audio], container, total)

    if not candidates:
        raise InvalidLink('No version of this video fits within the 200 MB limit.')
    candidates.sort(key=lambda candidate: candidate['score'], reverse=True)
    best = candidates[0]
    best['quality_label'] = f"{best['height']}p {best['ext']}" if best['height'] else best['ext']
    return best


def download_youtube_streams(url, choice, work_dir, *, cancel_event=None, progress=None, popen_factory=None):
    """Download (and, for a pair, merge) the chosen YouTube formats with yt-dlp itself.

    The extracted googlevideo URLs only download reliably through yt-dlp's own
    session, so the companion runs it as a subprocess and polls the growing part
    files for progress, the 200 MB cap, and cancellation. Returns the merged
    file staged in `work_dir`; the caller owns it.
    """
    import time
    binary = shutil.which('yt-dlp') if popen_factory is None else 'yt-dlp'
    if popen_factory is None and not binary:
        raise LinkDownloadError('YouTube downloads are not available on this companion yet (yt-dlp is missing). Rebuild the companion image to enable them.')
    selector = '+'.join(fmt['format_id'] for fmt in choice['formats'])
    tmpdir = Path(tempfile.mkdtemp(dir=work_dir, prefix='.link-yt-'))
    proc = None
    log_handle = None
    try:
        args = [binary or 'yt-dlp', '--no-warnings', '--no-playlist', '--socket-timeout', '30',
                '-f', selector, '--merge-output-format', choice['ext'],
                '-o', str(tmpdir / 'download.%(ext)s'), '--', url]
        final_path = tmpdir / f"download.{choice['ext']}"
        # YouTube stream hosts intermittently refuse a download partway through
        # (HTTP 403 observed live, clearing on a fresh attempt). Retry in the same
        # temp dir so yt-dlp resumes the .part file instead of starting over.
        for attempt in range(3):
            try:
                if popen_factory is None:
                    # To a file, not a pipe: a slow download's progress lines must never
                    # fill a pipe buffer and stall yt-dlp mid-transfer.
                    if log_handle is not None:
                        log_handle.close()
                    log_handle = (tmpdir / 'yt-dlp.log').open('wb')
                    proc = subprocess.Popen(args, stdout=log_handle, stderr=subprocess.STDOUT)
                else:
                    proc = popen_factory(args)
            except FileNotFoundError as exc:
                raise LinkDownloadError('YouTube downloads are not available on this companion yet (yt-dlp is missing). Rebuild the companion image to enable them.') from exc
            while True:
                # Count downloaded stream bytes once: the `download.f*` part files are the
                # streams; merge outputs (download.temp.* while merging, then the final
                # file) are copies of the same bytes coexisting with the parts, so they
                # only ever raise the reported progress, never add to it.
                stream_parts = sum(p.stat().st_size for p in tmpdir.iterdir()
                                   if p.is_file() and p.name.startswith('download.f') and p != final_path)
                outputs = [final_path, tmpdir / f"download.temp.{choice['ext']}",
                           tmpdir / f"download.{choice['ext']}.part"]
                output_size = max((p.stat().st_size for p in outputs if p.is_file()), default=0)
                done = max(stream_parts, output_size)
                if progress:
                    progress(done)
                if cancel_event is not None and cancel_event.is_set():
                    proc.terminate()
                    raise LinkCancelled()
                if done > MAX_BYTES:
                    proc.kill()
                    raise LinkDownloadError('Download exceeded the 200 MB limit.')
                if proc.poll() is not None:
                    break
                time.sleep(0.25)
            if proc.returncode == 0:
                break
            output = ''
            if log_handle is not None:
                log_handle.close()
                log_handle = None
                try:
                    output = (tmpdir / 'yt-dlp.log').read_text(errors='replace')
                except OSError:
                    output = ''
            else:
                try:
                    output = proc.communicate()[0] or ''
                except Exception:
                    output = ''
            if attempt < 2 and ('403' in output or 'Forbidden' in output):
                time.sleep(1)
                continue
            lines = [line.strip() for line in output.splitlines() if 'ERROR' in line]
            detail = lines[-1][:240] if lines else ''
            raise LinkDownloadError(f'Download failed: {detail}' if detail else 'Download failed.')
        final = final_path
        if not final.is_file():
            raise LinkDownloadError('Download produced no file.')
        if final.stat().st_size > MAX_BYTES:
            raise LinkDownloadError('Download exceeded the 200 MB limit.')
        staged = Path(work_dir) / f".link-{final.stat().st_size}-{abs(hash(str(final))) % 10**8}"
        os.replace(final, staged)
        return staged
    finally:
        if proc is not None and proc.poll() is None:
            proc.kill()
        if log_handle is not None:
            log_handle.close()
        shutil.rmtree(tmpdir, ignore_errors=True)


# -- Parsing and streaming ------------------------------------------------------

def parse_link(url, *, fetch_headers=None, extract_info=None, resolver=None):
    """The modal preview (FR-002/FR-003): declared or extracted values, never trusted later."""
    classified = classify_link(url)
    validate_public_https(url, resolver=resolver)
    if classified['service'] == 'youtube':
        info = (extract_info or extract_youtube_info)(url)
        choice = choose_format(info)
        title = str(info.get('title') or 'YouTube video')
        return {
            'service': classified['label'],
            'name': plain_filename(f"{title}.{choice['ext']}"),
            'declared_type': choice['quality_label'],
            'size': choice['size'],
            'estimated': True,
            'fits': True,
            'supported': True,
            'detail': {'title': title, 'duration_seconds': info.get('duration'),
                       'quality': choice['quality_label']},
        }
    normalized = google_download_url(url, classified)
    headers = (fetch_headers or (lambda u: _head_headers(u, resolver=resolver)))(normalized)
    if classified['service'] == 'google-drive':
        _reject_drive_html(headers)
    size = headers.get('size')
    return {
        'service': classified['label'],
        'name': _declared_filename(headers, url),
        'declared_type': headers.get('content_type') or 'Unknown',
        'size': size,
        'estimated': False,
        'fits': size is None or size <= MAX_BYTES,
        'supported': declared_supported(headers.get('content_type')),
        'detail': {},
    }


def stream_to_file(url, dest, *, cancel_event=None, progress=None, already=0, opener=None, resolver=None):
    validate_public_https(url, resolver=resolver)
    opener = opener or build_opener(resolver)
    request = urllib.request.Request(
        url, headers={'User-Agent': 'GKPS-Klender-Media/1.0', 'Accept': '*/*'})
    try:
        response = opener.open(request, timeout=60)
    except urllib.error.HTTPError as exc:
        raise LinkDownloadError(f'Download failed (HTTP {exc.code}).') from exc
    except InvalidLink:
        raise
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise LinkDownloadError('Download could not be reached.') from exc
    written = 0
    total = already
    with response, Path(dest).open('wb') as target:
        while True:
            if cancel_event is not None and cancel_event.is_set():
                raise LinkCancelled()
            block = response.read(1024 * 1024)
            if not block:
                break
            target.write(block)
            written += len(block)
            total += len(block)
            if progress:
                progress(total)
            if total > MAX_BYTES:
                raise LinkDownloadError('Download exceeded the 200 MB limit.')
        target.flush()
        os.fsync(target.fileno())
    return written


def _temp_path(work_dir):
    fd, name = tempfile.mkstemp(dir=work_dir, prefix='.link-')
    os.close(fd)
    return Path(name)


def fetch_link_file(url, work_dir, *, cancel_event=None, progress=None, on_plan=None,
                    opener=None, fetch_headers=None, extract_info=None, youtube_download=None, resolver=None):
    """Download `url` to a staged temp file; returns (path, filename, service label).

    The caller owns the returned path (imports it, then deletes it) and deletes
    nothing on success here; on any failure every staged file is removed first.
    """
    classified = classify_link(url)
    validate_public_https(url, resolver=resolver)
    work_dir = Path(work_dir)
    staged = []

    def temp():
        path = _temp_path(work_dir)
        staged.append(path)
        return path

    try:
        if classified['service'] == 'youtube':
            info = (extract_info or extract_youtube_info)(url)
            choice = choose_format(info)
            filename = plain_filename(f"{info.get('title') or 'YouTube video'}.{choice['ext']}")
            if on_plan:
                on_plan({'filename': filename, 'size': choice['size']})
            dest = (youtube_download or download_youtube_streams)(
                url, choice, work_dir, cancel_event=cancel_event, progress=progress)
            return dest, filename, classified['label']

        normalized = google_download_url(url, classified)
        headers = (fetch_headers or (lambda u: _head_headers(u, resolver=resolver)))(normalized)
        if classified['service'] == 'google-drive':
            _reject_drive_html(headers)
        filename = _declared_filename(headers, url)
        if on_plan:
            on_plan({'filename': filename, 'size': headers.get('size')})
        dest = temp()
        stream_to_file(normalized, dest, cancel_event=cancel_event, progress=progress,
                       opener=opener, resolver=resolver)
        return dest, filename, classified['label']
    except BaseException:
        for path in staged:
            path.unlink(missing_ok=True)
        raise
