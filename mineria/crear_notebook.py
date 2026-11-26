"""Genera Mineria_Olist.ipynb (el notebook que se presenta).
Uso:  .venv\\Scripts\\python.exe crear_notebook.py
Luego se ejecuta con:  .venv\\Scripts\\jupyter nbconvert --to notebook --execute --inplace Mineria_Olist.ipynb
"""
import nbformat as nbf

nb = nbf.v4.new_notebook()
C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s.strip()))
py = lambda s: C.append(nbf.v4.new_code_cell(s.strip()))

md("""
# Minería de datos sobre Olist

Este notebook aplica las tres técnicas del curso sobre los datos del proyecto:

| Semana | Técnica | Pregunta de negocio |
|---|---|---|
| 10 | **Clasificación** (árbol de decisión y Random Forest) | ¿Qué pedidos van a terminar con una mala reseña (1–2 estrellas)? |
| 11 | **Segmentación** (K-means con RFM) | ¿Qué tipos de clientes tiene Olist según cómo compran? |
| 12 | **Asociación** (Apriori) | ¿Qué se compra junto? ¿Qué condiciones van juntas con una mala reseña? |

Flujo: `OlistDB (SQL Server) → Python (pandas + scikit-learn + mlxtend) → tablas Mineria_* en OlistDW → Power BI (página Minería)`.
""")

md("## 0. Conexión y librerías")
py(r'''
import json, warnings
from pathlib import Path
import numpy as np, pandas as pd, pyodbc
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             roc_auc_score, confusion_matrix, ConfusionMatrixDisplay)
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from mlxtend.frequent_patterns import apriori, association_rules
warnings.filterwarnings("ignore")

# Usa el mismo servidor que configuró el ETL (etl_python/config.json)
cfg = json.loads(Path("../etl_python/config.json").read_text(encoding="utf-8-sig"))
def conectar(base):
    return pyodbc.connect(f"DRIVER={{{cfg['driver']}}};SERVER={cfg['server']};DATABASE={base};"
                          "Trusted_Connection=yes;Encrypt=yes;TrustServerCertificate=yes;APP=OlistMineria;")
cn = conectar("OlistDB")
leer = lambda sql: pd.read_sql(sql, cn)

GRAF = Path("graficos"); GRAF.mkdir(exist_ok=True)
AZUL, OCRE, VERDE, LADRILLO, GRIS = "#2E5C8A", "#C98A3D", "#3E7C5E", "#A9493A", "#8A94A3"
plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titleweight": "bold", "font.size": 10})
print("Conectado a", cfg["server"])
''')

md("""
## 1. Clasificación (semana 10): ¿el pedido terminará con mala reseña?

**Idea:** cada pedido entregado ya tiene su reseña. Le damos al modelo las características del pedido
(cuánto tardó, si llegó tarde, flete, precio, cuotas, etc.) y la respuesta real (¿fue mala reseña?).
El modelo aprende el patrón con el **80 %** de los pedidos y lo comprobamos con el **20 %** que no vio.

### 1.1 Preparar los datos (una fila por pedido)
""")
py(r'''
pedidos = leer("""
WITH it AS (
  SELECT i.order_id, COUNT(*) items, COUNT(DISTINCT i.seller_id) vendedores,
         SUM(i.price) precio, SUM(i.freight_value) flete,
         AVG(CAST(p.product_photos_qty AS float)) fotos, SUM(CAST(p.product_weight_g AS float)) peso_g,
         MAX(CASE WHEN s.seller_state = c.customer_state THEN 1 ELSE 0 END) mismo_estado
  FROM dbo.olist_order_items_dataset i
  JOIN dbo.olist_orders_dataset o ON o.order_id = i.order_id
  JOIN dbo.olist_customers_dataset c ON c.customer_id = o.customer_id
  JOIN dbo.olist_sellers_dataset s ON s.seller_id = i.seller_id
  LEFT JOIN dbo.olist_products_dataset p ON p.product_id = i.product_id
  GROUP BY i.order_id),
pg AS (SELECT order_id, MAX(payment_installments) cuotas,
              MAX(CASE WHEN payment_type='boleto' THEN 1 ELSE 0 END) pago_boleto
       FROM dbo.olist_order_payments_dataset GROUP BY order_id),
rv AS (SELECT order_id, MIN(review_score) review FROM dbo.olist_order_reviews_dataset GROUP BY order_id)
SELECT o.order_id, c.customer_state estado,
       DATEDIFF(day, o.order_purchase_timestamp, o.order_delivered_customer_date) dias_entrega,
       DATEDIFF(day, o.order_purchase_timestamp, o.order_estimated_delivery_date) dias_prometidos,
       DATEDIFF(day, o.order_estimated_delivery_date, o.order_delivered_customer_date) dias_retraso,
       it.items, it.vendedores, it.precio, it.flete, it.fotos, it.peso_g, it.mismo_estado,
       pg.cuotas, pg.pago_boleto, rv.review
FROM dbo.olist_orders_dataset o
JOIN dbo.olist_customers_dataset c ON c.customer_id = o.customer_id
JOIN it ON it.order_id = o.order_id
LEFT JOIN pg ON pg.order_id = o.order_id
JOIN rv ON rv.order_id = o.order_id
WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL
ORDER BY o.order_id
""")
pedidos["llego_tarde"] = (pedidos["dias_retraso"] > 0).astype(int)
pedidos["flete_pct"] = pedidos["flete"] / pedidos["precio"].where(pedidos["precio"] > 0)
pedidos["mala_resena"] = (pedidos["review"] <= 2).astype(int)
pedidos = pedidos.fillna({"cuotas": 1, "pago_boleto": 0, "fotos": pedidos["fotos"].median(),
                          "peso_g": pedidos["peso_g"].median(), "flete_pct": 0})
print(f"Pedidos entregados con reseña: {len(pedidos):,}")
print(f"Con mala reseña (1–2 ★): {pedidos['mala_resena'].mean():.1%}")
pedidos.head()
''')

md("### 1.2 Una primera mirada: el retraso pesa mucho")
py(r'''
t = pedidos.groupby("llego_tarde")["mala_resena"].mean().rename({0: "A tiempo", 1: "Tarde"})
fig, ax = plt.subplots(figsize=(5, 3))
t.mul(100).plot.bar(ax=ax, color=[AZUL, LADRILLO], rot=0)
for i, v in enumerate(t.mul(100)): ax.text(i, v + 1, f"{v:.0f}%", ha="center", fontweight="bold")
ax.set_ylabel("% con mala reseña"); ax.set_xlabel(""); ax.set_title("Mala reseña según puntualidad")
plt.tight_layout(); plt.savefig(GRAF / "clas_puntualidad.png"); plt.show()
print(f"Pedidos que llegaron tarde: {pedidos['llego_tarde'].mean():.1%}")
''')

md("### 1.3 Entrenar los modelos (80 % entrenamiento / 20 % prueba)")
py(r'''
VARS = ["dias_entrega", "dias_prometidos", "dias_retraso", "llego_tarde", "items", "vendedores",
        "precio", "flete", "flete_pct", "fotos", "peso_g", "mismo_estado", "cuotas", "pago_boleto"]
X, y = pedidos[VARS], pedidos["mala_resena"]
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

arbol = DecisionTreeClassifier(max_depth=4, min_samples_leaf=200, class_weight="balanced", random_state=42)
bosque = RandomForestClassifier(n_estimators=200, max_depth=12, min_samples_leaf=20,
                                class_weight="balanced", n_jobs=-1, random_state=42)
filas = []
for nombre, m in [("Árbol de decisión", arbol), ("Random Forest", bosque)]:
    m.fit(X_tr, y_tr)
    pred, prob = m.predict(X_te), m.predict_proba(X_te)[:, 1]
    filas.append({"modelo": nombre, "accuracy": accuracy_score(y_te, pred),
                  "precision": precision_score(y_te, pred), "recall": recall_score(y_te, pred),
                  "f1": f1_score(y_te, pred), "roc_auc": roc_auc_score(y_te, prob)})
metricas = pd.DataFrame(filas).set_index("modelo")
metricas.round(3)
''')

md("""
**Cómo leer las métricas:**
- **Accuracy:** de todos los pedidos de prueba, cuántos clasificó bien.
- **Precision:** de los que el modelo marcó como "mala reseña", cuántos realmente lo fueron.
- **Recall:** de todas las malas reseñas reales, cuántas detectó.
- **ROC-AUC:** qué tan bien separa los buenos de los malos (0,5 = al azar, 1 = perfecto).
""")
py(r'''
fig, axs = plt.subplots(1, 2, figsize=(9, 3.6))
for ax, (nombre, m) in zip(axs, [("Árbol de decisión", arbol), ("Random Forest", bosque)]):
    ConfusionMatrixDisplay(confusion_matrix(y_te, m.predict(X_te)),
                           display_labels=["Buena", "Mala"]).plot(ax=ax, cmap="Blues", colorbar=False, values_format=",")
    ax.set_title(nombre); ax.set_xlabel("Predicción"); ax.set_ylabel("Real")
plt.tight_layout(); plt.savefig(GRAF / "clas_matrices.png"); plt.show()
''')

md("### 1.4 ¿Qué variables pesan más? y el árbol explicado")
py(r'''
imp = pd.Series(bosque.feature_importances_, index=VARS).sort_values()
fig, ax = plt.subplots(figsize=(6, 4))
imp.tail(8).plot.barh(ax=ax, color=AZUL); ax.set_title("Importancia de variables (Random Forest)")
plt.tight_layout(); plt.savefig(GRAF / "clas_importancia.png"); plt.show()

fig, ax = plt.subplots(figsize=(14, 6))
plot_tree(DecisionTreeClassifier(max_depth=2, min_samples_leaf=200, class_weight="balanced", random_state=42).fit(X_tr, y_tr),
          feature_names=VARS, class_names=["Buena", "Mala"], filled=False, rounded=True, fontsize=11, ax=ax,
          impurity=False, proportion=True, precision=2)
for t in ax.texts:  # colorea cada caja según la clase que predice
    if "class = Mala" in t.get_text(): t.set_bbox(dict(boxstyle="round", fc="#F1D9D4", ec=LADRILLO))
    elif "class = Buena" in t.get_text(): t.set_bbox(dict(boxstyle="round", fc="#DCEBE3", ec=VERDE))
ax.set_title("Árbol de decisión (2 niveles): value = [% buena, % mala] ponderado")
plt.tight_layout(); plt.savefig(GRAF / "clas_arbol.png"); plt.show()
imp.sort_values(ascending=False).head(5).round(3)
''')

md("### 1.5 Probabilidad de mala reseña para cada pedido (se guarda para Power BI)")
py(r'''
pedidos["prob_mala_resena"] = bosque.predict_proba(X)[:, 1]
pedidos["riesgo"] = pd.cut(pedidos["prob_mala_resena"], [-0.01, 0.4, 0.7, 1.0], labels=["Bajo", "Medio", "Alto"])
resumen_riesgo = pedidos.groupby("riesgo", observed=True).agg(pedidos=("order_id", "size"),
                                                              mala_real=("mala_resena", "mean"))
resumen_riesgo
''')

md("""
## 2. Segmentación (semana 11): K-means con RFM

Para cada cliente (`customer_unique_id`) calculamos:
- **R — Recencia:** días desde su última compra hasta el final del histórico.
- **F — Frecuencia:** cuántos pedidos hizo.
- **M — Monto:** cuánto gastó en total (R$).

K-means agrupa a los clientes parecidos. No se entrena con respuestas: el algoritmo solo busca grupos.
""")
py(r'''
rfm = leer("""
SELECT c.customer_unique_id cliente, MAX(c.customer_state) estado,
       MAX(o.order_purchase_timestamp) ultima, COUNT(DISTINCT o.order_id) frecuencia, SUM(i.price) monto
FROM dbo.olist_orders_dataset o
JOIN dbo.olist_customers_dataset c ON c.customer_id = o.customer_id
JOIN dbo.olist_order_items_dataset i ON i.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_unique_id
ORDER BY c.customer_unique_id
""")
fin = rfm["ultima"].max()
rfm["recencia"] = (fin - rfm["ultima"]).dt.days
print(f"Clientes: {len(rfm):,} | compraron más de una vez: {(rfm['frecuencia'] > 1).mean():.1%}")
Z = StandardScaler().fit_transform(np.column_stack([rfm["recencia"], np.log1p(rfm["frecuencia"]), np.log1p(rfm["monto"])]))

muestra = np.random.RandomState(42).choice(len(Z), 15000, replace=False)
inercia, silu = [], []
for k in range(2, 8):
    km = KMeans(n_clusters=k, n_init=10, random_state=42).fit(Z)
    inercia.append(km.inertia_); silu.append(silhouette_score(Z[muestra], km.labels_[muestra]))
fig, axs = plt.subplots(1, 2, figsize=(9, 3))
axs[0].plot(range(2, 8), inercia, "o-", color=AZUL); axs[0].set_title("Método del codo"); axs[0].set_xlabel("k")
axs[1].plot(range(2, 8), silu, "o-", color=OCRE); axs[1].set_title("Silueta"); axs[1].set_xlabel("k")
plt.tight_layout(); plt.savefig(GRAF / "seg_codo.png"); plt.show()
''')

md("Elegimos **k = 4**: el codo se suaviza ahí y salen grupos fáciles de explicar al negocio.")
py(r'''
K = 4
rfm["cluster"] = KMeans(n_clusters=K, n_init=10, random_state=42).fit_predict(Z)
perfil = rfm.groupby("cluster").agg(clientes=("cliente", "size"), recencia=("recencia", "mean"),
                                    frecuencia=("frecuencia", "mean"), monto=("monto", "mean"))

# Nombres de negocio: el grupo con más compras = Recurrentes; de los demás, el más antiguo = Inactivos;
# los dos restantes se separan por monto.
nombres = {}
rec = perfil["frecuencia"].idxmax(); nombres[rec] = "Recurrentes"
resto = perfil.drop(rec)
ina = resto["recencia"].idxmax(); nombres[ina] = "Inactivos (más de 1 año)"
resto = resto.drop(ina)
nombres[resto["monto"].idxmax()] = "Recientes, gasto alto"
nombres[resto["monto"].idxmin()] = "Recientes, gasto bajo"
perfil["segmento"] = perfil.index.map(nombres)
rfm["segmento"] = rfm["cluster"].map(perfil["segmento"])
perfil["% clientes"] = 100 * perfil["clientes"] / perfil["clientes"].sum()
perfil.round(1).sort_values("monto", ascending=False)
''')
py(r'''
colores = {"Recurrentes": VERDE, "Recientes, gasto alto": AZUL, "Recientes, gasto bajo": OCRE, "Inactivos (más de 1 año)": GRIS}
fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
m = rfm.sample(8000, random_state=1)
for s, g in m.groupby("segmento"):
    axs[0].scatter(g["recencia"], g["monto"], s=6, alpha=.5, color=colores.get(s, AZUL), label=s)
axs[0].set_yscale("log"); axs[0].set_xlabel("Recencia (días)"); axs[0].set_ylabel("Monto (R$, log)")
axs[0].set_title("Clientes por segmento"); axs[0].legend(fontsize=8, markerscale=3)
cnt = rfm["segmento"].value_counts()
axs[1].barh(cnt.index, cnt.values, color=[colores.get(s, AZUL) for s in cnt.index]); axs[1].set_title("Cantidad de clientes")
plt.tight_layout(); plt.savefig(GRAF / "seg_segmentos.png"); plt.show()
''')

md("""
## 3. Asociación (semana 12): Apriori

### 3.1 Canasta de mercado por categorías
""")
py(r'''
canasta = leer("""
SELECT i.order_id, COALESCE(t.product_category_name_english, p.product_category_name, 'sin_categoria') categoria
FROM dbo.olist_order_items_dataset i
JOIN dbo.olist_products_dataset p ON p.product_id = i.product_id
LEFT JOIN dbo.product_category_name_translation t ON t.product_category_name = p.product_category_name
ORDER BY i.order_id
""").drop_duplicates()
canasta = canasta[canasta["categoria"] != "sin_categoria"]
por_pedido = canasta.groupby("order_id")["categoria"].nunique()
print(f"Pedidos: {len(por_pedido):,} | con 2+ categorías: {(por_pedido > 1).sum():,} ({(por_pedido > 1).mean():.2%})")
multi = canasta[canasta["order_id"].isin(por_pedido[por_pedido > 1].index)]
oh = pd.crosstab(multi["order_id"], multi["categoria"]).astype(bool)
frec = apriori(oh, min_support=0.01, use_colnames=True)
reglas_canasta = association_rules(frec, metric="lift", min_threshold=1.0).sort_values("lift", ascending=False)
reglas_canasta[["antecedents", "consequents", "support", "confidence", "lift"]].head(8)
''')
md("""
**Lectura:** casi todos los pedidos tienen una sola categoría, así que la compra cruzada es muy baja.
Las reglas anteriores salen solo de los pocos pedidos con varias categorías: son una **oportunidad**
de venta cruzada ("quien compra cama/baño también lleva muebles/decoración"), no un hábito ya instalado.

### 3.2 Reglas entre condiciones del pedido y la mala reseña
Convertimos cada pedido en "ítems" (llegó tarde, flete alto, varios vendedores, mala reseña…)
y buscamos qué condiciones aparecen juntas.
""")
py(r'''
items = pd.DataFrame({
    "llegó tarde": pedidos["llego_tarde"] == 1,
    "entrega > 20 días": pedidos["dias_entrega"] > 20,
    "flete alto (>30% del precio)": pedidos["flete_pct"] > 0.30,
    "varios vendedores": pedidos["vendedores"] > 1,
    "varios ítems": pedidos["items"] > 1,
    "otro estado": pedidos["mismo_estado"] == 0,
    "pago en boleto": pedidos["pago_boleto"] == 1,
    "mala reseña": pedidos["mala_resena"] == 1,
    "buena reseña (4-5)": pedidos["review"] >= 4,
})
frec2 = apriori(items, min_support=0.005, use_colnames=True)
r2 = association_rules(frec2, metric="lift", min_threshold=1.2)
r2 = r2[r2["consequents"].apply(lambda c: c in ({"mala reseña"}, {"buena reseña (4-5)"}))]
reglas_resena = r2.sort_values(["lift", "confidence"], ascending=False)
fmt = lambda s: " + ".join(sorted(s))
tabla = reglas_resena.assign(antecedente=reglas_resena["antecedents"].map(fmt),
                             consecuente=reglas_resena["consequents"].map(fmt))[
    ["antecedente", "consecuente", "support", "confidence", "lift"]]
tabla.head(10).round(3)
''')
md("""
**Cómo leer una regla:** *{llegó tarde} → {mala reseña}* con **confianza** 0,5 significa que la mitad de los
pedidos que llegaron tarde tuvieron mala reseña; **lift** 3 significa que eso pasa 3 veces más que en un
pedido cualquiera (lift > 1 = asociación real).
""")

md("## 4. Guardar resultados en OlistDW (para Power BI)")
py(r'''
def guardar(df, tabla, tipos):
    dw = conectar("OlistDW"); cur = dw.cursor(); cur.fast_executemany = True
    cur.execute(f"IF OBJECT_ID('dbo.{tabla}') IS NOT NULL DROP TABLE dbo.{tabla}")
    cur.execute(f"CREATE TABLE dbo.{tabla} (" + ", ".join(f"[{c}] {t}" for c, t in tipos.items()) + ")")
    cols = list(tipos)
    cur.executemany(f"INSERT INTO dbo.{tabla} ({', '.join('['+c+']' for c in cols)}) VALUES ({', '.join('?'*len(cols))})",
                    [tuple(None if pd.isna(v) else (v.item() if hasattr(v, 'item') else v) for v in fila)
                     for fila in df[cols].itertuples(index=False)])
    dw.commit(); dw.close(); print(f"dbo.{tabla}: {len(df):,} filas")

guardar(pedidos.assign(riesgo=pedidos["riesgo"].astype(str),
                      orden_riesgo=pedidos["riesgo"].cat.codes + 1), "Mineria_RiesgoPedido",
        {"order_id": "nvarchar(50)", "estado": "nvarchar(5)", "dias_entrega": "int", "dias_retraso": "int",
         "llego_tarde": "int", "flete_pct": "float", "review": "int", "mala_resena": "int",
         "prob_mala_resena": "float", "riesgo": "nvarchar(10)", "orden_riesgo": "int"})
guardar(rfm, "Mineria_SegmentoCliente",
        {"cliente": "nvarchar(50)", "estado": "nvarchar(5)", "recencia": "int", "frecuencia": "int",
         "monto": "float", "segmento": "nvarchar(40)"})
reglas_out = pd.concat([
    tabla.assign(tipo="Condiciones y reseña"),
    reglas_canasta.assign(antecedente=reglas_canasta["antecedents"].map(fmt),
                          consecuente=reglas_canasta["consequents"].map(fmt), tipo="Canasta por categoría")
    [["antecedente", "consecuente", "support", "confidence", "lift", "tipo"]]])
guardar(reglas_out.rename(columns={"support": "soporte", "confidence": "confianza"}), "Mineria_Reglas",
        {"tipo": "nvarchar(40)", "antecedente": "nvarchar(200)", "consecuente": "nvarchar(200)",
         "soporte": "float", "confianza": "float", "lift": "float"})
nombres_metrica = {"accuracy": "Accuracy", "precision": "Precisión", "recall": "Recall", "f1": "F1", "roc_auc": "ROC-AUC"}
guardar(metricas.reset_index().melt(id_vars="modelo", var_name="metrica", value_name="valor")
        .assign(metrica=lambda d: d["metrica"].map(nombres_metrica)), "Mineria_Metricas",
        {"modelo": "nvarchar(40)", "metrica": "nvarchar(20)", "valor": "float"})
''')

md("""
## 5. Conclusiones para el negocio
Las cifras exactas están en las salidas de arriba; en resumen:

1. **Clasificación:** el retraso en la entrega es la variable que más explica una mala reseña.
   Olist puede usar la probabilidad de cada pedido para **priorizar envíos en riesgo** y contactar al cliente antes de que se queje.
2. **Segmentación:** la gran mayoría de clientes compra **una sola vez**; los "Recurrentes" son solo ~3 %.
   Hay una oportunidad clara de **fidelización**: cupones de segunda compra para "Recientes, gasto alto" y
   campañas de reactivación para los "Inactivos".
3. **Asociación:** la compra cruzada entre categorías es casi nula (oportunidad de "comprados juntos");
   y las reglas confirman que **llegar tarde** y **demorar más de 20 días** van de la mano con la mala reseña.
""")

nb["cells"] = C
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "Mineria_Olist.ipynb")
print("Mineria_Olist.ipynb creado")
