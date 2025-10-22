// Web应用JavaScript
class TradingApp {
    constructor() {
        this.ws = null;
        this.isConnected = false;
        this.systemStatus = {
            is_running: false,
            mode: 'manual',
            positions: [],
            signals: [],
            risk_metrics: {}
        };
        
        this.init();
    }
    
    init() {
        this.setupWebSocket();
        this.setupEventListeners();
        this.loadSystemStatus();
        
        // 定期更新状态
        setInterval(() => {
            this.loadSystemStatus();
        }, 5000);
    }
    
    setupWebSocket() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/ws`;
        
        this.ws = new WebSocket(wsUrl);
        
        this.ws.onopen = () => {
            console.log('WebSocket连接已建立');
            this.isConnected = true;
        };
        
        this.ws.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                this.handleWebSocketMessage(data);
            } catch (error) {
                console.error('WebSocket消息解析错误:', error);
            }
        };
        
        this.ws.onclose = () => {
            console.log('WebSocket连接已关闭');
            this.isConnected = false;
            
            // 尝试重连
            setTimeout(() => {
                this.setupWebSocket();
            }, 5000);
        };
        
        this.ws.onerror = (error) => {
            console.error('WebSocket错误:', error);
        };
    }
    
    handleWebSocketMessage(data) {
        switch (data.type) {
            case 'status_update':
                this.updateSystemStatus(data.data);
                break;
            case 'data_update':
                this.updateAllData(data.data);
                break;
            case 'trade_executed':
                this.showNotification('交易执行', `交易已执行: ${data.data.side} ${data.data.amount} ${data.data.symbol}`);
                break;
        }
    }
    
    setupEventListeners() {
        // 模式切换
        document.getElementById('mode-select').addEventListener('change', (e) => {
            const mode = e.target.value;
            const manualPanel = document.getElementById('manual-trade-panel');
            
            if (mode === 'manual') {
                manualPanel.style.display = 'block';
            } else {
                manualPanel.style.display = 'none';
            }
        });
    }
    
    async loadSystemStatus() {
        try {
            const response = await fetch('/api/status');
            const data = await response.json();
            this.systemStatus = data;
            this.updateUI();
        } catch (error) {
            console.error('加载系统状态失败:', error);
        }
    }
    
    updateUI() {
        this.updateSystemStatus();
        this.updateSignals();
        this.updatePositions();
        this.updateRiskMetrics();
    }
    
    updateSystemStatus() {
        const statusElement = document.getElementById('system-status');
        const startBtn = document.getElementById('start-btn');
        const stopBtn = document.getElementById('stop-btn');
        
        if (this.systemStatus.is_running) {
            statusElement.innerHTML = '<i class="fas fa-circle text-success"></i> 系统在线';
            startBtn.disabled = true;
            stopBtn.disabled = false;
        } else {
            statusElement.innerHTML = '<i class="fas fa-circle text-danger"></i> 系统离线';
            startBtn.disabled = false;
            stopBtn.disabled = true;
        }
    }
    
    updateSignals() {
        const container = document.getElementById('signals-container');
        const signals = this.systemStatus.signals || [];
        
        if (signals.length === 0) {
            container.innerHTML = '<div class="text-center text-muted"><i class="fas fa-info-circle"></i> 暂无信号</div>';
            return;
        }
        
        container.innerHTML = signals.map(signal => `
            <div class="signal-item ${signal.signal_type}">
                <div class="d-flex justify-content-between align-items-center">
                    <div>
                        <strong>${signal.symbol}</strong>
                        <span class="badge ${signal.signal_type === 'buy' ? 'bg-success' : 'bg-danger'}">
                            ${signal.signal_type === 'buy' ? '买入' : '卖出'}
                        </span>
                    </div>
                    <div class="text-end">
                        <div class="fw-bold">$${signal.price.toFixed(2)}</div>
                        <div class="signal-confidence">置信度: ${(signal.confidence * 100).toFixed(1)}%</div>
                    </div>
                </div>
                <div class="signal-reason">${signal.reason}</div>
                <div class="text-muted small">${new Date(signal.timestamp).toLocaleString()}</div>
            </div>
        `).join('');
    }
    
    updatePositions() {
        const container = document.getElementById('positions-container');
        const positions = this.systemStatus.positions || [];
        
        if (positions.length === 0) {
            container.innerHTML = '<div class="text-center text-muted"><i class="fas fa-info-circle"></i> 暂无持仓</div>';
            return;
        }
        
        container.innerHTML = positions.map(position => `
            <div class="position-item">
                <div class="d-flex justify-content-between align-items-center">
                    <div>
                        <strong>${position.symbol}</strong>
                        <span class="badge ${position.side === 'long' ? 'bg-success' : 'bg-danger'}">
                            ${position.side === 'long' ? '多头' : '空头'}
                        </span>
                    </div>
                    <div class="text-end">
                        <div class="position-pnl ${position.unrealized_pnl >= 0 ? 'positive' : 'negative'}">
                            ${position.unrealized_pnl >= 0 ? '+' : ''}${position.unrealized_pnl.toFixed(2)}
                        </div>
                    </div>
                </div>
                <div class="row mt-2">
                    <div class="col-6">
                        <small class="text-muted">数量: ${position.size}</small>
                    </div>
                    <div class="col-6">
                        <small class="text-muted">入场价: $${position.entry_price.toFixed(2)}</small>
                    </div>
                </div>
                <div class="row">
                    <div class="col-6">
                        <small class="text-muted">当前价: $${position.current_price.toFixed(2)}</small>
                    </div>
                </div>
            </div>
        `).join('');
    }
    
    updateRiskMetrics() {
        const metrics = this.systemStatus.risk_metrics || {};
        
        document.getElementById('risk-level').textContent = metrics.risk_level || '-';
        document.getElementById('daily-pnl').textContent = metrics.daily_pnl ? `$${metrics.daily_pnl.toFixed(2)}` : '-';
        document.getElementById('max-drawdown').textContent = metrics.max_drawdown ? `${(metrics.max_drawdown * 100).toFixed(2)}%` : '-';
        document.getElementById('sharpe-ratio').textContent = metrics.sharpe_ratio ? metrics.sharpe_ratio.toFixed(2) : '-';
    }
    
    updateAllData(data) {
        this.systemStatus = data;
        this.updateUI();
    }
    
    async startSystem() {
        try {
            const response = await fetch('/api/start', { method: 'POST' });
            const result = await response.json();
            
            if (result.status === 'success') {
                this.showNotification('系统启动', result.message);
                this.loadSystemStatus();
            } else {
                this.showNotification('错误', result.message, 'error');
            }
        } catch (error) {
            this.showNotification('错误', '启动系统失败: ' + error.message, 'error');
        }
    }
    
    async stopSystem() {
        try {
            const response = await fetch('/api/stop', { method: 'POST' });
            const result = await response.json();
            
            if (result.status === 'success') {
                this.showNotification('系统停止', result.message);
                this.loadSystemStatus();
            } else {
                this.showNotification('错误', result.message, 'error');
            }
        } catch (error) {
            this.showNotification('错误', '停止系统失败: ' + error.message, 'error');
        }
    }
    
    async updateConfig() {
        const config = {
            symbol: document.getElementById('symbol-select').value,
            timeframe: document.getElementById('timeframe-select').value,
            mode: document.getElementById('mode-select').value,
            max_position_size: parseFloat(document.getElementById('max-position').value),
            stop_loss_pct: parseFloat(document.getElementById('stop-loss').value),
            take_profit_pct: parseFloat(document.getElementById('take-profit').value),
            api_key: document.getElementById('api-key').value,
            api_secret: document.getElementById('api-secret').value
        };
        
        try {
            const response = await fetch('/api/config', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(config)
            });
            const result = await response.json();
            
            if (result.status === 'success') {
                this.showNotification('配置更新', result.message);
            } else {
                this.showNotification('错误', result.message, 'error');
            }
        } catch (error) {
            this.showNotification('错误', '更新配置失败: ' + error.message, 'error');
        }
    }
    
    async updateApiConfig() {
        const apiKey = document.getElementById('api-key').value;
        const apiSecret = document.getElementById('api-secret').value;
        
        if (!apiKey || !apiSecret) {
            this.showNotification('错误', '请填写完整的API配置', 'error');
            return;
        }
        
        this.showNotification('API配置', 'API配置已更新，请重启系统生效');
    }
    
    async executeTrade() {
        const side = document.querySelector('input[name="trade-side"]:checked');
        const amount = document.getElementById('trade-amount').value;
        const price = document.getElementById('trade-price').value;
        const symbol = document.getElementById('symbol-select').value;
        
        if (!side || !amount || !price) {
            this.showNotification('错误', '请填写完整的交易信息', 'error');
            return;
        }
        
        try {
            const formData = new FormData();
            formData.append('symbol', symbol);
            formData.append('side', side.value);
            formData.append('amount', amount);
            formData.append('price', price);
            
            const response = await fetch('/api/trade', {
                method: 'POST',
                body: formData
            });
            const result = await response.json();
            
            if (result.status === 'success') {
                this.showNotification('交易执行', result.message);
                // 清空表单
                document.getElementById('trade-amount').value = '';
                document.getElementById('trade-price').value = '';
                document.querySelectorAll('input[name="trade-side"]').forEach(radio => radio.checked = false);
            } else {
                this.showNotification('错误', result.message, 'error');
            }
        } catch (error) {
            this.showNotification('错误', '执行交易失败: ' + error.message, 'error');
        }
    }
    
    showNotification(title, message, type = 'info') {
        const modal = new bootstrap.Modal(document.getElementById('notificationModal'));
        document.getElementById('notificationTitle').textContent = title;
        document.getElementById('notificationBody').textContent = message;
        
        // 设置样式
        const modalContent = document.querySelector('#notificationModal .modal-content');
        if (type === 'error') {
            modalContent.style.borderLeft = '4px solid #dc3545';
        } else if (type === 'success') {
            modalContent.style.borderLeft = '4px solid #28a745';
        } else {
            modalContent.style.borderLeft = '4px solid #007bff';
        }
        
        modal.show();
    }
}

// 全局函数
function startSystem() {
    app.startSystem();
}

function stopSystem() {
    app.stopSystem();
}

function updateConfig() {
    app.updateConfig();
}

function updateApiConfig() {
    app.updateApiConfig();
}

function executeTrade() {
    app.executeTrade();
}

// 初始化应用
const app = new TradingApp();
