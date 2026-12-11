/*
 * SPDX-FileCopyrightText: The LineageOS Project
 * SPDX-License-Identifier: Apache-2.0
 */

package miui.securityspace;

import android.content.Context;
import android.content.pm.PackageManager;

public class CrossUserUtils {
    public static boolean checkUidPermission(Context context, String permission) {
        return context.checkSelfPermission(permission) == PackageManager.PERMISSION_GRANTED;
    }
}
