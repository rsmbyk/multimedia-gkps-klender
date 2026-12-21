"""One warm Playwright browser per test worker for the E2E suite.

Starting Playwright's driver and Chromium costs seconds on each test.  The suite
previously did that in every setUp, over 1,400 times.  This module keeps one
driver and one Chromium process per worker for the whole test run.  Each
``sync_playwright().start()`` call still gets its own handle: ``browser.close()``
closes that handle's browser contexts (so every test starts with fresh storage)
but leaves the process warm for the next test.

Django's async-safety guard stays enabled.  Playwright's sync API keeps its
event loop registered as the thread's running loop between calls, so Django
would raise ``SynchronousOnlyOperation`` for ORM work in test code even though
that loop is paused in another greenlet.  The guard installed here makes
Django ignore that idle Playwright loop only in the main test greenlet.  Real
async contexts and Playwright event greenlets still raise as before; the
``DJANGO_ALLOW_ASYNC_UNSAFE`` override is not used.
"""
import atexit
import threading

import greenlet

from playwright import sync_api

_real_sync_playwright = sync_api.sync_playwright
_shared_lock = threading.Lock()
_shared = {'playwright': None, 'browser': None}
_playwright_loops = set()
_main_greenlet = None
_django_guard_installed = False


def _in_main_greenlet():
    return _main_greenlet is None or greenlet.getcurrent() is _main_greenlet


def _install_django_async_guard():
    global _django_guard_installed
    if _django_guard_installed:
        return
    from django.utils import asyncio as django_asyncio

    original = django_asyncio.get_running_loop

    def guarded_get_running_loop():
        loop = original()
        if loop in _playwright_loops and _in_main_greenlet():
            raise RuntimeError('no running event loop')
        return loop

    django_asyncio.get_running_loop = guarded_get_running_loop
    _django_guard_installed = True


def _shared_playwright():
    global _main_greenlet
    with _shared_lock:
        if _shared['playwright'] is None:
            if _main_greenlet is None:
                _main_greenlet = greenlet.getcurrent()
            playwright = _real_sync_playwright().start()
            loop = getattr(playwright, '_loop', None)
            if loop is not None:
                _playwright_loops.add(loop)
            _shared['playwright'] = playwright
            _install_django_async_guard()
            atexit.register(_shutdown)
        return _shared['playwright']


def _shared_browser():
    playwright = _shared_playwright()
    with _shared_lock:
        browser = _shared['browser']
        if browser is None or not browser.is_connected():
            browser = playwright.chromium.launch(headless=True)
            _shared['browser'] = browser
        return browser


def _shutdown():
    with _shared_lock:
        browser = _shared.get('browser')
        playwright = _shared.get('playwright')
        _shared['browser'] = None
        _shared['playwright'] = None
    try:
        if browser is not None:
            browser.close()
    except Exception:
        pass
    try:
        if playwright is not None:
            playwright.stop()
    except Exception:
        pass


def wait_for_animations(locator, timeout=5000):
    """Wait until every running CSS animation or transition on locator ends."""
    handle = locator.element_handle()
    if handle is None:
        return
    locator.page.wait_for_function(
        '(el) => el.getAnimations().every((a) => a.playState !== "running")',
        arg=handle,
        timeout=timeout,
    )


class BrowserLease:
    """A test-owned view of the shared browser, closed after each test."""

    def __init__(self, handle, browser):
        self._handle = handle
        self._browser = browser
        self._contexts = []
        self._closed = False

    def new_context(self, **kwargs):
        if self._closed:
            raise sync_api.Error('Browser has been closed')
        context = self._browser.new_context(**kwargs)
        self._contexts.append(context)
        return context

    def new_page(self, **kwargs):
        context = self.new_context(**kwargs)
        return context.new_page()

    def close(self):
        if self._closed:
            return
        self._closed = True
        contexts, self._contexts = self._contexts, []
        for context in contexts:
            try:
                # Route callbacks still in flight when a context closes can fire
                # into the closing browser and break the *next* test's new_context.
                for page in context.pages:
                    try:
                        page.unroute_all(behavior='ignoreErrors')
                    except Exception:
                        pass
                context.close()
            except Exception:
                pass
        self._handle._forget(self)

    def __getattr__(self, name):
        return getattr(self._browser, name)


class _Chromium:
    def __init__(self, handle):
        self._handle = handle

    def launch(self, **kwargs):
        special = set(kwargs) - {'headless'}
        if special or kwargs.get('headless') is False:
            browser = self._handle._real.chromium.launch(**kwargs)
            self._handle._owned.append(browser)
            return browser
        lease = BrowserLease(self._handle, _shared_browser())
        self._handle._leases.append(lease)
        return lease

    def launch_persistent_context(self, user_data_dir, **kwargs):
        context = self._handle._real.chromium.launch_persistent_context(
            user_data_dir, **kwargs)
        self._handle._contexts.append(context)
        return context

    def __getattr__(self, name):
        return getattr(self._handle._real.chromium, name)


class PlaywrightHandle:
    def __init__(self):
        self._real = _shared_playwright()
        self.chromium = _Chromium(self)
        self._leases = []
        self._owned = []
        self._contexts = []
        self._stopped = False

    def _forget(self, lease):
        try:
            self._leases.remove(lease)
        except ValueError:
            pass

    def stop(self):
        if self._stopped:
            return
        self._stopped = True
        leases, self._leases = self._leases, []
        owned, self._owned = self._owned, []
        contexts, self._contexts = self._contexts, []
        for lease in leases:
            lease.close()
        for browser in owned:
            try:
                browser.close()
            except Exception:
                pass
        for context in contexts:
            try:
                context.close()
            except Exception:
                pass


class _ContextManager:
    def __init__(self):
        self._handle = None

    def start(self):
        self._handle = PlaywrightHandle()
        return self._handle

    def __enter__(self):
        return self.start()

    def __exit__(self, *exc):
        self.stop()

    def stop(self):
        if self._handle is not None:
            self._handle.stop()
            self._handle = None


def sync_playwright():
    return _ContextManager()
