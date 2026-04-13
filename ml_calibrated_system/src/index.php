<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ML Calibrated System Dashboard</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        @keyframes pulse-glow {
            0%, 100% { box-shadow: 0 0 5px rgba(59, 130, 246, 0.5); }
            50% { box-shadow: 0 0 20px rgba(59, 130, 246, 0.8); }
        }
        .pulse-glow {
            animation: pulse-glow 2s ease-in-out infinite;
        }
        @keyframes data-flow {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        .data-flow {
            background: linear-gradient(90deg, #1e3a8a, #3b82f6, #1e3a8a);
            background-size: 200% 200%;
            animation: data-flow 3s ease infinite;
        }
        .gauge-container {
            position: relative;
            width: 200px;
            height: 100px;
            overflow: hidden;
        }
        .gauge-bg {
            width: 200px;
            height: 200px;
            border-radius: 50%;
            background: conic-gradient(from 180deg, #1e40af 0deg, #3b82f6 180deg, #1e40af 180deg);
        }
        .gauge-fill {
            position: absolute;
            top: 0;
            left: 0;
            width: 200px;
            height: 200px;
            border-radius: 50%;
            background: conic-gradient(from 180deg, #10b981 0deg, #34d399 var(--fill-angle), #1e40af var(--fill-angle), #1e40af 180deg);
            transition: --fill-angle 0.5s ease;
        }
        .gauge-center {
            position: absolute;
            bottom: 0;
            left: 50%;
            transform: translateX(-50%);
            width: 140px;
            height: 70px;
            background: #0f172a;
            border-radius: 140px 140px 0 0;
        }
    </style>
</head>
<body class="bg-slate-900 text-white min-h-screen">
    <div class="container mx-auto px-4 py-8">
        <!-- Header -->
        <header class="mb-8">
            <h1 class="text-4xl font-bold bg-gradient-to-r from-blue-400 to-emerald-400 bg-clip-text text-transparent">
                ML Calibrated System Dashboard
            </h1>
            <p class="text-slate-400 mt-2">Real-time sensor calibration with Multiple Linear Regression</p>
        </header>

        <!-- Live Pipeline Section -->
        <section class="mb-8">
            <h2 class="text-2xl font-semibold mb-4 flex items-center">
                <span class="w-3 h-3 bg-emerald-500 rounded-full mr-3 pulse-glow"></span>
                Live Pipeline
            </h2>
            <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
                <!-- Left Card: Raw Hardware Stream -->
                <div class="bg-slate-800 rounded-xl p-6 border border-slate-700">
                    <h3 class="text-lg font-semibold text-blue-400 mb-4 flex items-center">
                        <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"/>
                        </svg>
                        Raw Hardware Stream
                    </h3>
                    <div class="space-y-3">
                        <div class="bg-slate-900 rounded-lg p-4">
                            <div class="text-slate-400 text-sm mb-1">Raw Analog (ADC)</div>
                            <div id="raw-analog" class="text-3xl font-mono text-blue-300">---</div>
                        </div>
                        <div class="bg-slate-900 rounded-lg p-4">
                            <div class="text-slate-400 text-sm mb-1">Temperature</div>
                            <div id="raw-temp" class="text-2xl font-mono text-orange-300">---</div>
                        </div>
                        <div class="bg-slate-900 rounded-lg p-4">
                            <div class="text-slate-400 text-sm mb-1">Humidity</div>
                            <div id="raw-humidity" class="text-2xl font-mono text-cyan-300">---</div>
                        </div>
                        <div class="bg-slate-900 rounded-lg p-4">
                            <div class="text-slate-400 text-sm mb-1">Resistance</div>
                            <div id="raw-resistance" class="text-2xl font-mono text-red-300">---</div>
                        </div>
                    </div>
                    <div class="mt-4 text-xs text-slate-500">
                        Status: <span id="raw-status" class="text-yellow-500">Waiting for data...</span>
                    </div>
                </div>

                <!-- Center Card: ML Logic Engine -->
                <div class="bg-slate-800 rounded-xl p-6 border border-slate-700">
                    <h3 class="text-lg font-semibold text-emerald-400 mb-4 flex items-center">
                        <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"/>
                        </svg>
                        ML Logic Engine
                    </h3>
                    <div class="bg-slate-900 rounded-lg p-4 mb-4">
                        <div class="text-slate-400 text-sm mb-2">Active Equation</div>
                        <div id="equation" class="text-sm font-mono text-emerald-300 break-all">
                            y = β₀ + β₁·x₁ + β₂·x₂ + β₃·x₃ + β₄·x₄
                        </div>
                    </div>
                    <div class="space-y-2 text-sm font-mono">
                        <div class="flex justify-between">
                            <span class="text-slate-400">Intercept (β₀):</span>
                            <span id="intercept" class="text-emerald-300">---</span>
                        </div>
                        <div class="flex justify-between">
                            <span class="text-slate-400">Raw Coeff (β₁):</span>
                            <span id="coeff-raw" class="text-emerald-300">---</span>
                        </div>
                        <div class="flex justify-between">
                            <span class="text-slate-400">Temp Coeff (β₂):</span>
                            <span id="coeff-temp" class="text-emerald-300">---</span>
                        </div>
                        <div class="flex justify-between">
                            <span class="text-slate-400">Hum Coeff (β₃):</span>
                            <span id="coeff-hum" class="text-emerald-300">---</span>
                        </div>
                        <div class="flex justify-between">
                            <span class="text-slate-400">Res Coeff (β₄):</span>
                            <span id="coeff-res" class="text-emerald-300">---</span>
                        </div>
                    </div>
                    <div class="mt-4 h-2 bg-slate-700 rounded-full overflow-hidden">
                        <div id="ml-pulse" class="h-full data-flow w-full"></div>
                    </div>
                </div>

                <!-- Right Card: Calibrated Output -->
                <div class="bg-slate-800 rounded-xl p-6 border border-slate-700">
                    <h3 class="text-lg font-semibold text-purple-400 mb-4 flex items-center">
                        <svg class="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"/>
                        </svg>
                        Calibrated Output
                    </h3>
                    <div class="flex justify-center mb-6">
                        <div class="gauge-container">
                            <div class="gauge-bg"></div>
                            <div id="gauge-fill" class="gauge-fill" style="--fill-angle: 0deg;"></div>
                            <div class="gauge-center"></div>
                            <div class="absolute bottom-0 left-1/2 transform -translate-x-1/2 translate-y-2 text-center">
                                <div id="calibrated-value" class="text-3xl font-bold text-white">---</div>
                                <div class="text-xs text-slate-400">%</div>
                            </div>
                        </div>
                    </div>
                    <div class="bg-slate-900 rounded-lg p-4">
                        <div class="flex justify-between items-center mb-2">
                            <span class="text-slate-400 text-sm">Correction Delta</span>
                            <span id="correction-delta" class="text-purple-300 font-mono">---</span>
                        </div>
                        <div class="flex justify-between items-center">
                            <span class="text-slate-400 text-sm">Raw Est. Level</span>
                            <span id="raw-estimated" class="text-slate-300 font-mono">---</span>
                        </div>
                    </div>
                </div>
            </div>
        </section>

        <!-- ML Analytics Section -->
        <section class="mb-8">
            <h2 class="text-2xl font-semibold mb-4 flex items-center">
                <svg class="w-6 h-6 mr-2 text-emerald-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/>
                </svg>
                ML Analytics
            </h2>
            <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <!-- Performance Report Image -->
                <div class="bg-slate-800 rounded-xl p-6 border border-slate-700">
                    <h3 class="text-lg font-semibold text-slate-300 mb-4">Model Performance Report</h3>
                    <div class="bg-slate-900 rounded-lg p-4 flex items-center justify-center min-h-[300px]">
                        <img id="performance-report" src="../ml_engine/performance_report.png" 
                             alt="Performance Report" 
                             class="max-w-full h-auto rounded-lg"
                             onerror="this.style.display='none'; this.nextElementSibling.style.display='block';">
                        <div class="hidden text-slate-500 text-center">
                            <svg class="w-16 h-16 mx-auto mb-2 opacity-50" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"/>
                            </svg>
                            <p>Performance report not yet generated</p>
                            <p class="text-sm mt-1">Run train_model.py to create the report</p>
                        </div>
                    </div>
                </div>

                <!-- Model Metrics -->
                <div class="bg-slate-800 rounded-xl p-6 border border-slate-700">
                    <h3 class="text-lg font-semibold text-slate-300 mb-4">Model Metrics</h3>
                    <div class="space-y-4">
                        <div class="bg-slate-900 rounded-lg p-4">
                            <div class="text-slate-400 text-sm mb-1">R² Score</div>
                            <div id="r2-score" class="text-4xl font-bold text-emerald-400">---</div>
                            <div class="text-xs text-slate-500 mt-1">Coefficient of determination</div>
                        </div>
                        <div class="bg-slate-900 rounded-lg p-4">
                            <div class="text-slate-400 text-sm mb-1">Mean Squared Error</div>
                            <div id="mse-score" class="text-2xl font-bold text-orange-400">---</div>
                            <div class="text-xs text-slate-500 mt-1">Lower is better</div>
                        </div>
                        <div class="bg-slate-900 rounded-lg p-4">
                            <div class="text-slate-400 text-sm mb-2">Feature Importance</div>
                            <div class="space-y-2">
                                <div>
                                    <div class="flex justify-between text-sm mb-1">
                                        <span class="text-slate-300">Raw Analog</span>
                                        <span id="importance-raw" class="text-blue-400">---</span>
                                    </div>
                                    <div class="h-2 bg-slate-700 rounded-full overflow-hidden">
                                        <div id="bar-raw" class="h-full bg-blue-500 transition-all duration-500" style="width: 0%"></div>
                                    </div>
                                </div>
                                <div>
                                    <div class="flex justify-between text-sm mb-1">
                                        <span class="text-slate-300">Temperature</span>
                                        <span id="importance-temp" class="text-orange-400">---</span>
                                    </div>
                                    <div class="h-2 bg-slate-700 rounded-full overflow-hidden">
                                        <div id="bar-temp" class="h-full bg-orange-500 transition-all duration-500" style="width: 0%"></div>
                                    </div>
                                </div>
                                <div>
                                    <div class="flex justify-between text-sm mb-1">
                                        <span class="text-slate-300">Humidity</span>
                                        <span id="importance-hum" class="text-cyan-400">---</span>
                                    </div>
                                    <div class="h-2 bg-slate-700 rounded-full overflow-hidden">
                                        <div id="bar-hum" class="h-full bg-cyan-500 transition-all duration-500" style="width: 0%"></div>
                                    </div>
                                </div>
                                <div>
                                    <div class="flex justify-between text-sm mb-1">
                                        <span class="text-slate-300">Resistance</span>
                                        <span id="importance-res" class="text-red-400">---</span>
                                    </div>
                                    <div class="h-2 bg-slate-700 rounded-full overflow-hidden">
                                        <div id="bar-res" class="h-full bg-red-500 transition-all duration-500" style="width: 0%"></div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </section>

        <!-- Footer -->
        <footer class="text-center text-slate-500 text-sm">
            <p>Last updated: <span id="last-update">Never</span></p>
        </footer>
    </div>

    <script>
        let modelConfig = null;

        // Load model configuration
        async function loadModelConfig() {
            try {
                const response = await fetch('../ml_engine/model_config.json');
                if (response.ok) {
                    modelConfig = await response.json();
                    updateModelDisplay();
                }
            } catch (error) {
                console.log('Model config not loaded yet');
            }
        }

        // Update model display
        function updateModelDisplay() {
            if (!modelConfig) return;

            document.getElementById('intercept').textContent = modelConfig.intercept.toFixed(4);
            document.getElementById('coeff-raw').textContent = modelConfig.coefficients.raw_analog.toFixed(4);
            document.getElementById('coeff-temp').textContent = modelConfig.coefficients.temperature.toFixed(4);
            document.getElementById('coeff-hum').textContent = modelConfig.coefficients.humidity.toFixed(4);
            document.getElementById('coeff-res').textContent = modelConfig.coefficients.resistance.toFixed(6);

            document.getElementById('r2-score').textContent = modelConfig.metrics.r2.toFixed(4);
            document.getElementById('mse-score').textContent = modelConfig.metrics.mse.toFixed(4);

            // Calculate feature importance (normalized absolute coefficients)
            const coeffs = [
                Math.abs(modelConfig.coefficients.raw_analog),
                Math.abs(modelConfig.coefficients.temperature),
                Math.abs(modelConfig.coefficients.humidity),
                Math.abs(modelConfig.coefficients.resistance)
            ];
            const total = coeffs.reduce((a, b) => a + b, 0);
            const percentages = coeffs.map(c => (c / total * 100).toFixed(1));

            document.getElementById('importance-raw').textContent = percentages[0] + '%';
            document.getElementById('importance-temp').textContent = percentages[1] + '%';
            document.getElementById('importance-hum').textContent = percentages[2] + '%';
            document.getElementById('importance-res').textContent = percentages[3] + '%';

            document.getElementById('bar-raw').style.width = percentages[0] + '%';
            document.getElementById('bar-temp').style.width = percentages[1] + '%';
            document.getElementById('bar-hum').style.width = percentages[2] + '%';
            document.getElementById('bar-res').style.width = percentages[3] + '%';
        }

        // Update live data
        async function updateLiveData() {
            try {
                const response = await fetch('live_data.json');
                if (response.ok) {
                    const data = await response.json();
                    
                    // Update raw values
                    document.getElementById('raw-analog').textContent = data.raw_values.raw_analog.toFixed(0);
                    document.getElementById('raw-temp').textContent = data.raw_values.temperature.toFixed(1) + '°C';
                    document.getElementById('raw-humidity').textContent = data.raw_values.humidity.toFixed(1) + '%';
                    const resistance = data.raw_values.resistance || 0;
                    document.getElementById('raw-resistance').textContent = resistance.toFixed(0) + 'Ω';
                    document.getElementById('raw-status').textContent = 'Live';
                    document.getElementById('raw-status').className = 'text-emerald-500';

                    // Update calibrated output
                    const calibrated = data.calibrated_level;
                    document.getElementById('calibrated-value').textContent = calibrated.toFixed(1);
                    
                    // Update gauge (0-100 maps to 0-180 degrees)
                    const fillAngle = (calibrated / 100) * 180;
                    document.getElementById('gauge-fill').style.setProperty('--fill-angle', fillAngle + 'deg');

                    // Update correction info
                    document.getElementById('correction-delta').textContent = 
                        (data.correction_delta >= 0 ? '+' : '') + data.correction_delta.toFixed(2) + '%';
                    document.getElementById('correction-delta').className = 
                        data.correction_delta >= 0 ? 'text-emerald-300 font-mono' : 'text-red-300 font-mono';
                    document.getElementById('raw-estimated').textContent = data.raw_estimated_level.toFixed(1) + '%';

                    // Update equation display with live values
                    if (modelConfig) {
                        const term1 = (modelConfig.coefficients.raw_analog * data.raw_values.raw_analog).toFixed(2);
                        const term2 = (modelConfig.coefficients.temperature * data.raw_values.temperature).toFixed(2);
                        const term3 = (modelConfig.coefficients.humidity * data.raw_values.humidity).toFixed(2);
                        const term4 = (modelConfig.coefficients.resistance * resistance).toFixed(2);
                        document.getElementById('equation').innerHTML = 
                            `y = ${modelConfig.intercept.toFixed(2)} + ${term1} + ${term2} + ${term3} + ${term4}`;
                    }

                    // Update timestamp
                    const date = new Date(data.timestamp * 1000);
                    document.getElementById('last-update').textContent = date.toLocaleTimeString();
                }
            } catch (error) {
                console.log('Waiting for live data...');
                document.getElementById('raw-status').textContent = 'Waiting for data...';
                document.getElementById('raw-status').className = 'text-yellow-500';
            }
        }

        // Initialize
        loadModelConfig();
        updateLiveData();

        // Poll every 500ms
        setInterval(updateLiveData, 500);
        setInterval(loadModelConfig, 5000); // Reload model config every 5 seconds
    </script>
</body>
</html>
