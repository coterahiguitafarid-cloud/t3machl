import joblib
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression 

#predecir precios de viviendas seogun la superficie en m2 

# datos de entrenamiento  X y Y

x = np.array([[70], [80], [90], [100], [110], [120], [130], [140], [150]])
y = np.array([420000000,800000000,967000000,120000000,150000000,175000000,199000000,210000000,249000000])


model = LinearRegression()
model.fit(x,y)
#prediccion de prueba
y_pred = model.predict(x)


#imprimir 

print("coeficiente de regresion: ", model.coef_[0])
print("Termino independiente: ", model.intercept_)

plt.scatter(x,y, color='red', label='Datos reales')
  

plt.show() 

