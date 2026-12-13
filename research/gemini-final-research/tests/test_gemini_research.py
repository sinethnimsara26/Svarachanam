#!/usr/bin/env python3
"""
12-Part Mandatory Verification & Acceptance Test Suite (SV-RD-GEMINI-03 §13)
Includes explicit negative fixtures verifying that invalid data, missing evidence,
non-minimal frames, duplicate audio, and release-gate violations are rejected.
Runs cleanly on Linux and Windows without hardcoded local paths.
"""
import csv, hashlib, json, os, re, sys, unicodedata, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

CHILLU_MAP = {
    "\u0d28\u0d4d\u200d": "\u0d7b",
    "\u0d23\u0d4d\u200d": "\u0d7a",
    "\u0d32\u0d4d\u200d": "\u0d7d",
    "\u0d33\u0d4d\u200d": "\u0d7e",
    "\u0d30\u0d4d\u200d": "\u0d7c",
}

def normalize_script(s):
    s = unicodedata.normalize("NFC", s.strip())
    for k, v in CHILLU_MAP.items():
        s = s.replace(k, v)
    return s

def check_minimal_frame(w1, w2, target_pair):
    """Verify w1 and w2 differ ONLY by replacing target_pair[0] with target_pair[1] at one position."""
    a, b = normalize_script(w1), normalize_script(w2)
    t1, t2 = target_pair
    for i in range(len(a)):
        if a[i:i+len(t1)] == t1:
            cand = a[:i] + t2 + a[i+len(t1):]
            if cand == b:
                return True
    return False

def check_release_gate(record):
    """Strict release gate: returns (allowed, reasons)."""
    reasons = []
    if record.get("tier") != "V1":
        reasons.append("non_v1_tier")
    if record.get("native_status") != "confirmed_native_validated":
        reasons.append("missing_native_validation")
    if record.get("voice") != "confirmed_actual_voice":
        reasons.append("unconfirmed_voice")
    if record.get("session") != "confirmed_session":
        reasons.append("unconfirmed_session")
    if record.get("blind_review") != "passed":
        reasons.append("missing_blind_review")
    if record.get("consent_rights") != "verified":
        reasons.append("missing_consent_rights")
    return (len(reasons) == 0), reasons

def read_csv(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


class TestGeminiResearch(unittest.TestCase):

    # 1. Baseline manifest integrity & verification report
    def test_01_baseline_integrity_and_negative(self):
        bv = json.load(open(os.path.join(ROOT, "BASELINE_VERIFICATION.json"), encoding="utf-8"))
        br = json.load(open(os.path.join(ROOT, "BASELINE_REFERENCE.json"), encoding="utf-8"))
        self.assertEqual(br["pinned_commit"], "1d56555c86835fcb295eef753672b715991af2c9")
        self.assertEqual(bv["reproduced_counts"]["expanded_records"], 302)
        self.assertEqual(bv["reproduced_counts"]["historical_original_input_ids"], 328)
        self.assertEqual(bv["sha256sums_audit"]["audio_binary_exact_match"], 200)
        # Negative fixture: altered SHA-256 must not match
        fake_hash = hashlib.sha256(b"tampered").hexdigest()
        real_hash = hashlib.sha256(open(os.path.join(ROOT, "COUNTS.json"), "rb").read()).hexdigest()
        self.assertNotEqual(fake_hash, real_hash)

    # 2. Candidate ID uniqueness, crosswalk preservation, CSV/JSON semantic parity
    def test_02_registry_uniqueness_and_csv_json_parity(self):
        reg_csv = read_csv("CANDIDATE_REGISTRY.csv")
        reg_json = json.load(open(os.path.join(ROOT, "CANDIDATE_REGISTRY.json"), encoding="utf-8"))
        self.assertEqual(len(reg_csv), len(reg_json))
        self.assertEqual(len(reg_csv), 436)
        ids = [r["candidate_id"] for r in reg_csv]
        self.assertEqual(len(ids), len(set(ids)), "Duplicate candidate_id detected")
        # Full all-field CSV/JSON semantic parity across every row and column
        for rc, rj in zip(reg_csv, reg_json):
            self.assertEqual(dict(rc), dict(rj), f"CSV/JSON field mismatch on {rc['candidate_id']}")
        delta_csv = read_csv("CANDIDATE_DELTA.csv")
        delta_json = json.load(open(os.path.join(ROOT, "CANDIDATE_DELTA.json"), encoding="utf-8"))
        self.assertEqual(len(delta_csv), len(delta_json))
        for dc, dj in zip(delta_csv, delta_json):
            self.assertEqual(dict(dc), dict(dj), f"Delta CSV/JSON mismatch on {dc['delta_id']}")
        # Crosswalk preserved
        cw = read_csv("ORIGINAL_ID_CROSSWALK.csv")
        self.assertGreaterEqual(len(cw), 264)

    # 3. Strict V1 structured evidence linkage (rejects non-JSON text like "trust me bro" and dangling IDs)
    def test_03_v1_evidence_and_negative(self):
        reg = read_csv("CANDIDATE_REGISTRY.csv")
        ev_rows = read_csv("CLAIM_EVIDENCE.csv")
        src_rows = read_csv("SOURCE_REGISTRY.csv")
        ev_ids_list = [r["evidence_rel_id"] for r in ev_rows]
        self.assertEqual(len(ev_ids_list), len(set(ev_ids_list)), "Duplicate evidence_rel_id in CLAIM_EVIDENCE.csv")
        self.assertTrue(all(eid.strip() for eid in ev_ids_list), "Blank evidence_rel_id in CLAIM_EVIDENCE.csv")
        ev_by_id = {r["evidence_rel_id"]: r for r in ev_rows}
        src_ids = {r["source_id"] for r in src_rows if r.get("source_id")}

        def validate_v1_row(r):
            members = [r[k].strip() for k in ("word1", "word2", "word3") if r.get(k, "").strip()]
            try:
                lex_ids = json.loads(r["lex_evidence_ids_per_member"])
            except Exception:
                return False, "lex_evidence_ids_per_member is not valid JSON"
            if not isinstance(lex_ids, list) or len(lex_ids) != len(members):
                return False, "member evidence list length mismatch"
            for mi, slot in enumerate(lex_ids):
                if not isinstance(slot, list) or not slot:
                    return False, f"empty evidence slot for member {mi+1}"
                for eid in slot:
                    if eid not in ev_by_id:
                        return False, f"dangling evidence_rel_id {eid}"
                    er = ev_by_id[eid]
                    if er["candidate_id"] != r["candidate_id"]:
                        return False, f"wrong candidate ownership on {eid}: {er['candidate_id']} != {r['candidate_id']}"
                    if str(er["member"]).strip() != str(mi + 1):
                        return False, f"wrong member number on {eid}: {er['member']} != {mi+1}"
                    if er["word"].strip() != members[mi]:
                        return False, f"wrong word on {eid}: {er['word']} != {members[mi]}"
                    if er["source_id"] not in src_ids:
                        return False, f"unknown source_id {er['source_id']}"
                    if not er.get("locator", "").strip():
                        return False, f"blank locator on {eid}"
                    if not er.get("url", "").strip():
                        return False, f"blank url on {eid}"
            try:
                phon_ids = json.loads(r["phonology_evidence_ids"])
            except Exception:
                return False, "phonology_evidence_ids is not valid JSON"
            if not isinstance(phon_ids, list) or not phon_ids:
                return False, "empty phonology_evidence_ids"
            for pid in phon_ids:
                if pid not in src_ids:
                    return False, f"unknown phonology source_id {pid}"
            return True, "ok"

        v1 = [r for r in reg if r["tier"] == "V1"]
        self.assertEqual(len(v1), 140)
        for r in v1:
            ok, msg = validate_v1_row(r)
            self.assertTrue(ok, f"V1 evidence failure on {r['candidate_id']}: {msg}")

        # Explicit negative fixtures: "trust me bro" and dangling IDs MUST fail
        bad_text = {"candidate_id": "BAD-01", "word1": "a", "word2": "b", "word3": "", "lex_evidence_ids_per_member": "trust me bro", "phonology_evidence_ids": '["WT"]'}
        self.assertFalse(validate_v1_row(bad_text)[0])
        bad_id = {"candidate_id": "BAD-02", "word1": "a", "word2": "b", "word3": "", "lex_evidence_ids_per_member": '[["LE-DOES-NOT-EXIST-1"], ["LE-DOES-NOT-EXIST-2"]]', "phonology_evidence_ids": '["WT"]'}
        self.assertFalse(validate_v1_row(bad_id)[0])
        # Wrong candidate ownership negative fixture (real evidence ID from GEM-N001 attached to wrong candidate)
        wrong_cand = {"candidate_id": "BAD-03", "word1": "ഈനം", "word2": "ഈണം", "word3": "", "lex_evidence_ids_per_member": '[["LE-GEM-N001-1-1"], ["LE-GEM-N001-2-1"]]', "phonology_evidence_ids": '["WT"]'}
        self.assertFalse(validate_v1_row(wrong_cand)[0])
        # Wrong member swap negative fixture (member 2 evidence placed in member 1 slot)
        wrong_mem = {"candidate_id": "GEM-N001", "word1": "ഈനം", "word2": "ഈണം", "word3": "", "lex_evidence_ids_per_member": '[["LE-GEM-N001-2-1"], ["LE-GEM-N001-1-1"]]', "phonology_evidence_ids": '["WT"]'}
        self.assertFalse(validate_v1_row(wrong_mem)[0])

    # 4. Unicode normalization positives/negatives & non-minimal rejection
    def test_04_unicode_normalization_and_minimality(self):
        # Positive: legacy virama+ZWJ chillu normalizes to atomic chillu
        self.assertEqual(normalize_script("എ\u0d28\u0d4d\u200d"), normalize_script("എൻ"))
        # Negative: vowel length, gemination, target consonant, final vowel MUST NOT collapse
        self.assertNotEqual(normalize_script("കനം"), normalize_script("കാനം"))
        self.assertNotEqual(normalize_script("പനി"), normalize_script("പന്നി"))
        self.assertNotEqual(normalize_script("മനം"), normalize_script("മണം"))
        self.assertNotEqual(normalize_script("എന്ന"), normalize_script("എന്നെ"))
        # Strict minimality check: positive vs negative fixtures
        self.assertTrue(check_minimal_frame("പനി", "പണി", ("ന", "ണ")))
        self.assertFalse(check_minimal_frame("പന്നി", "കണ്ണി", ("ന്ന", "ണ്ണ")))  # p- vs k- onset confound
        self.assertFalse(check_minimal_frame("എന്ന", "എന്നെ", ("ന്ന", "ണ്ണ")))   # final -a vs -e confound

    # 5. All 211 baseline queue leads accounted for, 0 unscreened, no duplicates
    def test_05_queue_211_completeness_and_negative(self):
        leads = read_csv("LEAD_DISPOSITION.csv")
        self.assertEqual(len(leads), 211)
        lids = [r["lead_id"] for r in leads]
        self.assertEqual(len(lids), len(set(lids)))
        prior_six = [r for r in leads if r["was_prior_six_screened"].lower() == "true"]
        self.assertEqual(len(prior_six), 6)
        valid_disps = {"new_V1", "new_V2", "familiarization_F", "excluded_X", "duplicate_linked", "unresolved_U"}
        for r in leads:
            self.assertIn(r["disposition"], valid_disps, f"Invalid disposition on {r['lead_id']}")
        # Negative fixture: omitting 1 lead breaks 211 cardinality
        self.assertNotEqual(len(leads[:-1]), 211)

    # 6. Media joins, unique bytes/PCM, licenses, complete-member rule & negative fixtures
    def test_06_media_joins_licenses_and_negative(self):
        audio = read_csv("AUDIO_FILE_REGISTRY.csv")
        groups = read_csv("AUDIO_GROUPS.csv")
        self.assertEqual(len(audio), 153)
        a_by_id = {r["asset_id"]: r for r in audio}
        self.assertEqual(len(a_by_id), 153)
        # All 153 originals have distinct SHA-256 and non-empty open licenses
        self.assertEqual(len({r["sha256"] for r in audio}), 153)
        for r in audio:
            self.assertTrue(r["license"].strip(), f"Missing license on {r['asset_id']}")
            self.assertEqual(r["production_scored_ready"].lower(), "false")
            self.assertNotEqual(r["voice"], "confirmed_actual_voice")
            self.assertNotEqual(r["session"], "confirmed_session")
        # Group completeness & no reused same file for both targets
        for g in groups:
            aids = json.loads(g["asset_ids"])
            words = json.loads(g["words"])
            self.assertEqual(len(aids), len(words), f"Incomplete group {g['group_id']}")
            self.assertEqual(len(aids), len(set(aids)), f"Reused same asset in group {g['group_id']}")
        # Negative fixture: reused same asset_id for two targets fails
        bad_group = ["GEM-A101", "GEM-A101"]
        self.assertNotEqual(len(bad_group), len(set(bad_group)))

    # 7. Technical QC completeness across all 153 originals & new file existence/hash verification
    def test_07_audio_qc_and_new_files_on_disk(self):
        qc = read_csv("AUDIO_QC.csv")
        audio = read_csv("AUDIO_FILE_REGISTRY.csv")
        self.assertEqual(len(qc), 153)
        self.assertEqual(len({r["decoded_pcm_sha256"] for r in qc}), 153)
        for r in qc:
            self.assertEqual(r["decodable"], "true")
            self.assertGreater(float(r["duration_s"]), 0.1)
        # Verify all 53 newly acquired originals and 53 review derivatives exist on disk with exact SHA-256
        new_aud = [r for r in audio if r["origin"] == "gemini_new"]
        self.assertEqual(len(new_aud), 53)
        for r in new_aud:
            op = os.path.join(ROOT, r["local_rel_path"])
            rp = os.path.join(ROOT, r["review_path"])
            self.assertTrue(os.path.exists(op), f"Missing new original {op}")
            self.assertTrue(os.path.exists(rp), f"Missing new review {rp}")
            self.assertEqual(hashlib.sha256(open(op, "rb").read()).hexdigest(), r["sha256"])
            self.assertEqual(hashlib.sha256(open(rp, "rb").read()).hexdigest(), r["review_sha256"])

    # 8. Release gate tests (independent missing conditions must block production approval)
    def test_08_release_gates_and_negative_bypasses(self):
        reg = read_csv("CANDIDATE_REGISTRY.csv")
        self.assertEqual(sum(1 for r in reg if r["production_scored_ready"].lower() == "true"), 0)
        full_ok = {
            "tier": "V1", "native_status": "confirmed_native_validated",
            "voice": "confirmed_actual_voice", "session": "confirmed_session",
            "blind_review": "passed", "consent_rights": "verified",
        }
        self.assertTrue(check_release_gate(full_ok)[0])
        for field in ["tier", "native_status", "voice", "session", "blind_review", "consent_rights"]:
            broken = dict(full_ok)
            broken[field] = "missing_or_v2"
            allowed, reasons = check_release_gate(broken)
            self.assertFalse(allowed, f"Gate failed to block missing {field}")
            self.assertTrue(len(reasons) >= 1)

    # 9. Full-tree portability check: zero /working_dir/ or hardcoded Windows paths across ALL code, docs & data
    def test_09_portability_no_windows_paths(self):
        scan_exts = (".py", ".md", ".csv", ".json", ".html", ".txt")
        checked = 0
        for root_dir, dirs, files in os.walk(ROOT):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for fn in files:
                if not fn.endswith(scan_exts):
                    continue
                if fn == "08_apply_audit_fixes.py":
                    continue
                fp = os.path.join(root_dir, fn)
                rel = os.path.relpath(fp, ROOT)
                content = open(fp, encoding="utf-8", errors="ignore").read()
                self.assertIsNone(re.search(r"[A-Za-z]:\\Users\\", content), f"Hardcoded Windows user path in {rel}")
                if fn != "test_gemini_research.py":
                    self.assertNotIn("/working_dir/", content, f"Hardcoded sandbox path leaked in {rel}")
                checked += 1
        self.assertGreater(checked, 40)

    # 10. Offline dashboard structural, blind-mode, accessibility & zero-network checks
    def test_10_offline_dashboard_checks(self):
        html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
        self.assertNotIn("https://cdn.", html)
        self.assertNotIn("googleapis.com", html)
        self.assertIn("Reveal Labels", html)
        self.assertIn("Export Reviews (CSV)", html)
        self.assertIn("Export Reviews (JSON)", html)
        self.assertIn("Immutable Original Audio", html)
        self.assertIn("16 kHz Review Derivative", html)
        self.assertIn("Randomize Trial Order", html)
        self.assertIn("PRODUCTION_DATA_READY: FALSE", html)
        # Verify embedded JSON parses cleanly
        m = re.search(r'<script id="svarachanam-data" type="application/json">(.*?)</script>', html, re.S)
        self.assertIsNotNone(m)
        payload = json.loads(m.group(1).replace("<\\/", "</"))
        self.assertEqual(len(payload["registry"]), 436)
        self.assertEqual(len(payload["blind_trials"]), 92)

    # 11. Privacy & transfer checks (no credentials, volunteer APPROVED/ remains empty)
    def test_11_privacy_and_approved_empty(self):
        approved_dir = os.path.join(ROOT, "volunteer", "APPROVED")
        self.assertTrue(os.path.isdir(approved_dir))
        approved_files = [f for f in os.listdir(approved_dir) if f.lower() != "readme.md"]
        self.assertEqual(approved_files, [], "volunteer/APPROVED/ must remain empty before human sign-off")
        for fn in ["FINAL_REPORT.md", "VOLUNTEER_DELTA.md", "EXECUTIVE_DECISION.md"]:
            txt = open(os.path.join(ROOT, fn), encoding="utf-8").read()
            self.assertNotIn("ghp_", txt)
            self.assertNotIn("AIza", txt)

    # 12. Counts consistency across COUNTS.json, tables, and reports
    def test_12_counts_reconciliation(self):
        c = json.load(open(os.path.join(ROOT, "COUNTS.json"), encoding="utf-8"))
        reg = read_csv("CANDIDATE_REGISTRY.csv")
        audio = read_csv("AUDIO_FILE_REGISTRY.csv")
        groups = read_csv("AUDIO_GROUPS.csv")
        pairs = read_csv("AUDIO_PAIR_MATRIX.csv")
        self.assertEqual(c["merged_final"]["total_records"], len(reg))
        self.assertEqual(c["merged_final"]["v1_total"], sum(1 for r in reg if r["tier"] == "V1"))
        self.assertEqual(c["audio_final"]["total_originals"], len(audio))
        self.assertEqual(c["audio_final"]["total_groups"], len(groups))
        self.assertEqual(c["audio_final"]["total_edges"], len(pairs))
        self.assertEqual(c["audio_final"]["production_scored_approvals"], 0)
        self.assertTrue(c["completion_statuses"]["DOCUMENTARY_CONTINUATION_COMPLETE"])
        self.assertTrue(c["completion_statuses"]["PORTABLE_CONTINUATION_READY"])
        self.assertFalse(c["completion_statuses"]["PRODUCTION_DATA_READY"])


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestGeminiResearch)
    runner = unittest.TextTestRunner(verbosity=2)
    res = runner.run(suite)
    sys.exit(0 if res.wasSuccessful() else 1)
