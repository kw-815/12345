@echo off
REM Script para facilitar el deployment del dashboard
REM Uso: Ejecutar deploy.bat desde el directorio del proyecto

echo ========================================
echo   Deployment Helper - Dashboard AN
echo ========================================
echo.

REM Verificar si Git esta inicializado
if not exist ".git" (
    echo [PASO 1] Inicializando Git...
    git init
    echo Git inicializado correctamente.
    echo.
) else (
    echo [INFO] Git ya esta inicializado.
    echo.
)

REM Configurar usuario de Git si es necesario
echo [PASO 2] Configurar Git (si es la primera vez)
echo Por favor ingresa tu nombre de usuario de Git:
set /p gituser="Nombre: "
if not "%gituser%"=="" (
    git config --global user.name "%gituser%"
)

echo Por favor ingresa tu email de Git:
set /p gitemail="Email: "
if not "%gitemail%"=="" (
    git config --global user.email "%gitemail%"
)
echo.

REM Agregar archivos
echo [PASO 3] Agregando archivos a Git...
git add .
echo Archivos agregados.
echo.

REM Mostrar status
echo [PASO 4] Status de Git:
git status
echo.

REM Solicitar mensaje de commit
echo [PASO 5] Crear commit
set /p commitmsg="Mensaje del commit (o presiona Enter para default): "
if "%commitmsg%"=="" (
    set commitmsg=Update: Cambios en el dashboard
)

git commit -m "%commitmsg%"
echo Commit creado.
echo.

REM Verificar si hay remote configurado
git remote -v | findstr origin > nul
if errorlevel 1 (
    echo [PASO 6] Configurar repositorio remoto
    echo Por favor ingresa la URL de tu repositorio GitHub:
    echo Ejemplo: https://github.com/TU_USUARIO/tablero-asamblea-nacional.git
    set /p remoteurl="URL: "

    if not "%remoteurl%"=="" (
        git remote add origin %remoteurl%
        git branch -M main
        echo Repositorio remoto configurado.
    ) else (
        echo No se configuro repositorio remoto. Puedes hacerlo manualmente:
        echo git remote add origin TU_URL
    )
) else (
    echo [INFO] Repositorio remoto ya configurado.
)
echo.

REM Push
echo [PASO 7] Subir cambios a GitHub
echo IMPORTANTE: Cuando se te pida password, usa tu Personal Access Token, NO tu password de GitHub
pause
git push -u origin main
echo.

if errorlevel 0 (
    echo ========================================
    echo   DEPLOYMENT EXITOSO
    echo ========================================
    echo.
    echo Siguientes pasos:
    echo 1. Ve a https://share.streamlit.io
    echo 2. Inicia sesion con GitHub
    echo 3. Haz clic en "New app"
    echo 4. Selecciona tu repositorio
    echo 5. Branch: main
    echo 6. Main file: app.py
    echo 7. Deploy!
    echo.
    echo Revisa INSTRUCCIONES_DEPLOYMENT.md para mas detalles.
) else (
    echo ========================================
    echo   ERROR EN DEPLOYMENT
    echo ========================================
    echo.
    echo Verifica:
    echo - Que tengas conexion a internet
    echo - Que hayas usado el Personal Access Token como password
    echo - Que la URL del repositorio sea correcta
    echo.
    echo Revisa INSTRUCCIONES_DEPLOYMENT.md para ayuda.
)

echo.
pause
