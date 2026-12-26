import hashlib
import unittest

from fetch_sources import git_blob_sha, source_parts


class SourcePinningTest(unittest.TestCase):
    def test_source_path_preserves_branch_and_nested_path(self):
        self.assertEqual(
            source_parts("https://raw.githubusercontent.com/owner/repo/main/subscriptions/v2ray/super-sub.txt"),
            ("owner", "repo", "main", "subscriptions/v2ray/super-sub.txt"),
        )

    def test_non_github_source_is_rejected(self):
        with self.assertRaises(ValueError):
            source_parts("https://example.invalid/private/subscription")

    def test_git_blob_hash_matches_git_format(self):
        body = b"test\n"
        self.assertEqual(git_blob_sha(body), hashlib.sha1(b"blob 5\0test\n").hexdigest())


if __name__ == "__main__":
    unittest.main()
