"""TV and monitors (GitHub issue #358): which display is a screen of the device and which a TV (ScreenRole, on the JVM with android/app/src/jvmtest's
ScreenRoleJvmTest), and that Peanuts' pages only ever use the device's own screens while a game may play on the TV."""
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
JAVA = ROOT / 'android/app/src/main/java'
PEANUTS = JAVA / 'dev/peanuts'
JVMTEST = ROOT / 'android/app/src/jvmtest/java/dev/peanuts'


def read(rel):
    return (JAVA / rel).read_text(encoding='utf-8')


class ScreenRoleJvm(unittest.TestCase):
    @unittest.skipUnless(shutil.which('javac') and shutil.which('java'), 'no JDK')
    def test_jvm(self):
        with tempfile.TemporaryDirectory() as t:
            subprocess.run(['javac', '-encoding', 'UTF-8', '-Xlint:all', '-Werror', '-d', t, str(PEANUTS / 'ScreenRole.java'), str(JVMTEST / 'ScreenRoleJvmTest.java')], check=True)
            r = subprocess.run(['java', '-cp', t, 'dev.peanuts.ScreenRoleJvmTest'], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(r.stdout.strip(), 'ok')

    def test_types_match_android(self):
        # android.view.Display.TYPE_INTERNAL .. TYPE_VIRTUAL (hidden, unchanged since Android 4.2)
        self.assertIn('UNKNOWN = 0, INTERNAL = 1, EXTERNAL = 2, WIFI = 3, OVERLAY = 4, VIRTUAL = 5', (PEANUTS / 'ScreenRole.java').read_text(encoding='utf-8'))


class OnlyTheDevicesScreens(unittest.TestCase):
    def test_no_first_other_display_rule_left(self):
        # the old rule (any valid display besides the default one) took a TV for the second screen
        src = read('dev/peanuts/Screens.java')
        self.assertNotRegex(src, r'if \(d\.getDisplayId\(\) != own && d\.getDisplayId\(\) != Display\.DEFAULT_DISPLAY && d\.isValid\(\)\) return d;', 'dev/peanuts/Screens.java')

    def test_users_bottom_uses_device_screens(self):
        pages = read('dev/peanuts/users/Bottom.java')   # the second half of Users, the Mii editor, Picture and Who's playing
        pages = pages[pages.index('private static Display second(Activity a, DisplayManager dm)'):]
        self.assertIn('d.isValid() && dev.peanuts.Screens.ownScreen(a, d)) return d;', pages[:pages.index('\n    }')])

    def test_screens_off_covers_only_device_screens(self):
        src = read('dev/peanuts/ui/ScreensOff.java')
        self.assertIn('!dev.peanuts.Screens.ownScreen(a, d)) continue;', src)


class PlayOnTheTv(unittest.TestCase):
    def test_tv_first_then_plain(self):
        src = read('dev/peanuts/Screens.java')
        start = src[src.index('public static void startGame'):src.index('static boolean startOn')]
        tv, plain = start.index('PeanutsPrefs.tvPlay(launcher)'), start.index('launcher.startActivity(intent);')
        self.assertLess(tv, plain)
        # a launcher already on a TV (Samsung DeX) starts the game where it is
        self.assertIn("role(launcher, launcher.getDisplay()) != ScreenRole.TV", start)
        # the game knows it was started on the TV, and the app's icon brings it back there
        self.assertIn('new Intent(intent).putExtra(TV, true), tv.getDisplayId())', start)
        self.assertIn('GameReturn.startedOn(launcher, tv.getDisplayId());', start)

    def test_default_follows_the_system(self):
        # David, 2026-11-23: what the system does with a TV comes first (Android's mirror, the AYN firmware turning its screens off); Play on the TV is a choice
        self.assertIn('getBoolean("tv_play", false)', read('dev/peanuts/PeanutsPrefs.java'))

    def test_hold_never_stopped_before_it_is_in_the_foreground(self):
        # two screen rebuilds in a row (a TV off and another on) stopped it early, and Android ended the game for it
        hold = (PEANUTS / 'GameHold.java').read_text(encoding='utf-8')
        stop = hold[hold.index('public static void stop(Context c)'):hold.index('public int onStartCommand(')]
        self.assertLess(stop.index('if (pending || !up) return;'), stop.index('c.stopService('))
        command = hold[hold.index('public int onStartCommand('):hold.index('public void onDestroy()')]
        self.assertLess(command.index('startForeground(NOTE, n'), command.index('if (!wanted) { stopping = true; stopSelf(); }'))
        start = hold[hold.index('public static void start(Context c, String gameName)'):hold.index('public static void stop(Context c)')]
        self.assertLess(start.index('if (pending || up && !stopping) return;'), start.index('startForegroundService('))

    def test_picture_hooks(self):
        game = read('dev/nxnative/android/GameActivity.java')
        self.assertRegex(game, r'setContentView\(root\);\s+dev\.peanuts\.TvPicture\.fit\(this\);\s+// PEANUTS:')
        changed = game[game.index('public void onConfigurationChanged(Configuration c)'):]
        self.assertRegex(changed[:changed.index('\n    }')], r'dev\.peanuts\.TvPicture\.fit\(this\);\s+// PEANUTS:')
        pic = (PEANUTS / 'TvPicture.java').read_text(encoding='utf-8')
        self.assertIn('setPreferMinimalPostProcessing(tv)', pic)
        self.assertIn('setSizeFromLayout()', pic)

    def test_row_text_follows_the_ui_rules(self):
        src = read('dev/peanuts/ui/LibrarySettings.java')
        row = src[src.index('if (tvRow != null) tvRow.value('):]
        row = row[:row.index(';') + 1]
        texts = ''.join(re.findall(r'"([^"]*)"', row))
        self.assertIn('Play on the TV', texts)
        self.assertIn('System:', texts)
        for bad in ('—', '–', '·', '•', '!'):
            self.assertNotIn(bad, texts)
        self.assertIn('new PUi.Setting(a, "", "TV and monitors"', src)   # no emoji: the tile is an icon of Peanuts' set
        self.assertTrue((ROOT / 'android/app/src/peanuts/res/drawable/pi_tv.xml').is_file())
        sections = read('dev/peanuts/ui/SettingsSections.java')
        self.assertIn('new Group("TV", r("TV and monitors", "tv"))', sections)   # Settings › Screens
        self.assertIn('put(m, "TV and monitors",', read('dev/peanuts/ui/SettingsHelp.java'))



if __name__ == '__main__':
    unittest.main()
