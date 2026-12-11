#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

import hashlib
import os
import re
import struct
import subprocess
import zipfile
import zlib
from pathlib import Path

from extract_utils.fixups_blob import blob_fixup, blob_fixups_user_type
from extract_utils.fixups_lib import lib_fixups, lib_fixups_user_type
from extract_utils.main import ExtractUtils, ExtractUtilsModule

DEVICE_DIR = Path(__file__).resolve().parent

def add_miui_stubs(ctx, file, file_path, *args, tmp_dir=None, **kwargs):
    """Compile stubs/ and append them to the APK as one more classesN.dex."""
    top = Path(os.environ.get('ANDROID_BUILD_TOP') or DEVICE_DIR.parents[2])
    java = top / 'prebuilts/jdk/jdk21/linux-x86/bin'
    android_jar = top / 'prebuilts/sdk/current/public/android.jar'
    classes = Path(tmp_dir) / 'classes'

    sources = sorted((DEVICE_DIR / 'stubs').rglob('*.java'))
    subprocess.run(
        [java / 'javac', '--release', '11', '-cp', android_jar, '-d', classes, *sources],
        check=True,
    )
    subprocess.run(
        [java / 'java', '-cp', top / 'prebuilts/r8/r8.jar', 'com.android.tools.r8.D8',
         '--min-api', '34', '--lib', android_jar, '--output', tmp_dir,
         *sorted(classes.rglob('*.class'))],
        check=True,
    )

    with zipfile.ZipFile(file_path, 'a') as apk:
        count = sum(bool(re.fullmatch(r'classes\d*\.dex', n)) for n in apk.namelist())
        info = zipfile.ZipInfo(f'classes{count + 1}.dex', (2009, 1, 1, 0, 0, 0))
        apk.writestr(info, (Path(tmp_dir) / 'classes.dex').read_bytes())

DEX_PATCHES = {
    'classes.dex': (
        rb'(\x13\x00\x0d\x00)\x6e\x20..\x04\x00',
        b'\\1\x00\x00\x00\x00\x00\x00',
    ),
    'classes2.dex': (
        rb'\x0a\x05\x38\x05\x2a\x00(?=\x62\x05)',
        b'\x0a\x05\x00\x00\x00\x00',
    ),
}

def patch_dex(ctx, file, file_path, *args, tmp_dir=None, **kwargs):
    """Drop the MiSys write test toast and always collect the HAL vendor keys."""
    patched = Path(tmp_dir) / 'patched.apk'
    with zipfile.ZipFile(file_path) as src, zipfile.ZipFile(patched, 'w') as dst:
        for info in src.infolist():
            data = src.read(info)
            if info.filename in DEX_PATCHES:
                regex, repl = DEX_PATCHES[info.filename]
                data, hits = re.subn(regex, repl, data, flags=re.DOTALL)
                assert hits == 1, f'{info.filename} patch matched {hits} times'
                dex = bytearray(data)
                dex[12:32] = hashlib.sha1(dex[32:]).digest()
                dex[8:12] = struct.pack('<I', zlib.adler32(dex[12:]))
                data = bytes(dex)
            dst.writestr(info, data)
    patched.replace(file_path)

def lib_fixup_system_ext_suffix(lib: str, partition: str, *args, **kwargs):
    return f'{lib}_{partition}' if partition == 'system_ext' else None

lib_fixups: lib_fixups_user_type = {
    **lib_fixups,
    (
        'vendor.mediatek.hardware.camera.isphal-V1-ndk',
        'vendor.mediatek.hardware.camera.isphal@1.0',
    ): lib_fixup_system_ext_suffix,
}

blob_fixups: blob_fixups_user_type = {
    'system_ext/priv-app/MiuiCamera/MiuiCamera.apk': blob_fixup()
        .call(patch_dex)
        .call(add_miui_stubs),
    'system_ext/lib64/libcamera_ispinterface_jni.xiaomi.so': blob_fixup()
        .binary_regex_replace(
            rb'\xe3\x03\x1f\x2a\x08\xad\x40\xf9',
            b'\xe3\x03\x1f\x2a\x08\x5d\x40\xf9',
        ),
    'system_ext/lib64/vendor.mediatek.hardware.camera.isphal-V1-ndk.so': blob_fixup()
        .replace_needed(
            'android.hardware.graphics.common-V6-ndk.so',
            'android.hardware.graphics.common-V7-ndk.so',
        ),
}  # fmt: skip

module = ExtractUtilsModule(
    'obsidian-miuicamera',
    'xiaomi',
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
    namespace_imports=['device/xiaomi/obsidian-miuicamera'],
    add_firmware_proprietary_file=False,
)

if __name__ == '__main__':
    ExtractUtils.device(module).run()
