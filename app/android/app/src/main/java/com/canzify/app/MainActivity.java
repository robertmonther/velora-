package com.canzify.app;

import android.content.pm.ActivityInfo;
import android.graphics.Color;
import android.os.Bundle;
import androidx.activity.EdgeToEdge;
import androidx.activity.SystemBarStyle;
import com.getcapacitor.BridgeActivity;
import com.getcapacitor.JSObject;
import com.getcapacitor.Logger;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginHandle;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        // Capacitor first: it leaves the launch theme for the app's own theme and puts the web page on screen.
        super.onCreate(savedInstanceState);
        // Only then: the page draws behind the status and navigation bars and keeps its own safe margins
        // (styles.css, html.native). Light icons on both bars, because the app is always dark.
        // Never before super.onCreate: touching the window that early builds it with the LAUNCH theme, which on
        // Android 12 and newer has a title bar. That was the stray bar with the stretched launch picture that
        // Robert found on his phone on 15 Nov 2026.
        EdgeToEdge.enable(this, SystemBarStyle.dark(Color.TRANSPARENT), SystemBarStyle.dark(Color.TRANSPARENT));
        // Phones stay upright. Tablets (600 dp and wider) turn with the hand: the page has its own tablet layout,
        // and Android 16 no longer lets an app lock large screens anyway. Set here, not in the manifest, so
        // tablets on older Android versions behave the same.
        if (getResources().getConfiguration().smallestScreenWidthDp < 600) {
            setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_PORTRAIT);
        }
    }

    @Override
    public void onDestroy() {
        // The window goes away for good (the app was swiped away from the recent apps), and the page that plays the
        // music goes with it. The playback service and its notification must go too: on some Android 14 emulators they
        // stayed and showed a song that no longer played (25 Dec 2026). This works as long as the page starts the
        // service once only: droidState() in app.js sees to that.
        stopPlaybackService();
        super.onDestroy();
    }

    /** What the page does when nothing plays any more: the MediaSession plugin then lets go of its service. */
    private void stopPlaybackService() {
        PluginHandle session = bridge == null ? null : bridge.getPlugin("MediaSession");
        if (session == null) return;
        JSObject none = new JSObject().put("playbackState", "none");
        try {
            session.invoke("setPlaybackState", new PluginCall(null, "MediaSession", PluginCall.CALLBACK_ID_DANGLING, "setPlaybackState", none) {
                @Override
                public void resolve() {
                    // Nobody waits for the answer: the page is gone.
                }
            });
        } catch (Exception e) {
            Logger.error("The playback service could not be stopped", e);
        }
    }
}
