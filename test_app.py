import unittest
from unittest.mock import patch,Mock
from chatbot import respond,llm_rank

class LibraryTests(unittest.TestCase):
    def test_python(self):
        text,_,ids,mode=respond('Suggest Python books for beginners.',use_ai=False)
        self.assertEqual(ids,['B001','B002','B003']); self.assertIn('Offline',mode)
    def test_author(self):
        self.assertEqual(respond('Find books written by Eric Matthes.',use_ai=False)[2],['B001'])
    def test_ai(self):
        self.assertEqual(set(respond('Recommend books about artificial intelligence.',use_ai=False)[2]),{'B007','B008','B009'})
    def test_available(self):
        text,_,ids,_=respond('Show available machine learning books.',use_ai=False)
        self.assertTrue(ids); self.assertNotIn('B010',ids); self.assertNotIn('Issued',text)
    def test_title(self):
        text,_,ids,_=respond('Where can I find Effective Java?',use_ai=False)
        self.assertEqual(ids,['B016']);self.assertIn('Shelf C4',text)
    def test_no_match(self):
        self.assertEqual(respond('Suggest books about medieval pottery.',use_ai=False)[2],[])
    def test_followup(self):
        _,context,_,_=respond('Recommend Python books.',use_ai=False)
        _,_,ids,_=respond('Which of these is best for beginners?',context,use_ai=False)
        self.assertEqual(ids,['B001','B002','B003'])
    def test_llm_validation(self):
        with patch.dict('os.environ',{'GROQ_API_KEY':'test-not-real'}),patch('chatbot.requests.post') as post:
            post.return_value=Mock();post.return_value.json.return_value={'choices':[{'message':{'content':'{"recommendations":[{"book_id":"FAKE","reason":"fake"},{"book_id":"B001","reason":"Practice Python"}]}'}}]}
            _,_,ids,mode=respond('Python Crash Course',use_ai=True)
            self.assertEqual(ids,['B001']);self.assertIn('Live LLM',mode)
if __name__=='__main__': unittest.main(verbosity=2)
