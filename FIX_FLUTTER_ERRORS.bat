@echo off
echo ========================================
echo Fixing All Flutter Errors
echo ========================================
echo.

cd "android applications"

echo [1/3] Getting dependencies...
call flutter pub get

echo.
echo [2/3] Running code generation...
call flutter pub run build_runner build --delete-conflicting-outputs

echo.
echo [3/3] Analyzing code...
call flutter analyze

echo.
echo ========================================
echo Fix Complete!
echo ========================================
echo.
echo Next: Run the app with 'flutter run'
pause
