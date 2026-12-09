"""Turkish spoken commands reach the same free (no-AI) paths as the English ones, and English stays untouched."""
import os
import subprocess
import unittest
from unittest.mock import patch

import acar
from tests import scratch_dir


class TurkishCommandTests(unittest.TestCase):
    def setUp(self):
        self.root = scratch_dir(self)
        for p in [*[patch.object(acar, k, str(self.root / name)) for k, name in
                    [('SKILLS', 'skills.json'), ('LAST', 'last'), ('RECENT', 'recent.jsonl'),
                     ('ME_FILE', 'me.json'), ('WORKED', 'worked.json'), ('MEMORY', 'memory.md')]],
                  patch.dict(os.environ, {'ACAR_DIR': str(self.root), 'ACAR_SCREEN': 'Request display'}, clear=True)]:
            p.start(); self.addCleanup(p.stop)

    def test_spoken_turkish_becomes_the_english_command(self):
        # Turkish is verb-last and marks the object ("Spotify'ı kapat"): plain() translates and moves the verb.
        for said, want in [
            ("Spotify'ı kapat", 'close spotify'),
            ("Safari'yi aç", 'open safari'),
            ("gmail'i aç", 'open gmail'),
            ("safari'yi sonlandır", 'quit safari'),
            ("Acar, lütfen müziği çal", 'play the music'),
            ("spotify'ı sola taşı", 'move spotify left'),
            ("pencereyi sola taşı", 'move window left'),
            ("monitöre taşı", 'move monitor'),
            ("bluetooth'a tıkla", 'click bluetooth'),
            ("spotify'da çal", 'play spotify'),
            ('aşağı kaydır', 'scroll down'),
            ('yukarı kaydır', 'scroll up'),
            ('sayfa aşağı', 'page down'),
            ('geri git', 'go back'),
            ('entera bas', 'hit enter'),
            ("esc'ye bas", 'press escape'),
            ('tam ekran yap', 'fullscreen yap'),
            ('hava durumu nedir', 'hava durumu nedir'),   # a question is not a command: it goes to the AI as is
        ]:
            with self.subTest(said=said): self.assertEqual(acar.plain(said), want)

    def test_english_keeps_its_word_order(self):
        # The verb-front reordering only runs when a Turkish word really was translated.
        for said, want in [
            ('open spotify', 'open spotify'),
            ('close safari', 'close safari'),
            ('what did you play', 'what did you play'),
            ('can you open spotify please', 'open spotify'),
            ('move chrome to the left', 'move chrome to the left'),
            ('scroll down a bit', 'scroll down a bit'),
            ("don't open that", "don't open that"),
            ('umbrella', 'umbrella'),
            ('summer thermal humming permanent', 'summer thermal humming permanent'),
        ]:
            with self.subTest(said=said): self.assertEqual(acar.plain(said), want)

    def test_turkish_hands_commands(self):
        for said, want in [
            ('aşağı kaydır', (['scroll', 'down'], None)),
            ('yukarı kaydır', (['scroll', 'up'], None)),
            ('sayfa aşağı', (['scroll', 'down'], None)),
            ('geri git', (['press', 'cmd+['], None)),
            ('entera bas', (['press', 'return'], None)),
            ("esc'ye bas", (['press', 'escape'], None)),
        ]:
            with self.subTest(said=said): self.assertEqual(acar.hands_command(acar.plain(said)), want)

    def test_turkish_window_placement(self):
        with patch.object(acar, 'app_named', side_effect=lambda w: 'Spotify' if 'spotify' in w else None):
            self.assertEqual(acar.move_target(acar.plain("Spotify'ı sola taşı")), ('Spotify', 'left', 'current'))
            self.assertEqual(acar.move_target(acar.plain("Spotify'ı monitöre taşı")), ('Spotify', 'center', 'monitor'))
            self.assertEqual(acar.move_target(acar.plain("Spotify'ı tam ekrana taşı")), ('Spotify', 'fullscreen', 'current'))

    def test_turkish_opens_and_closes_an_app_without_the_ai(self):
        with patch.object(acar, 'app_named', return_value='Safari'), \
             patch.object(acar, 'app_heard', return_value=None), \
             patch.object(acar, 'folder_named', return_value=None), \
             patch.object(acar.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0)):
            self.assertEqual(acar.fast("Safari'yi aç"), 'Opened Safari.')
            self.assertTrue(acar.fast.cmds)
        with patch.object(acar, 'app_named', return_value='Safari'), \
             patch.object(acar, 'app_id', return_value='com.apple.Safari'), \
             patch.object(acar, 'quit_app', return_value=True):
            self.assertEqual(acar.fast("Safari'yi kapat"), 'Closed Safari.')
