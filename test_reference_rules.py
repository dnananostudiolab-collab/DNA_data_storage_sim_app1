import unittest, random
from itertools import product
from reference_rules import B_TABLES, ORIGINAL_B_TABLES, B4_TABLES, P8_TABLES, CORRECTIONS
from dna_mapping import encode_bytes_to_dna, decode_dna_with_mapping
from dna_codec import longest_homopolymer, encode_bits_to_dna, decode_p8_bits
from config import MAPPING_OPTIONS

class RuleTests(unittest.TestCase):
    def test_tables(self):
        all_d = {a+b for a,b in product('ACGT',repeat=2)}
        for name,table in B_TABLES.items():
            for prev,row in table.items():
                expected = {d for d in all_d if (name!='R2_B15' or d!=prev[-1]*2) and (name not in ('R1_B12','R0_B9') or d[0]!=d[1]) and (name not in ('R1_B12_V2','R0_B9') or d[0]!=prev[-1])}
                self.assertEqual(set(row),expected)
                self.assertEqual(len(row),len(expected))
        self.assertEqual([(n,s,i,o,B_TABLES[n][s][i]) for n,t in ORIGINAL_B_TABLES.items() for s,row in t.items() for i,o in enumerate(row) if o!=B_TABLES[n][s][i]], CORRECTIONS)
        for table in B4_TABLES.values():
            for row in table.values():self.assertEqual(set(row),set('ACGT'))
        for name,table in P8_TABLES.items():
            for row in table:
                self.assertEqual(len(row),16)
                self.assertEqual(len(set(row)),16 if name=='RINF_P8' else 12)
    def test_roundtrip(self):
        samples=[bytes([i]) for i in range(256)]+[b'\x00'*20,b'\xff'*20,b'\x00\x01\x02',random.Random(4).randbytes(1024)]
        limits={'R2_B15':3,'R1_B12':2,'R1_B12_V2':2,'R0_B9':1}
        for name in MAPPING_OPTIONS:
            if name=='R1_P8':continue
            for data in samples:
                dna,_,meta=encode_bytes_to_dna(data,name)
                decoded,_,_=decode_dna_with_mapping(dna,name,meta)
                self.assertEqual(data,decoded,name)
                if name in limits:self.assertLessEqual(longest_homopolymer(dna),limits[name])
    def test_examples(self):
        data=bytes.fromhex('eb46')
        self.assertEqual(encode_bytes_to_dna(data,'RINF_P8')[0],'AGTGCGCT')
        self.assertEqual(encode_bytes_to_dna(data,'R1_P8')[0],'CGGAAGAG')
        with self.assertRaises(ValueError):decode_p8_bits('CGGAAGAG','R1_P8')
        bits,meta=decode_p8_bits('CGGAAGAG','R1_P8',allow_lossy=True)
        self.assertEqual(meta['ambiguous_dimers'],2)
        self.assertIn(bits,['1110101101000101','1110101101000110','1110101101010101','1110101101010110'])
        self.assertEqual(encode_bits_to_dna('1111111111','RINF_B16',whiten=False,prepend_one=False)[0],'TGGGGT')
    def test_fast_b16(self):
        for data in [b'',b'\x00\xff',bytes(range(256))]:
            self.assertEqual(encode_bytes_to_dna(data,'RINF_B16')[0],encode_bits_to_dna(''.join(f'{b:08b}' for b in data),'RINF_B16',whiten=False)[0])

if __name__=='__main__':unittest.main()
