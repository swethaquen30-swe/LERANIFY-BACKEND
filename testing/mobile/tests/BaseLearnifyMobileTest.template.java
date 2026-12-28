package com.example.learnify.qa;

import static org.junit.Assume.assumeTrue;

import android.app.Activity;
import android.os.Bundle;
import android.os.SystemClock;

import androidx.test.espresso.intent.Intents;
import androidx.test.platform.app.InstrumentationRegistry;
import androidx.test.runner.lifecycle.ActivityLifecycleMonitorRegistry;
import androidx.test.runner.lifecycle.Stage;

import org.junit.After;
import org.junit.Before;

import java.net.HttpURLConnection;
import java.net.URL;
import java.util.Collection;

/**
 * Reusable Espresso base class kept outside Learnify2/ so zero Android source files are modified.
 * Copy into androidTest/ only when approved for device/emulator execution.
 */
public abstract class BaseLearnifyMobileTest {

    protected static final long DEFAULT_TIMEOUT_MS = 15_000;
    protected static final long SERVER_TIMEOUT_MS = 40_000;

    @Before
    public void baseSetUp() {
        Intents.init();
    }

    @After
    public void baseTearDown() {
        Intents.release();
    }

    protected static String requiredArg(String key) {
        Bundle args = InstrumentationRegistry.getArguments();
        String value = args.getString(key);
        assumeTrue("Missing instrumentation argument: -e " + key + " <value>",
                value != null && !value.trim().isEmpty());
        return value.trim();
    }

    protected static void assumeStagingReachable(String baseUrl) {
        String trimmed = baseUrl == null ? "" : baseUrl.trim();
        assumeTrue("Staging baseUrl not configured", !trimmed.isEmpty());
        String pingUrl = (trimmed.endsWith("/") ? trimmed : trimmed + "/") + "ping.php";
        boolean ok;
        try {
            HttpURLConnection conn = (HttpURLConnection) new URL(pingUrl).openConnection();
            conn.setConnectTimeout(6000);
            conn.setReadTimeout(6000);
            ok = conn.getResponseCode() == 200;
            conn.disconnect();
        } catch (Exception e) {
            ok = false;
        }
        assumeTrue("Staging API unreachable at " + pingUrl, ok);
    }

    protected static String waitForResumedActivity(Class<? extends Activity> target, long timeoutMs) {
        long deadline = System.currentTimeMillis() + timeoutMs;
        String current = currentResumedActivityName();
        while (!target.getName().equals(current) && System.currentTimeMillis() < deadline) {
            SystemClock.sleep(150);
            current = currentResumedActivityName();
        }
        return current;
    }

    private static String currentResumedActivityName() {
        final String[] holder = {"none"};
        InstrumentationRegistry.getInstrumentation().runOnMainSync(() -> {
            Collection<Activity> resumed =
                    ActivityLifecycleMonitorRegistry.getInstance().getActivitiesInStage(Stage.RESUMED);
            if (!resumed.isEmpty()) {
                holder[0] = resumed.iterator().next().getClass().getName();
            }
        });
        return holder[0];
    }
}
