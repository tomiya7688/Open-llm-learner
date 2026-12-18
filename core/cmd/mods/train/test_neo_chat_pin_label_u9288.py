import unittest

from neo_chat_pin_label_u9288 import neo_chat_pin_label_u9288


class NeoChatPinLabelU9288Test(unittest.TestCase):
    # True は「ピン留め」、False は「通常」になること
    def test_labels(self):
        self.assertEqual(neo_chat_pin_label_u9288(True), "ピン留め")
        self.assertEqual(neo_chat_pin_label_u9288(False), "通常")

    # bool 以外（int の 1 や 0 を含む）は TypeError になること
    def test_type_error(self):
        for bad in (1, 0, "True", None):
            with self.assertRaises(TypeError):
                neo_chat_pin_label_u9288(bad)


if __name__ == "__main__":
    unittest.main()
