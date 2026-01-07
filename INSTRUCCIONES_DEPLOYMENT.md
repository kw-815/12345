# 🚀 Instrucciones para Publicar el Dashboard en Streamlit Community Cloud

## 📋 Archivos Preparados

✅ `.gitignore` - Configurado para excluir archivos innecesarios
✅ `.streamlit/config.toml` - Configuración del dashboard
✅ `requirements.txt` - Dependencias actualizadas
✅ `README_GITHUB.md` - README para GitHub (renombrar a README.md)
✅ Excel incluido (2.90 MB - dentro del límite de GitHub)

---

## PASO 1: Preparar Git y GitHub

### 1.1 Inicializar Git localmente

Abre **PowerShell** o **CMD** y ejecuta:

```powershell
# Navegar al proyecto
cd "C:\Users\Keyword\Documents\Asamblea Nacional\proyecto-tablero"

# Inicializar Git
git init

# Verificar que Git esté inicializado
git status
```

### 1.2 Renombrar README para GitHub

```powershell
# Renombrar el README preparado
move README_GITHUB.md README_backup.md
move README.md README_original.md
move README_backup.md README.md
```

### 1.3 Agregar archivos a Git

```powershell
# Agregar todos los archivos
git add .

# Verificar qué se agregará
git status

# Crear el primer commit
git commit -m "Initial commit: Dashboard de Análisis de Votaciones - Asamblea Nacional"
```

---

## PASO 2: Crear Repositorio en GitHub

### 2.1 Crear cuenta en GitHub (si no tienes)

1. Ve a [github.com](https://github.com)
2. Haz clic en **"Sign up"**
3. Completa el registro

### 2.2 Crear nuevo repositorio

1. Una vez logueado, haz clic en el botón **"+"** (esquina superior derecha)
2. Selecciona **"New repository"**
3. Llena el formulario:
   - **Repository name**: `tablero-asamblea-nacional`
   - **Description**: `Dashboard interactivo de análisis de votaciones de la Asamblea Nacional`
   - **Visibility**: ✅ **Public** (para deployment gratuito)
   - ❌ **NO** marques "Add a README file"
   - ❌ **NO** marques "Add .gitignore"
4. Haz clic en **"Create repository"**

### 2.3 Obtener Personal Access Token

**IMPORTANTE**: GitHub ya no acepta contraseñas normales para git push.

1. Ve a: [github.com/settings/tokens](https://github.com/settings/tokens)
2. Haz clic en **"Generate new token"** → **"Generate new token (classic)"**
3. Configura el token:
   - **Note**: `Streamlit Dashboard Deploy`
   - **Expiration**: `No expiration` (o elige 90 días)
   - **Scopes**: Marca ✅ **`repo`** (acceso completo al repositorio)
4. Haz clic en **"Generate token"**
5. **⚠️ COPIA EL TOKEN INMEDIATAMENTE** (no podrás verlo de nuevo)
6. Guárdalo en un lugar seguro (puedes usar un administrador de contraseñas)

---

## PASO 3: Conectar con GitHub y Subir Código

### 3.1 Configurar Git (primera vez solamente)

```powershell
# Configurar tu nombre y email
git config --global user.name "Tu Nombre"
git config --global user.email "tu-email@ejemplo.com"
```

### 3.2 Conectar con el repositorio remoto

**IMPORTANTE**: Reemplaza `TU_USUARIO` con tu nombre de usuario de GitHub

```powershell
# Agregar el repositorio remoto
git remote add origin https://github.com/TU_USUARIO/tablero-asamblea-nacional.git

# Renombrar la rama a 'main'
git branch -M main

# Verificar que el remoto esté configurado
git remote -v
```

### 3.3 Subir el código a GitHub

```powershell
# Push al repositorio (primera vez)
git push -u origin main
```

**Cuando te pida credenciales**:
- **Username**: Tu nombre de usuario de GitHub
- **Password**: **EL TOKEN QUE COPIASTE** (NO tu contraseña de GitHub)

---

## PASO 4: Desplegar en Streamlit Community Cloud

### 4.1 Crear cuenta en Streamlit

1. Ve a [share.streamlit.io](https://share.streamlit.io)
2. Haz clic en **"Sign up"**
3. Selecciona **"Continue with GitHub"**
4. Autoriza a Streamlit a acceder a tu GitHub

### 4.2 Crear nueva app

1. Una vez logueado, haz clic en **"New app"**
2. Llena el formulario:
   - **Repository**: Selecciona `TU_USUARIO/tablero-asamblea-nacional`
   - **Branch**: `main`
   - **Main file path**: `app.py`
   - **App URL** (opcional): Puedes personalizar, ej: `asamblea-nacional`
3. Haz clic en **"Deploy!"**

### 4.3 Esperar el deployment

- Verás un log en tiempo real mostrando la instalación
- Puede tardar **5-10 minutos** la primera vez
- Instalará las dependencias de `requirements.txt`
- Cargará el archivo Excel
- Ejecutará el dashboard

### 4.4 ¡Listo!

Una vez completado, recibirás una URL como:
```
https://asamblea-nacional.streamlit.app
```

O:
```
https://TU_USUARIO-tablero-asamblea-nacional.streamlit.app
```

---

## 🔄 Actualizar el Dashboard (Futuro)

Cuando hagas cambios al código o al Excel:

```powershell
# 1. Navegar al proyecto
cd "C:\Users\Keyword\Documents\Asamblea Nacional\proyecto-tablero"

# 2. Ver cambios
git status

# 3. Agregar cambios
git add .

# 4. Crear commit descriptivo
git commit -m "Descripción de los cambios realizados"

# 5. Subir a GitHub
git push
```

**Streamlit detectará automáticamente los cambios y actualizará la app** (tarda 1-2 minutos).

---

## ⚙️ Configuraciones Adicionales (Opcional)

### Agregar botón "View on GitHub"

En Streamlit Cloud:
1. Ve a tu app
2. Clic en **"Settings"** (⚙️)
3. **"General"** → Marca ✅ **"Show GitHub icon"**

### Configurar dominio personalizado

1. En Settings → **"General"**
2. **"Custom subdomain"**: Elige un nombre único
3. Ejemplo: `asamblea-votaciones.streamlit.app`

### Ver logs y estadísticas

1. En tu dashboard de Streamlit
2. Clic en **"Manage app"**
3. Ver **"Logs"** para debugging
4. Ver **"Analytics"** para estadísticas de uso

---

## 🐛 Solución de Problemas

### Error: "ModuleNotFoundError"

**Causa**: Falta una dependencia en `requirements.txt`

**Solución**:
1. Agrega la dependencia a `requirements.txt`
2. Haz commit y push:
   ```powershell
   git add requirements.txt
   git commit -m "Fix: Agregar dependencia faltante"
   git push
   ```

### Error: "File not found: proy-tablero.xlsx"

**Causa**: El Excel no se subió a GitHub

**Solución**:
1. Verifica que el Excel esté en el directorio
2. Asegúrate de que NO esté en `.gitignore`
3. Agrégalo manualmente:
   ```powershell
   git add proy-tablero.xlsx
   git commit -m "Add: Archivo de datos Excel"
   git push
   ```

### La app se queda "Loading..."

**Causa**: El archivo Excel es pesado o el procesamiento es lento

**Solución**:
- El caché ayuda, pero la primera carga siempre es lenta
- Streamlit Community Cloud tiene recursos limitados (gratuito)
- Considera optimizar consultas pesadas

### Error de límite de tamaño de GitHub

**Causa**: Archivo mayor a 100 MB

**Solución**: Tu Excel (2.90 MB) está bien, pero si crece:
```powershell
# Convertir a formato más eficiente
python -c "import pandas as pd; df = pd.read_excel('proy-tablero.xlsx'); df.to_parquet('proy-tablero.parquet', compression='gzip')"
```

---

## 📧 Compartir tu Dashboard

Una vez publicado, puedes compartir con:

### Link directo
```
https://tu-app.streamlit.app
```

### QR Code
1. Usa [qr-code-generator.com](https://www.qr-code-generator.com/)
2. Pega tu URL
3. Descarga el QR

### Embed en web
```html
<iframe src="https://tu-app.streamlit.app" width="100%" height="800px"></iframe>
```

### Redes sociales
Comparte el link en Twitter, LinkedIn, Facebook con:
```
🏛️ Tablero Interactivo de Análisis de Votaciones - Asamblea Nacional

Dashboard profesional con análisis de:
✅ Disciplina partidaria
✅ Clustering de asambleístas
✅ Clasificación temática
✅ Visualizaciones interactivas

🔗 https://tu-app.streamlit.app

#AnálisisDatos #Transparencia #AsembleaNacional
```

---

## ✅ Checklist Final

Antes de hacer deployment, verifica:

- [ ] Git inicializado (`git status` funciona)
- [ ] Todos los archivos agregados (`git add .`)
- [ ] Primer commit creado (`git commit`)
- [ ] Repositorio creado en GitHub
- [ ] Personal Access Token generado y guardado
- [ ] Código subido a GitHub (`git push`)
- [ ] README.md actualizado con info del proyecto
- [ ] Excel incluido en el repositorio
- [ ] Cuenta creada en Streamlit Cloud
- [ ] App desplegada exitosamente

---

## 🎉 ¡Felicidades!

Tu dashboard está ahora publicado y accesible desde cualquier parte del mundo.

**Próximos pasos recomendados**:

1. Prueba la URL en diferentes dispositivos
2. Comparte con colegas para feedback
3. Monitorea los logs por si hay errores
4. Actualiza el README con la URL final
5. Considera agregar Google Analytics (opcional)

---

**¿Necesitas ayuda?**

- Documentación Streamlit: https://docs.streamlit.io/
- Comunidad Streamlit: https://discuss.streamlit.io/
- GitHub Docs: https://docs.github.com/

---

*Documento creado: Enero 2026*
