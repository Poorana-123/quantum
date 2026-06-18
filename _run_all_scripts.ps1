$ErrorActionPreference = "Continue"
Set-Location "c:\Users\ELCOT\Desktop\Q"
$env:PYTHONPATH = "c:\Users\ELCOT\Desktop\Q"

function Banner($msg) {
    Write-Output ""
    Write-Output "================================================================================"
    Write-Output "  $msg"
    Write-Output "================================================================================"
}

# --- Root & phase demos ---
Banner "final_project_output.py"
python final_project_output.py 2>&1

Banner "show_project_output.py"
python show_project_output.py 2>&1

Banner "phase2_simple_demo.py"
python phase2_simple_demo.py 2>&1

Banner "phase2_demo.py"
python phase2_demo.py 2>&1

Banner "nn_predictor.py"
python nn_predictor.py 2>&1

# --- ai modules (as scripts) ---
Banner "python -m ai.enhanced_rl"
python -m ai.enhanced_rl 2>&1

Banner "python -m ai.advanced_fuzzy"
python -m ai.advanced_fuzzy 2>&1

Banner "python -m ai.lstm_predictor"
python -m ai.lstm_predictor 2>&1

# --- backend training & simulation ---
Banner "python -m backend.training.train_qlearning"
python -m backend.training.train_qlearning 2>&1

Banner "python -m backend.simulation.run (short, no server expected)"
python -m backend.simulation.run --duration 3 --servers 3 --rps 2 --objective imbalance --solver sa 2>&1

Banner "python -m backend.simulation.realtime (short, no server expected)"
python -m backend.simulation.realtime --duration 2 --servers 3 --rps 2 --strategy qubo 2>&1

# --- Library-only: import smoke test ---
Banner "import smoke: ai + backend packages"
python -c "
import ai.nn_model
import ai.fuzzy
import ai.qubo
import ai.rl_agent
import ai.utils
import backend.platform.decision_engine
import backend.platform.logging_config
import backend.platform.metrics_store
import backend.platform.registry
import backend.simulation.api_client
import backend.simulation.metrics
import backend.simulation.request_generator
import backend.simulation.server_pool
import dashboard.app
print('OK: all library modules imported.')
" 2>&1

# --- Flask backend: start briefly then stop ---
Banner "backend/app.py (Flask, ~4s sample then SIGTERM)"
$job = Start-Job -ScriptBlock {
    Set-Location "c:\Users\ELCOT\Desktop\Q"
    $env:PYTHONPATH = "c:\Users\ELCOT\Desktop\Q"
    python backend/app.py 2>&1
}
Wait-Job $job -Timeout 4 | Out-Null
Receive-Job $job 2>&1
Stop-Job $job -ErrorAction SilentlyContinue
Remove-Job $job -Force -ErrorAction SilentlyContinue

# --- Streamlit dashboards: streamlit run ~5s then kill child tree ---
function Run-StreamlitSample($relPath, $port) {
    Banner "streamlit run $relPath (~5s sample on port $port)"
    $p = Start-Process -FilePath "python" -ArgumentList @("-m", "streamlit", "run", $relPath, "--server.port=$port", "--server.headless", "true", "--browser.gatherUsageStats", "false") -PassThru -NoNewWindow -WorkingDirectory "c:\Users\ELCOT\Desktop\Q"
    Start-Sleep -Seconds 5
    Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue
    Get-Process -Name "streamlit" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
}

Run-StreamlitSample "dashboard\app.py" 8501
Run-StreamlitSample "dashboard\output_showcase.py" 8502
Run-StreamlitSample "dashboard\phase2_dashboard.py" 8503

Banner "DONE"
