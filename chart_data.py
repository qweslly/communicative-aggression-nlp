from pathlib import Path
import json
from openpyxl import Workbook
from openpyxl.chart import BarChart,Reference
from openpyxl.styles import Font,PatternFill,Alignment
P=Path(__file__).parent
data=json.loads((P/'experiment.json').read_text())
wb=Workbook();s=wb.active;s.title='Метрики';s.append(['Конфігурація','Accuracy','Precision macro','Recall macro','F1 macro'])
names={'word':'Слова','char':'Символи','combined':'Комбіновані'}
for k,m in data['metrics'].items():s.append([names[k],m['accuracy'],m['precision_macro'],m['recall_macro'],m['f1_macro']])
for row in s.iter_rows(min_row=2,min_col=2): 
    for c in row:c.number_format='0.0%'
for col,w in zip('ABCDE',[25,17,20,19,19]):s.column_dimensions[col].width=w
chart=BarChart();chart.title='Якість класифікації';chart.y_axis.title='Частка';chart.y_axis.scaling.min=0;chart.y_axis.scaling.max=1;chart.y_axis.numFmt='0%';chart.add_data(Reference(s,min_col=2,max_col=5,min_row=1,max_row=4),titles_from_data=True);chart.set_categories(Reference(s,min_col=1,min_row=2,max_row=4));chart.width=22;chart.height=11;s.add_chart(chart,'A7')
q=wb.create_sheet('За класами');q.append(['Клас','Слова','Символи','Комбіновані'])
for i,label in enumerate(data['labels']):q.append([label,*[data['metrics'][k]['confusion'][i][i] for k in names]])
for col,w in zip('ABCD',[25,17,17,20]):q.column_dimensions[col].width=w
c=BarChart();c.title='Правильні прогнози за класами (з 10)';c.y_axis.scaling.min=0;c.y_axis.scaling.max=10;c.add_data(Reference(q,min_col=2,max_col=4,min_row=1,max_row=5),titles_from_data=True);c.set_categories(Reference(q,min_col=1,min_row=2,max_row=5));c.width=22;c.height=11;q.add_chart(c,'A8')
for sh in (s,q):
    sh.freeze_panes='B2'
    for x in sh[1]:x.font=Font(bold=True,color='FFFFFF');x.fill=PatternFill('solid',fgColor='244C66');x.alignment=Alignment(wrap_text=True)
wb.save(P/'Аналітика.xlsx')
# PNG — ті самі дані, не заміна діаграм Excel.
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
fig,ax=plt.subplots(figsize=(8.3,4.2));x=np.arange(3);w=.19
for i,m in enumerate(['accuracy','precision_macro','recall_macro','f1_macro']):
 ax.bar(x+(i-1.5)*w,[data['metrics'][k][m]*100 for k in names],w,label=m)
ax.set_xticks(x,list(names.values()));ax.set_ylim(0,105);ax.set_ylabel('%');ax.legend(ncol=2,loc='lower center');ax.grid(axis='y',alpha=.2);fig.tight_layout();fig.savefig(P/'metrics.png',dpi=180);plt.close(fig)
fig,ax=plt.subplots(figsize=(8.3,4.2));x=np.arange(4)
for i,k in enumerate(names):ax.bar(x+(i-1)*.25,[data['metrics'][k]['confusion'][j][j] for j in range(4)],.25,label=names[k])
ax.set_xticks(x,data['labels']);ax.set_ylim(0,11);ax.set_ylabel('Правильні з 10');ax.legend(loc='lower center');ax.grid(axis='y',alpha=.2);fig.tight_layout();fig.savefig(P/'classes.png',dpi=180)
