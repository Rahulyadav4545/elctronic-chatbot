import pytest
from utils.preprocess import clean_text, preprocess_query

def test_clean_text():
    # Test basic cleaning
    assert clean_text("Silver 15'' laptop—with HDMI!") == ['silver', 'laptop', 'hdmi']
    
    # Test stopword removal
    assert clean_text("This is a test of the system") == ['test', 'system']
    
    # Test lemmatization
    assert clean_text("running faster") == ['running', 'fast']

def test_preprocess_query():
    assert preprocess_query("Silver 15'' laptop—with HDMI!") == "silver laptop hdmi"
    assert preprocess_query("  Extra   spaces  ") == "extra space"
