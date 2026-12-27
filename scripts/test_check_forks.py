import unittest
from unittest.mock import patch
import check_forks as cf


class ForkTests(unittest.TestCase):
    def test_equal(self):
        refs = {"main": "1", "thomas-kimi-santé": "2"}
        self.assertEqual(list(cf.compare("Le-vaisseau", refs, refs)), [])

    def test_both_directions(self):
        a = {"main": "1", "a": "2"}
        b = {"main": "3", "b": "4"}
        expected = [("a", "2", "-"), ("b", "-", "4"), ("main", "1", "3")]
        for name in cf.FULL:
            self.assertEqual(list(cf.compare(name, a, b)), expected)

    def test_focus(self):
        refs = {"main": "1"}
        for repo, branch in cf.EXTRA.items():
            self.assertEqual(list(cf.compare(repo, refs, refs)), [(branch, "-", "-")])
        self.assertFalse(list(cf.compare("nimML", refs, dict(refs, wip="2"))))
        self.assertTrue(list(cf.compare("nimML", refs, dict(refs, wip="2"), True)))

    @patch("check_forks.subprocess.run")
    def test_read_only(self, run):
        run.return_value.stdout = "abcd\trefs/heads/work/a\n"
        self.assertEqual(cf.heads("nimWorld", "nimML"), {"work/a": "abcd"})
        self.assertEqual(run.call_args.args[0][:3], ["git", "ls-remote", "--heads"])
        run.return_value.stdout = ""
        with self.assertRaises(ValueError):
            cf.heads("nimWorld", "nimML")

    @patch("sys.argv", ["check_forks.py", "--repo", "nimML"])
    @patch("check_forks.heads")
    def test_status(self, heads):
        heads.return_value = {"main": "a"}
        self.assertEqual(cf.main(), 0)
        heads.side_effect = [{"main": "a"}, {"main": "b"}]
        self.assertEqual(cf.main(), 1)
        heads.side_effect = OSError()
        self.assertEqual(cf.main(), 2)


if __name__ == "__main__":
    unittest.main()
