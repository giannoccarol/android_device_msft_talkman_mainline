# Recovery

`twrp-talkman.img` is the TWRP of the 3.10 build (`twrp-talkman-a17.img`, TWRP 3.7.0_9-0), changed so
that it can read both builds of this phone. TWRP itself and the command line of the kernel are the same.

The mainline build has its system and vendor inside a super partition, in the place of the system
partition. The old image tries to mount that as a file system: it shows `Failed to mount '/system'`,
and it warns that no OS is installed.

| File | In the ramdisk | What |
|---|---|---|
| `map-super.sh` | `/sbin/map-super.sh` | makes `/dev/block/mapper/system` and `vendor`: links to the partitions of the 3.10 build, or loop devices on the super partition of the mainline build. Also `/dev/block/by-name`, the path that Android uses today for the partitions: an update from the Updater app names them so |
| `map-super.rc` | end of `/init.recovery.bullhead.rc` | runs it before TWRP starts |
| `twrp.fstab` | `/etc/twrp.fstab` | mounts those two; System and Vendor cannot be wiped by hand, the installation zips write them whole |

The kernel is the one of the 3.10 build with one fix, branch `twrp-talkman` of
[android_kernel_mmo_msm8994](https://github.com/giannoccarol/android_kernel_mmo_msm8994): a backport in
the 3.10 tree had left loop devices on top of a partition unreadable. Loop devices on plain files were
not affected.

The installation zip of the mainline build puts this image in the recovery partition when it finds
the TWRP of the official installer or `twrp-talkman-a17.img` there, and leaves any other recovery
alone. It also runs `map-super.sh` itself at the end, so that the zip of the Google apps can follow
without a restart of the recovery. In the old image, which cannot read the loop devices, the two come
from the device mapper instead: `installer/dm-linear` makes them, a small program without libraries
that the zip brings along.

The kernel of the build has fs-verity off: Android turns that feature on for the user's data when the
kernel offers it, and the 3.10 kernel of the recovery cannot mount the data after that.

SHA-256 of `twrp-talkman.img`:
`1f7a9877ab0dfc62517da1941c117908f358712a8fa6856dbb16df046f66f475`

Started from memory on a Lumia 950 with the 3.10 build (26 December 2026): it mounts the data and
the cache, and finds system and vendor. With the mainline build on the phone it has not been tried yet.

## Credits

TWRP (TeamWin); sonic011gamer for the TWRP of this phone in the Android4Lumia950 installer (djokcho,
EpicLPer, j0sh1x and the community).
