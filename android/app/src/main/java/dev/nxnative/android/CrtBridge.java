package dev.nxnative.android;

import android.content.Context;

/** PEANUTS: the CRT filter's choice for a second-screen page, as GameFilesBridge: CrtFilter is package-private */
public final class CrtBridge {
    private CrtBridge() {}

    /** The look (a DM_VK_CRT value) for a second-screen page: there is none any more, so 0 (the main screen's own look is CrtFilter.mode) */
    public static int bottomMode(Context c, String titleId) { return 0; }
}
