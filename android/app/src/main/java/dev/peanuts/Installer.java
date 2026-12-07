package dev.peanuts;

import org.json.JSONObject;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;

/**
 * What is installed of a dual-screen companion package: the version installed.json records for the package in a folder, or null when there is none.
 * Only the read side is left: the companion's install, switch, remove and self-heal code went with the companion feature. The folders on disk stay
 * readable, so the catalog page and the control interface can still say which version is installed.
 */
public final class Installer {
    private Installer() {}

    public static File installedDir(File root, String packageName) { return new File(root, packageName); }

    /** The installed version of a package in root, or null */
    public static String installedVersion(File root, String packageName) { return versionOf(installedDir(root, packageName)); }

    private static String versionOf(File dir) {
        File f = new File(dir, "installed.json");
        if (!f.isFile()) return new File(dir, "package.json").isFile() ? "?" : null;
        try { return new JSONObject(new String(Files.readAllBytes(f.toPath()), StandardCharsets.UTF_8)).optString("version", "?"); } catch (Exception e) { return "?"; }
    }
}
