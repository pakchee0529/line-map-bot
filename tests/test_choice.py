import unittest
from line_flex_builder import build_flex_payload

def actions(**opts):
    sample=dict(status='unresolved',title='見本線13',suggestion_text='見本線13E1',
                candidates=['見本線13E1','見本線13W1','見本線13N1','見本線13S1'])
    sample.update(opts)
    result=build_flex_payload({'cards':[sample]})
    return [x['action'] for x in result['contents']['footer']['contents']]

class TestChoice(unittest.TestCase):
    def test_branch_candidates(self):
        out=actions()
        self.assertEqual([a['text'] for a in out],['見本線13E1','見本線13W1','見本線13N1'])
        self.assertTrue(all(a['type']=='message' and a['text']==a['label'] for a in out))
    def test_skip_clipped_or_duplicate(self):
        self.assertEqual([a['text'] for a in actions(candidates=['見本線13E1',None,'','見本線13W1','長'*21,'見本\n線'])],['見本線13E1','見本線13W1'])
    def test_long_suggestion_never_truncated(self):
        for n in (125,302):
            value='見本線'+'1'*n+'E1'
            card=dict(status='unresolved',title='見本線',suggestion_text=value,secondary_url='javascript:invalid')
            msg=build_flex_payload({'cards':[card]})['contents']
            if n==125:
                self.assertIn('候補　'+value,[b.get('text') for b in msg['body']['contents']])
                self.assertEqual(msg['footer']['contents'][0]['action']['text'],value)
            else:self.assertNotIn('footer',msg)
    def test_filtered_choices_keep_name_visible(self):
        msg=build_flex_payload({'cards':[dict(status='unresolved',title='見本線13',suggestion_text='見本線13E1',candidates=['見本線13E1','長'*24,'見本線13E1'])]})
        self.assertIn('候補　見本線13E1',[b.get('text') for b in msg['contents']['body']['contents']])
    def test_keep_single_action_and_map_priority(self):
        msg=build_flex_payload({'cards':[dict(status='unresolved',title='見本線13',suggestion_text='見本線13E1')]})
        self.assertIn('候補　見本線13E1',[b.get('text') for b in msg['contents']['body']['contents']])
        self.assertEqual(actions(candidates=['見本線13E1'])[0]['label'],'候補を検索')
        self.assertEqual([a['type'] for a in actions(secondary_url='https://example.com/other')],['uri'])
