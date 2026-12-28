# LineageOS 24 on the mainline kernel for the Lumia 950 (talkman)

Device tree of `lineage_talkman_mainline`: Android 17 on Linux 7.3. It is a branch of
the [one of the Lumia 950 XL](https://github.com/giannoccarol/android_device_msft_cityman_mainline),
with the smaller chip (MSM8992) and what the board has of its own. The build with the
3.10 kernel is
[android_device_msft_talkman](https://github.com/giannoccarol/android_device_msft_talkman).

**It runs on a Lumia 950 (RM-1104) since 26 December 2026**, installed from the Updater app over the
3.10 build, with the data kept, and it starts in 34 seconds. Screen, touch, Wi-Fi, Bluetooth, both cameras with
their two-stage button, torch, hardware video, sensors, vibration and sleep work, with SELinux enforcing. The
animations are as smooth as those of the 950 XL, and 4K videos play on time. With a SIM (Iliad) there are 4G, mobile data,
calls and messages. Without one the phone finds a cell for emergency calls. The GPS gets a fix outdoors. Settings
tells how much charge the battery still holds, once the phone has seen a charge from half or less up to the top. The
builds are in the
[releases](https://github.com/giannoccarol/android_device_msft_talkman_mainline/releases).

On that phone NFC sees a card and loses it. Wireless charging stops after a few seconds on one pad and stays on with
another one.

Not tried yet: the loudspeaker in a call, headsets, a real monitor or dock, the Google apps, the RM-1118 with its two
SIM slots.

What differs from the 950 XL:

- six CPU cores, two of them Cortex-A57, with their own clocks and voltages;
- the Adreno 418, with 512 KiB of memory of its own;
- the Wi-Fi module on the other PCIe port;
- the ADSP firmware, the video firmware and the calibration of the Wi-Fi module;
- the modem firmware, read from the `modem` partition;
- battery, temperature limits, power profile and performance hints.

The image processor of the cameras is an older one (VFE 4.4), with code of its own in the kernel
driver and in libcamera. It takes video and still pictures from both cameras, and exposure, white balance
and focus settle by themselves, tuned by the calibration of the two modules and still to be judged by daylight
([camera](camera/README.md)).

[Aurora Store](prebuilts/AuroraStore/README.md) comes with the build: it installs the apps of
Google Play without a Google account and without the Google apps. The browser is
[Firefox](browser/README.md), in a partition of its own.

## When it restarts by itself

Android keeps the kernel log of the starts before this one, and gives it without root:

    adb shell dumpsys dropbox --print SYSTEM_LAST_KMSG > kmsg.txt
    adb shell "logcat -b kernel -d | grep power-on"

The second line says why the phone was switched on and off the last time. Up to the build of 2026-12-27 the log has
only warnings and errors, afterwards all the messages. It contains the serial number of the phone: send it in private.

## How it is built

- Kernel: [giannoccarol/linux](https://github.com/giannoccarol/linux), branch
  `lineage-24-talkman`, built apart and copied to `prebuilt/Image.gz-dtb` with its
  device tree appended.
- `prebuilt/firmware`: `ath10k/QCA6174/hw3.0/firmware-6.bin` and
  `qca/{nvm,rampatch}_00440302.bin` from
  [linux-firmware](https://git.kernel.org/pub/scm/linux/kernel/git/firmware/linux-firmware.git).
  Neither is kept in this repository.
- `vendor/msft/talkman` for the calibration of the Wi-Fi module, the ADSP and video
  firmware and the audio calibration databases.
- `system` and `vendor` are logical partitions in a `super` written over the
  `system` partition. The partition table does not change.
- `profiles`: the code each app uses when it starts, recorded on the Lumia 950 XL with
  `profiles/collect.sh` and compiled with the build.
- `installer`: the zip for the recovery.
- `browser`: the browser, downloaded from Mozilla with `browser/fetch.sh` and put in
  the zip apart from the system.
- `drm`: protobuf as it was in Android 8.1, which the Widevine library of the
  3.10 build needs, and the script that builds it.
- Keys: a build tree with its own in `vendor/lineage-priv/keys`, made as in the
  [guide of LineageOS](https://wiki.lineageos.org/signing_builds), signs the system
  with them, and the published builds do since the second one of 2026-12-26. Without
  them the public test keys of Android are used. An update from one to the other
  keeps the data. The zip itself is always signed with the test key, the only one
  that the Updater app of the earlier builds takes.

## Credits

This tree is mostly the work of others:

- **davigamer987** (`dvg987`), [msm8994-mainline](https://github.com/msm8994-mainline):
  the OnePlus 2 device tree this one is a fork of, the kernel base, and the
  changes to Mesa for the Adreno 4xx (`gles-a4xx`, with the Vulkan driver
  `fd4vk`), qcom-common, minigbm, v4l2_codec2, tinyhal and the LineageOS
  interfaces used by the build. The
  audio of this tree is also theirs: the sound drivers of the WCD9330 and the
  MSM8994, `acdbtool` and the layout of the audio routes. So is the vibration:
  the PMI8994 haptics driver and the HAL in `vibrator`. The QMI radio HAL
  (`radio`), the GNSS HAL (`gnss`), the call audio (`audio/call_audio`), the list
  of video codecs, the double tap setup and most of the SELinux rules are theirs
  as well. So are the cameras: the CAMSS drivers with the hardware image
  processor and the CPP, the libcamera pipeline and algorithms, and the tuning
  ours starts from (see [camera](camera/README.md)), and the CPU shares of the
  apps in the background.
- **phhusson** (Pierre-Hugues Husson) and **krazey** for the IMS stack
  ([PhhIms](https://github.com/krazey/ims)) that brings VoLTE.
- The **libcamera** project (Laurent Pinchart, Jacopo Mondi, Kieran Bingham and
  contributors) and its Android camera HAL.
- **AuroraOSS** (Rahul Patel, `whyorean`, and contributors) for Aurora Store, GPL-3.0-or-later,
  which comes with the build ([prebuilts/AuroraStore](prebuilts/AuroraStore/README.md)).
- **Mozilla** and the contributors of [Firefox](https://github.com/mozilla-firefox/firefox),
  MPL-2.0, which comes with the build as they publish it ([browser](browser/README.md)).
- **hraj9258** for the IMX230 register tables and the lens protocol of the
  3.10 work, which the mainline sensor and lens drivers start from.
- **Yumi Yukimura** (me-cafebabe) for the Android builds of `glib`, `libqmi` and
  `libqrtr-glib`; the **libqmi** authors (Aleksander Morgado and contributors);
  **Bjorn Andersson** and Linaro for `rmtfs` and QRTR; **AOSP** for libminradio.
- **LineageOS Mainline**: Yumi Yukimura (0xCAFEBABE), Aaron Kling, Sebastiano
  Barezzi, Azkali Manad, Oliver Scott and the other authors of
  [common](https://github.com/LineageOS/android_device_mainline_common),
  [qcom-common](https://github.com/LineageOS/android_device_mainline_qcom-common),
  the mainline HALs and the kernel configs.
- The Wi-Fi HAL in `wifi/hal` is the one of the Android emulator (**AOSP**), with
  the country passed on to the kernel.
- **Konrad Dybcio** and **Gustave Monce** for the first device trees of the two
  Lumias in the mainline kernel; **sonic011gamer** for the panel of the Lumia 950,
  its display controller settings and its battery; **EpicLPer** for the first picture
  on that screen with a 7.x kernel and for the Wi-Fi supply, and for finding, on a
  Lumia 950 XL, that the ROM did not declare the OpenGL ES Extension Pack, which some
  games ask for, and which settings keep the GPU going; with djokcho, j0sh1x and
  [Android4Lumia950](https://github.com/Android4Lumia950) for the Lumia kernel
  bring-up, 3.10 and mainline, and the firmware package.
- **NXP** for the NFC service of the PN547 and the interface of its kernel driver;
  **Google** for the Pixel thermal HAL and for protobuf, in `drm` as it is in
  [AOSP](https://android.googlesource.com/platform/external/protobuf) at
  `android-8.1.0_r1` ([licence](drm/LICENSE.protobuf)).
- **Mesa** and freedreno (Rob Clark, Ilia Mirkin and contributors),
  **drm_hwcomposer** (Roman Stratiienko, Robert Foss and contributors),
  **minigbm** (ChromiumOS), **tinyhal** (Richard Fitzgerald, Cirrus Logic),
  **v4l2_codec2** (Google), **timekeep** (Sony Mobile, kept by LineageOS).
- **Qualcomm** and **linux-firmware** for the Wi-Fi, Bluetooth and GPU firmware.
- **LineageOS** and the **Android Open Source Project**.

The full list for the kernel is in its
[README](https://github.com/giannoccarol/linux/blob/lineage-24-talkman/.github/README.md).
