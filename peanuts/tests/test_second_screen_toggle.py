"""The bottom screen's page for games without one, and the game's threads while it is out of the top-app group (measured on the AYN Thor, 2026-11-24): a tap on another app's window there made that app
Android's top one, the game's process went from top-app to foreground and its threads to the small cores. So Peanuts' page is on by default for games without a
companion (its window is the game's process), and the game's threads go to the fast cores while Android has it out of top-app. The companion and its
four-finger toggle are gone with it."""
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PEANUTS = REPO / 'android/app/src/main/java/dev/peanuts'
GAME = REPO / 'android/app/src/main/java/dev/nxnative/android/GameActivity.java'


def body(src, start, end):
    return src[src.index(start):src.index(end, src.index(start))]


class PageByDefault(unittest.TestCase):
    def test_games_without_a_companion_keep_peanuts_page_by_default(self):
        prefs = (PEANUTS / 'PeanutsPrefs.java').read_text(encoding='utf-8')
        self.assertIn('return of(c).getBoolean("bottom_screen_games", true);', prefs)
        # an old player's cover: decided from the stored value, not the default
        self.assertIn('!p.contains("bottom_screen_games_page") && p.getBoolean("bottom_screen_games", false)', prefs)


class FastCoresAway(unittest.TestCase):
    def test_threads_placed_while_out_of_top_app(self):
        g = GAME.read_text(encoding='utf-8')
        tick = body(g, 'private void pinTick()', 'private void pinStart()')
        self.assertIn('cpuGroup()', tick)
        self.assertIn('!group.equals("top-app")', tick)
        self.assertIn('Native.pinThreads(separateMain)', tick)   # PEANUTS: #969 passes separateMain
        self.assertIn('Native.unpinThreads()', tick)   # Android's move back to top-app left the threads placed (Thor, 2026-11-24)
        self.assertRegex(g, re.compile(r'onTopResumedActivityChanged\(boolean top\).*topResumed = top;.*if \(!top && started\) pinStart\(\);'))
        self.assertIn('indexOf(":cpu:/")', body(g, 'static String cpuGroup()', '\n    }\n'))


if __name__ == '__main__':
    unittest.main()
