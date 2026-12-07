"""Swap screens (GitHub issue #131): the game's start goes through dev.peanuts.Screens, and the app's icon brings it back to the display it was started on.
The second screen and the companion are gone; Screens now only ever starts a game on a TV or where the launcher is."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
JAVA = ROOT / 'android/app/src/main/java'


class SwapScreens(unittest.TestCase):
    def test_both_game_starts_use_the_same_fallback(self):
        for f in ('dev/nxnative/android/MainActivity.java', 'dev/nxnative/android/FrontendLaunch.java'):
            src = (JAVA / f).read_text(encoding='utf-8')
            self.assertRegex(src, r'dev\.peanuts\.Screens\.startGame\(this, \w+\);\s+// PEANUTS:', f)

    def test_the_display_the_game_started_on_is_kept(self):
        src = (JAVA / 'dev/peanuts/Screens.java').read_text(encoding='utf-8')
        start = src[src.index('public static void startGame'):src.index('static boolean startOn')]
        self.assertIn('GameReturn.startedOn(launcher, tv.getDisplayId());', start)
        # a start on the launcher's display forgets an earlier game's other display
        self.assertLess(start.index('GameReturn.startedOn(launcher, Display.INVALID_DISPLAY);'), start.index('launcher.startActivity(intent);'))

    def test_app_icon_brings_the_game_back_to_its_display(self):
        src = (JAVA / 'dev/peanuts/GameReturn.java').read_text(encoding='utf-8')
        self.assertIn('putInt("display", display)', src)
        back = src[src.index('public static boolean back'):src.index('private static Map<String, String> record')]
        self.assertIn('p.getInt("display", Display.INVALID_DISPLAY)', back)
        # the recorded display first, the plain start only when it is gone or refused
        self.assertRegex(back, r'boolean there = display != Display\.INVALID_DISPLAY && Screens\.startOn\(home, i, display\);\s+if \(!there\) home\.startActivity\(i\);')
        self.assertNotRegex(back, r'(?<!if \(!there\) )home\.startActivity\(i\);')


if __name__ == '__main__':
    unittest.main()
