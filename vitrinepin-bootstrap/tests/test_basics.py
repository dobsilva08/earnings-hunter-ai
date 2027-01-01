import unittest
from vitrinepin.affiliates import validate_affiliate_url
from vitrinepin.scoring import score_product

class AffiliateValidationTests(unittest.TestCase):
    def test_official_domain_shape(self):
        self.assertTrue(validate_affiliate_url("https://www.mercadolivre.com.br/p/MLB123"))
        self.assertTrue(validate_affiliate_url("https://www.mercadolibre.com/item/123"))

    def test_rejects_unrelated_and_insecure_domains(self):
        self.assertFalse(validate_affiliate_url("http://mercadolivre.com.br/item"))
        self.assertFalse(validate_affiliate_url("https://mercadolivre.com.br.attacker.example/item"))
        self.assertFalse(validate_affiliate_url("https://example.com/item"))

class ProductScoringTests(unittest.TestCase):
    def test_full_metadata_scores_90(self):
        item = {"thumbnail": "image", "price": 100, "permalink": "url", "sold_quantity": 5, "category_id": "cat"}
        self.assertEqual(score_product(item), 90)

    def test_empty_metadata_scores_30(self):
        self.assertEqual(score_product({}), 30)

if __name__ == "__main__":
    unittest.main()
