import json, os
from pathlib import Path
import requests
from dotenv import load_dotenv
from book_search import search
from prompts import SYSTEM_PROMPT
load_dotenv(Path(__file__).with_name('.env'))
MODEL=os.getenv('GROQ_MODEL','openai/gpt-oss-120b')

def llm_rank(query, candidates, previous):
    key=os.getenv('GROQ_API_KEY','').strip()
    if not key: raise RuntimeError('API key not configured')
    response=requests.post('https://api.groq.com/openai/v1/chat/completions',headers={'Authorization':f'Bearer {key}'},json={'model':MODEL,'messages':[{'role':'system','content':SYSTEM_PROMPT},{'role':'user','content':json.dumps({'question':query,'previous_search':previous,'candidate_catalogue':candidates},ensure_ascii=False)}],'temperature':0.2,'response_format':{'type':'json_object'},'max_completion_tokens':1200},timeout=40)
    response.raise_for_status()
    data=json.loads(response.json()['choices'][0]['message']['content'])
    recs=data['recommendations']
    if not isinstance(recs,list): raise ValueError('Invalid recommendations')
    lookup={r['book_id']:r for r in candidates}; result=[]; seen=set()
    for item in recs:
        if not isinstance(item,dict): continue
        bid=item.get('book_id'); reason=item.get('reason')
        if isinstance(bid,str) and bid in lookup and bid not in seen and isinstance(reason,str) and reason.strip():
            result.append((lookup[bid],reason[:240])); seen.add(bid)
        if len(result)==3: break
    if recs and not result: raise ValueError('No valid catalogue IDs')
    return result

def respond(query, previous='', use_ai=True):
    query=query.strip()
    if not query: return 'Please enter a book title, topic or author.',previous,[], 'No query'
    candidates,context=search(query,previous)
    if not candidates: return 'No matching books were found in the sample catalogue. Try a different topic, title or author.',previous,[], 'Catalogue search'
    mode='Offline catalogue demo (no LLM call)'
    result=[(r,r['description']) for r in candidates[:3]]
    if use_ai and os.getenv('GROQ_API_KEY','').strip():
        try:
            result=llm_rank(query,candidates,previous); mode=f'Live LLM: {MODEL}'
        except (requests.RequestException,RuntimeError,ValueError,KeyError,TypeError,IndexError):
            mode='Offline fallback (LLM request failed)'
    if not result: return f'**{mode}**\n\nNo relevant recommendations were returned.',context,[],mode
    lines=[f'**{mode}**',f'Found {len(result)} recommendation(s) from the sample library.']
    for i,(r,reason) in enumerate(result,1):
        lines.append(f"**{i}. {r['title']}**  \n{r['author']} | {r['category']} | {r['level']}  \n{r['status']} | Shelf {r['shelf']}  \n{reason}")
    return '\n\n'.join(lines),context,[r['book_id'] for r,_ in result],mode
