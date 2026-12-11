import os
import tempfile
import unittest

import dataset_streaming as st


class StreamingTest(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.p = os.path.join(self.d.name, "a.txt")
        with open(self.p, "w", encoding="utf-8") as f:
            f.write("\n".join(f"行{i}" for i in range(25)) + "\n")

    def tearDown(self):
        self.d.cleanup()

    def test_chunks(self):
        chunks = list(st.stream_chunks(self.p, chunk_size=10))
        self.assertEqual([len(c) for c in chunks], [10, 10, 5])
        self.assertEqual(chunks[0][0], "行0")

    def test_shuffle_same_items_and_seed(self):
        a = [x for c in st.stream_chunks(self.p, 7, buffer_size=8, seed=1) for x in c]
        b = [x for c in st.stream_chunks(self.p, 7, buffer_size=8, seed=1) for x in c]
        self.assertEqual(a, b)
        self.assertEqual(sorted(a), sorted(f"行{i}" for i in range(25)))
        self.assertNotEqual(a, [f"行{i}" for i in range(25)])

    def test_index_random_access(self):
        off = st.build_index(self.p)
        self.assertEqual(len(off), 25)
        self.assertEqual(st.read_at(self.p, off, 24), "行24")
        self.assertEqual(st.read_at(self.p, off, 0), "行0")
        with self.assertRaises(IndexError):
            st.read_at(self.p, off, 25)

    def test_errors(self):
        with self.assertRaises(ValueError):
            list(st.iter_lines(os.path.join(self.d.name, "none")))
        with self.assertRaises(ValueError):
            list(st.chunked([1], 0))
        with self.assertRaises(ValueError):
            list(st.shuffle_buffer([1], 0))


if __name__ == "__main__":
    unittest.main()
