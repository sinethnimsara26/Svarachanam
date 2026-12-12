import sys,unittest,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from link import *
class Closeout(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(normalize('ന്\u200d'),normalize('ൻ'))
        self.assertNotEqual(normalize('കാണ'),normalize('കണ'))
        self.assertNotEqual(normalize('കണി'),normalize('കണ്ണി'))
    def test_exact_media_and_negative_fixtures(self):
        files=read(out/'AUDIO_FILE_REGISTRY.csv')
        edges=read(out/'AUDIO_PAIR_MATRIX.csv')
        byid={a['asset_id']:a for a in files}
        edge=next(e for e in edges if e['audio_match_id']=='AM-028')
        pair=[byid[i] for i in json.loads(edge['asset_ids'])]
        words=json.loads(edge['words'])
        if not media_allowed(pair,words):pair.reverse()
        self.assertTrue(media_allowed(pair,words))
        self.assertFalse(media_allowed(pair,words[::-1]))
        self.assertFalse(media_allowed([pair[0],pair[0]],words))
        for field in ['speaker','license_url','sha256']:
            self.assertFalse(media_allowed([dict(pair[0],**{field:''}),pair[1]],words))
        self.assertTrue(any('Booradleyp'==a['uploader'] and not a['speaker'] for a in files))
    def test_release_gates(self):
        all_yes={k:True for k in 'project_speaker variety meaning standalone consent token_minimality actual_voice session_or_controls technical_pass blind_listener app_rights label_check'.split()}
        row=dict(tier='V1',minimality_status='supported_inference',existing_audio_reuse_ready=True)
        self.assertEqual(release(row,all_yes),(True,True))
        for key in all_yes:self.assertFalse(release(row,dict(all_yes,**{key:False}))[1],key)
        for t in ['F','X','U','V2']:self.assertEqual(release(dict(row,tier=t),all_yes),(False,False))
        self.assertFalse(release(dict(row,minimality_status='near_minimal'),all_yes)[1])
    def test_evidence_and_gaps(self):
        registry=load(out/'CANDIDATE_REGISTRY.json')
        ev={r['evidence_rel_id']:r for r in read(out/'CLAIM_EVIDENCE.csv')}
        self.assertEqual(len({r['predecessor_id'] for r in registry if r['origin']!='discovery' and r['language']=='Malayalam' and r['track_kind']=='primary_nasal'}),41)
        self.assertEqual({r['candidate_id'] for r in registry},{r['candidate_id'] for r in read(out/'RECORDING_GAP_MATRIX.csv')})
        for r in registry:
            if r['tier']=='V1':
                words,_=label_forms(r)
                self.assertEqual(len(words),len(r['lex_evidence_ids_per_member']))
                for j,refs in enumerate(r['lex_evidence_ids_per_member'],1):
                    self.assertTrue(refs)
                    self.assertTrue(all(ev[i]['candidate_id']==r['candidate_id'] and int(ev[i]['member'])==j for i in refs))
                self.assertTrue(r['phonology_evidence_ids'])
if __name__=='__main__':unittest.main()

