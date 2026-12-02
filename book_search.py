from pathlib import Path
import re, unicodedata
import pandas as pd

PATH = Path(__file__).with_name('library_catalogue.csv')
CATALOGUE = pd.read_csv(PATH, dtype=str).fillna('')
STOP = set('a an the i me my can could would you please show suggest recommend find give get list tell want need looking for about on of by in to with and or book books written author title where is are it available only shelf location best beginner beginners intermediate advanced level learn learning which these those them among one some ones'.split())
ALIASES = {'ai':'artificial intelligence','ml':'machine learning','nlp':'natural language processing','dbms':'database','sql':'sql','dsa':'algorithms','os':'operating systems'}

def normalize(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',str(s).lower()) if not unicodedata.combining(c))

def tokens(s):
    s = normalize(s)
    s = re.sub(r'\b(ai|ml|nlp|dbms|dsa|os)\b',lambda m: ALIASES[m.group()],s)
    return set(re.findall(r'[a-z0-9]+',s))-STOP

def search(query, previous=''):
    q=normalize(query)
    follow=bool(re.search(r'\b(these|those|them|of these|of them|among|which one|which is|only available|any available)\b',q)) or (not tokens(q) and bool(previous))
    combined=(previous+' '+query) if follow else query
    words=tokens(combined)
    rows=CATALOGUE.copy()
    combined_n=normalize(combined)
    if re.search(r'\bavailable\b',combined_n) and not re.search(r'\b(is|whether)\b.*\bavailable\b',combined_n):
        rows=rows[rows.status=='Available']
    level=next((v for v in ['Beginner','Intermediate','Advanced'] if re.search(r'\b'+v.lower()+r's?\b',q)),None)
    def score(row):
        title=tokens(row.title); author=tokens(row.author); cat=tokens(row.category); desc=tokens(row.description)
        if not words: return 0
        base=5*len(words & title)+6*len(words & author)+4*len(words & cat)+len(words & desc)
        if not base: return 0
        return base+(5 if level and row.level==level else 0)
    if not words: return rows.iloc[0:0].to_dict('records'),combined
    # Require all meaningful words for a match when possible; otherwise rank partial matches.
    rows=rows.assign(score=rows.apply(score,axis=1))
    rows=rows[rows.score>0].sort_values(['score','book_id'],ascending=[False,True])
    exact=rows[rows.apply(lambda r: words <= (tokens(r.title)|tokens(r.author)|tokens(r.category)|tokens(r.description)),axis=1)] if not rows.empty else rows
    if not exact.empty: rows=exact
    return rows.head(12).drop(columns='score').to_dict('records'),combined
