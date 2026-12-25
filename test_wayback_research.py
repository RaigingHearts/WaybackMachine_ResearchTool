# -*- coding: utf-8 -*-
import json
import os
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import wayback_research as wr


class WaybackResearchTests(unittest.TestCase):
    def test_all_dataset_reference_sources_are_configured(self):
        self.assertEqual(len(wr.TARGETS), 8)
        self.assertEqual(len({target["url"] for target in wr.TARGETS}), 8)

    def test_snapshot_metadata_keeps_available_fields(self):
        snapshot = SimpleNamespace(
            timestamp="20180102030405",
            statuscode=200,
            mimetype="text/html",
            original="http://example.test/",
            archive_url="https://web.archive.org/example",
            digest="ABC123",
            length="1234",
        )
        result = wr.snapshot_metadata(snapshot)
        self.assertEqual(result["timestamp"], "20180102030405")
        self.assertEqual(result["statuscode"], 200)
        self.assertEqual(result["digest"], "ABC123")

    def test_extension_is_selected_from_mime_type(self):
        self.assertEqual(wr._extension(SimpleNamespace(mimetype="application/pdf")), ".pdf")
        self.assertEqual(wr._extension(SimpleNamespace(mimetype="text/html")), ".html")
        self.assertEqual(wr._extension(SimpleNamespace(mimetype="application/octet-stream")), ".bin")

    @patch.object(wr, "get_snapshots")
    @patch.object(wr, "download_snapshot")
    def test_run_writes_report_and_continues_after_lookup_error(self, download, lookup):
        lookup.side_effect = [
            [SimpleNamespace(
                timestamp="20000101000000",
                statuscode=200,
                mimetype="text/html",
                original="http://example.test/",
                archive_url="https://web.archive.org/example",
            )],
            RuntimeError("simulated CDX failure"),
            [],
            [],
            [],
            [],
            [],
            [],
        ]
        download.return_value = {
            "http_status": 200,
            "bytes_written": 12,
            "sha256": "abc",
        }

        with tempfile.TemporaryDirectory() as output:
            report = wr.run(output, limit=8, pause=0)
            report_path = os.path.join(output, "wayback_report.json")
            self.assertTrue(os.path.isfile(report_path))
            with open(report_path, encoding="utf-8") as stream:
                saved_report = json.load(stream)

        self.assertEqual(len(report["targets"]), 8)
        self.assertEqual(len(saved_report["targets"][0]["snapshots"]), 1)
        self.assertIsNotNone(saved_report["targets"][1]["lookup_error"])
        self.assertEqual(saved_report["targets"][7]["snapshots"], [])
        self.assertEqual(lookup.call_count, 8)
        self.assertEqual(download.call_count, 1)


if __name__ == "__main__":
    unittest.main()
