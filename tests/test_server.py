import io
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import server

class Response(io.BytesIO):
    def __enter__(self): return self
    def __exit__(self, *args): self.close()

class ServiceTests(unittest.TestCase):
    def setUp(self): server.CACHE.clear()

    def test_history_adjustment_and_cache(self):
        item={'meta': {'currency':'USD','symbol':'TEST','exchangeTimezoneName':'UTC'},
              'timestamp':[1704067200+86400*i for i in range(32)],
              'indicators': {'quote':[{'close':[100]*32}], 'adjclose':[{'adjclose':[50]*31+[100]}]}}
        raw=json.dumps({'chart':{'result':[item]}}).encode()
        with patch('server.urllib.request.urlopen', side_effect=lambda *a,**k: Response(raw)) as fetch:
            first=server.get_history('TEST');second=server.get_history('TEST')
            self.assertEqual(fetch.call_count,1)
            self.assertEqual(first,second)
            self.assertEqual(first['rows'][0]['close'],50)
            self.assertEqual(first['rows'][-1]['close'],100)

    def test_rejects_invalid_symbols(self):
        for bad in ['../../etc/passwd', '', 'A&B', 'x'*21]:
            with self.assertRaises(ValueError): server.get_history(bad)

    def test_missing_adjusted_data(self):
        item={'meta': {},'timestamp': [], 'indicators': {'quote':[{'close':[]} ]}}
        raw=json.dumps({'chart':{'result':[item]}}).encode()
        with patch('server.urllib.request.urlopen', return_value=Response(raw)):
            with self.assertRaisesRegex(ValueError,'Adjusted'): server.get_history('AAPL')

if __name__=='__main__': unittest.main()
