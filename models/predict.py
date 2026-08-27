import os
import sys
import joblib

# Add parent folder to path to import utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.preprocess import preprocess_text

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
model_path = os.path.join(base_dir, 'models', 'model.pkl')
vectorizer_path = os.path.join(base_dir, 'models', 'vectorizer.pkl')

_model = None
_vectorizer = None

def load_resources():
    global _model, _vectorizer
    if _model is None or _vectorizer is None:
        if not os.path.exists(model_path) or not os.path.exists(vectorizer_path):
            print("Model/Vectorizer files not found. Auto-training now...")
            # Inline import to avoid circular dependency
            from models.train_model import train
            train()
        
        _model = joblib.load(model_path)
        _vectorizer = joblib.load(vectorizer_path)

# Dictionary of standard spam keywords and their explanations
SPAM_KEYWORD_DB = {
    'free': 'Unsolicited promotional offer',
    'winner': 'Lottery or raffle scam indicator',
    'claim': 'Instruction to receive rewards, typical of phishing',
    'cash': 'Financial reward indicator',
    'urgent': 'High-pressure urgency trigger word',
    'verify': 'Phishing request asking for credentials',
    'guaranteed': 'Deceptive quality promise',
    'lottery': 'Gambling/lottery scheme indicator',
    'crypto': 'High-risk cryptocurrency solicitation',
    'investment': 'Potential financial advisory scam',
    'payout': 'Unsolicited payout transaction notification',
    'refinance': 'Unsolicited loan advertisement',
    'supplement': 'Spam pharmaceutical promotion',
    'refund': 'Phishing hook regarding money refund',
    'billion': 'Exaggerated monetary reward indicator',
    'million': 'Exaggerated monetary reward indicator',
    'inheritance': 'Inheritance fraud keyword',
    'overdue': 'Billing collection tactic',
    'invoice': 'Phishing attachment reference'
}

def predict_email(email_text):
    load_resources()
    
    # 1. Clean the text using the preprocess utility
    cleaned_text = preprocess_text(email_text)
    
    if not cleaned_text.strip():
        return {
            'prediction': 'Safe',
            'confidence': 50.0,
            'risk_level': 'Low',
            'keywords': [],
            'summary': 'The email contains no meaningful text to analyze.'
        }
        
    # 2. Vectorize using TF-IDF
    vectorized_text = _vectorizer.transform([cleaned_text])
    
    # 3. Predict class and probabilities
    prediction_label = _model.predict(vectorized_text)[0] # 'spam' or 'ham'
    probabilities = _model.predict_proba(vectorized_text)[0]
    
    # Extract classes and determine index
    classes = _model.classes_
    spam_idx = list(classes).index('spam')
    ham_idx = list(classes).index('ham')
    
    spam_prob = probabilities[spam_idx]
    ham_prob = probabilities[ham_idx]
    
    # Map label to friendly output and assign risk level
    if prediction_label == 'spam':
        prediction = 'Spam'
        confidence = spam_prob * 100
        if confidence > 85:
            risk_level = 'High'
        elif confidence > 65:
            risk_level = 'Medium'
        else:
            risk_level = 'Low'
    else:
        prediction = 'Safe'
        confidence = ham_prob * 100
        risk_level = 'Low'
        
    # 4. Identify spam keywords present in the email
    import re
    cleaned_lower = email_text.lower()
    detected_keywords = []
    
    for kw, reason in SPAM_KEYWORD_DB.items():
        # Match word boundaries to prevent matching partial words
        pattern = r'\b' + re.escape(kw) + r'\b'
        if re.search(pattern, cleaned_lower):
            detected_keywords.append({
                'keyword': kw,
                'reason': reason
            })
            
    # 5. Create summary text
    if prediction == 'Spam':
        if detected_keywords:
            kw_list = ", ".join([f"'{k['keyword']}'" for k in detected_keywords[:3]])
            summary = f"The email contains multiple promotional keywords and suspicious phrases (such as {kw_list}), therefore it is predicted as Spam."
        else:
            summary = "The email contains linguistic structures and phrasing patterns highly characteristic of unsolicited commercial mail, therefore it is predicted as Spam."
    else:
        if detected_keywords:
            kw_list = ", ".join([f"'{k['keyword']}'" for k in detected_keywords[:2]])
            summary = f"Although the email contains minor marketing terms like {kw_list}, its overall structure remains consistent with safe and authentic correspondence."
        else:
            summary = "The email contains standard, safe conversational language with no spam-like indicators or high-risk phrases."
            
    return {
        'prediction': prediction,
        'confidence': round(confidence, 2),
        'risk_level': risk_level,
        'keywords': detected_keywords,
        'summary': summary
    }
