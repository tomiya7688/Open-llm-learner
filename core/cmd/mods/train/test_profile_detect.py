# 類型 J・K・O の検知（profile_detect.py・U465）の試験。読み取りは関数の注入で偽の値を渡し、実機の値に依らない。
# {"責務":{"module":"detect_other_sessions・detect_on_battery・detect_removable の判定と、読めない時の False を確かめる"},
#  "処理":["utmp の偽の記録で J を確かめる","電源の偽の一覧で K を確かめる","マウント表と sysfs の偽の値で O を確かめる"],
#  "引数":[],"戻り値":[],"副作用":"なし（読み取りは注入した偽の値だけ）"}
import sys
import unittest

import profile_detect as pd

UTMP_REC = 384


def utmp_record(user, ut_type=7):
    # {"責務":{"utmp_record":"偽の utmp の 1 件（種類・利用者名）を作る"},"引数":{"user":"利用者名","ut_type":"ut_type（7 はログイン）"},"戻り値":{"record":"384 バイトの列"}}
    rec = bytearray(UTMP_REC)
    rec[0:2] = ut_type.to_bytes(2, sys.byteorder, signed=True)
    name = user.encode("utf-8")[:32]
    rec[44:44 + len(name)] = name
    return bytes(rec)


class ProfileDetectTest(unittest.TestCase):
    # {"責務":{"test_other_sessions":"自分以外の利用者のログインを J として見つけ、自分だけ・読めない・名前が取れない時は False"}}
    def test_other_sessions(self):
        data = utmp_record("alice") + utmp_record("me")
        self.assertTrue(pd.detect_other_sessions(read=lambda p: data, current_user="me"))
        self.assertFalse(pd.detect_other_sessions(read=lambda p: utmp_record("me"), current_user="me"))
        # 起動の記録（種類 2）は利用者のセッションではない
        self.assertFalse(pd.detect_other_sessions(read=lambda p: utmp_record("bob", ut_type=2), current_user="me"))
        self.assertFalse(pd.detect_other_sessions(read=lambda p: None, current_user="me"))
        self.assertFalse(pd.detect_other_sessions(read=lambda p: b"", current_user="me"))
        self.assertFalse(pd.detect_other_sessions(read=lambda p: utmp_record("bob")[:100], current_user="me"))
        self.assertFalse(pd.detect_other_sessions(read=lambda p: data, current_user=""))  # 自分の名前が取れない

    # {"責務":{"test_on_battery":"電池で動く時だけ K とし、電源につながる・電池が無い・読めない時は重ねない"}}
    def test_on_battery(self):
        files = {"/p/BAT0/type": "Battery", "/p/AC/type": "Mains", "/p/AC/online": "1"}

        def read(path):
            return files.get(path)

        def listing(root):
            return ["BAT0", "AC"] if root == "/p" else None

        self.assertFalse(pd.detect_on_battery(read=read, listdir=listing, root="/p"))  # 電源につながる
        files["/p/AC/online"] = "0"
        self.assertTrue(pd.detect_on_battery(read=read, listdir=listing, root="/p"))  # 電池で動く
        files["/p/AC/online"] = None
        self.assertTrue(pd.detect_on_battery(read=read, listdir=listing, root="/p"))  # 電池は分かり、電源だけ読めない
        del files["/p/BAT0/type"]
        self.assertFalse(pd.detect_on_battery(read=read, listdir=listing, root="/p"))  # 電池が無い
        files["/p/BAT0/type"] = "Battery"
        self.assertFalse(pd.detect_on_battery(read=read, listdir=lambda r: None, root="/p"))  # 一覧が読めない

    # {"責務":{"test_removable":"取り外せるデバイス（removable が 1・USB の実体）の上のパスを O とし、最も深いマウントで判定する"}}
    def test_removable(self):
        mounts = ("/dev/sda1 / ext4 rw 0 0\n"
                  "/dev/sdb1 /media/usb\\040disk vfat rw 0 0\n"
                  "/dev/sdc1 /mnt/ext ext4 rw 0 0\n"
                  "/dev/nvme0n1p2 /mnt/nv ext4 rw 0 0\n"
                  "overlay /tmp overlay rw 0 0\n")
        links = {"/sys/block/sdb": "/sys/devices/pci/usb1/1-1/host/block/sdb"}
        files = {"/sys/block/sdc/removable": "1", "/sys/block/nvme0n1/removable": "1"}

        def real(p):
            return links.get(p, p)

        def read(p):
            return files.get(p)

        self.assertTrue(pd.detect_removable("/media/usb disk/x", mounts=mounts, read=read, realpath=real))  # USB の実体
        self.assertTrue(pd.detect_removable("/mnt/ext/a", mounts=mounts, read=read, realpath=real))  # removable が 1
        self.assertTrue(pd.detect_removable("/mnt/nv/b", mounts=mounts, read=read, realpath=real))  # NVMe の区切り
        self.assertFalse(pd.detect_removable("/home/u/x", mounts=mounts, read=read, realpath=real))  # 内蔵
        self.assertFalse(pd.detect_removable("/tmp/x", mounts=mounts, read=read, realpath=real))  # 重ね（overlay）
        self.assertFalse(pd.detect_removable("/mnt/extra/x", mounts=mounts, read=read, realpath=real))  # 名前の前方一致は別の場所

    # {"責務":{"test_removable_unknown_is_false":"マウント表・sysfs・実体のどれも取れない時は False"}}
    def test_removable_unknown_is_false(self):
        self.assertFalse(pd.detect_removable("/x", mounts="", read=lambda p: "1", realpath=lambda p: p))
        self.assertFalse(pd.detect_removable("", mounts="/dev/sdc1 / ext4 rw", read=lambda p: "1",
                                             realpath=lambda p: p))
        self.assertFalse(pd.detect_removable("/x", mounts="/dev/sdc1 / ext4 rw", read=lambda p: None,
                                             realpath=lambda p: p))  # 元の値が読めない
        self.assertFalse(pd.detect_removable("/x", mounts="/dev/sdc1 / ext4 rw", read=lambda p: "0",
                                             realpath=lambda p: p))  # 内蔵の値

    # {"責務":{"test_disk_name":"パーティションの名前からディスクの名前を求める"}}
    def test_disk_name(self):
        self.assertEqual(pd._disk_name("sdb1"), "sdb")
        self.assertEqual(pd._disk_name("nvme0n1p2"), "nvme0n1")
        self.assertEqual(pd._disk_name("mmcblk0p1"), "mmcblk0")
        self.assertEqual(pd._disk_name("sda"), "sda")


if __name__ == "__main__":
    unittest.main()
