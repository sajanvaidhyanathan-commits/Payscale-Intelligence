import unittest
from app import app, db, User, Quote

from werkzeug.security import generate_password_hash

import os

class PricingTestCase(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test.db'
        app.config['WTF_CSRF_ENABLED'] = False
        self.app = app.test_client()
        
        with app.app_context():
            db.create_all()
            hashed_pw = generate_password_hash('password')
            user = User(username='test', password=hashed_pw)
            db.session.add(user)
            db.session.commit()
            
    def tearDown(self):
        with app.app_context():
            db.session.remove()
            db.drop_all()
        if os.path.exists('test.db'):
            os.remove('test.db')
            
    def login(self):
        return self.app.post('/login', data=dict(
            username='test',
            password='password'
        ), follow_redirects=True)

    def test_pricing_logic_small(self):
        """
        Test Case 1 (Small): 
        5k units (Tier 1 @ $1) = $5000
        1 Seat ($20) = $20
        Total Recurring Mo = $5020
        ARR = $60,240
        Support (10%) = $6,024
        Imp = $10,000
        Term = 1 Year
        
        TCV = (ARR + Support) * 1 + Imp
        TCV = 66,264 * 1 + 10,000 = 76,264
        """
        self.login()
        rv = self.app.post('/calculate', data=dict(
            customer_name="Small Client",
            volume=5000,
            seats=1,
            years=1,
            discount=0
        ), follow_redirects=True)
        
        with app.app_context():
            quote = Quote.query.filter_by(customer_name="Small Client").first()
            self.assertIsNotNone(quote)
            self.assertAlmostEqual(quote.total_tcv, 76264.0, places=2)
            breakdown = quote.breakdown
            self.assertEqual(breakdown['consumption_monthly'], 5000.0)
            self.assertEqual(breakdown['seats_monthly'], 20.0)

    def test_pricing_logic_tiered(self):
        """
        Test Case 2 (Tiered):
        20k units:
          10k @ $1 = $10,000
          10k @ $0.50 = $5,000
          Total = $15,000
        10 Seats = $200
        Total Recurring Mo = $15,200
        ARR = $182,400
        Support = $18,240
        Total Rec Yr = $200,640
        Imp = $10,000
        Term = 1 Year
        
        TCV = 200,640 + 10,000 = 210,640
        """
        self.login()
        rv = self.app.post('/calculate', data=dict(
            customer_name="Tiered Client",
            volume=20000,
            seats=10,
            years=1,
            discount=0
        ), follow_redirects=True)
        
        with app.app_context():
            quote = Quote.query.filter_by(customer_name="Tiered Client").first()
            self.assertIsNotNone(quote)
            self.assertAlmostEqual(quote.total_tcv, 210640.0, places=2)

if __name__ == '__main__':
    unittest.main()
