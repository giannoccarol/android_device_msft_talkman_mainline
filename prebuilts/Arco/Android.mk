# Arco 0.5.2, the camera app for this phone (github.com/giannoccarol/cityman-camera,
# release v0.5.2, sha256 2a9b94bcc549aaeeade5a9c0d753642ee1c92996ba80dbc89e4f4037721fd050).
# Kept with its own signature, so later releases install over it as updates: the
# build must not touch the APK, which has signature v2 and targets SDK 30 or later.
LOCAL_PATH := $(call my-dir)

include $(CLEAR_VARS)
LOCAL_MODULE := Arco
LOCAL_MODULE_CLASS := APPS
LOCAL_MODULE_TAGS := optional
LOCAL_SRC_FILES := Arco.apk
LOCAL_REPLACE_PREBUILT_APK_INSTALLED := $(LOCAL_PATH)/Arco.apk
LOCAL_CERTIFICATE := PRESIGNED
LOCAL_DEX_PREOPT := false
LOCAL_OPTIONAL_USES_LIBRARIES := androidx.window.extensions androidx.window.sidecar
include $(BUILD_PREBUILT)
