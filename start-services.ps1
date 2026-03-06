# Quick Service Startup Script for KRISHI Backend

Write-Host "🚀 Starting KRISHI Backends" -ForegroundColor Green
Write-Host "==========================`n" -ForegroundColor Green

# Start Java Backend
Write-Host "▶️  Starting Java Backend (port 8081)..." -ForegroundColor Yellow
$javaProcess = Start-Process -FilePath "java" `
    -ArgumentList "-jar", "d:\project\krishi-backend\backend-java\target\backend-java-1.0.0.jar" `
    -NoNewWindow `
    -PassThru `
    -RedirectStandardOutput "d:\project\java-backend.log" `
    -RedirectStandardError "d:\project\java-backend-error.log"

Write-Host "   PID: $($javaProcess.Id)" -ForegroundColor Gray

# Start  ML Service  
Write-Host "`n▶️  Starting ML Service (port 8000)..." -ForegroundColor Yellow
$mlProcess = Start-Process -FilePath "python" `
    -ArgumentList "d:\project\krishi-backend\ml_service\app.py" `
    -NoNewWindow `
    -PassThru `
    -RedirectStandardOutput "d:\project\ml-service.log" `
    -RedirectStandardError "d:\project\ml-service-error.log"

Write-Host "   PID: $($mlProcess.Id)" -ForegroundColor Gray

Write-Host "`n⏳ Waiting for services to boot (15 seconds)..." -ForegroundColor Cyan
Start-Sleep -Seconds 15

Write-Host "`n🔍 Testing Services..." -ForegroundColor Yellow

# Test Java Backend
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8081/api/health" -TimeoutSec 2 -UseBasicParsing -ErrorAction Stop
    Write-Host "✅ Java Backend: RESPONDING ($($response.StatusCode))" -ForegroundColor Green
} catch {
    Write-Host "❌ Java Backend: NOT RESPONDING" -ForegroundColor Red
    Write-Host "   Check: d:\project\java-backend-error.log" -ForegroundColor Gray
}

# Test ML Service
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/" -TimeoutSec 2 -UseBasicParsing -ErrorAction Stop
    Write-Host "✅ ML Service: RESPONDING ($($response.StatusCode))" -ForegroundColor Green
} catch {
    Write-Host "❌ ML Service: NOT RESPONDING" -ForegroundColor Red
    Write-Host "   Check: d:\project\ml-service-error.log" -ForegroundColor Gray
}

Write-Host "`n✅ Services Started" -ForegroundColor Green
Write-Host "📋 Logs:" -ForegroundColor Yellow
Write-Host "   Java:      d:\project\java-backend.log" -ForegroundColor Gray
Write-Host "   ML:        d:\project\ml-service.log" -ForegroundColor Gray
Write-Host "`n🔗 API Endpoints:" -ForegroundColor Yellow
Write-Host "   Backend: http://localhost:8081" -ForegroundColor Gray
Write-Host "   ML:      http://localhost:8000" -ForegroundColor Gray
