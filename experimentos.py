import sys,datetime as dt,numpy as np,pandas as pd
sys.path.insert(0,'.')
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.db.modelos import Base
from app.simulador import clientes,generador,inyector
from app.detector.deteccion import ejecutar_deteccion
from app.detector.modelo import ParametrosDeteccion
from app.evaluacion.evaluar import evaluar_ejecucion
rows=[]
for tip in inyector.TIPOLOGIAS:
  for s in range(10):
    e=create_engine('sqlite://');Base.metadata.create_all(e)
    with Session(e) as db:
      for i in range(50):
        clientes.crear_cliente(db,nombre_simulado=f'c{i}',cuentas=[clientes.CuentaNueva('A','PEN'),clientes.CuentaNueva('B','USD' if i%5==0 else 'PEN')])
      generador.generar_lote(db,generador.Escenario(cantidad=2000,inicio=dt.datetime(2026,1,1),fin=dt.datetime(2026,3,1),tasa_anomalias=0,semilla=1000+s))
      L=generador.generar_lote(db,generador.Escenario(cantidad=2000,inicio=dt.datetime(2026,3,1),fin=dt.datetime(2026,4,1),tasa_anomalias=0.05,semilla=s,tipologia=tip))
      n=len(L.etiquetas)
      r=ejecutar_deteccion(db,lote_id=L.lote.id,parametros=ParametrosDeteccion(semilla=s,k_alertas=n,contamination=0.05))
      ev=evaluar_ejecucion(db,r.ejecucion.id)
      for m,key in [('IF','detector'),('Amount','linea_base_monto'),('Rules','linea_base_reglas')]:
        rows.append(dict(t=tip,s=s,m=m,n=n,**{x:ev[key][x] for x in ['precision','recall','f1','auc_roc','auc_pr','falsos_positivos']}))
  print(tip,flush=True)
df=pd.DataFrame(rows);df['fpr']=df.falsos_positivos/(2000-df.n);df.to_csv('resultados.csv',index=False)
for agg in ['mean','std']:
  print(agg);print(df.groupby(['t','m'])[['precision','recall','f1','fpr','auc_roc','auc_pr','n']].agg(agg).round(3).to_string())
  print(df.groupby(['m','s'])[['precision','recall','f1','fpr','auc_roc','auc_pr']].mean().groupby('m').agg(agg).round(3))
