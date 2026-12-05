import csv,re,unicodedata,sqlite3,joblib,json,time
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline,FeatureUnion
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score,precision_recall_fscore_support,confusion_matrix
from common import serve
P=Path(__file__).parent
LABELS=['Неагресивний','Образа','Погроза','Глузування']
def normalize(t):
    t=unicodedata.normalize('NFKC',t).lower().replace('’',"'").replace('ʼ',"'")
    t=re.sub(r'https?://\S+',' URL ',t);t=re.sub(r'@\w+',' USER ',t)
    return ' '.join(t.split())
def read(file):
    with (P/file).open(encoding='utf-8-sig') as f:return [(normalize(r['text']),r['label']) for r in csv.DictReader(f)]
def vector(kind):
    word=TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True)
    char=TfidfVectorizer(analyzer='char',ngram_range=(3,5),sublinear_tf=True)
    return {'word':word,'char':char,'combined':FeatureUnion([('word',word),('char',char)])}[kind]
def train():
    X,Y=zip(*read('train.csv'));T,U=zip(*read('test.csv'))
    assert not set(X)&set(T)
    results={};predictions={}
    for k in ('word','char','combined'):
        p=Pipeline([('features',vector(k)),('classifier',LogisticRegression(C=10,max_iter=1500,random_state=18))])
        start=time.perf_counter();p.fit(X,Y);elapsed=time.perf_counter()-start
        pred=p.predict(T);prec,rec,f1,_=precision_recall_fscore_support(U,pred,average='macro',zero_division=0)
        results[k]={'accuracy':float(accuracy_score(U,pred)),'precision_macro':float(prec),'recall_macro':float(rec),'f1_macro':float(f1),'fit_seconds':elapsed,'confusion':confusion_matrix(U,pred,labels=LABELS).tolist()}
        predictions[k]=pred.tolist()
        if k=='combined':joblib.dump(p,P/'model.joblib')
    data={'train':len(X),'test':len(T),'labels':LABELS,'metrics':results,'cases':[{'text':t,'expected':u,**{k:predictions[k][i] for k in predictions}} for i,(t,u) in enumerate(zip(T,U))]}
    (P/'experiment.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    return data
def analyze(t):
    t=normalize(t)
    if not t or not re.search(r'[а-яіїєґa-z]',t,re.I):raise ValueError("Введіть непорожній текст з літерами")
    if len(t)>3000:raise ValueError("Максимум 3000 символів")
    if not (P/'model.joblib').exists():train()
    m=joblib.load(P/'model.joblib'); scores=m.predict_proba([t])[0]
    ranked=sorted(zip(m.classes_,scores),key=lambda a:-a[1])
    label=ranked[0][0];review=ranked[0][1]<.60 or ranked[0][1]-ranked[1][1]<.20
    return label,ranked,review
def record(t,label,score,review):
    with sqlite3.connect(P/'history.db') as db:
        db.execute("CREATE TABLE IF NOT EXISTS analyses(id INTEGER PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP, comment TEXT NOT NULL, label TEXT NOT NULL, score REAL NOT NULL, review INTEGER NOT NULL)")
        db.execute("INSERT INTO analyses(comment,label,score,review) VALUES(?,?,?,?)",(t,label,float(score),int(review)))
def action(d):
    if d.get('save','0') not in ('0','1'):raise ValueError('Некоректна ознака збереження')
    label,ranked,review=analyze(d['text'])
    if d.get('save')=='1':record(d['text'],label,ranked[0][1],review)
    out=f"Клас: {label}\n"+"\n".join(f"{k}: {v:.4f}" for k,v in ranked)
    out+="\nПотрібна ручна перевірка." if review else "\nПопередня оцінка моделі; не автоматичне блокування."
    if d.get('save')=='1':out+="\nЗбережено в локальній базі історії."
    return out
def test():
    data=train(); tests=[]
    for desc,t in [('Порожній текст',''),('Без літер','123!'),('Завеликий текст','а'*3001)]:
        try:analyze(t); ok=False
        except ValueError:ok=True
        tests.append((desc,'Відмова','Відмова' if ok else 'Прийнято',ok))
    for c in data['cases']:
        a,_,_=analyze(c['text']);tests.append((c['text'],c['expected'],a,c['expected']==a))
    # Функціональна перевірка збереження; після тесту видаляється тільки тестовий запис.
    label,ranked,review=analyze("Дякую за пораду")
    with sqlite3.connect(P/'history.db') as db:
        db.execute("CREATE TABLE IF NOT EXISTS analyses(id INTEGER PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP, comment TEXT NOT NULL, label TEXT NOT NULL, score REAL NOT NULL, review INTEGER NOT NULL)")
        before=db.execute("SELECT count(*) FROM analyses").fetchone()[0]
    record("Дякую за пораду",label,ranked[0][1],review)
    with sqlite3.connect(P/'history.db') as db:
        after=db.execute("SELECT count(*) FROM analyses").fetchone()[0];db.execute("DELETE FROM analyses WHERE id=(SELECT max(id) FROM analyses)")
    tests.append(('Збереження аналізу','+1 запис',f'+{after-before} запис',after==before+1))
    with (P/'tests.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['case','expected','actual','passed']);w.writerows(tests)
    return f"Пройдено {sum(x[3] for x in tests)} з {len(tests)} перевірок (включно з тестами якості).\n"+json.dumps(data['metrics'],ensure_ascii=False,indent=2)
if __name__=='__main__':
    import sys
    if '--train' in sys.argv:print(test())
    else:serve("Аналіз комунікативної агресії",[('text','Україномовний коментар','Ти нічого не тямиш, невігласе.',4),('save','Зберегти результат у локальну історію','0',1)],action)
