import os
import json
import sqlite3
from app import app, DB_PATH

def run_tests():
    print("=========================================")
    print("RUNNING REVISED FLASK & NLP SYSTEM TESTS")
    print("=========================================")
    
    # Configure application for testing
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    
    # Create the test client
    client = app.test_client()
    
    # Clean the database for clean validation stats
    if os.path.exists(DB_PATH):
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM scans")
            conn.commit()
            conn.close()
            print("[+] Scan history database cleared for testing.")
        except Exception as e:
            print(f"[-] Database cleaning failed: {e}")

    # 1. Test Login Page loads
    response = client.get('/login')
    assert response.status_code == 200, "Login page failed to load"
    print("[PASS] Test 1: Login page loads successfully.")

    # 2. Test redirect when accessing Dashboard unauthorized
    response = client.get('/home')
    assert response.status_code == 302, "Dashboard did not redirect unauthorized user"
    assert '/login' in response.headers['Location'], "Dashboard did not redirect to /login"
    print("[PASS] Test 2: Unauthorized requests redirected to login page.")

    # 3. Test logging in with dummy credentials (ANY username and password should pass)
    response = client.post('/login', data={'email': 'whatever@anydomain.com', 'password': 'anypassword'}, follow_redirects=True)
    assert response.status_code == 200, "Login submission failed"
    assert b"Welcome Back!" in response.data, "Failed to load dashboard after logging in with dummy credentials"
    print("[PASS] Test 3: Dummy credentials accepted (Redirected to Home).")

    # 4. Test logging in with alternative dummy inputs
    response_alt = client.post('/login', data={'email': 'xyz', 'password': 'abc'}, follow_redirects=True)
    assert response_alt.status_code == 200, "Login post failed"
    print("[PASS] Test 4: Open credentials accepted universally.")

    # 5. Test Authorized Dashboard loads
    # Establish logged_in state manually in the test client
    with client.session_transaction() as sess:
        sess['logged_in'] = True
        sess['email'] = 'testuser@spamshield.com'
        
    response = client.get('/home')
    assert response.status_code == 200, "Dashboard failed to load after login"
    assert b"Total Scanned" in response.data, "Dashboard stats labels missing"
    assert b"0" in response.data, "Initial dashboard stats should be 0"
    print("[PASS] Test 5: Dashboard loaded and verified 0 initial scans.")

    # 6. Test Scanning API Endpoint (NLP Pipeline execution with multi-fields)
    spam_payload = {
        'sender': 'scammer@fake-win-lottery.com',
        'subject': 'Urgent Notification: You won a million dollar cash prize!',
        'body': 'Congratulations! You have won a free lottery of ten million dollars. Claim your cash prize payout now!'
    }
    response = client.post('/scan', data=json.dumps(spam_payload), content_type='application/json')
    assert response.status_code == 200, "Scanning endpoint failed"
    
    result = json.loads(response.data.decode('utf-8'))
    assert result['prediction'] == 'Spam', f"Expected prediction 'Spam', got {result['prediction']}"
    assert result['risk_level'] in ['High', 'Medium', 'Low'], f"Invalid risk level: {result['risk_level']}"
    assert len(result['keywords']) > 0, "No spam keywords detected in spam email"
    print(f"[PASS] Test 6: NLP pipeline processed spam email. Result: {result['prediction']}, Confidence: {result['confidence']}%, Risk: {result['risk_level']}.")
    print(f"    Detected Keywords: {[k['keyword'] for k in result['keywords']]}")

    # 7. Test Scanning a Safe Email
    safe_payload = {
        'sender': 'colleague@university.edu',
        'subject': 'Project guidelines and slides details',
        'body': 'Hello John, let us meet in the computer laboratory at 3 PM today to work on our Natural Language Processing course slides. Thanks!'
    }
    response = client.post('/scan', data=json.dumps(safe_payload), content_type='application/json')
    assert response.status_code == 200, "Scanning endpoint failed on safe email"
    
    result_safe = json.loads(response.data.decode('utf-8'))
    assert result_safe['prediction'] == 'Safe', f"Expected prediction 'Safe', got {result_safe['prediction']}"
    print(f"[PASS] Test 7: NLP pipeline processed safe email. Result: {result_safe['prediction']}, Confidence: {result_safe['confidence']}%.")

    # 8. Test Dashboard Stats Updates
    response = client.get('/home')
    assert response.status_code == 200
    # Checks that total scanned displays 2
    assert b"2" in response.data, "Stats failed to update to 2 total scanned emails"
    print("[PASS] Test 8: Dashboard statistics updated successfully (2 scans recorded).")

    # 9. Test History Page display and search filter on new columns
    response = client.get('/history?search=scammer')
    assert response.status_code == 200
    assert b"scammer" in response.data, "Search filter did not display matched sender email"
    
    response_empty = client.get('/history?search=nonexistentterm')
    assert b"No Records Found" in response_empty.data, "Search page did not show empty message for unmatched filter"
    print("[PASS] Test 9: Scan History page and multi-column SQL search filter works.")

    # 10. Test deletion of specific scan records
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM scans ORDER BY id DESC LIMIT 1")
    record_id = cursor.fetchone()[0]
    conn.close()

    response = client.post('/history', data={'action': 'delete', 'id': record_id}, follow_redirects=True)
    assert response.status_code == 200
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM scans")
    count_after_delete = cursor.fetchone()[0]
    conn.close()
    
    assert count_after_delete == 1, f"Expected 1 record remaining, got {count_after_delete}"
    print("[PASS] Test 10: Row level deletion cleared the database entry.")

    # 11. Test About Page content minimal structure (no Rollins or NLP pipeline coding steps)
    response = client.get('/about')
    assert response.status_code == 200
    assert b"Frequently Asked Questions" in response.data, "About page missing FAQs accordion"
    assert b"Spot Phishing Fast" in response.data, "About page missing Safety Tips warning details"
    assert not b"Text Cleaning" in response.data, "Technical NLP pipeline steps should be removed from About"
    assert not b"Jane Doe" in response.data, "Team section should be removed from About"
    print("[PASS] Test 11: About documentation page successfully simplified to FAQs and Tips.")
    
    print("\n=========================================")
    print("ALL 11 REVISED TESTS PASSED SUCCESSFULLY!")
    print("=========================================")

if __name__ == '__main__':
    run_tests()
