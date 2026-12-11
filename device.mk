#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

$(call inherit-product, vendor/xiaomi/obsidian-miuicamera/obsidian-miuicamera-vendor.mk)

PRODUCT_SOONG_NAMESPACES += \
    device/xiaomi/obsidian-miuicamera

PRODUCT_COPY_FILES += \
    device/xiaomi/obsidian-miuicamera/configs/privapp-permissions-miuicamera.xml:$(TARGET_COPY_OUT_SYSTEM_EXT)/etc/permissions/privapp-permissions-miuicamera.xml
