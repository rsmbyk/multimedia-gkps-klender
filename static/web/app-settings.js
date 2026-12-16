(function () {
  'use strict';

  function initSignin() {
    var form = document.getElementById('signinForm');
    if (!form) return;

    var modeInput = document.getElementById('signinModeInput');
    var totpPanel = document.getElementById('signinTotpPanel');
    var pwPanel = document.getElementById('signinPasswordPanel');
    var lead = document.getElementById('signinLead');
    var submit = document.getElementById('signinSubmit');
    var toggle = document.getElementById('signinModeToggle');
    var totpInput = document.getElementById('totpCode');
    var userInput = document.getElementById('signinUsername');
    var pwInput = document.getElementById('signinPassword');
    var errorEl = document.getElementById('signinError');

    if (!modeInput || !totpPanel || !pwPanel || !lead || !submit || !toggle) return;

    function applyMode(mode, focusField) {
      var isPassword = mode === 'password';
      modeInput.value = isPassword ? 'password' : 'totp';
      totpPanel.hidden = isPassword;
      pwPanel.hidden = !isPassword;
      if (totpInput) totpInput.disabled = isPassword || form.dataset.locked === 'true';
      if (userInput) userInput.disabled = !isPassword || form.dataset.locked === 'true';
      if (pwInput) pwInput.disabled = !isPassword || form.dataset.locked === 'true';
      lead.textContent = isPassword
        ? 'Enter your username and password.'
        : 'Enter the 6-digit code from your authenticator app.';
      submit.textContent = isPassword ? 'Sign in' : 'Verify';
      toggle.textContent = isPassword
        ? 'Use authenticator code instead'
        : 'Sign in with password';
      if (focusField) {
        var target = isPassword ? userInput : totpInput;
        if (target && !target.disabled) target.focus();
      }
    }

    toggle.addEventListener('click', function () {
      if (toggle.disabled) return;
      var next = modeInput.value === 'password' ? 'totp' : 'password';
      if (errorEl) {
        errorEl.hidden = true;
        errorEl.textContent = '';
      }
      [totpInput, userInput, pwInput].forEach(function (el) {
        if (el) el.classList.remove('is-invalid');
      });
      applyMode(next, true);
    });

    applyMode(modeInput.value === 'password' ? 'password' : 'totp', false);
  }

  function initDrawer() {
    var shell = document.getElementById('screenShell');
    var toggle = document.getElementById('drawerToggle');
    var backdrop = document.getElementById('settingsBackdrop');
    if (!shell || !toggle) return null;

    function setDrawer(open) {
      shell.classList.toggle('is-drawer-open', open);
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    }

    toggle.addEventListener('click', function () {
      setDrawer(!shell.classList.contains('is-drawer-open'));
    });

    if (backdrop) {
      backdrop.addEventListener('click', function () {
        setDrawer(false);
      });
    }

    return {
      isOpen: function () { return shell.classList.contains('is-drawer-open'); },
      close: function () { setDrawer(false); }
    };
  }

  function initActivityFilters() {
    var form = document.getElementById('activityFilterForm');
    if (!form) return null;
    var dropdowns = Array.prototype.slice.call(form.querySelectorAll('.settings-th-filter'));
    if (!dropdowns.length) return null;

    function closeAll(except) {
      dropdowns.forEach(function (dd) {
        if (dd !== except && dd.open) dd.open = false;
      });
    }

    dropdowns.forEach(function (dd) {
      dd.addEventListener('toggle', function () {
        if (dd.open) closeAll(dd);
      });
    });

    document.addEventListener('click', function (e) {
      if (!e.target.closest('.settings-th-filter')) closeAll(null);
    });

    form.querySelectorAll('[data-reset-dropdown]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var dd = document.getElementById(btn.getAttribute('data-reset-dropdown'));
        if (!dd) return;
        dd.querySelectorAll('input[type="checkbox"]').forEach(function (cb) {
          cb.checked = false;
        });
        dd.open = false;
        form.submit();
      });
    });

    return {
      hasOpen: function () {
        return dropdowns.some(function (dd) { return dd.open; });
      },
      closeAll: function () { closeAll(null); }
    };
  }

  function initQrDialog() {
    var showBtn = document.getElementById('securityShowQr');
    var dialog = document.getElementById('securityQrDialog');
    if (!showBtn || !dialog) return;

    var closeBtn = document.getElementById('qrDialogClose');
    var loadingEl = document.getElementById('qrDialogLoading');
    var errorEl = document.getElementById('qrDialogError');
    var contentEl = document.getElementById('qrDialogContent');
    var svgSlot = document.getElementById('qrSvgSlot');
    var manualKeyEl = document.getElementById('qrManualKey');
    var csrfInput = document.querySelector('#securityQrForm input[name="csrfmiddlewaretoken"]');

    function clearSecretDom() {
      if (svgSlot) svgSlot.innerHTML = '';
      if (manualKeyEl) manualKeyEl.textContent = '';
    }

    function renderSvg(svgMarkup) {
      if (!svgSlot) return false;
      var parser = new DOMParser();
      var doc = parser.parseFromString(svgMarkup, 'image/svg+xml');
      var svgEl = doc && doc.documentElement;
      if (!svgEl || svgEl.tagName.toLowerCase() !== 'svg') return false;
      svgSlot.innerHTML = '';
      var imported = document.importNode(svgEl, true);
      imported.classList.add('settings-qr__svg');
      svgSlot.appendChild(imported);
      return true;
    }

    function closeDialog() {
      if (dialog.open) dialog.close();
      clearSecretDom();
    }

    showBtn.addEventListener('click', function () {
      var url = showBtn.getAttribute('data-qr-url');
      if (!url) return;

      clearSecretDom();
      if (loadingEl) loadingEl.hidden = false;
      if (errorEl) errorEl.hidden = true;
      if (contentEl) contentEl.hidden = true;
      if (!dialog.open) dialog.showModal();

      var headers = { 'Accept': 'application/json' };
      if (csrfInput && csrfInput.value) {
        headers['X-CSRFToken'] = csrfInput.value;
      }

      fetch(url, {
        method: 'POST',
        credentials: 'same-origin',
        headers: headers
      })
        .then(function (resp) {
          if (!resp.ok) throw new Error('QR fetch failed');
          return resp.json();
        })
        .then(function (data) {
          if (!dialog.open) return;
          if (loadingEl) loadingEl.hidden = true;
          if (!data || !data.svg || !data.manual_key || !renderSvg(data.svg)) {
            if (errorEl) errorEl.hidden = false;
            return;
          }
          if (manualKeyEl) manualKeyEl.textContent = data.manual_key;
          if (contentEl) contentEl.hidden = false;
        })
        .catch(function () {
          if (!dialog.open) return;
          if (loadingEl) loadingEl.hidden = true;
          if (contentEl) contentEl.hidden = true;
          if (errorEl) errorEl.hidden = false;
        });
    });

    if (closeBtn) {
      closeBtn.addEventListener('click', closeDialog);
    }

    dialog.addEventListener('click', function (e) {
      if (e.target === dialog) closeDialog();
    });

    dialog.addEventListener('close', function () {
      clearSecretDom();
    });
  }

  initSignin();
  var drawer = initDrawer();
  var filters = initActivityFilters();
  initQrDialog();

  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    if (filters && filters.hasOpen()) filters.closeAll();
    if (drawer && drawer.isOpen()) drawer.close();
  });
})();
