#!/bin/bash
#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#
# Makes the ISP state of the two cameras from the one of the OnePlus 2's rear
# camera, and the lens shading tables from the calibration of the modules:
# generate.sh DIR DCC, with DIR the camera folder of davigamer987's
# msm8994-mainline/android_device_oneplus_oneplus2_mainline and DCC the
# camera-dcc folder of android_vendor_msft_cityman.
set -e
cd "$(dirname "$0")"
BASE="$1/ov13860-4224x3120.bin"
BLACK=1024,1024,1024,1024
gen() { python3 -I gen-isp-records.py "$BASE" "$@"; }

# Rear, IMX230. The 16:9 mode reads the middle 3008 of 3744 lines.
WB=1.97,1.76
gen ipa/imx230-5344x3744.bin 5344x3744 RGGB $BLACK $WB imx230.mesh
gen ipa/imx230-5344x3008.bin 5344x3008 RGGB $BLACK $WB imx230.mesh 0,0.0983,1,0.8034
gen ipa/imx230-2672x1872.bin 2672x1872 RGGB $BLACK $WB imx230.mesh

# Front, VS6955. Eight pixels of every line are not picture.
WB=1.70,1.60
gen ipa/vs6955-2600x1944.bin 2600x1944 GRBG $BLACK $WB vs6955.mesh
gen ipa/vs6955-1304x972.bin 1304x972 GRBG $BLACK $WB vs6955.mesh

# Lens shading: colour temperature = illuminant of the calibration file, and for
# the rear camera the light of the factory's measurement. 18 and 19 are lamps
# with a narrow spectrum, 0, 3 and 6 daylight from warm to cold.
lsc() { python3 -I gen-calibration.py lsc "$@"; }
lsc ipa/imx230.lsc "$2/0AEACA05.dcc" imx230.falloff 0.75 \
	2300=18 3000=18 4100=19 5000=0:1 6500=3:1 7500=6:1
lsc ipa/vs6955.lsc "$2/0A214000.dcc" vs6955.mesh 0.85 \
	2300=18 3000=18 4100=19 5000=0 6500=3 7500=6

# The VFE 4.4 of the MSM8992 (Lumia 950): the same cameras, with the state and
# the noise reduction that the 3.10 build of that phone wrote.
gen44() { python3 -I gen-vfe44.py "$@"; }
BLACK=256,256,256,256
WB=1.97,1.76
gen44 state vfe44/imx230.state ipa-vfe44/imx230-5344x3744.bin 5344x3744 RGGB $BLACK $WB imx230.mesh
gen44 state vfe44/imx230.state ipa-vfe44/imx230-5344x3008.bin 5344x3008 RGGB $BLACK $WB imx230.mesh 0,0.0983,1,0.8034
gen44 state vfe44/imx230.state ipa-vfe44/imx230-2672x1872.bin 2672x1872 RGGB $BLACK $WB imx230.mesh
gen44 noise vfe44/imx230.noise ipa-vfe44/imx230-dn 0 1 2 3 4 5
WB=1.70,1.60
gen44 state vfe44/vs6955.state ipa-vfe44/vs6955-2600x1944.bin 2600x1944 GRBG $BLACK $WB vs6955.mesh
gen44 state vfe44/vs6955.state ipa-vfe44/vs6955-1304x972.bin 1304x972 GRBG $BLACK $WB vs6955.mesh
gen44 noise vfe44/vs6955.noise ipa-vfe44/vs6955-dn 0 1 1 2 2 3

# The rest of the tuning is the one of the same modules on the 950 XL
for cam in imx230 vs6955; do
	cp ipa/$cam.lsc ipa-vfe44/
	cp ipa/ov13860-cpp-wnr.bin ipa-vfe44/$cam-cpp-wnr.bin
	sed -e "s/ov13860-dn/$cam-dn/" -e "s/Lumia 950 XL/Lumia 950/" -e "s/VFE 4\\.6/VFE 4.4/" \
	    -e "s/rear camera of the OnePlus 2, to start from/3.10 build/" ipa/$cam.yaml > ipa-vfe44/$cam.yaml
done
