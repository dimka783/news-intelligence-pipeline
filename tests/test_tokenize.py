from app.nlp import tokenize

def test_tokenize_basic():
    s = "Bitcoin jumps 10% on ETF news!"
    toks = tokenize(s)
    assert 'bitcoin' in toks and 'etf' in toks
