# J・K・O の検知結果を profile_defaults の既定へ重ねる接続（U504）の試験。検知は偽の値で行う。
# {"責務":{"module":"検知が真の時だけ既定が変わり、None・偽・例外では既定のままであることを確かめる"},
#  "処理":["偽の検知で重ね方を確かめる","detect_conditions の例外・型の違いを None にすることを確かめる"],"引数":[],"戻り値":[],"副作用":"なし"}
import unittest

import user_profile as up

HW = {"ram_bytes": 32 * up.GB, "cores": 8, "vram_bytes": 24 * up.GB}
REQ = {"intent": "none"}


class OverlayJKO(unittest.TestCase):
    # {"責務":{"base":"検知なしの結果を返す"},"戻り値":{"result":"profile_defaults の結果"}}
    def base(self):
        return up.profile_defaults(REQ, hw=HW, storage_free_bytes=0)

    def test_no_detection_keeps_defaults(self):
        base = self.base()
        for det in (None, {}, {"J": None, "K": None, "O": None}, {"J": False, "K": False, "O": False}):
            r = up.profile_defaults(REQ, hw=HW, storage_free_bytes=0, detected=det)
            self.assertEqual(r["defaults"], base["defaults"])
            self.assertEqual(r["type"], base["type"])

    def test_true_detection_changes_defaults(self):
        base = self.base()
        r = up.profile_defaults(REQ, hw=HW, storage_free_bytes=0, detected={"J": True, "K": None, "O": False})
        self.assertEqual(r["type"], base["type"] + "J")
        self.assertLess(r["defaults"]["threads"], base["defaults"]["threads"])
        self.assertEqual(r["defaults"]["nice"], 10)
        self.assertTrue(any("J" in w for w in r["warnings"]))

    def test_all_three_combine_strictly(self):
        r = up.profile_defaults(REQ, hw=HW, storage_free_bytes=0, detected={"J": True, "K": True, "O": True})
        self.assertTrue(r["type"].endswith("JKO"))
        self.assertEqual(r["defaults"]["threads"], max(1, int(8 * 0.25)))

    def test_detect_flag_off_does_not_call_detection(self):
        calls = []
        orig = up.detect_conditions
        up.detect_conditions = lambda *a, **k: calls.append(1) or {"J": True}
        try:
            up.profile_defaults(REQ, hw=HW, storage_free_bytes=0)
            self.assertEqual(calls, [])
            r = up.profile_defaults(dict(REQ, detect_profile=True), hw=HW, storage_free_bytes=0)
            self.assertEqual(calls, [1])
            self.assertTrue(r["type"].endswith("J"))
        finally:
            up.detect_conditions = orig

    def test_detect_flag_must_be_bool(self):
        with self.assertRaises(up.ProfileError):
            up.profile_defaults(dict(REQ, detect_profile="yes"), hw=HW, storage_free_bytes=0)

    def test_inference_only_ignores_detection(self):
        r = up.profile_defaults(dict(REQ, profile_types=["L"]), hw=HW, storage_free_bytes=0, detected={"J": True})
        self.assertEqual(r["type"], "L")

    def test_detect_conditions_exceptions_become_none(self):
        def boom():
            raise OSError("x")
        out = up.detect_conditions("", fns={"J": boom, "K": lambda: "yes", "O": lambda: True})
        self.assertEqual(out, {"J": None, "K": None, "O": True})

    def test_detect_conditions_real_returns_bool_or_none(self):
        out = up.detect_conditions("/")
        self.assertEqual(set(out), {"J", "K", "O"})
        self.assertTrue(all(v is None or isinstance(v, bool) for v in out.values()))


if __name__ == "__main__":
    unittest.main()
