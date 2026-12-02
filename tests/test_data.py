import unittest
from unittest.mock import patch, Mock
import requests
from data import transform, fetch, API_URL

class DataTests(unittest.TestCase):
    def setUp(self):
        self.payload={'source':'gtatown.com','rows':[
            {'name':'Test A','class':'Sports','maker':'Test Brand','price':100,'speed':7,'url':'/vehicles/test-a'},
            {'name':'Test B','class':{'name':'SUV'},'manufacturer':{'name':'Test Brand 2'},'stats':{'speed':5},'spoiler':True,'url':'https://gtatown.com/vehicles/test-b'},
            {'name':'Test A','class':'Sports','maker':'Test Brand','price':100},
            {'name':'Test C','class':'Sports','maker':'Test Brand','price':'invalid','url':'javascript:alert(1)'},
        ]}
    def test_transform(self):
        df,r=transform(self.payload)
        self.assertEqual(len(df),3)
        self.assertEqual(r['filas_json'],4)
        self.assertEqual(df.loc[1,'Clase'],'SUV')
        self.assertEqual(df.loc[1,'Velocidad'],5)
        self.assertTrue(df.loc[1,'Spoiler'])
        self.assertIsNone(df.loc[2,'Data: GTA Town'])
        self.assertTrue(df['Precio'].isna().iloc[2])
    def test_direct_array(self):
        self.assertEqual(len(transform(self.payload['rows'])[0]),3)
    def test_invalid_schema(self):
        with self.assertRaises(ValueError): transform({'message':'Error'})
    def test_missing_class(self):
        with self.assertRaises(ValueError): transform([{'name':'x','maker':'y'}])
    @patch('data.requests.get')
    def test_get(self,get):
        response=Mock(); response.json.return_value=self.payload; get.return_value=response
        (df,_),timestamp=fetch()
        self.assertEqual(len(df),3)
        self.assertIsNotNone(timestamp.tzinfo)
        self.assertEqual(get.call_args.args[0],API_URL)
        response.raise_for_status.assert_called_once()
    @patch('data.requests.get', side_effect=requests.Timeout('test'))
    def test_timeout(self,get):
        with self.assertRaises(requests.Timeout): fetch()

if __name__=='__main__': unittest.main()
