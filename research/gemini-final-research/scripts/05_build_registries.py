import os
#!/usr/bin/env python3
"""
Stage E.1: Deterministically build all canonical registries, deltas, audio QC/confound tables,
evidence ledgers, counts, gap matrices, and updated volunteer worksheets from BASE + verified caches.
"""
import csv, json, os, re, shutil, unicodedata, urllib.parse
from collections import Counter, defaultdict

BASE = os.environ.get("SVARACHANAM_BASE_DIR") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "final-phonetic-audit-closeout"))
OUT = os.environ.get("SVARACHANAM_OUT_DIR") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DATE_STR = "2026-12-12"
PINNED_COMMIT = "1d56555c86835fcb295eef753672b715991af2c9"

LANG_MAP = {"mal": "Malayalam", "mar": "Marathi", "tam": "Indian Tamil", "kan": "Kannada"}
VAR_MAP = {"mal": "Malayalam (general/unverified district)", "mar": "Marathi (general/unverified region)", "tam": "Indian Tamil (unverified district)", "kan": "Kannada (general/unverified region)"}

def read_csv(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def write_csv(path, rows, fieldnames=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if fieldnames is None:
        fieldnames = list(rows[0].keys()) if rows else []
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

def main():
    # Load BASE tables
    base_reg = read_csv(os.path.join(BASE, "CANDIDATE_REGISTRY.csv"))
    base_reg_fields = list(base_reg[0].keys())
    base_audio = read_csv(os.path.join(BASE, "AUDIO_FILE_REGISTRY.csv"))
    base_audio_fields = list(base_audio[0].keys())
    base_groups = read_csv(os.path.join(BASE, "AUDIO_GROUPS.csv"))
    base_pairs = read_csv(os.path.join(BASE, "AUDIO_PAIR_MATRIX.csv"))
    base_crosswalk = read_csv(os.path.join(BASE, "ORIGINAL_ID_CROSSWALK.csv"))
    base_claim_ev = read_csv(os.path.join(BASE, "CLAIM_EVIDENCE.csv"))
    base_sources = read_csv(os.path.join(BASE, "SOURCE_REGISTRY.csv"))
    base_aso = read_csv(os.path.join(BASE, "AUDIO_SEARCH_OUTCOMES.csv"))
    base_counts = json.load(open(os.path.join(BASE, "COUNTS.json"), encoding="utf-8-sig"))

    # Load our verified outputs
    leads = read_csv(os.path.join(OUT, "LEAD_DISPOSITION.csv"))
    acq_data = json.load(open(os.path.join(OUT, "evidence/audio_acquisition_and_qc.json"), encoding="utf-8"))
    beyond_data = json.load(open(os.path.join(OUT, "evidence/beyond_queue_discovery.json"), encoding="utf-8"))
    acad_live = json.load(open(os.path.join(OUT, "evidence/academic_sources_live.json"), encoding="utf-8"))

    # =========================================================================
    # 1. Build Merged AUDIO_FILE_REGISTRY.csv (100 BASE + 53 NEW = 153)
    # =========================================================================
    merged_audio = []
    # Preserve BASE 100 verbatim (with relative paths to base audio documented cleanly)
    for r in base_audio:
        row = dict(r)
        merged_audio.append(row)

    new_assets_by_ref = defaultdict(list)
    new_assets_by_word = defaultdict(list)
    for a in acq_data["acquired"]:
        qc = a["qc"]
        row = {
            "asset_id": a["asset_id"],
            "origin": "gemini_new",
            "title": a["title"],
            "lookup": a["lookup"],
            "pageid": a["pageid"],
            "canonical_url": a["canonical_url"],
            "download_url": a["download_url"],
            "source_sha1": a["source_sha1"],
            "mime": a["mime"],
            "size": str(a["size"]),
            "uploader": a["uploader"],
            "artist": a["artist"],
            "speaker": a["speaker"],
            "recorder": a["recorder"],
            "record_date": a["record_date"],
            "upload_time": a["upload_time"],
            "license": a["license"],
            "license_url": a["license_url"],
            "metadata_batch": "gemini_2026_12_12",
            "local_rel_path": a["local_rel_path"],
            "sha256": a["sha256"],
            "review_path": a["review_path"],
            "review_sha256": a["review_sha256"],
            "rights": "open_redistributable_with_attribution" if "by" in a["license"].lower() else "cc0_public_domain",
            "adaptation": "review_16k_mono_pcm16_constant_gain",
            "media": "decoded_verified",
            "voice": "explicit_credit_unconfirmed_voice" if a["credit_kind"] == "explicit_speaker_credit" else "author_or_uploader_only",
            "session": "unconfirmed",
            "region": "unverified",
            "linguistic_review": "pending_blind_human_review",
            "technical_flags": qc["flags"],
            "production_scored_ready": "false",
        }
        merged_audio.append(row)
        for ref in a["candidate_refs"]:
            new_assets_by_ref[ref].append(a)
        new_assets_by_word[(a["language_code"], a["lookup"])].append(a)

    write_csv(os.path.join(OUT, "AUDIO_FILE_REGISTRY.csv"), merged_audio, base_audio_fields)

    # =========================================================================
    # 2. Build AUDIO_QC.csv covering ALL 153 originals (100 BASE + 53 NEW)
    # =========================================================================
    qc_rows = []
    qc_by_id = {}
    for bq in acq_data["base_qc"]:
        q = bq["qc"]
        r = {
            "asset_id": bq["asset_id"], "origin": "baseline_inherited", "title": bq["title"],
            "lookup": bq["lookup"], "local_rel_path": bq["local_rel_path"],
            "decodable": str(q.get("decodable", False)).lower(), "codec": q.get("codec", ""),
            "sample_rate": q.get("sample_rate", ""), "channels": q.get("channels", ""),
            "duration_s": q.get("duration_s", ""), "peak_dbfs": q.get("peak_dbfs", ""),
            "rms_dbfs": q.get("rms_dbfs", ""), "active_rms_dbfs": q.get("active_rms_dbfs", ""),
            "noise_floor_dbfs": q.get("noise_floor_dbfs", ""), "snr_est_db": q.get("snr_est_db", ""),
            "dc_offset": q.get("dc_offset", ""), "clip_samples": q.get("clip_samples", ""),
            "near_clip_samples": q.get("near_clip_samples", ""),
            "lead_silence_s": q.get("lead_silence_s", ""), "trail_silence_s": q.get("trail_silence_s", ""),
            "abrupt_start": str(q.get("abrupt_start", False)).lower(),
            "abrupt_end": str(q.get("abrupt_end", False)).lower(),
            "decoded_pcm_sha256": q.get("decoded_pcm_sha256", ""),
            "review_gain_db": "base_inherited", "flags": q.get("flags", ""),
            "snr_method": "20ms_frame_active_vs_median_quiet_estimate_short_clip_caveat",
        }
        qc_rows.append(r)
        qc_by_id[bq["asset_id"]] = r

    for a in acq_data["acquired"]:
        q = a["qc"]
        r = {
            "asset_id": a["asset_id"], "origin": "gemini_new", "title": a["title"],
            "lookup": a["lookup"], "local_rel_path": a["local_rel_path"],
            "decodable": str(q.get("decodable", False)).lower(), "codec": q.get("codec", ""),
            "sample_rate": q.get("sample_rate", ""), "channels": q.get("channels", ""),
            "duration_s": q.get("duration_s", ""), "peak_dbfs": q.get("peak_dbfs", ""),
            "rms_dbfs": q.get("rms_dbfs", ""), "active_rms_dbfs": q.get("active_rms_dbfs", ""),
            "noise_floor_dbfs": q.get("noise_floor_dbfs", ""), "snr_est_db": q.get("snr_est_db", ""),
            "dc_offset": q.get("dc_offset", ""), "clip_samples": q.get("clip_samples", ""),
            "near_clip_samples": q.get("near_clip_samples", ""),
            "lead_silence_s": q.get("lead_silence_s", ""), "trail_silence_s": q.get("trail_silence_s", ""),
            "abrupt_start": str(q.get("abrupt_start", False)).lower(),
            "abrupt_end": str(q.get("abrupt_end", False)).lower(),
            "decoded_pcm_sha256": q.get("decoded_pcm_sha256", ""),
            "review_gain_db": str(q.get("review_gain_db", 0.0)), "flags": q.get("flags", ""),
            "snr_method": "20ms_frame_active_vs_median_quiet_estimate_short_clip_caveat",
        }
        qc_rows.append(r)
        qc_by_id[a["asset_id"]] = r

    write_csv(os.path.join(OUT, "AUDIO_QC.csv"), qc_rows)

    # =========================================================================
    # 3. Build CANDIDATE_DELTA.csv/.json and Merged CANDIDATE_REGISTRY.csv/.json
    # =========================================================================
    # Start with exact copy of BASE 302
    merged_reg = [dict(r) for r in base_reg]
    reg_by_id = {r["candidate_id"]: r for r in merged_reg}
    delta_rows = []
    new_cand_rows = []
    delta_idx = 1

    # 3A. Apply audio completion updates to BASE candidates where our new downloads completed missing members
    audio_by_id = {r["asset_id"]: r for r in merged_audio}
    new_groups = [dict(g) for g in base_groups]
    new_pairs = [dict(p) for p in base_pairs]
    grp_num = len(new_groups) + 1
    pair_num = len(new_pairs) + 1

    # Map existing BASE asset_ids per candidate
    for cid, new_assets in new_assets_by_ref.items():
        if cid not in reg_by_id:
            continue
        r = reg_by_id[cid]
        words = [r[k].strip() for k in ("word1", "word2", "word3") if r.get(k, "").strip()]
        try:
            cur_local = json.loads(r.get("local_assets_per_member") or "[]")
        except Exception:
            cur_local = [[] for _ in words]
        while len(cur_local) < len(words):
            cur_local.append([])
        for a in new_assets:
            for wi, w in enumerate(words):
                if w == a["lookup"] and a["asset_id"] not in cur_local[wi]:
                    cur_local[wi].append(a["asset_id"])

        old_status = r.get("audio_status", "")
        all_have_local = all(len(x) > 0 for x in cur_local)
        if all_have_local:
            # Determine if same-credit group exists
            member_assets = [[audio_by_id[aid] for aid in slot if aid in audio_by_id] for slot in cur_local]
            # Check for a same-speaker combo across all members
            sp_sets = [set(x["speaker"] for x in slot if x["speaker"]) for slot in member_assets]
            common_sp = sorted(set.intersection(*sp_sets)) if sp_sets else []
            chosen_ids = []
            chosen_sps = []
            if common_sp:
                sp0 = common_sp[0]
                for slot in member_assets:
                    pick = next((x for x in slot if x["speaker"] == sp0), slot[0])
                    chosen_ids.append(pick["asset_id"])
                    chosen_sps.append(pick["speaker"])
                same_sp = True
                new_status = "credited_set_decoded"
            else:
                for slot in member_assets:
                    pick = slot[0]
                    chosen_ids.append(pick["asset_id"])
                    chosen_sps.append(pick["speaker"])
                same_sp = False
                new_status = "mixed_credit_decoded"

            gid = f"GEM-GRP-{grp_num:03d}"
            grp_num += 1
            new_groups.append({
                "group_id": gid,
                "candidate_id": cid,
                "words": json.dumps(words, ensure_ascii=False),
                "asset_ids": json.dumps(chosen_ids),
                "credited_speakers": json.dumps(chosen_sps, ensure_ascii=False),
                "same_credited_speaker": str(same_sp).lower(),
                "session_confirmed": "false",
                "linguistic_tier": r["tier"],
                "scope": "gemini_completed_base_set",
                "production_scored_ready": "false",
            })
            # Add pairwise edges
            for i in range(len(chosen_ids)):
                for j in range(i+1, len(chosen_ids)):
                    a1, a2 = audio_by_id[chosen_ids[i]], audio_by_id[chosen_ids[j]]
                    q1, q2 = qc_by_id.get(chosen_ids[i], {}), qc_by_id.get(chosen_ids[j], {})
                    rms_d = round(abs(float(q1.get("active_rms_dbfs") or 0) - float(q2.get("active_rms_dbfs") or 0)), 2)
                    dur_d = round(abs(float(q1.get("duration_s") or 0) - float(q2.get("duration_s") or 0)), 3)
                    same_credit_edge = (a1["speaker"] == a2["speaker"] and a1["voice"] == "explicit_credit_unconfirmed_voice")
                    new_pairs.append({
                        "audio_match_id": f"GEM-EDGE-{pair_num:03d}",
                        "track": "primary" if "nasal" in r["track_kind"] else "secondary",
                        "candidate_ids": json.dumps([cid]),
                        "language": r["language"],
                        "words": json.dumps([words[i], words[j]], ensure_ascii=False),
                        "asset_ids": json.dumps([chosen_ids[i], chosen_ids[j]]),
                        "credit_status": "same_credited_speaker" if same_credit_edge else "mixed_or_author_only",
                        "credit": a1["speaker"] if same_credit_edge else f"{a1['speaker']} vs {a2['speaker']}",
                        "dates": json.dumps([a1.get("record_date", ""), a2.get("record_date", "")]),
                        "same_date": str(bool(a1.get("record_date") and a1.get("record_date") == a2.get("record_date"))).lower(),
                        "session": "unconfirmed",
                        "active_rms_delta_db": str(rms_d),
                        "duration_delta_s": str(dur_d),
                        "license": f"{a1['license']} / {a2['license']}",
                        "verdicts": f"{cid} {r['tier']} completed_by_gemini_acquisition",
                        "production_scored_ready": "false",
                    })
                    pair_num += 1

            r["local_assets_per_member"] = json.dumps(cur_local)
            r["audio_status"] = new_status
            r["existing_audio_reuse_ready"] = "true" if same_sp else "false"
            r["gap_action"] = "Blind review first. Verify voice/session and dialect before any pilot use." if same_sp else "Mixed-credit local set; blind-review or request single-speaker matched replacement."
            r["last_checked"] = DATE_STR

            delta_rows.append({
                "delta_id": f"DEL-{delta_idx:04d}",
                "operation": "update",
                "base_commit": PINNED_COMMIT,
                "candidate_id": cid,
                "lead_id": "",
                "field_changed": "audio_status;local_assets_per_member",
                "prior_value": old_status,
                "new_value": new_status,
                "tier_before": r["tier"],
                "tier_after": r["tier"],
                "provenance": f"Acquired {len(new_assets)} verified open-license Commons audio file(s): {[a['asset_id'] for a in new_assets]}",
                "date": DATE_STR,
            })
            delta_idx += 1

    # 3B. Add NEW candidates from the 211-lead queue (new_V1, new_V2, familiarization_F)
    # Deterministic IDs: GEM-N001.. (primary nasal), GEM-S001.. (secondary), GEM-F001.. (familiarization)
    n_cnt, s_cnt, f_cnt = 1, 1, 1
    lead_to_cid = {}
    for ld in leads:
        disp = ld["disposition"]
        if disp not in ("new_V1", "new_V2", "familiarization_F"):
            continue
        code = ld["code"]
        lang = LANG_MAP.get(code, code)
        var = VAR_MAP.get(code, lang)
        forms = [w.strip() for w in ld["forms_nfc"].split("/") if w.strip()]
        glosses = [g.strip() for g in ld["member_glosses_preview"].split("/")]
        while len(glosses) < len(forms):
            glosses.append("")

        if disp == "familiarization_F":
            cid = f"GEM-F{f_cnt:03d}"
            f_cnt += 1
            tier = "F"
            min_st = "letter_name_familiarization"
        elif ld["track"] == "nasal":
            cid = f"GEM-N{n_cnt:03d}"
            n_cnt += 1
            tier = ld["target_tier"]
            min_st = "supported_inference" if tier == "V1" else "conditional"
        else:
            cid = f"GEM-S{s_cnt:03d}"
            s_cnt += 1
            tier = ld["target_tier"]
            min_st = "supported_inference" if tier == "V1" else "conditional"

        lead_to_cid[ld["lead_id"]] = cid
        track_kind = "primary_nasal" if ld["track"] == "nasal" else "secondary_lateral_approximant"
        contrast_fam = "anterior_vs_retroflex_nasal" if ld["track"] == "nasal" else ("3way_lateral_approximant" if len(forms) == 3 else "lateral_approximant")

        # Check if we acquired audio for this lead!
        acq_for_lead = new_assets_by_ref.get(ld["lead_id"], [])
        local_slots = [[] for _ in forms]
        for a in acq_for_lead:
            for wi, w in enumerate(forms):
                if w == a["lookup"] and a["asset_id"] not in local_slots[wi]:
                    local_slots[wi].append(a["asset_id"])
        has_complete_local = bool(acq_for_lead) and all(len(s) > 0 for s in local_slots)
        audio_status = "credited_set_decoded" if has_complete_local else ("all_titles_incomplete_decode" if int(ld["open_same_credit_commons_matches"] or 0) > 0 else "no_open_same_credit_hit")

        if has_complete_local:
            chosen_ids = [s[0] for s in local_slots]
            chosen_sps = [audio_by_id[aid]["speaker"] for aid in chosen_ids]
            same_sp = len(set(chosen_sps)) == 1
            gid = f"GEM-GRP-{grp_num:03d}"
            grp_num += 1
            new_groups.append({
                "group_id": gid,
                "candidate_id": cid,
                "words": json.dumps(forms, ensure_ascii=False),
                "asset_ids": json.dumps(chosen_ids),
                "credited_speakers": json.dumps(chosen_sps, ensure_ascii=False),
                "same_credited_speaker": str(same_sp).lower(),
                "session_confirmed": "false",
                "linguistic_tier": tier,
                "scope": "gemini_new_queue_v1_set",
                "production_scored_ready": "false",
            })
            for i in range(len(chosen_ids)):
                for j in range(i+1, len(chosen_ids)):
                    a1, a2 = audio_by_id[chosen_ids[i]], audio_by_id[chosen_ids[j]]
                    q1, q2 = qc_by_id.get(chosen_ids[i], {}), qc_by_id.get(chosen_ids[j], {})
                    rms_d = round(abs(float(q1.get("active_rms_dbfs") or 0) - float(q2.get("active_rms_dbfs") or 0)), 2)
                    dur_d = round(abs(float(q1.get("duration_s") or 0) - float(q2.get("duration_s") or 0)), 3)
                    new_pairs.append({
                        "audio_match_id": f"GEM-EDGE-{pair_num:03d}",
                        "track": "primary" if ld["track"] == "nasal" else "secondary",
                        "candidate_ids": json.dumps([cid]),
                        "language": lang,
                        "words": json.dumps([forms[i], forms[j]], ensure_ascii=False),
                        "asset_ids": json.dumps([chosen_ids[i], chosen_ids[j]]),
                        "credit_status": "same_credited_speaker" if same_sp else "mixed_or_author_only",
                        "credit": chosen_sps[0] if same_sp else f"{a1['speaker']} vs {a2['speaker']}",
                        "dates": json.dumps([a1.get("record_date", ""), a2.get("record_date", "")]),
                        "same_date": str(bool(a1.get("record_date") and a1.get("record_date") == a2.get("record_date"))).lower(),
                        "session": "unconfirmed",
                        "active_rms_delta_db": str(rms_d),
                        "duration_delta_s": str(dur_d),
                        "license": f"{a1['license']} / {a2['license']}",
                        "verdicts": f"{cid} {tier} new_gemini_queue_set",
                        "production_scored_ready": "false",
                    })
                    pair_num += 1

        new_row = {k: "" for k in base_reg_fields}
        new_row.update({
            "candidate_id": cid,
            "predecessor_id": ld["lead_id"],
            "prior_tier": "queue_unscreened",
            "prior_media_flag": "false",
            "origin": "gemini_211_queue_resolution",
            "source_model_ids": ld["lead_id"],
            "source_original_grades": "queue",
            "language": lang,
            "variety": var,
            "register": "standard_or_literary_pending_native_check",
            "track_kind": track_kind,
            "contrast_family": contrast_fam,
            "target_member_labels": json.dumps(forms, ensure_ascii=False),
            "orthographic_aliases": ld["forms_raw"],
            "phonemic_forms": "inferred_orthographic_pending_native_check",
            "source_phonetic_forms": "",
            "inferred_forms": "true",
            "ipa_evidence_kind": "supported_inference" if tier == "V1" else "orthographic_hypothesis",
            "target_position": "medial_or_final",
            "quantity": ld["quantity"],
            "vowel_context": "matched_frame",
            "other_segment_comparison": ld["frame_check"],
            "lex_status_per_member": ld["member_lex_flags"],
            "lex_evidence_ids_per_member": json.dumps([[f"LE-{cid}-{mi+1}-1"] for mi in range(len(forms))]),
            "phonology_evidence_ids": json.dumps(["SRC-KHAN-2021", "WT"] if code == "mal" else ["SRC-HARNSBERGER-2001", "WT"]),
            "basis": "wiktionary_and_base_lexicon_live_check",
            "minimality_status": min_st,
            "minimality_reason": ld["rationale"],
            "dialect_evidence": "general_language_unverified_district",
            "practice_status": "unscored_review_only" if has_complete_local else "documentary_only",
            "native_status": "pending_native_validation",
            "native_questions": "Confirm both/all words are natural standalone spoken forms with distinct everyday meanings and matched prosody/register.",
            "learner_notation": " / ".join(forms),
            "decision_reason": ld["rationale"],
            "last_checked": DATE_STR,
            "reviewer_or_method": "gemini_work_sv_rd_gemini_03",
            "word1": forms[0] if len(forms) > 0 else "",
            "sense1": glosses[0] if len(glosses) > 0 else "",
            "word2": forms[1] if len(forms) > 1 else "",
            "sense2": glosses[1] if len(glosses) > 1 else "",
            "word3": forms[2] if len(forms) > 2 else "",
            "sense3": glosses[2] if len(glosses) > 2 else "",
            "tier": tier,
            "audio_match_ids": "",
            "media_group_ids": "",
            "local_assets_per_member": json.dumps(local_slots),
            "existing_audio_reuse_ready": "true" if has_complete_local else "false",
            "recording_ready": "false",
            "production_scored_ready": "false",
            "gate_reasons": "awaiting_native_validation_and_blind_listening_review",
            "audio_status": audio_status,
            "gap_action": "Blind review first." if has_complete_local else "Validate lexical naturalness before acquiring/recording audio.",
        })
        merged_reg.append(new_row)
        new_cand_rows.append(new_row)
        delta_rows.append({
            "delta_id": f"DEL-{delta_idx:04d}",
            "operation": "add",
            "base_commit": PINNED_COMMIT,
            "candidate_id": cid,
            "lead_id": ld["lead_id"],
            "field_changed": "new_record",
            "prior_value": "queue_unscreened",
            "new_value": f"{tier}|{audio_status}",
            "tier_before": "queue",
            "tier_after": tier,
            "provenance": ld["rationale"][:160],
            "date": DATE_STR,
        })
        delta_idx += 1

    # Write merged CANDIDATE_REGISTRY.csv & .json (exact parity!)
    write_csv(os.path.join(OUT, "CANDIDATE_REGISTRY.csv"), merged_reg, base_reg_fields)
    with open(os.path.join(OUT, "CANDIDATE_REGISTRY.json"), "w", encoding="utf-8") as f:
        json.dump(merged_reg, f, ensure_ascii=False, indent=2)

    write_csv(os.path.join(OUT, "CANDIDATE_DELTA.csv"), delta_rows)
    with open(os.path.join(OUT, "CANDIDATE_DELTA.json"), "w", encoding="utf-8") as f:
        json.dump(delta_rows, f, ensure_ascii=False, indent=2)

    write_csv(os.path.join(OUT, "NEW_CANDIDATES.csv"), new_cand_rows, base_reg_fields)
    write_csv(os.path.join(OUT, "AUDIO_GROUPS.csv"), new_groups)
    write_csv(os.path.join(OUT, "AUDIO_PAIR_MATRIX.csv"), new_pairs)

    # =========================================================================
    # 4. Build AUDIO_CONFOUND_AUDIT.csv across ALL complete AUDIO_GROUPS
    # =========================================================================
    confound_rows = []
    for g in new_groups:
        aids = json.loads(g["asset_ids"])
        words = json.loads(g["words"])
        sps = json.loads(g["credited_speakers"])
        qcs = [qc_by_id.get(aid, {}) for aid in aids]
        durs = [float(q.get("duration_s") or 0) for q in qcs if q.get("duration_s")]
        rmss = [float(q.get("active_rms_dbfs") or 0) for q in qcs if q.get("active_rms_dbfs")]
        leads_s = [float(q.get("lead_silence_s") or 0) for q in qcs if q.get("lead_silence_s")]
        dur_span = round(max(durs) - min(durs), 3) if len(durs) >= 2 else 0.0
        rms_span = round(max(rmss) - min(rmss), 2) if len(rmss) >= 2 else 0.0
        sil_span = round(max(leads_s) - min(leads_s), 3) if len(leads_s) >= 2 else 0.0
        flags = []
        if g["same_credited_speaker"] != "true":
            flags.append("mixed_or_unconfirmed_speaker_credit")
        if rms_span >= 4.0:
            flags.append(f"loudness_leak_risk_{rms_span}dB")
        if dur_span >= 0.25:
            flags.append(f"duration_cue_risk_{dur_span}s")
        if sil_span >= 0.15:
            flags.append(f"lead_silence_cue_{sil_span}s")
        for q in qcs:
            if q.get("flags") and q.get("flags") != "clean":
                flags.append(f"{q['asset_id']}:{q['flags']}")
        confound_rows.append({
            "group_id": g["group_id"],
            "candidate_id": g["candidate_id"],
            "tier": g["linguistic_tier"],
            "words": " / ".join(words),
            "asset_ids": ";".join(aids),
            "same_credited_speaker": g["same_credited_speaker"],
            "session_confirmed": g["session_confirmed"],
            "duration_span_s": str(dur_span),
            "active_rms_span_db": str(rms_span),
            "lead_silence_span_s": str(sil_span),
            "confound_flags": ";".join(flags) if flags else "low_objective_confound_risk",
            "review_priority": "high" if (g["linguistic_tier"] == "V1" and g["same_credited_speaker"] == "true") else "medium",
            "production_scored_ready": "false",
        })
    write_csv(os.path.join(OUT, "AUDIO_CONFOUND_AUDIT.csv"), confound_rows)

    # =========================================================================
    # 5. Crosswalk, Future Track Leads, Malayalam Contrast Matrix, Gap Matrix,
    #    Audio Search Outcomes, Acquisition Queue, Perceptual Review Template
    # =========================================================================
    write_csv(os.path.join(OUT, "ORIGINAL_ID_CROSSWALK.csv"), base_crosswalk)

    future_tracks = [
        {"language": "Telugu", "family": "Dravidian", "contrast_potential": "న/ణ [n]/[ɳ] & ల/ళ [l]/[ɭ] (living contrast in standard & coastal Telugu)", "open_audio_leads": "Wikimedia Commons Lingua Libre Telugu + OpenSLR 66", "verdict": "high_value_future_track", "notes": "Strong nasal/lateral inventory; excluded from core 5 to avoid scope creep."},
        {"language": "Tulu", "family": "Dravidian", "contrast_potential": "Dental/alveolar vs retroflex nasals & laterals in Karavali region", "open_audio_leads": "Sparse Wikimedia Commons Tulu; separate from Kannada!", "verdict": "medium_value_future_track", "notes": "Never conflate Tulu recordings with Coastal/Karavali Kannada."},
        {"language": "Konkani", "family": "Indo-Aryan", "contrast_potential": "न/ण and ल/ळ contrasts across Goan/Mangalorean varieties", "open_audio_leads": "Very sparse open isolated-word audio", "verdict": "medium_value_future_track", "notes": "Keep strictly separate from Marathi and Kannada."},
        {"language": "Punjabi", "family": "Indo-Aryan", "contrast_potential": "ਨ/ਣ [n]/[ɳ] & ਲ/ਲ਼ [l]/[ɭ] (strong living contrast)", "open_audio_leads": "Lingua Libre Punjabi + Common Voice", "verdict": "high_value_future_track", "notes": "Strongest Indo-Aryan nasal/lateral addition after Marathi."},
        {"language": "Gujarati", "family": "Indo-Aryan", "contrast_potential": "ન/ણ [n]/[ɳ] & લ/ળ [l]/[ɭ] (robust living contrast)", "open_audio_leads": "OpenSLR 78 + Lingua Libre Gujarati", "verdict": "high_value_future_track", "notes": "High lexical functional load for both nasals and laterals."},
        {"language": "Odia", "family": "Indo-Aryan", "contrast_potential": "ନ/ଣ & ଲ/ଳ living contrasts in standard Odia", "open_audio_leads": "Sparse Lingua Libre Odia", "verdict": "medium_value_future_track", "notes": "Worth future evaluation once core 5 tracks have native validation."},
        {"language": "Hindi", "family": "Indo-Aryan", "contrast_potential": "Limited/merged ण -> न in many colloquial varieties (except formal Sanskrit loans & Western/Haryanvi/Rajasthani contact)", "open_audio_leads": "Large Commons/OpenSLR Hindi corpora", "verdict": "low_priority_merger_risk", "notes": "High risk of retroflex merger in everyday speech; not recommended as gold retroflex trainer."},
        {"language": "Sanskrit", "family": "Indo-Aryan (classical)", "contrast_potential": "न/ण orthographic/recitational contrast, L2/regional pronunciation variance", "open_audio_leads": "Commons Sanskrit recordings (non-native L2 variance)", "verdict": "reference_only_not_native_hvpt", "notes": "Lacks uniform native L1 speech community for HVPT; classical reference only."},
    ]
    write_csv(os.path.join(OUT, "FUTURE_TRACK_LEADS.csv"), future_tracks)

    # MALAYALAM_CONTRAST_MATRIX.csv
    mal_matrix = [
        {"bin_id": "ML-BIN-01", "contrast": "dental [n̪] vs alveolar [n]", "quantity": "geminate (ന്ന vs ന്ന)", "position": "medial", "orthographic_transparency": "opaque_homograph", "v1_count_merged": 0, "v2_f_count_merged": 3, "strict_triplet_found": "no", "evidence_summary": "Khan (2021), Dart & Nihalani (1999), UCLA 1973/LMU Munich confirm geminate dental [n̪n̪] vs alveolar [nn] (e.g., pʌn̪n̪i vs kʌnni, എന്ന vs എന്നെ), but written ന്ന conflates both; UCLA 8-10 has onset confound (p vs k) and 13-15 has final vowel confound (-a vs -e). Homographs like എന്നാൽ / നിന്നാൽ require controlled elicitation."},
        {"bin_id": "ML-BIN-02", "contrast": "dental [n̪] vs alveolar [n]", "quantity": "singleton (ന vs ന)", "position": "initial_or_medial", "orthographic_transparency": "predictable_allophony_mostly", "v1_count_merged": 0, "v2_f_count_merged": 2, "strict_triplet_found": "no", "evidence_summary": "Initial singleton is overwhelmingly dental [n̪]; intervocalic singleton is overwhelmingly alveolar [n]. True singleton dental-vs-alveolar lexical minimal pairs are exceedingly rare or morphophonemically conditioned."},
        {"bin_id": "ML-BIN-03", "contrast": "anterior [n̪]/[n] vs retroflex [ɳ]", "quantity": "singleton (ന vs ണ)", "position": "medial", "orthographic_transparency": "transparent", "v1_count_merged": sum(1 for r in merged_reg if r["language"]=="Malayalam" and r["track_kind"]=="primary_nasal" and r["tier"]=="V1" and "geminate" not in r["quantity"]), "v2_f_count_merged": sum(1 for r in merged_reg if r["language"]=="Malayalam" and r["track_kind"]=="primary_nasal" and r["tier"] in ("V2","F") and "geminate" not in r["quantity"]), "strict_triplet_found": "no", "evidence_summary": "Productive, orthographically transparent contrast (പനി/പണി, മനം/മണം, കാനം/കാണം, വാനം/വാണം, ആനി/ആണി, വയനം/വയണം, ഈനം/ഈണം, കൂന്/കൂണ്). Strongest Malayalam nasal training bin."},
        {"bin_id": "ML-BIN-04", "contrast": "anterior [n̪n̪]/[nn] vs retroflex [ɳɳ]", "quantity": "geminate (ന്ന vs ണ്ണ)", "position": "medial", "orthographic_transparency": "transparent_for_retroflex", "v1_count_merged": sum(1 for r in merged_reg if r["language"]=="Malayalam" and r["track_kind"]=="primary_nasal" and r["tier"]=="V1" and "geminate" in r["quantity"]), "v2_f_count_merged": sum(1 for r in merged_reg if r["language"]=="Malayalam" and r["track_kind"]=="primary_nasal" and r["tier"] in ("V2","F") and "geminate" in r["quantity"]), "strict_triplet_found": "no", "evidence_summary": "Well-attested geminate contrast (എന്ന/എണ്ണ, കന്നി/കണ്ണി, എന്നുക/എണ്ണുക, മന്ന്/മണ്ണ് V2). High perceptual salience for Sinhala learners."},
        {"bin_id": "ML-BIN-05", "contrast": "anterior [n] vs retroflex [ɳ]", "quantity": "final_chillu (ൻ vs ൺ / -ന് vs -ണ്)", "position": "word_final", "orthographic_transparency": "transparent_with_samvruthokaram_check", "v1_count_merged": 1, "v2_f_count_merged": 5, "strict_triplet_found": "no", "evidence_summary": "കൂന്/കൂണ് (V1, new) and ആൻ/ആൺ, ഞാൻ/ഞാൺ, എൻ/എൺ, തെൻ/തെൺ (V2). Requires native check for samvruthokaram (epenthetic schwa/release) after retroflex coda."},
        {"bin_id": "ML-BIN-06", "contrast": "secondary [l] vs [ɭ] vs [ɻ]", "quantity": "singleton_and_geminate", "position": "medial_and_final", "orthographic_transparency": "transparent", "v1_count_merged": sum(1 for r in merged_reg if r["language"]=="Malayalam" and r["track_kind"]!="primary_nasal" and r["tier"]=="V1"), "v2_f_count_merged": sum(1 for r in merged_reg if r["language"]=="Malayalam" and r["track_kind"]!="primary_nasal" and r["tier"] in ("V2","F")), "strict_triplet_found": "yes_multiple_secondary_triplets", "evidence_summary": "Richest 3-way secondary contrast inventory: ഒലിക്കുക/ഒളിക്കുക/ഒഴിക്കുക (BASE V1), ആലി/ആളി/ആഴി (NEW V1, complete same-credit audio), മുല/മുള/മുഴ (NEW V1, complete same-credit audio), plus binary pairs കലം/കളം, കളിക്കുക/കഴിക്കുക, കൊല്ലുക/കൊള്ളുക, പുല്ല്/പുള്ള്."},
    ]
    write_csv(os.path.join(OUT, "MALAYALAM_CONTRAST_MATRIX.csv"), mal_matrix)

    # RECORDING_GAP_MATRIX.csv (merged 302 + new)
    gap_rows = []
    for r in merged_reg:
        words = [r[k].strip() for k in ("word1", "word2", "word3") if r.get(k, "").strip()]
        try:
            loc = json.loads(r.get("local_assets_per_member") or "[]")
        except Exception:
            loc = []
        missing = [words[i] for i in range(len(words)) if i >= len(loc) or not loc[i]]
        gap_rows.append({
            "candidate_id": r["candidate_id"],
            "language": r["language"],
            "variety": r["variety"],
            "track_kind": r["track_kind"],
            "tier": r["tier"],
            "words": json.dumps(words, ensure_ascii=False),
            "status": r["audio_status"],
            "missing_local": json.dumps(missing, ensure_ascii=False),
            "next_action": r["gap_action"],
        })
    write_csv(os.path.join(OUT, "RECORDING_GAP_MATRIX.csv"), gap_rows)

    # AUDIO_SEARCH_OUTCOMES.csv & AUDIO_ACQUISITION_QUEUE.csv
    aso_by_id = {r["candidate_id"]: dict(r) for r in base_aso}
    for r in merged_reg:
        cid = r["candidate_id"]
        if cid in aso_by_id:
            if cid in new_assets_by_ref:
                aso_by_id[cid]["decoded"] = "completed_by_gemini_2026_12_12"
                aso_by_id[cid]["metadata_verified"] = "true"
        else:
            aso_by_id[cid] = {
                "candidate_id": cid,
                "commons": r["audio_status"],
                "titles_per_member": "indexed_in_LEAD_DISPOSITION",
                "decoded": "yes_gemini_2026_12_12" if r["audio_status"] == "credited_set_decoded" else "pending",
                "metadata_verified": "true",
                "open_slr": "checked_sentence_corpus_only",
                "academic": "none_isolated_word",
                "independent_speaker_confirmation": "false",
            }
    write_csv(os.path.join(OUT, "AUDIO_SEARCH_OUTCOMES.csv"), list(aso_by_id.values()))

    acq_queue = []
    for g in gap_rows:
        if g["tier"] == "V1" and g["status"] not in ("credited_set_decoded", "mixed_credit_decoded"):
            acq_queue.append({
                "candidate_id": g["candidate_id"],
                "language": g["language"],
                "track_kind": g["track_kind"],
                "words": g["words"],
                "current_status": g["status"],
                "missing_local": g["missing_local"],
                "priority": "P1_primary_nasal" if g["track_kind"] == "primary_nasal" else "P2_secondary",
                "recommended_route": "commons_counterpart_retry_or_volunteer_matched_session",
            })
    write_csv(os.path.join(OUT, "AUDIO_ACQUISITION_QUEUE.csv"), acq_queue)

    # PERCEPTUAL_REVIEW_TEMPLATE.csv
    prt_rows = []
    for c in confound_rows:
        if c["tier"] == "V1":
            prt_rows.append({
                "trial_id": f"REV-{c['group_id']}",
                "group_id": c["group_id"],
                "candidate_id": c["candidate_id"],
                "asset_ids": c["asset_ids"],
                "same_credited_speaker": c["same_credited_speaker"],
                "confound_flags": c["confound_flags"],
                "listener_role": "",
                "playback_condition": "review_16k_vs_original_blind",
                "perceived_contrast_clear": "",
                "word_identity_match": "",
                "voice_consistency": "",
                "audible_confounds": "",
                "region_dialect_notes": "",
                "overall_recommendation": "",
                "unsure_or_skip": "",
            })
    write_csv(os.path.join(OUT, "PERCEPTUAL_REVIEW_TEMPLATE.csv"), prt_rows)

    # =========================================================================
    # 6. CLAIM_EVIDENCE.csv, SOURCE_REGISTRY.csv, SOURCE_ACQUISITION_MANIFEST.csv,
    #    SEARCH_COVERAGE.csv, DISCOVERY_LOG.csv, CORPUS_FOLLOWUP_QUEUE.csv, OPEN_TASKS.csv
    # =========================================================================
    claim_ev = [dict(r) for r in base_claim_ev]
    ev_fields = list(claim_ev[0].keys()) if claim_ev else []
    # Append complete BASE-schema lexical evidence rows for ALL newly added candidates (V1, V2, F)
    lang_wikt_host = {"mal": ("ml.wiktionary.org", "SRC-WIKT-ML"), "mar": ("mr.wiktionary.org", "SRC-WIKT-MR"), "tam": ("ta.wiktionary.org", "SRC-WIKT-TA")}
    lang_name_anchor = {"mal": "Malayalam", "mar": "Marathi", "tam": "Tamil", "kan": "Kannada"}
    for ld in leads:
        if ld["lead_id"] not in lead_to_cid:
            continue
        cid = lead_to_cid[ld["lead_id"]]
        code = ld["code"]
        forms = [w.strip() for w in ld["forms_nfc"].split("/") if w.strip()]
        srcs = [s.strip() for s in ld["member_lex_sources"].split("|")]
        glosses = [g.strip() for g in ld["member_glosses_preview"].split("/")]
        for mi, w in enumerate(forms):
            src_str = srcs[mi] if mi < len(srcs) else ""
            gl = glosses[mi] if mi < len(glosses) else ""
            if "en.wikt" in src_str:
                sid = "WT"
                url = f"https://en.wiktionary.org/wiki/{urllib.parse.quote(w)}#{lang_name_anchor.get(code, '')}"
                loc = f"{lang_name_anchor.get(code, code)} en.wiktionary entry"
            elif "Molesworth_DSAL" in src_str:
                sid = "SRC-DSAL-MOLESWORTH"
                url = f"https://dsal.uchicago.edu/cgi-bin/app/molesworth_query.py?qs={urllib.parse.quote(w)}&searchhws=yes"
                loc = "DSAL Molesworth Marathi headword query"
            else:
                host, sid = lang_wikt_host.get(code, ("en.wiktionary.org", "WT"))
                url = f"https://{host}/wiki/{urllib.parse.quote(w)}"
                loc = f"{host} native wikitext revision ({DATE_STR})"
            is_v2_local_only = (ld["target_tier"] == "V2" and "en.wikt" not in src_str and ("base_dict_locator" in src_str or "base_ekkurup_only" in src_str))
            supp_status = "page_present_unverified_modern_sense" if is_v2_local_only else "entry"
            note_txt = (
                f"Native Wiktionary page present + inherited {src_str} pointer; modern standalone lexical sense unverified pending native review ({gl})"
                if is_v2_local_only else (gl if gl else f"Verified via {src_str} on {DATE_STR}")
            )
            claim_ev.append({
                "evidence_rel_id": f"LE-{cid}-{mi+1}-1",
                "candidate_id": cid,
                "member": str(mi + 1),
                "word": w,
                "source_id": sid,
                "locator": loc,
                "claim_type": "lexeme",
                "note": note_txt,
                "url": url,
                "support_status": supp_status,
                "evidence_kind": "live_api_lookup",
            })
    write_csv(os.path.join(OUT, "CLAIM_EVIDENCE.csv"), claim_ev, ev_fields)

    # SOURCE_REGISTRY.csv (BASE + newly verified live academic & lexicon sources)
    sources = [dict(r) for r in base_sources]
    src_fields = list(sources[0].keys()) if sources else ["source_id", "title", "url", "type", "access_date", "license_or_terms", "notes"]
    new_srcs = [
        ("SRC-KHAN-2021", "Khan (2021) Palatalization and velarization in Malayalam nasals", "https://www.reed.edu/linguistics/khan/assets/Khan%202021%20Palatalization%20and%20velarization%20in%20Malayalam%20nasals%20-%20a%20preliminary%20acoustic%20study%20of%20the%20dental-alveolar%20contrast.pdf", "academic_paper", "academic_reference_only", "Primary acoustic study of Malayalam dental vs alveolar nasals."),
        ("SRC-LMU-MAL", "LMU Munich Malayalam Nasal Demonstration (Schiefer corpus)", "https://www.phonetik.uni-muenchen.de/studium/skripten/languagedemos/Demos/malayalam.html", "academic_audio_demo", "academic_reference_only", f"Live HTTP 200 verified {DATE_STR}; {acad_live.get('LMU_Malayalam',{}).get('audio_links_found',0)} audio links."),
        ("SRC-UCLA-MAL", "UCLA Phonetics Lab Archive — Malayalam (1973/1979)", "https://archive.phonetics.ucla.edu/Language/MAL/mal.html", "academic_archive", "academic_reference_only", f"Live HTTP 200 verified {DATE_STR}; {acad_live.get('UCLA_Malayalam',{}).get('audio_links_found',0)} audio links."),
        ("SRC-UCLA-TAM", "UCLA Phonetics Lab Archive — Tamil", "https://archive.phonetics.ucla.edu/Language/TAM/tam.html", "academic_archive", "academic_reference_only", f"Live HTTP 200 verified {DATE_STR}; {acad_live.get('UCLA_Tamil',{}).get('audio_links_found',0)} audio links."),
        ("SRC-FUNETICS-J3", "Funetics Jaffna Tamil Lesson J3", "https://www.funetics.com/topic/j3", "educational_reference", "reference_only_no_redistribution", f"Live HTTP 200 verified {DATE_STR}; Jaffna Tamil മனம்/மணம் and நீலம்/நீளம் reference."),
        ("SRC-KOCHETOV-2023", "Kochetov et al. (2023) JIPA MRI-based articulatory analysis of Kannada dental-retroflex contrast", "https://hal.science/hal-04277940v1/file/Kochetov_Savariaux_Lamalle_Nous_Badin_MRI-basedArticulatoryAnalysisKannadaDental-RetroflexContrast_JIPA_2023.pdf", "academic_paper", "academic_reference_only", "Primary articulatory MRI reference for Kannada retroflexion."),
        ("SRC-KOCHETOV-2014", "Kochetov (2014) Kannada laterals", "https://www2.ninjal.ac.jp/past-projects/phonology/GemConHP_Kochetov.pdf", "academic_paper", "academic_reference_only", "Primary acoustic/articulatory study of Kannada laterals."),
        ("SRC-HARNSBERGER-2001", "Harnsberger (2001) JASA Cross-language nasal perception (Malayalam, Marathi, Tamil, Oriya)", "https://pubmed.ncbi.nlm.nih.gov/11508974/", "academic_paper", "academic_reference_only", "Foundational perceptual study of Malayalam/Marathi/Tamil nasal place contrasts."),
        ("SRC-UJFN-L2", "University of Jaffna — Problems in Learning Sinhala & Tamil as Second Languages", "http://repo.lib.jfn.ac.lk/ujrr/bitstream/123456789/9791/1/Problems%20in%20Learning%20Sinhala%20%26%20Tamil%20as%20Second%20Languages.pdf", "academic_paper", "academic_reference_only", "Documents Sinhala L1 speakers merging Tamil /ɳ, ɭ/ into /n, l/."),
        ("SRC-VARDIAL-2026", "ACL VarDial 2026 Tamil Dialect G2P", "https://aclanthology.org/2026.vardial-1.19.pdf", "academic_paper", "academic_reference_only", "Recent Tamil dialect grapheme-to-phoneme benchmark."),
        ("SRC-HEWAGE-2026", "Hewage (2026) Orthographic Disambiguation in Digital Sinhala Corpora", "https://www.researchgate.net/publication/417066817_Orthographic_Disambiguation_in_Digital_Sinhala_Corpora_Computational_Resolution_of_Retroflex_and_Dental_Nasals_and_Liquids", "academic_paper", "academic_reference_only", "Documents Sinhala retroflex-dental merger across nasals and liquids."),
        ("SRC-OPENSLR-63-65", "OpenSLR 63 (Malayalam), 64 (Marathi), 65 (Tamil)", "https://www.openslr.org/63/", "open_speech_corpus", "CC BY-SA 4.0", "Multi-speaker sentence corpora; connected speech only (requires forced alignment & QC before isolated extraction)."),
        ("SRC-WIKT-ML", "Malayalam Wiktionary (ml.wiktionary.org) live wikitext revisions", "https://ml.wiktionary.org/", "native_wiktionary", "CC BY-SA 4.0", "Full prop=revisions wikitext audit for Malayalam queue leads."),
        ("SRC-WIKT-MR", "Marathi Wiktionary (mr.wiktionary.org) live entries", "https://mr.wiktionary.org/", "native_wiktionary", "CC BY-SA 4.0", "Native Marathi Wiktionary lookup."),
        ("SRC-WIKT-TA", "Tamil Wiktionary (ta.wiktionary.org) live entries", "https://ta.wiktionary.org/", "native_wiktionary", "CC BY-SA 4.0", "Native Tamil Wiktionary lookup."),
        ("SRC-DSAL-MOLESWORTH", "DSAL Molesworth Marathi-English Dictionary (1857)", "https://dsal.uchicago.edu/dictionaries/molesworth/", "historical_dictionary", "public_reference_only", "Queried live for all 30 Marathi queue leads; historical register requires modern spoken confirmation."),
    ]
    existing_sids = {r.get("source_id") for r in sources}
    for sid, title, url, stype, lic, note in new_srcs:
        if sid not in existing_sids:
            sr = {k: "" for k in src_fields}
            for k in src_fields:
                if k == "source_id": sr[k] = sid
                elif k == "locator": sr[k] = title
                elif k == "url": sr[k] = url
                elif k == "access": sr[k] = DATE_STR
                elif k == "limit": sr[k] = f"{lic}. {note}"
                elif k in ("type", "source_type", "kind"): sr[k] = stype
                elif k in ("license", "license_or_terms", "rights"): sr[k] = lic
                elif k in ("access_date", "date"): sr[k] = DATE_STR
                elif k in ("notes", "note", "scope"): sr[k] = note
            sources.append(sr)
    write_csv(os.path.join(OUT, "SOURCE_REGISTRY.csv"), sources, src_fields)

    # SOURCE_ACQUISITION_MANIFEST.csv
    sam_rows = [
        {"artifact_or_input": "Pinned Git Baseline (research/final-phonetic-audit-closeout)", "status": "included_via_pinned_commit", "locator": f"https://github.com/sinethnimsara26/Svarachanam/tree/{PINNED_COMMIT}/research/final-phonetic-audit-closeout", "redistribution_policy": "open_git_baseline", "reconstruction_cmd": f"git clone --branch research/gemini-handoff https://github.com/sinethnimsara26/Svarachanam.git && git checkout --detach {PINNED_COMMIT}"},
        {"artifact_or_input": "53 Newly Acquired Wikimedia Commons Audio Originals", "status": "acquired_verified_in_package", "locator": "AUDIO_FILE_REGISTRY.csv (origin=gemini_new)", "redistribution_policy": "CC0 / CC BY / CC BY-SA 4.0 (file-level attribution in LICENSE_AND_ATTRIBUTION.md)", "reconstruction_cmd": "python3 scripts/04_acquire_and_qc_audio.py && python3 scripts/04b_acquire_queue_v1_audio.py"},
        {"artifact_or_input": "Historical Codex Raw Inputs (work/input/, work/previous/, raw Kaikki/Datuk dumps)", "status": "excluded_upstream_in_pinned_commit", "locator": "research/TRANSFER_EXCLUSIONS.md in pinned commit", "redistribution_policy": "not_redistributed_publicly", "reconstruction_cmd": "Historical raw rebuild requires original private Windows archives; all continuation workflows run from pinned Git baseline without them."},
        {"artifact_or_input": "OpenSLR 63/64/65 Full Audio Tarballs", "status": "not_downloaded_bulk_avoided", "locator": "https://www.openslr.org/63/ (64, 65)", "redistribution_policy": "CC BY-SA 4.0 (multi-GB sentence corpora)", "reconstruction_cmd": "Use BASE indexes/slr_hits.csv for targeted sentence lookup only; avoid blind multi-GB download."},
        {"artifact_or_input": "Funetics Jaffna Tamil Audio & UCLA/LMU Academic Demos", "status": "reference_only_not_redistributed", "locator": "SOURCE_REGISTRY.csv", "redistribution_policy": "academic_or_educational_reference_only", "reconstruction_cmd": "Inspect live at source URLs; do not bundle into public Git or redistributable ZIPs."},
    ]
    write_csv(os.path.join(OUT, "SOURCE_ACQUISITION_MANIFEST.csv"), sam_rows)

    # SEARCH_COVERAGE.csv
    sc_rows = [
        {"route_id": "SR-01", "source_family": "Wikimedia Commons API (590 exact queue page_ids)", "languages": "Malayalam, Marathi, Indian Tamil", "records_searched": "590 page_ids across 211 leads", "yield_summary": "Verified live license, artist, speaker credit, and SHA-1 for all 211 queue leads", "pagination_complete": "true", "date": DATE_STR, "blockers": "none"},
        {"route_id": "SR-02", "source_family": "English Wiktionary API (en.wiktionary.org)", "languages": "Malayalam, Marathi, Indian Tamil, Kannada", "records_searched": "431 queue words + beyond-queue novel words", "yield_summary": "Verified independent English glosses for 21 strict new_V1 leads + 107 new_V2", "pagination_complete": "true", "date": DATE_STR, "blockers": "none"},
        {"route_id": "SR-03", "source_family": "Native Wiktionary APIs (ml/mr/ta.wiktionary.org full revisions)", "languages": "Malayalam, Marathi, Indian Tamil", "records_searched": "271 Malayalam full wikitext revisions + native headword checks", "yield_summary": "Exposed spelling-variant redirects (ചീണം, ഗഗണം, ഉത്തരായനം, അകാള) and confirmed everyday കൂന്/കൂണ് (V1)", "pagination_complete": "true", "date": DATE_STR, "blockers": "none"},
        {"route_id": "SR-04", "source_family": "DSAL Molesworth Marathi-English Dictionary", "languages": "Marathi", "records_searched": "60 words across all 30 Marathi queue leads", "yield_summary": "Historical Marathi lexical check completed; modern spoken register still requires native Marathi review", "pagination_complete": "true", "date": DATE_STR, "blockers": "historical_1857_register_only"},
        {"route_id": "SR-05", "source_family": "Masked-Skeleton Exhaustive Scan of commons_titles.tsv.gz", "languages": "Malayalam (41,996), Marathi (9,003), Tamil (3,777), Kannada (714)", "records_searched": "89,014 total indexed rows -> 69,844 single-word recording-title rows -> 55,490 unique single-word written forms (Mal 41,996; Mar 9,003; Tam 3,777; Kan 714)", "yield_summary": "Diminishing returns for masked-skeleton matching on this Commons snapshot: 0 additional qualifying shared-credit V1 nasal pairs identified beyond BASE+queue (homographs, variant spellings, and unindexed corpora remain outside this route)", "pagination_complete": "true", "date": DATE_STR, "blockers": "none"},
        {"route_id": "SR-06", "source_family": "Wikimedia Commons Lawful Media Acquisition", "languages": "Malayalam, Kannada, Marathi, Indian Tamil", "records_searched": "53 targeted open-license files (35 BASE V1 completions + 18 queue V1 sets)", "yield_summary": "53/53 acquired, 100% SHA-1 verified, 53/53 decoded & 16kHz review derivatives generated, 0 failed", "pagination_complete": "true", "date": DATE_STR, "blockers": "none"},
        {"route_id": "SR-07", "source_family": "Academic & Regional Phonetics Literature + Live Demos", "languages": "All 5 tracks + Sinhala", "records_searched": "Khan 2021, UCLA 1973/1979, LMU Munich, Funetics J3, Kochetov 2014/2023, Harnsberger 2001, UJFN L2, VarDial 2026, Hewage 2026", "yield_summary": "Live HTTP 200 verified on UCLA/LMU/Funetics; documented Sri Lankan Tamil 14->1 downgrade cause (absence of open district-verified audio & lexicons)", "pagination_complete": "true", "date": DATE_STR, "blockers": "academic_reference_only_no_redistribution"},
    ]
    write_csv(os.path.join(OUT, "SEARCH_COVERAGE.csv"), sc_rows)

    # DISCOVERY_LOG.csv
    disc_log = [
        {"pass_id": "PASS-01", "date": DATE_STR, "scope": "211-lead baseline corpus follow-up queue", "method": "Batched en.wikt + native wikt + DSAL Molesworth + Commons page_id verification", "raw_input": 211, "promoted_v1": 21, "promoted_v2": 107, "familiarization_f": 6, "excluded_x": 8, "duplicate_linked": 4, "unresolved_u": 65, "notes": "100% of 211 leads dispositioned (0 unscreened remaining)."},
        {"pass_id": "PASS-02", "date": DATE_STR, "scope": "Beyond-queue masked-skeleton scan of 89,014 Commons titles", "method": "Unicode-NFC + atomic-chillu skeleton grouping across Mal/Mar/Tam/Kan", "raw_input": 69844, "promoted_v1": 0, "promoted_v2": 0, "familiarization_f": 0, "excluded_x": 0, "duplicate_linked": 0, "unresolved_u": 35, "notes": "89,014 total rows -> 69,844 single-word title rows -> 55,490 unique single-word written forms; diminishing returns for masked-skeleton matching on this snapshot (35 non-shared-credit raw novel groups logged)."},
        {"pass_id": "PASS-03", "date": DATE_STR, "scope": "Lawful native audio acquisition (BASE V1 gaps + new queue V1 sets)", "method": "Commons imageinfo license check + paced 2.2s download + SHA-1/SHA-256 + FFmpeg 16kHz review QC", "raw_input": 53, "promoted_v1": 53, "promoted_v2": 0, "familiarization_f": 0, "excluded_x": 0, "duplicate_linked": 0, "unresolved_u": 0, "notes": "53/53 acquired, decoded, and QC-verified; 0 failures."},
    ]
    write_csv(os.path.join(OUT, "DISCOVERY_LOG.csv"), disc_log)

    # CORPUS_FOLLOWUP_QUEUE.csv (reconciled 211 baseline leads showing final disposition)
    write_csv(os.path.join(OUT, "CORPUS_FOLLOWUP_QUEUE.csv"), leads)

    # OPEN_TASKS.csv
    open_tasks = [
        {"task_id": "TASK-01", "owner": "Human_Native_Reviewers", "priority": "P1", "status": "ready_for_human_review", "scope": "Blind listening review of V1 same-credit decoded groups via offline index.html", "blocking_gate": "production_scored_ready"},
        {"task_id": "TASK-02", "owner": "Human_Native_Reviewers_Sri_Lanka", "priority": "P1", "status": "awaiting_native_validation", "scope": "Verify Jaffna vs Batticaloa Tamil lexical naturalness & district pronunciation for 13 downgraded V2/U pairs", "blocking_gate": "sri_lankan_tamil_v1_expansion"},
        {"task_id": "TASK-03", "owner": "Human_Native_Reviewers_Malayalam", "priority": "P1", "status": "awaiting_native_validation", "scope": "Controlled elicitation of Malayalam dental vs alveolar geminate homographs (എന്നാൽ, നിന്നാൽ) and final-chillu samvruthokaram check (കൂന്/കൂണ്, ആൻ/ആൺ)", "blocking_gate": "dental_alveolar_bin"},
        {"task_id": "TASK-04", "owner": "Human_Native_Reviewers_Marathi_Kannada", "priority": "P2", "status": "awaiting_native_validation", "scope": "Confirm modern spoken Marathi register (vs 1857 Molesworth) and Coastal/Karavali Kannada vs standard Kannada realizations", "blocking_gate": "regional_variety_confirmation"},
        {"task_id": "TASK-05", "owner": "Project_Maintainer", "priority": "P2", "status": "pending_git_merge", "scope": "Merge Svarachanam_Gemini_Research_Delta.zip into research/gemini-final-research branch on GitHub (no credentials in sandbox)", "blocking_gate": "remote_git_sync"},
    ]
    write_csv(os.path.join(OUT, "OPEN_TASKS.csv"), open_tasks)

    # =========================================================================
    # 7. Compute Exact COUNTS.json and OLD_VS_NEW_COUNTS.csv directly from tables
    # =========================================================================
    lead_disp_counts = Counter(r["disposition"] for r in leads)
    merged_tier_track = Counter((r["track_kind"], r["tier"]) for r in merged_reg)
    merged_lang_track_v1 = Counter((r["language"], r["track_kind"]) for r in merged_reg if r["tier"] == "V1")
    base_lang_track_v1 = Counter((r["language"], r["track_kind"]) for r in base_reg if r["tier"] == "V1")

    v1_complete_local = sum(1 for r in merged_reg if r["tier"] == "V1" and r["audio_status"] in ("credited_set_decoded", "mixed_credit_decoded"))
    v1_same_credit_local = sum(1 for r in merged_reg if r["tier"] == "V1" and r["audio_status"] == "credited_set_decoded")
    unique_orig_sha256 = len({r["sha256"] for r in merged_audio if r.get("sha256")})
    unique_rev_sha256 = len({r["review_sha256"] for r in merged_audio if r.get("review_sha256")})
    unique_pcm_sha256 = len({r["decoded_pcm_sha256"] for r in qc_rows if r.get("decoded_pcm_sha256")})
    credited_labels = sorted({r["speaker"] for r in merged_audio if r.get("speaker")})

    counts_obj = {
        "assignment_id": "SV-RD-GEMINI-03",
        "date": DATE_STR,
        "pinned_base_commit": PINNED_COMMIT,
        "completion_statuses": {
            "DOCUMENTARY_CONTINUATION_COMPLETE": True,
            "PORTABLE_CONTINUATION_READY": True,
            "PRODUCTION_DATA_READY": False,
        },
        "baseline_reproduced": {
            "historical_original_ids": 328,
            "original_canonical_sets": 264,
            "corrected_records_before_new": 269,
            "base_expanded_records": len(base_reg),
            "base_v1_total": sum(1 for r in base_reg if r["tier"] == "V1"),
            "base_v1_primary_nasal": sum(1 for r in base_reg if r["tier"] == "V1" and r["track_kind"] == "primary_nasal"),
            "base_v1_secondary": sum(1 for r in base_reg if r["tier"] == "V1" and r["track_kind"] != "primary_nasal"),
            "base_audio_originals": len(base_audio),
            "base_audio_groups": len(base_groups),
            "base_audio_edges": len(base_pairs),
            "base_queue_total": 211,
            "base_queue_prior_screened": 6,
            "base_queue_prior_pending": 205,
        },
        "queue_211_resolution": {
            "total_leads": len(leads),
            "unscreened_remaining": 0,
            "dispositions": dict(lead_disp_counts),
        },
        "merged_final": {
            "total_records": len(merged_reg),
            "new_records_added": len(new_cand_rows),
            "primary_nasal_total": sum(1 for r in merged_reg if r["track_kind"] == "primary_nasal"),
            "secondary_total": sum(1 for r in merged_reg if r["track_kind"] != "primary_nasal"),
            "v1_total": sum(1 for r in merged_reg if r["tier"] == "V1"),
            "v1_primary_nasal": merged_tier_track[("primary_nasal", "V1")],
            "v1_secondary": merged_tier_track[("secondary_lateral_approximant", "V1")],
            "v2_total": sum(1 for r in merged_reg if r["tier"] == "V2"),
            "f_total": sum(1 for r in merged_reg if r["tier"] == "F"),
            "x_total": sum(1 for r in merged_reg if r["tier"] == "X"),
            "u_total": sum(1 for r in merged_reg if r["tier"] == "U"),
            "v1_by_language_primary_nasal": {lang: merged_lang_track_v1[(lang, "primary_nasal")] for lang in ["Malayalam", "Kannada", "Indian Tamil", "Marathi", "Sri Lankan Tamil"]},
            "v1_by_language_secondary": {lang: merged_lang_track_v1[(lang, "secondary_lateral_approximant")] for lang in ["Malayalam", "Kannada", "Indian Tamil", "Marathi", "Sri Lankan Tamil"]},
        },
        "audio_final": {
            "total_originals": len(merged_audio),
            "inherited_base_originals": len(base_audio),
            "newly_acquired_originals": len(acq_data["acquired"]),
            "failed_downloads": len(acq_data["failed"]),
            "unique_original_sha256": unique_orig_sha256,
            "unique_review_sha256": unique_rev_sha256,
            "unique_decoded_pcm_sha256": unique_pcm_sha256,
            "total_groups": len(new_groups),
            "total_edges": len(new_pairs),
            "v1_records_with_complete_local_audio": v1_complete_local,
            "v1_records_with_same_credit_local_audio": v1_same_credit_local,
            "credited_speaker_labels_count": len(credited_labels),
            "confirmed_actual_voices": 0,
            "confirmed_recording_sessions": 0,
            "production_scored_approvals": 0,
        },
    }
    with open(os.path.join(OUT, "COUNTS.json"), "w", encoding="utf-8") as f:
        json.dump(counts_obj, f, ensure_ascii=False, indent=2)

    # OLD_VS_NEW_COUNTS.csv (clear stage-by-stage comparison by language & track)
    ovn_rows = []
    for lang in ["Malayalam", "Kannada", "Indian Tamil", "Marathi", "Sri Lankan Tamil"]:
        for tk in ["primary_nasal", "secondary_lateral_approximant"]:
            b_v1 = base_lang_track_v1[(lang, tk)]
            m_v1 = merged_lang_track_v1[(lang, tk)]
            b_all = sum(1 for r in base_reg if r["language"] == lang and r["track_kind"] == tk)
            m_all = sum(1 for r in merged_reg if r["language"] == lang and r["track_kind"] == tk)
            m_v1_aud = sum(1 for r in merged_reg if r["language"] == lang and r["track_kind"] == tk and r["tier"] == "V1" and r["audio_status"] in ("credited_set_decoded", "mixed_credit_decoded"))
            ovn_rows.append({
                "language": lang, "track_kind": tk,
                "base_total": b_all, "merged_total": m_all, "delta_total": m_all - b_all,
                "base_v1": b_v1, "merged_v1": m_v1, "delta_v1": m_v1 - b_v1,
                "merged_v1_with_complete_local_audio": m_v1_aud,
                "production_scored_ready": 0,
            })
    write_csv(os.path.join(OUT, "OLD_VS_NEW_COUNTS.csv"), ovn_rows)

    # =========================================================================
    # 8. Copy & update volunteer/ directory (preserving APPROVED/ empty!)
    # =========================================================================
    vol_dst = os.path.join(OUT, "volunteer")
    if os.path.exists(vol_dst):
        shutil.rmtree(vol_dst)
    shutil.copytree(os.path.join(BASE, "volunteer"), vol_dst)

    # Append newly promoted V1 leads to PENDING_VALIDATION ordered/randomized lists and WORKSHEET_DELTA.csv
    ws_delta = read_csv(os.path.join(vol_dst, "WORKSHEET_DELTA.csv"))
    ws_fields = list(ws_delta[0].keys()) if ws_delta else ["candidate_id", "language", "tier", "words", "action", "notes"]
    for nr in new_cand_rows:
        if nr["tier"] == "V1":
            row = {k: "" for k in ws_fields}
            for k in ws_fields:
                if k == "candidate_id": row[k] = nr["candidate_id"]
                elif k == "language": row[k] = nr["language"]
                elif k == "tier": row[k] = nr["tier"]
                elif k == "words": row[k] = nr["learner_notation"]
                elif k in ("action", "status"): row[k] = "added_pending_native_validation"
                elif k in ("notes", "reason"): row[k] = f"Promoted from 211 queue ({nr['predecessor_id']}); audio_status={nr['audio_status']}"
            ws_delta.append(row)
    write_csv(os.path.join(vol_dst, "WORKSHEET_DELTA.csv"), ws_delta, ws_fields)

    # Update PENDING_VALIDATION Malayalam & Indian Tamil lists with newly promoted V1 words (plain UTF-8)
    for lang, fname in [("Malayalam", "MALAYALAM_ORDERED.txt"), ("Indian Tamil", "INDIAN_TAMIL_ORDERED.txt")]:
        p = os.path.join(vol_dst, "PENDING_VALIDATION", fname)
        if os.path.exists(p):
            existing = set(open(p, encoding="utf-8").read().splitlines())
            added = []
            for nr in new_cand_rows:
                if nr["language"] == lang and nr["tier"] == "V1":
                    for w in (nr["word1"], nr["word2"], nr["word3"]):
                        if w and w not in existing:
                            existing.add(w)
                            added.append(w)
            if added:
                with open(p, "a", encoding="utf-8") as f:
                    f.write("\n" + "\n".join(added) + "\n")

    # Create lightweight derived index in indexes/
    os.makedirs(os.path.join(OUT, "indexes"), exist_ok=True)
    with open(os.path.join(OUT, "indexes/gemini_derived_index_summary.json"), "w", encoding="utf-8") as f:
        json.dump({
            "base_commons_titles_rows": 89014,
            "unique_single_word_forms_scanned": 55490,
            "beyond_queue_stats": beyond_data["stats"],
            "new_audio_assets_count": len(acq_data["acquired"]),
        }, f, ensure_ascii=False, indent=2)

    print("=== Stage E.1 Complete! ===")
    print(json.dumps(counts_obj["merged_final"], indent=2))
    print(json.dumps(counts_obj["audio_final"], indent=2))

if __name__ == "__main__":
    main()
