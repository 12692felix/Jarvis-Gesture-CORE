// Theme Switcher & UI Shell Logic
const themes = ['theme-fusion', 'theme-jarvis', 'theme-stark'];
let currentThemeIndex = 0;

// MediaPipe Hand Connections (bones)
const HAND_CONNECTIONS = [
    [0, 1], [1, 2], [2, 3], [3, 4], // Thumb
    [0, 5], [5, 6], [6, 7], [7, 8], // Index
    [5, 9], [9, 10], [10, 11], [11, 12], // Middle
    [9, 13], [13, 14], [14, 15], [15, 16], // Ring
    [13, 17], [0, 17], [17, 18], [18, 19], [19, 20] // Pinky
];

document.addEventListener('DOMContentLoaded', () => {
    // --- 1. Theme Switcher ---
    const themeBtn = document.getElementById('theme-toggle');
    const savedTheme = localStorage.getItem('jarvis-theme');
    if (savedTheme && themes.includes(savedTheme)) {
        document.body.className = savedTheme;
        currentThemeIndex = themes.indexOf(savedTheme);
    }
    themeBtn.addEventListener('click', () => {
        currentThemeIndex = (currentThemeIndex + 1) % themes.length;
        const newTheme = themes[currentThemeIndex];
        document.body.className = newTheme;
        localStorage.setItem('jarvis-theme', newTheme);
    });

    // --- 2. WebSocket & Canvas Rendering ---
    const canvas = document.getElementById('hand-canvas');
    const ctx = canvas.getContext('2d');
    const overlay = document.getElementById('hero-overlay');
    const camStatus = document.getElementById('status-camera');
    const fpsPill = document.querySelector('.status-pills .pill:nth-child(3)');
    const armPill = document.getElementById('status-arm');
    const activeVal = document.querySelector('.active-function .value');
    const logStream = document.querySelector('.log-stream');
    const tableBody = document.getElementById('function-table-body');
    
    let latestFrame = null;
    let ws;

    // Handle Canvas Resizing
    function resizeCanvas() {
        canvas.width = canvas.clientWidth;
        canvas.height = canvas.clientHeight;
    }
    window.addEventListener('resize', resizeCanvas);
    resizeCanvas();

    // Connect to Backend WebSocket
    function connectWS() {
        ws = new WebSocket('ws://127.0.0.1:8765/ws/events');
        
        ws.onopen = () => {
            overlay.style.display = 'none'; // Hide loading text
            camStatus.innerText = 'CAM: ONLINE';
            camStatus.style.color = 'var(--accent-cyan)';
        };

        ws.onmessage = (event) => {
            latestFrame = JSON.parse(event.data);
            
            // --- Update Engage Status (Arming/Armed/Safe) ---
            armPill.innerText = latestFrame.system_state;
            if (latestFrame.system_state === 'ARMED') {
                armPill.style.color = 'var(--accent-cyan)';
                armPill.style.borderColor = 'var(--accent-cyan)';
            } else if (latestFrame.system_state === 'SAFE' || latestFrame.system_state === 'ARMING') {
                armPill.style.color = 'var(--accent-amber)';
                armPill.style.borderColor = 'var(--accent-amber)';
            } else {
                armPill.style.color = 'var(--text-muted)';
                armPill.style.borderColor = 'var(--border-glow)';
            }

            // --- Function Table Logic ---
            if (latestFrame.gesture_stats) {
                tableBody.innerHTML = ''; // Clear existing rows
                
                latestFrame.gesture_stats.forEach(stat => {
                    const row = document.createElement('div');
                    row.className = `table-row ${stat.state.toLowerCase()}`;
                    
                    // Format name: "open_palm" -> "OPEN PALM"
                    const displayName = stat.name.toUpperCase().replace('_', ' ');
                    
                    row.innerHTML = `
                        <div class="name-cell">
                            ${displayName}
                            <div class="conf-bar-bg"><div class="conf-bar-fill" style="width: ${stat.confidence * 100}%"></div></div>
                        </div>
                        <div>${stat.state}</div>
                        <div>${(stat.confidence * 100).toFixed(0)}%</div>
                        <div>${stat.trigger_count}</div>
                    `;
                    tableBody.appendChild(row);
                });
            }

            // --- Handle Fired Gestures (Update Active Function & Log) ---
            if (latestFrame.fired_gesture) {
                // 1. Update Active Function Panel
                activeVal.innerText = latestFrame.fired_gesture.toUpperCase().replace('_', ' ');
                
                // Flash the active function panel
                activeVal.style.textShadow = '0 0 20px var(--accent-cyan)';
                setTimeout(() => { activeVal.style.textShadow = 'none'; }, 300);

                // 2. Add to Log Stream
                const timeStr = new Date().toLocaleTimeString('en-US', { hour12: false });
                const logItem = document.createElement('div');
                logItem.className = 'log-item';
                // Make the fired gesture stand out in the log
                logItem.innerHTML = `<span style="color:var(--accent-amber)">[${timeStr}]</span> ${latestFrame.fired_gesture.toUpperCase().replace('_', ' ')} (Conf: ${(latestFrame.gesture_confidence * 100).toFixed(0)}%)`;
                
                logStream.insertBefore(logItem, logStream.children[1]); // Insert after the <h2>

                // Limit log length to prevent memory leaks
                if (logStream.children.length > 15) {
                    logStream.lastChild.remove();
                }
            }
        };

        ws.onclose = () => {
            overlay.style.display = 'block';
            camStatus.innerText = 'CAM: DISCONNECTED';
            camStatus.style.color = 'var(--accent-amber)';
            setTimeout(connectWS, 2000); // Auto-reconnect
        };
    }
    connectWS();

    // Render Loop (60 FPS)
    function render() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);

        if (latestFrame) {
            // Data is flowing! Update FPS.
            fpsPill.innerText = 'FPS: 30';

            if (latestFrame.hands && latestFrame.hands.length > 0) {
                latestFrame.hands.forEach(hand => {
                    const lms = hand.landmarks;
                    
                    // Draw Bones
                    ctx.strokeStyle = '#00E5FF';
                    ctx.lineWidth = 2;
                    ctx.shadowBlur = 8;
                    ctx.shadowColor = '#00E5FF';

                    HAND_CONNECTIONS.forEach(pair => {
                        const pt1 = lms[pair[0]];
                        const pt2 = lms[pair[1]];
                        if(pt1 && pt2) {
                            ctx.beginPath();
                            ctx.moveTo(pt1.x * canvas.width, pt1.y * canvas.height);
                            ctx.lineTo(pt2.x * canvas.width, pt2.y * canvas.height);
                            ctx.stroke();
                        }
                    });

                    // Draw Joints
                    lms.forEach(lm => {
                        ctx.beginPath();
                        ctx.arc(lm.x * canvas.width, lm.y * canvas.height, 4, 0, 2 * Math.PI);
                        ctx.fillStyle = '#FFFFFF';
                        ctx.fill();
                        ctx.strokeStyle = '#FF9F1C'; // Stark amber accent
                        ctx.lineWidth = 1;
                        ctx.stroke();
                    });
                });
            }
        }
        requestAnimationFrame(render);
    }
    render();
});