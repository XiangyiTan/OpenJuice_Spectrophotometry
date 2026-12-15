"""Saved and reproducible preparation-level validation inside Analysis."""
from pathlib import Path
import tkinter as tk
from tkinter import ttk

OUT = Path(__file__).resolve().parents[1]/'analysis'/'validation_results'


class ValidationPage(ttk.Frame):
    def __init__(self,parent,owner):
        super().__init__(parent,padding=8)
        self.owner=owner
        self.data={}
        self.protocol=tk.StringVar(value='Day')
        self.model=tk.StringVar(value='Nested')
        self.fruit=tk.StringVar(value='orange')
        self.routing=tk.StringVar(value='Known juice')
        self.view=tk.StringVar(value='Matrices')
        self.status=tk.StringVar()
        bar=ttk.Frame(self)
        bar.pack(fill='x')
        ttk.Button(bar,text='Rebuild from raw',command=self.rebuild).pack(side='left')
        for var,values,width in [(self.protocol,['Day','Dec12'],10),
                                 (self.view,['Matrices','By juice','Compare','By group','Predictions','Type errors',
                                             'Inner folds','Lab contrasts','Capture audit','Preparations'],18),
                                 (self.model,['Nested'],24)]:
            picker=ttk.Combobox(bar,textvariable=var,values=values,width=width,state='readonly')
            picker.pack(side='left',padx=4)
            picker.bind('<<ComboboxSelected>>',self.paint)
        self.picker=picker
        ttk.Button(bar,text='Save CSV',command=lambda:owner.write_csv(self.current) if self.data else None).pack(side='left')
        ttk.Label(self,text='Day holds out one recording date. Dec12 holds out one dilution across all juices and A/B. '
                  'All results are exploratory. Nested uses training folds for selection.',wraplength=1120).pack(anchor='w',pady=5)
        ttk.Label(self,textvariable=self.status,wraplength=1120).pack(anchor='w')
        self.body=ttk.Frame(self)
        self.body.pack(fill='both',expand=True)
        self.bind('<Map>',self.load)

    def load(self,event=None):
        if self.data:
            return
        if not (OUT/'summary.csv').exists():
            self.status.set('Rebuild from raw to create results and candidate.json.')
            return
        import pandas as pd
        self.finish({k:pd.read_csv(OUT/(k+'.csv'),keep_default_na=False) for k in
                     ['summary','predictions','audit','inner','preparations','contrasts']})

    def rebuild(self):
        from analysis.validation import run
        self.owner.background('Matching blanks and running grouped validation…',run,self.finish,self.status)

    def finish(self,data):
        self.data=data
        self.picker['values']=list(data['summary'].model.unique())
        self.paint()

    def table(self,t,height=14,expand=True):
        f=ttk.Frame(self.body)
        f.pack(fill='both',expand=expand)
        keys=list(map(str,t.columns))
        grid=ttk.Treeview(f,columns=keys,show='headings',height=height)
        for j,key in enumerate(keys):
            grid.heading(key,text=key)
            width=max([len(key),8]+[len(str(x)) for x in t.iloc[:100,j]])
            grid.column(key,width=min(430,8*width+18),stretch=False)
        for row in t.itertuples(index=False,name=None):
            grid.insert('','end',values=list(row))
        for axis,side,fill in [('x','bottom','x'),('y','right','y')]:
            scroll=ttk.Scrollbar(f,orient='horizontal' if axis=='x' else 'vertical',command=getattr(grid,axis+'view'))
            grid.configure(**{axis+'scrollcommand':scroll.set})
            scroll.pack(side=side,fill=fill)
        grid.pack(fill='both',expand=True)

    def paint(self,event=None):
        if not self.data:
            return
        from analysis.validation import matrices
        for child in self.body.winfo_children():
            child.destroy()
        protocol,name,view=self.protocol.get(),self.model.get(),self.view.get()
        s=self.data['summary']
        s=s[s.protocol==protocol]
        r=s[(s.model==name)&(s.subset=='All')].iloc[0]
        p=self.data['predictions']
        p=p[(p.protocol==protocol)&(p.model==name)]
        self.current=p
        denom=139 if protocol=='Day' else 60
        self.status.set(f'{name}   |   {r.n}/{denom} scored   |   Balanced {r.balanced:.2f}%   |   MAE {r.mae:.2f} pp'
                        f'   |   Exact {r.exact:.1f}%   |   Within 10 pp {r.within:.1f}%   |   Joint {r.joint:.1f}%')
        if view=='By juice':
            from analysis.by_juice import evaluate, NAMES
            controls=ttk.Frame(self.body)
            controls.pack(fill='x',pady=5)
            for var,values in [(self.fruit,NAMES),(self.routing,['Known juice','Automatic'])]:
                box=ttk.Combobox(controls,textvariable=var,values=values,state='readonly',width=16)
                box.pack(side='left',padx=4)
                box.bind('<<ComboboxSelected>>',self.paint)
            ttk.Label(controls,text='Both modes keep every preparation of the actual juice.').pack(side='left')
            stats=[]
            for known in (False,True):
                matrix,score=evaluate(p,self.fruit.get(),known)
                if known==(self.routing.get()=='Known juice'):
                    self.current=matrix
                stats.append(f"{score['mode']}   MAE {score['mae']:.2f} pp   Exact {score['exact']:.1f}%   Within 10 pp {score['within']:.1f}%")
            self.status.set(f"{name}   |   {self.fruit.get()}   |   n = {score['n']}   |   "+'     /     '.join(stats))
            ttk.Label(self.body,text='Known juice selects the true juice regressor. Rows are actual levels, columns predicted levels. Save CSV exports this matrix.').pack(anchor='w',pady=5)
            self.table(self.current,10)
            return
        if view=='Matrices':
            ttk.Label(self.body,text='Rows are actual, columns predicted. Cells show counts and row percentages. Save CSV exports the underlying predictions.').pack(anchor='w',pady=6)
            a,b=matrices(p)
            self.table(a,3,False)
            self.table(b,10)
            return
        if view=='Compare':
            t=s[s.subset=='All']
        elif view=='By group':
            t=s[s.model==name]
        elif view in ('Predictions','Type errors'):
            t=p if view=='Predictions' else p[~p.correct]
            t=t[['fold','label','juice','predicted','pct','estimate','level','error','known','joint','choice','recording','review','scans']]
        elif view=='Inner folds':
            t=self.data['inner']
            t=t[t.protocol==protocol]
            ttk.Label(self.body,text='Nested selection only. Outer test and inner test identify held-out groups. Remaining groups train the model.').pack(anchor='w')
        else:
            t=self.data[{'Lab contrasts':'contrasts','Capture audit':'audit','Preparations':'preparations'}[view]]
            ttk.Label(self.body,text='Full dataset diagnostics, independent of model selection. Lab contrasts use December 12 pairs only.').pack(anchor='w')
        self.current=t
        self.table(t.round(3).fillna(''))

