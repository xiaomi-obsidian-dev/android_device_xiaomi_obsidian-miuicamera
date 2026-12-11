/*
 * SPDX-FileCopyrightText: The LineageOS Project
 * SPDX-License-Identifier: Apache-2.0
 */

package miui.util;

import android.content.Context;
import android.os.VibrationAttributes;

public class HapticFeedbackUtil {
    public HapticFeedbackUtil(Context context, boolean fromService) {}

    public static boolean isSupportLinearMotorVibrate() { return false; }
    public static boolean isSupportLinearMotorVibrate(int effect) { return false; }
    public boolean performExtHapticFeedback(int effect) { return false; }
    public boolean performHapticFeedback(int effect, double strength, String reason) { return false; }
    public boolean performHapticFeedback(int effect, boolean always) { return false; }
    public boolean performHapticFeedback(int effect, boolean always, int delay) { return false; }
    public boolean performHapticFeedback(VibrationAttributes attrs, int effect, double strength,
            String reason) { return false; }
    public boolean performHapticFeedback(VibrationAttributes attrs, int effect, boolean always) {
        return false;
    }
    public boolean performHapticFeedback(VibrationAttributes attrs, int effect, boolean always,
            int delay) { return false; }
}
