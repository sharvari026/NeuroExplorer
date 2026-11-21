import unittest
from app import app
from database import init_db

class NeuroExplorerTestCase(unittest.TestCase):
    def setUp(self):
        init_db()
        self.app = app.test_client()
        self.app.testing = True

    def test_routes(self):
        # Test index redirect
        r = self.app.get('/')
        self.assertIn(r.status_code, [200, 302])

        # Test login page
        r = self.app.get('/login')
        self.assertEqual(r.status_code, 200)
        self.assertIn(b'Welcome Back', r.data)

        # Test register page
        r = self.app.get('/register')
        self.assertEqual(r.status_code, 200)
        self.assertIn(b'Join NeuroExplorer', r.data)

        # Test profile page
        r = self.app.get('/profile')
        self.assertEqual(r.status_code, 200)
        self.assertIn(b'rutuj kamlakar wagh', r.data)

        # Test dashboard page
        r = self.app.get('/dashboard')
        self.assertEqual(r.status_code, 200)
        self.assertIn(b'Ready for Your Cognitive Challenge', r.data)

        # Test memory test page
        r = self.app.get('/test/memory')
        self.assertEqual(r.status_code, 200)
        self.assertIn(b'Memory Challenge', r.data)

        # Test attention test page
        r = self.app.get('/test/attention')
        self.assertEqual(r.status_code, 200)
        self.assertIn(b'Attention Focus Test', r.data)

        # Test perception test page
        r = self.app.get('/test/perception')
        self.assertEqual(r.status_code, 200)
        self.assertIn(b'Visual Perception Test', r.data)

        # Test logic test page
        r = self.app.get('/test/logic')
        self.assertEqual(r.status_code, 200)
        self.assertIn(b'Logic & Reasoning Test', r.data)

        # Test report page
        r = self.app.get('/report')
        self.assertEqual(r.status_code, 200)
        self.assertIn(b'NeuroExplorer Professional ADHD', r.data)
        self.assertIn(b'NE-000002', r.data)

        # Test API submit
        r = self.app.post('/api/submit_test', json={
            'test_type': 'memory',
            'score': 15,
            'accuracy': 90.0,
            'avg_speed': 1.2
        })
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.get_json()['status'] == 'success')

        print("ALL TESTS PASSED SUCCESSFULLY!")

if __name__ == '__main__':
    unittest.main()
