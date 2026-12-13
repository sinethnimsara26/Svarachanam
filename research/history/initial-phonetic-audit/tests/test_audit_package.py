#!/usr/bin/env python3
"""Stage 5c: Automated verification and reproducibility test suite (§12)."""

import csv
import hashlib
import json
import os
import re
import unittest

OUT_DIR = "/working_dir/c_99bed2900468abb9/artifacts/file_generation/ttl=63d/output/final-phonetic-audit"


class TestSvarachanamAuditPackage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reg_json = json.load(open(f"{OUT_DIR}/CANDIDATE_REGISTRY.json", encoding="utf-8"))
        cls.reg_csv = list(csv.DictReader(open(f"{OUT_DIR}/CANDIDATE_REGISTRY.csv", encoding="utf-8")))
        cls.xwalk = list(csv.DictReader(open(f"{OUT_DIR}/ORIGINAL_ID_CROSSWALK.csv", encoding="utf-8")))
        cls.counts = json.load(open(f"{OUT_DIR}/COUNTS_AND_COVERAGE.json", encoding="utf-8"))
        cls.audio_reg = list(csv.DictReader(open(f"{OUT_DIR}/AUDIO_FILE_REGISTRY.csv", encoding="utf-8")))
        cls.audio_pm = list(csv.DictReader(open(f"{OUT_DIR}/AUDIO_PAIR_MATRIX.csv", encoding="utf-8")))
        cls.audio_qc = list(csv.DictReader(open(f"{OUT_DIR}/AUDIO_QC.csv", encoding="utf-8")))
        cls.sources = list(csv.DictReader(open(f"{OUT_DIR}/SOURCE_REGISTER.csv", encoding="utf-8")))
        cls.claims = list(csv.DictReader(open(f"{OUT_DIR}/CLAIM_EVIDENCE.csv", encoding="utf-8")))

    def test_01_required_deliverables_exist(self):
        required = [
            "README.md", "FINAL_REPORT.md", "EXECUTIVE_DECISION.md", "INPUT_MANIFEST.json",
            "DATA_DICTIONARY.md", "DISCREPANCY_DOCKET.md", "SOURCE_REGISTER.csv",
            "CLAIM_EVIDENCE.csv", "ORIGINAL_ID_CROSSWALK.csv", "CANDIDATE_REGISTRY.csv",
            "CANDIDATE_REGISTRY.json", "NASAL_VALIDATION_V1.csv", "NASAL_EXPLORATORY_V2.csv",
            "SECONDARY_LATERALS_AND_TRIPLETS.csv", "EXCLUDED_AND_UNRESOLVED.csv",
            "AUDIO_FILE_REGISTRY.csv", "AUDIO_PAIR_MATRIX.csv", "AUDIO_QC.csv",
            "AUDIO_RIGHTS_AND_ATTRIBUTION.md", "SEARCH_LOG.jsonl", "SCIENTIFIC_EVIDENCE.md",
            "COUNTS_AND_COVERAGE.json", "OPEN_QUESTIONS.md", "CHECKPOINT.md", "index.html",
            "volunteer/RECORDING_GUIDE.md", "volunteer/CONSENT_AND_ATTRIBUTION.md",
            "volunteer/ITEM_MAP.csv", "volunteer/APPROVED/README.md",
        ]
        for rel in required:
            p = os.path.join(OUT_DIR, rel)
            self.assertTrue(os.path.isfile(p), f"Missing required deliverable: {rel}")
            self.assertGreater(os.path.getsize(p), 50, f"Deliverable too small/empty: {rel}")

    def test_02_registry_csv_json_roundtrip_and_unique_ids(self):
        self.assertEqual(len(self.reg_json), len(self.reg_csv))
        ids = [r["candidate_id"] for r in self.reg_json]
        self.assertEqual(len(ids), len(set(ids)), "Duplicate candidate_id detected")
        for rj, rc in zip(self.reg_json, self.reg_csv):
            self.assertEqual(rj["candidate_id"], rc["candidate_id"])
            self.assertEqual(rj["word1"], rc["word1"])
            self.assertEqual(rj["tier"], rc["tier"])

    def test_03_crosswalk_100_percent_coverage(self):
        # 157 Gemini primary + 65 GPT primary + 63 Gemini secondary + 43 GPT secondary = 328
        self.assertEqual(len(self.xwalk), 328)
        pairs = [(r["original_model"], r["original_id"]) for r in self.xwalk]
        self.assertEqual(len(pairs), len(set(pairs)), "Duplicate original_id in crosswalk")
        canon_ids = {r["candidate_id"] for r in self.reg_json}
        for r in self.xwalk:
            self.assertIn(r["canonical_id"], canon_ids, f"Dangling canonical_id: {r['canonical_id']}")

    def test_04_strict_release_gates_and_dialect_isolation(self):
        for r in self.reg_json:
            self.assertFalse(r["recording_ready"], f"recording_ready must be false pending native validation: {r['candidate_id']}")
            self.assertFalse(r["production_scored_ready"], f"production_scored_ready must be false pending perceptual QC: {r['candidate_id']}")
            self.assertTrue(bool(r["decision_reason"]), f"Missing decision_reason on {r['candidate_id']}")
            if r["language"] == "Sri Lankan Tamil":
                self.assertEqual(r["audio_match_ids"], [], f"Indian Tamil audio leaked to Sri Lankan Tamil: {r['candidate_id']}")
                self.assertFalse(r["existing_audio_reuse_ready"])

    def test_05_homographs_triplets_and_v1_evidence(self):
        # Homographs must be V2, not V1
        for r in self.reg_json:
            if r["word1"] == r["word2"] and r["track_kind"] == "primary_nasal":
                self.assertEqual(r["tier"], "V2", f"Homograph {r['candidate_id']} must be V2")
            if r["tier"] == "V1":
                self.assertTrue(all(s == "confirmed" for s in r["lex_status_per_member"]), f"V1 {r['candidate_id']} lacks confirmed lex_status")
        triplets = [r for r in self.reg_json if r["track_kind"] == "secondary_lateral_approximant" and r["word3"]]
        self.assertEqual(len(triplets), 7, "Expected 7 canonical 3-way secondary triplets")

    def test_06_audio_files_hashes_licenses_and_qc(self):
        self.assertEqual(len(self.audio_reg), 66)
        self.assertEqual(len(self.audio_qc), 66)
        self.assertEqual(len(self.audio_pm), 37)
        for r in self.audio_reg:
            self.assertEqual(r["media_status"], "decoded_verified")
            self.assertEqual(r["downloaded_sha1_matches"], "true")
            p = os.path.join(OUT_DIR, r["local_rel_path"])
            self.assertTrue(os.path.isfile(p), f"Missing audio file: {r['local_rel_path']}")
            h = hashlib.sha256(open(p, "rb").read()).hexdigest()
            self.assertEqual(h, r["downloaded_sha256"], f"SHA-256 mismatch on {r['asset_id']}")
            lic = r["license_short"].upper()
            self.assertTrue("CC0" in lic or "CC BY" in lic, f"Non-open license bundled: {lic}")

    def test_07_volunteer_lists_clean_utf8_and_approved_empty(self):
        app_txts = [f for f in os.listdir(f"{OUT_DIR}/volunteer/APPROVED") if f.endswith(".txt")]
        self.assertEqual(app_txts, [], "APPROVED folder must not contain recording lists before validation")
        pnd_files = sorted(f for f in os.listdir(f"{OUT_DIR}/volunteer/PENDING_VALIDATION") if f.endswith(".txt"))
        self.assertEqual(len(pnd_files), 10, "Expected 5 ordered + 5 random pilot word lists")
        for fn in pnd_files:
            lines = [l.strip() for l in open(f"{OUT_DIR}/volunteer/PENDING_VALIDATION/{fn}", encoding="utf-8") if l.strip()]
            self.assertEqual(len(lines), len(set(lines)), f"Duplicate word in {fn}")
            for w in lines:
                self.assertIsNone(re.search(r"[A-Za-z]", w), f"Accidental Latin/IPA in {fn}: {w}")

    def test_08_offline_dashboard_self_contained(self):
        html_txt = open(f"{OUT_DIR}/index.html", encoding="utf-8").read()
        self.assertNotIn("<script src=\"http", html_txt.lower())
        self.assertNotIn("<link href=\"http", html_txt.lower())
        self.assertNotIn("autoplay", html_txt.lower())
        self.assertIn("<noscript>", html_txt.lower())


if __name__ == "__main__":
    unittest.main(verbosity=2)
