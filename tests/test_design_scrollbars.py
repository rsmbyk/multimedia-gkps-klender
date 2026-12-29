"""The scrollbar's mechanism (spec 087).

In Blink and WebKit the custom ``::-webkit-scrollbar`` path is taken only while the
standard properties are absent. Set ``scrollbar-width``/``scrollbar-color`` as well
and the standard properties win: the platform's thin bar is painted -- stepper
buttons and all -- and every ``::-webkit-scrollbar`` rule, the button suppression
included, is ignored (measured on Chromium 145: a 10px bar with a stepper glyph,
against 5px and bare on the custom path).

These assertions parse the stylesheets, so a later edit cannot quietly put both
mechanisms back in play, and they keep the thumb inside the contrast band the
"softer, but still visible" change was chosen for.

Spec 270 thins the bar to a flat 3px (revision 9), dims the resting tone (1.27:1 light /
1.25:1 dark, revision 16), reserves the lane inside padded panes' own padding so content
never shifts, and morphs the thumb's tone on scroll through the registered
--scroll-dim property (Blink transitions no scrollbar-pseudo property).
"""

import re
from pathlib import Path

from django.test import SimpleTestCase

DESIGN = Path(__file__).resolve().parent.parent / 'static/styles/design'
COMPONENTS_CSS = DESIGN / 'components.css'
TOKENS_CSS = DESIGN / 'tokens.css'

GATE = r'@supports\s+not\s+selector\(::-webkit-scrollbar\)\s*\{'
LIGHT = ':root'
DARK = ':root[data-theme="dark"]'


def _block(css, selector):
    """Return {token: value} for one selector block."""
    match = re.search(re.escape(selector) + r'\s*\{([^}]*)\}', css, re.S)
    if not match:
        raise AssertionError(f'selector {selector!r} not found in tokens.css')
    return dict(re.findall(r'(--[\w-]+)\s*:\s*([^;]+);', match.group(1)))


def _luminance(hex_color):
    channels = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def _contrast(fg, bg):
    light, dark = _luminance(fg), _luminance(bg)
    hi, lo = max(light, dark), min(light, dark)
    return (hi + 0.05) / (lo + 0.05)


class ScrollbarMechanismTests(SimpleTestCase):
    def setUp(self):
        self.css = COMPONENTS_CSS.read_text(encoding='utf-8')
        gate = re.search(GATE, self.css)
        if not gate:
            raise AssertionError('the @supports gate around the standard properties is gone')
        self.gate = self.css[gate.start():self._gate_end(gate.start())]

    def _gate_end(self, start):
        depth = 0
        for index in range(start, len(self.css)):
            if self.css[index] == '{':
                depth += 1
            elif self.css[index] == '}':
                depth -= 1
                if depth == 0:
                    return index + 1
        raise AssertionError('unbalanced braces in components.css')

    def test_the_standard_properties_live_only_inside_the_gate(self):
        self.assertIn('scrollbar-width: thin', self.gate)
        self.assertIn('scrollbar-color: var(--scroll-thumb) transparent', self.gate)

    def test_no_standard_width_survives_outside_the_gate(self):
        # a lone `scrollbar-width: thin` anywhere else puts Blink back on the native
        # bar for that scroller, stepper buttons included
        outside = self.css.replace(self.gate, '')
        self.assertNotIn('scrollbar-width: thin', outside)
        self.assertNotIn('scrollbar-width: auto', outside)

    def test_the_custom_bar_is_three_pixels_and_buttonless(self):
        self.assertRegex(self.css, r'::-webkit-scrollbar\s*\{\s*width: 3px;\s*height: 3px;')
        self.assertRegex(
            self.css,
            r'::-webkit-scrollbar-button[^{]*\{\s*display: none;\s*width: 0;\s*height: 0;')

    def test_the_track_and_corner_never_paint(self):
        self.assertRegex(
            self.css, r'::-webkit-scrollbar-track[^{]*::-webkit-scrollbar-corner[^{]*\{[^}]*'
                       r'background: transparent;')

    def test_the_deliberately_hidden_bars_stay_hidden(self):
        self.assertIn(
            '[data-nav="mini"] .panel__body::-webkit-scrollbar { display: none; }', self.css)
        self.assertIn('.ch__body::-webkit-scrollbar { display: none; }', self.css)


class ScrollbarThumbTests(SimpleTestCase):
    """Softer, but still visible: the resting thumb has to read against its surface,
    and the hover state has to be clearly stronger (spec 087)."""

    def setUp(self):
        self.css = TOKENS_CSS.read_text(encoding='utf-8')

    def _ratios(self, selector, canvas):
        block = _block(self.css, selector)
        return (
            _contrast(block['--scroll-thumb'], block[canvas]),
            _contrast(block['--scroll-thumb-hover'], block[canvas]),
        )

    def test_the_light_thumb_sits_in_the_intended_band(self):
        block = _block(self.css, LIGHT)
        self.assertEqual(block['--scroll-thumb'], '#E0DBCF')
        self.assertEqual(block['--scroll-thumb-hover'], '#918B82')
        resting, hover = self._ratios(LIGHT, '--canvas')
        self.assertAlmostEqual(resting, 1.27, places=2)
        self.assertAlmostEqual(hover, 3.10, places=2)
        self.assertGreater(hover, resting)

    def test_the_dark_thumb_sits_in_the_intended_band(self):
        block = _block(self.css, DARK)
        self.assertEqual(block['--scroll-thumb'], '#2A2721')
        self.assertEqual(block['--scroll-thumb-hover'], '#69645A')
        resting, hover = self._ratios(DARK, '--canvas')
        self.assertAlmostEqual(resting, 1.25, places=2)
        self.assertAlmostEqual(hover, 3.16, places=2)
        self.assertGreater(hover, resting)


class PaddedPaneReservationTests(SimpleTestCase):
    """Spec 270: padded panes reserve their flat 4px lane inside their own padding
    (stable gutter + 4px given back), so content boxes never move; the mini panel,
    whose bar is hidden, reserves nothing."""

    def setUp(self):
        self.css = COMPONENTS_CSS.read_text(encoding='utf-8')
        self.generate = (DESIGN / 'generate.css').read_text(encoding='utf-8')
        self.dock = (DESIGN / 'obs-dock.css').read_text(encoding='utf-8')
        self.projector = (DESIGN / 'projector.css').read_text(encoding='utf-8')

    def test_the_padded_panes_reserve_their_lane_inside_padding(self):
        for expected in (
                'scrollbar-gutter: stable;\n  padding: 0 10px 20px; padding-right: 12px;',
                '.editor__content { padding: 22px; padding-right: 24px; scrollbar-gutter: stable;',
                'margin: 0 -8px -8px; padding: 0 8px 8px; padding-right: 10px; scrollbar-gutter: stable;',
                'padding: 0 22px 22px; padding-right: 24px; scrollbar-gutter: stable;'):
            self.assertIn(expected, self.css)
        self.assertIn('.generate__body--form { padding: 20px 26px 0; padding-right: 28px; '
                      'scrollbar-gutter: stable; }', self.generate)
        self.assertIn('padding-right: 14px; scrollbar-gutter: stable;', self.generate)  # chooser
        self.assertIn('padding-right: 10px; scrollbar-gutter: stable;', self.dock)      # dock body
        self.assertIn('padding-right: 16px; scrollbar-gutter: stable;', self.dock)      # keysheet
        self.assertIn('padding-right: 26px; scrollbar-gutter: stable;', self.projector)  # sheet
        self.assertIn('padding-right: 18px; scrollbar-gutter: stable;', self.projector)  # find

    def test_the_mini_panel_reserves_no_lane_for_its_hidden_bar(self):
        self.assertIn('[data-nav="mini"] .panel__body {\n'
                      '  padding: 3px 0 8px;   /* spec 317: same top reserve as .ch__body, '
                      'so mini book tiles share the chapter tiles\' row tops */\n'
                      '  scrollbar-width: none;\n'
                      '  scrollbar-gutter: auto;   /* spec 270: the hidden mini bar reserves no lane */',
                      self.css)


class MorphWiringTests(SimpleTestCase):
    """Spec 270: the thumb tone morphs on scroll through the registered --scroll-dim,
    transitioned on the scroller element (Blink transitions nothing on the pseudo);
    thumb hover stays the instant rule, and no pane-hover rule brightens by hovering
    the pane."""

    def test_the_thumb_morphs_via_the_registered_property(self):
        tokens = TOKENS_CSS.read_text(encoding='utf-8')
        components = COMPONENTS_CSS.read_text(encoding='utf-8')
        self.assertIn('@property --scroll-dim', tokens)
        self.assertIn('inherits: true;', tokens)
        self.assertIn('transition: --scroll-dim var(--ease);', components)
        # Revision 12: the transition is scoped to scrollers, never universal — a universal
        # declaration (and any morph at the root) restyles the whole document per frame.
        self.assertNotIn(':root, :root * { transition: --scroll-dim', components)
        self.assertIn(':root.is-scrolling::-webkit-scrollbar-thumb '
                      '{ background: var(--scroll-thumb-hover); }', components)
        self.assertIn('color-mix(in srgb, var(--scroll-thumb) var(--scroll-dim, 100%), '
                      'var(--scroll-thumb-hover))', components)
        self.assertIn(':root *.is-scrolling { --scroll-dim: 0%; }', components)
        for sheet in ('components.css', 'generate.css', 'obs-dock.css', 'projector.css'):
            css = (DESIGN / sheet).read_text(encoding='utf-8')
            self.assertNotIn(':hover { --scroll-dim', css,
                             f'{sheet} brightens by pane hover; spec 270 forbids it')
        # generate.css carries no thumb rules of its own: the shell's universal rule covers it.
        for sheet in ('components.css', 'obs-dock.css', 'projector.css'):
            css = (DESIGN / sheet).read_text(encoding='utf-8')
            self.assertIn('::-webkit-scrollbar-thumb:hover', css,
                          f'{sheet} lost the instant thumb-hover rule')
            self.assertIn('.is-scrolldragging', css,
                          f'{sheet} lost the snap-while-dragging duration override (rev. 11)')

    def test_the_scroll_activity_listener_is_delegated_and_capture_phase(self):
        script = (DESIGN.parent.parent / 'web' / 'scrollbars.js').read_text(encoding='utf-8')
        self.assertIn("addEventListener('scroll'", script)
        self.assertIn('var IDLE_MS = 100;', script)
        self.assertIn('}, true);', script)
        self.assertIn('is-scrolling', script)
        # Revision 10 grab assist: delegated pointerdown, strip width, pointer capture;
        # the painted lane itself is excluded (native drag), touch and RTL bail out.
        self.assertIn("addEventListener('pointerdown'", script)
        self.assertIn('var GRAB_STRIP_PX = 10;', script)
        self.assertIn('setPointerCapture', script)
        self.assertIn('is-scrolldragging', script)
        self.assertIn("event.pointerType === 'touch'", script)
        self.assertIn("'rtl'", script)


class SheetDrawingTests(SimpleTestCase):
    """Spec 270: the standalone sheets draw the same flat 4px bar, and the projector
    find panel — which carried no scrollbar rules and painted the platform bar —
    joins the shared drawing."""

    def test_the_sheet_and_find_panel_join_the_shared_drawing(self):
        projector = (DESIGN / 'projector.css').read_text(encoding='utf-8')
        for selector in ('.sheet::-webkit-scrollbar { width: 3px; height: 3px; }',
                         '.entry-list::-webkit-scrollbar { width: 3px; height: 3px; }',
                         '.projector-find::-webkit-scrollbar { width: 3px; height: 3px; }'):
            self.assertIn(selector, projector)
        dock = (DESIGN / 'obs-dock.css').read_text(encoding='utf-8')
        for selector in ('.dock__body::-webkit-scrollbar { width: 3px; height: 3px; }',
                         '.keysheet__body::-webkit-scrollbar { width: 3px; height: 3px; }'):
            self.assertIn(selector, dock)

    def test_the_song_mode_sidebar_shows_its_bar(self):
        # Revision 13: chapter mode keeps the hidden bar + chevrons, but song mode
        # (song lists and tatib service entries) suppressed the chevrons too, leaving
        # that sidebar with no scroll affordance — it paints the shared bar instead.
        css = COMPONENTS_CSS.read_text(encoding='utf-8')
        self.assertIn('.ch__body::-webkit-scrollbar { display: none; }', css)
        # the standard-property suppression must not match in song mode, or Blink would
        # paint its native bar over the custom one there (spec 087 mechanism)
        self.assertIn(':root:not([data-ch-mode="song"]) .ch__body { scrollbar-width: none; }', css)
        self.assertIn(':root[data-ch-mode="song"] .ch__body::-webkit-scrollbar { display: block; }',
                      css)
