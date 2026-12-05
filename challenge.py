# Окремий набір складних авторських прикладів; не використовується для навчання.
import csv,json,joblib
from pathlib import Path
from sklearn.metrics import confusion_matrix,classification_report
from main import analyze,normalize,LABELS,read
P=Path(__file__).parent
cases=[
('Неагресивний','Не згодна з цим рішенням: воно погано обґрунтоване.','критика рішення'),
('Неагресивний','Слово «дурень» у цьому уривку є прикладом образи.','цитування'),
('Неагресивний','Не погрожуй людям, це неприпустимо.','заперечення'),
('Неагресивний','Дякую, жахлива погода, та зустріч була чудовою.','негативна лексика'),
('Неагресивний','Цей аргумент помилковий, перевірмо джерело.','предметна критика'),
('Неагресивний','@user можна уточнити, звідки ця інформація?','згадка користувача'),
('Образа','Твої міркування показують, який ти бездарний.','персональна оцінка'),
('Образа','Ти такий неук, що й говорити немає сенсу.','персональна оцінка'),
('Образа','Не пиши сюди, неосвічений бовдуре.','зневага'),
('Образа','Ти справжнісінький нікчема.','відмінена форма'),
('Образа','Нічого ти не вартуєш, безпорадний типе.','непряма образа'),
('Образа','Ду-ре-ню, перестань повчати інших!','маскування слова'),
('Погроза','Завтра знайду тебе, і ти за це відповіси.','неявна погроза'),
('Погроза','Припини, інакше я тобі нашкоджу.','умова'),
('Погроза','Я ще прийду до тебе, і добра не чекай.','залякування'),
('Погроза','Не думай, що тобі вдасться уникнути моєї помсти.','неявна погроза'),
('Погроза','Якщо знову напишеш, знищу твої речі.','умова'),
('Погроза','Ти будеш жалкувати, що відкрив рота.','залякування'),
('Глузування','Оце так інтелект, аж калькулятор заплакав.','іронічна похвала'),
('Глузування','Браво, генію, знову переплутав усе на світі.','іронічна похвала'),
('Глузування','Невже наш професор нарешті навчився читати?','риторичне запитання'),
('Глузування','Ну звісно, куди нам до такого великого знавця!','непряма насмішка'),
('Глузування','Ха-ха, твій великий план знову провалився.','висміювання'),
('Глузування','Медаль тобі за найрозумнішу помилку року.','сарказм')]
def run():
 train={x for x,y in read('train.csv')}; test={x for x,y in read('test.csv')}
 assert all(normalize(t) not in train|test for _,t,_ in cases)
 rows=[]
 for expected,t,category in cases:
  pred,scores,review=analyze(t)
  rows.append({'expected':expected,'text':t,'feature':category,'actual':pred,'score':float(scores[0][1]),'review':bool(review),'correct':pred==expected})
 result={'n':len(rows),'correct':sum(r['correct'] for r in rows),'review':sum(r['review'] for r in rows),'review_errors':sum(r['review'] and not r['correct'] for r in rows),'confusion':confusion_matrix([r['expected'] for r in rows],[r['actual'] for r in rows],labels=LABELS).tolist(),'rows':rows}
 (P/'challenge.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
 with (P/'challenge.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
 print(json.dumps({k:v for k,v in result.items() if k!='rows'},ensure_ascii=False,indent=2))
if __name__=='__main__':run()
