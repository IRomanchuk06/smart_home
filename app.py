#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from flask import Flask, render_template_string, jsonify, request
from datetime import datetime
import json
import os

app = Flask(__name__)

# ===== БАЗА ДАННЫХ В ПАМЯТИ =====
DATABASE = {
    'user': {
        'name': 'Иван Петров',
        'email': 'ivan.petrov@example.com',
        'phone': '+375 29 123-45-67',
        'temperature': 23.5,
        'brightness': 75,
        'wake_time': '07:00'
    },
    'devices': [
        {'id': 1, 'name': 'Умная лампа', 'type': 'light', 'category': 'lighting', 'location': 'Гостиная', 'status': 'online'},
        {'id': 2, 'name': 'Умный термостат', 'type': 'thermostat', 'category': 'climate', 'location': 'Гостиная', 'status': 'online'},
        {'id': 3, 'name': 'Умный замок', 'type': 'lock', 'category': 'security', 'location': 'Входная дверь', 'status': 'online'},
        {'id': 4, 'name': 'Камера', 'type': 'camera', 'category': 'security', 'location': 'Прихожая', 'status': 'online'},
        {'id': 5, 'name': 'Умная розетка', 'type': 'socket', 'category': 'lighting', 'location': 'Кухня', 'status': 'offline'},
        {'id': 6, 'name': 'Датчик движения', 'type': 'sensor', 'category': 'security', 'location': 'Коридор', 'status': 'online'},
    ],
    'scenarios': [
        {'id': 1, 'name': 'Доброе утро', 'description': 'Включить свет, открыть шторы', 'trigger': 'schedule', 'time': '07:00', 'active': True},
        {'id': 2, 'name': 'Киновечер', 'description': 'Приглушить свет, закрыть шторы', 'trigger': 'voice', 'time': '', 'active': True},
        {'id': 3, 'name': 'Спокойной ночи', 'description': 'Выключить всё, включить охрану', 'trigger': 'schedule', 'time': '23:00', 'active': True},
        {'id': 4, 'name': 'Экономия энергии', 'description': 'Оптимизация потребления', 'trigger': 'sensor', 'time': '', 'active': True},
    ],
    'security_events': [
        {'id': 1, 'type': 'Дверь открыта', 'description': 'Входная дверь', 'time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')},
        {'id': 2, 'type': 'Движение обнаружено', 'description': 'Коридор', 'time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')},
    ],
    'next_device_id': 7,
    'next_scenario_id': 5,
    'next_event_id': 3
}

# ===== API ENDPOINTS =====

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/dashboard')
def get_dashboard():
    user = DATABASE['user']
    devices = DATABASE['devices']
    scenarios = [s for s in DATABASE['scenarios'] if s['active']]

    return jsonify({
        'user': {'name': user['name']},
        'stats': {
            'devices': len(devices),
            'online_devices': len([d for d in devices if d['status'] == 'online']),
            'scenarios': len(scenarios)
        },
        'climate': {
            'temperature': user['temperature'],
            'humidity': 45
        },
        'energy': {
            'consumption': 2.3,
            'cost': 45.60
        }
    })

@app.route('/api/devices')
def get_devices():
    return jsonify(DATABASE['devices'])

@app.route('/api/devices/<int:device_id>/toggle', methods=['POST'])
def toggle_device(device_id):
    for device in DATABASE['devices']:
        if device['id'] == device_id:
            device['status'] = 'offline' if device['status'] == 'online' else 'online'
            return jsonify({'success': True, 'status': device['status']})
    return jsonify({'success': False, 'error': 'Device not found'}), 404

@app.route('/api/devices', methods=['POST'])
def add_device():
    data = request.json
    new_device = {
        'id': DATABASE['next_device_id'],
        'name': data.get('name', 'Новое устройство'),
        'type': data.get('type', 'other'),
        'category': data.get('category', 'other'),
        'location': data.get('location', 'Не указано'),
        'status': 'offline'
    }
    DATABASE['devices'].append(new_device)
    DATABASE['next_device_id'] += 1
    return jsonify(new_device)

@app.route('/api/devices/<int:device_id>', methods=['DELETE'])
def delete_device(device_id):
    DATABASE['devices'] = [d for d in DATABASE['devices'] if d['id'] != device_id]
    return jsonify({'success': True})

@app.route('/api/scenarios')
def get_scenarios():
    return jsonify(DATABASE['scenarios'])

@app.route('/api/scenarios', methods=['POST'])
def add_scenario():
    data = request.json
    new_scenario = {
        'id': DATABASE['next_scenario_id'],
        'name': data.get('name', 'Новый сценарий'),
        'description': data.get('description', ''),
        'trigger': data.get('trigger', 'manual'),
        'time': data.get('time', ''),
        'active': True
    }
    DATABASE['scenarios'].append(new_scenario)
    DATABASE['next_scenario_id'] += 1
    return jsonify(new_scenario)

@app.route('/api/scenarios/<int:scenario_id>', methods=['DELETE'])
def delete_scenario(scenario_id):
    DATABASE['scenarios'] = [s for s in DATABASE['scenarios'] if s['id'] != scenario_id]
    return jsonify({'success': True})

@app.route('/api/scenarios/<int:scenario_id>/toggle', methods=['POST'])
def toggle_scenario(scenario_id):
    for scenario in DATABASE['scenarios']:
        if scenario['id'] == scenario_id:
            scenario['active'] = not scenario['active']
            return jsonify({'success': True, 'active': scenario['active']})
    return jsonify({'success': False}), 404

@app.route('/api/security/events')
def get_security_events():
    return jsonify(DATABASE['security_events'])

@app.route('/api/security/mode', methods=['POST'])
def set_security_mode():
    data = request.json
    mode = data.get('mode', 'full')
    return jsonify({'success': True, 'mode': mode})

@app.route('/api/profile')
def get_profile():
    user = DATABASE['user']
    return jsonify({
        'name': user['name'],
        'email': user['email'],
        'phone': user['phone'],
        'preferences': {
            'temperature': user['temperature'],
            'brightness': user['brightness'],
            'wake_time': user['wake_time']
        },
        'stats': {
            'devices': len(DATABASE['devices']),
            'scenarios': len(DATABASE['scenarios'])
        }
    })

@app.route('/api/profile/preferences', methods=['POST'])
def update_preferences():
    data = request.json
    user = DATABASE['user']
    user['temperature'] = float(data.get('temperature', user['temperature']))
    user['brightness'] = int(data.get('brightness', user['brightness']))
    user['wake_time'] = data.get('wake_time', user['wake_time'])
    return jsonify({'success': True})

# ===== HTML TEMPLATE (из предыдущей версии) =====
HTML_TEMPLATE = '''<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Умный дом</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, sans-serif; background: #f5f7fa; color: #333; }
        .container { display: flex; min-height: 100vh; }
        .sidebar { width: 250px; background: linear-gradient(180deg, #1e3c72 0%, #2a5298 100%); color: white; padding: 20px; position: fixed; height: 100vh; }
        .logo { font-size: 24px; margin-bottom: 40px; }
        .nav-menu { list-style: none; }
        .nav-menu li { margin-bottom: 10px; }
        .nav-link { display: block; padding: 12px 16px; color: rgba(255,255,255,0.8); text-decoration: none; border-radius: 8px; cursor: pointer; transition: 0.3s; }
        .nav-link:hover { background: rgba(255,255,255,0.1); }
        .nav-link.active { background: rgba(255,255,255,0.2); font-weight: 600; }
        .main { margin-left: 250px; flex: 1; padding: 20px 40px; }
        h1 { font-size: 32px; color: #1e3c72; margin-bottom: 10px; }
        .subtitle { color: #666; margin-bottom: 30px; }
        .page { display: none; }
        .page.active { display: block; }
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 20px; margin-top: 20px; }
        .card { background: white; border-radius: 12px; padding: 24px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }
        .card h3 { margin-bottom: 16px; color: #1e3c72; }
        .btn { padding: 10px 20px; border: none; border-radius: 8px; font-size: 14px; cursor: pointer; transition: 0.3s; }
        .btn-primary { background: #1e3c72; color: white; }
        .btn-primary:hover { background: #2a5298; }
        .btn-secondary { background: #f5f7fa; color: #333; border: 1px solid #ddd; }
        .btn-danger { background: #f44336; color: white; }
        .btn-success { background: #4caf50; color: white; }
        .btn-sm { padding: 6px 12px; font-size: 12px; }
        .device-card { background: white; border-radius: 12px; padding: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }
        .device-header { display: flex; justify-content: space-between; margin-bottom: 12px; }
        .device-name { font-weight: 600; font-size: 16px; }
        .device-status { padding: 4px 10px; border-radius: 12px; font-size: 11px; font-weight: 600; }
        .device-status.online { background: #e8f5e9; color: #4caf50; }
        .device-status.offline { background: #ffebee; color: #f44336; }
        .device-details { color: #666; font-size: 14px; margin-bottom: 16px; }
        .device-actions { display: flex; gap: 8px; }
        .scenario-card { background: white; border-radius: 12px; padding: 20px; margin-bottom: 16px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }
        .scenario-header { display: flex; justify-content: space-between; margin-bottom: 12px; }
        .scenario-name { font-weight: 600; font-size: 18px; }
        .scenario-actions { margin-top: 12px; display: flex; gap: 8px; }
        .modal { display: none; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.5); z-index: 1000; }
        .modal.show { display: flex; align-items: center; justify-content: center; }
        .modal-content { background: white; border-radius: 12px; padding: 30px; max-width: 500px; width: 90%; }
        .modal-header { display: flex; justify-content: space-between; margin-bottom: 20px; }
        .close { font-size: 32px; cursor: pointer; color: #999; }
        .form-group { margin-bottom: 16px; }
        .form-group label { display: block; margin-bottom: 8px; font-weight: 600; }
        .form-group input, .form-group select { width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 6px; font-size: 14px; }
        .stat-value { font-size: 48px; font-weight: bold; color: #1e3c72; text-align: center; }
        .stat-label { color: #666; margin-top: 8px; text-align: center; }
        .security-modes { display: flex; gap: 10px; margin: 20px 0; }
        .mode-btn { flex: 1; padding: 12px; border: 2px solid #ddd; background: white; border-radius: 8px; cursor: pointer; font-weight: 600; }
        .mode-btn.active { background: #4caf50; color: white; border-color: #4caf50; }
        .toolbar { display: flex; gap: 16px; margin: 20px 0; }
    </style>
</head>
<body>
    <div class="container">
        <nav class="sidebar">
            <div class="logo">🏠 Умный дом</div>
            <ul class="nav-menu">
                <li><a class="nav-link active" onclick="showPage('home')">📊 Главная</a></li>
                <li><a class="nav-link" onclick="showPage('devices')">💡 Устройства</a></li>
                <li><a class="nav-link" onclick="showPage('scenarios')">⚙️ Сценарии</a></li>
                <li><a class="nav-link" onclick="showPage('security')">🔒 Безопасность</a></li>
                <li><a class="nav-link" onclick="showPage('profile')">👤 Профиль</a></li>
            </ul>
        </nav>

        <main class="main">
            <!-- Home Page -->
            <div id="page-home" class="page active">
                <h1>Добро пожаловать домой, <span id="userName">Иван</span>!</h1>
                <p class="subtitle">Текущее состояние вашего умного дома</p>
                <div class="grid">
                    <div class="card">
                        <h3>🌡️ Климат</h3>
                        <div class="stat-value" id="temperature">23.5</div>
                        <div style="text-align:center">°C Гостиная</div>
                        <div style="text-align:center; margin-top:10px">Влажность: <span id="humidity">45</span>%</div>
                    </div>
                    <div class="card">
                        <h3>💡 Устройства</h3>
                        <div class="stat-value" id="devicesCount">6</div>
                        <div class="stat-label">Всего устройств</div>
                        <div style="margin-top:16px; text-align:center">
                            <span style="color:#4caf50; font-size:18px; font-weight:bold" id="onlineCount">4</span>
                            <span style="color:#666"> онлайн</span>
                        </div>
                    </div>
                    <div class="card">
                        <h3>⚡ Энергия</h3>
                        <div style="font-size:36px; font-weight:bold; color:#ff9800; text-align:center" id="energy">2.3</div>
                        <div style="text-align:center">кВт·ч</div>
                        <div style="font-size:24px; font-weight:bold; margin-top:10px; text-align:center">₽<span id="cost">45.60</span></div>
                    </div>
                </div>
            </div>

            <!-- Devices Page -->
            <div id="page-devices" class="page">
                <h1>Управление устройствами</h1>
                <p class="subtitle">Все подключенные устройства</p>
                <div class="toolbar">
                    <button class="btn btn-primary" onclick="showAddDeviceModal()">+ Добавить устройство</button>
                </div>
                <div id="devicesList" class="grid"></div>
            </div>

            <!-- Scenarios Page -->
            <div id="page-scenarios" class="page">
                <h1>Сценарии и автоматизация</h1>
                <p class="subtitle">Создавайте правила для дома</p>
                <button class="btn btn-primary" onclick="showAddScenarioModal()">+ Создать сценарий</button>
                <div id="scenariosList" style="margin-top:20px"></div>
            </div>

            <!-- Security Page -->
            <div id="page-security" class="page">
                <h1>Система безопасности</h1>
                <p class="subtitle">Мониторинг безопасности</p>
                <div class="card">
                    <h3>Режим охраны</h3>
                    <div class="security-modes">
                        <button class="mode-btn active" onclick="setSecurityMode('full')">Полная</button>
                        <button class="mode-btn" onclick="setSecurityMode('night')">Ночная</button>
                        <button class="mode-btn" onclick="setSecurityMode('off')">Отключена</button>
                    </div>
                </div>
                <div class="card" style="margin-top:20px">
                    <h3>События</h3>
                    <div id="securityEvents"></div>
                </div>
            </div>

            <!-- Profile Page -->
            <div id="page-profile" class="page">
                <h1>Мой профиль</h1>
                <p class="subtitle">Управление настройками</p>
                <div class="grid">
                    <div class="card">
                        <h3>Мои предпочтения</h3>
                        <div class="form-group">
                            <label>Температура комфорта</label>
                            <input type="number" id="prefTemp" step="0.5"> °C
                        </div>
                        <div class="form-group">
                            <label>Яркость: <span id="brightnessValue">75</span>%</label>
                            <input type="range" id="prefBrightness" min="0" max="100" value="75" 
                                   oninput="document.getElementById('brightnessValue').textContent=this.value">
                        </div>
                        <div class="form-group">
                            <label>Время пробуждения</label>
                            <input type="time" id="prefWakeTime">
                        </div>
                        <button class="btn btn-primary" onclick="savePreferences()">Сохранить</button>
                    </div>
                </div>
            </div>
        </main>
    </div>

    <!-- Modals -->
    <div id="addDeviceModal" class="modal">
        <div class="modal-content">
            <div class="modal-header">
                <h2>Добавить устройство</h2>
                <span class="close" onclick="closeModal('addDeviceModal')">&times;</span>
            </div>
            <div class="form-group">
                <label>Название</label>
                <input type="text" id="newDeviceName" placeholder="Умная лампа">
            </div>
            <div class="form-group">
                <label>Тип</label>
                <select id="newDeviceType">
                    <option value="light">Освещение</option>
                    <option value="thermostat">Термостат</option>
                    <option value="lock">Замок</option>
                    <option value="camera">Камера</option>
                </select>
            </div>
            <div class="form-group">
                <label>Категория</label>
                <select id="newDeviceCategory">
                    <option value="lighting">Освещение</option>
                    <option value="climate">Климат</option>
                    <option value="security">Безопасность</option>
                </select>
            </div>
            <div class="form-group">
                <label>Расположение</label>
                <input type="text" id="newDeviceLocation" placeholder="Гостиная">
            </div>
            <button class="btn btn-primary" onclick="addDevice()">Добавить</button>
        </div>
    </div>

    <div id="addScenarioModal" class="modal">
        <div class="modal-content">
            <div class="modal-header">
                <h2>Создать сценарий</h2>
                <span class="close" onclick="closeModal('addScenarioModal')">&times;</span>
            </div>
            <div class="form-group">
                <label>Название</label>
                <input type="text" id="newScenarioName" placeholder="Мой сценарий">
            </div>
            <div class="form-group">
                <label>Описание</label>
                <input type="text" id="newScenarioDesc" placeholder="Что делает">
            </div>
            <div class="form-group">
                <label>Триггер</label>
                <select id="newScenarioTrigger">
                    <option value="schedule">По расписанию</option>
                    <option value="voice">Голосовая команда</option>
                    <option value="sensor">По датчику</option>
                </select>
            </div>
            <div class="form-group">
                <label>Время</label>
                <input type="time" id="newScenarioTime">
            </div>
            <button class="btn btn-primary" onclick="addScenario()">Создать</button>
        </div>
    </div>

    <script>
        function showPage(name) {
            document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
            document.getElementById('page-' + name).classList.add('active');
            document.querySelectorAll('.nav-link').forEach(l => l.classList.remove('active'));
            event.target.classList.add('active');
            if (name === 'home') loadDashboard();
            if (name === 'devices') loadDevices();
            if (name === 'scenarios') loadScenarios();
            if (name === 'security') loadSecurity();
            if (name === 'profile') loadProfile();
        }
        async function api(url, options = {}) {
            const response = await fetch(url, {headers: {'Content-Type': 'application/json'}, ...options});
            return response.json();
        }
        async function loadDashboard() {
            const data = await api('/api/dashboard');
            document.getElementById('userName').textContent = data.user.name.split(' ')[0];
            document.getElementById('temperature').textContent = data.climate.temperature;
            document.getElementById('humidity').textContent = data.climate.humidity;
            document.getElementById('devicesCount').textContent = data.stats.devices;
            document.getElementById('onlineCount').textContent = data.stats.online_devices;
            document.getElementById('energy').textContent = data.energy.consumption;
            document.getElementById('cost').textContent = data.energy.cost;
        }
        async function loadDevices() {
            const devices = await api('/api/devices');
            document.getElementById('devicesList').innerHTML = devices.map(d => `
                <div class="device-card">
                    <div class="device-header">
                        <div class="device-name">${d.name}</div>
                        <span class="device-status ${d.status}">${d.status === 'online' ? '● Онлайн' : '○ Офлайн'}</span>
                    </div>
                    <div class="device-details">📍 ${d.location} | 🔧 ${d.type}</div>
                    <div class="device-actions">
                        <button class="btn btn-sm ${d.status === 'online' ? 'btn-secondary' : 'btn-success'}" 
                                onclick="toggleDevice(${d.id})">${d.status === 'online' ? 'Выключить' : 'Включить'}</button>
                        <button class="btn btn-sm btn-danger" onclick="deleteDevice(${d.id})">Удалить</button>
                    </div>
                </div>
            `).join('');
        }
        async function toggleDevice(id) {
            await api('/api/devices/' + id + '/toggle', {method: 'POST'});
            loadDevices(); loadDashboard();
        }
        async function deleteDevice(id) {
            if (confirm('Удалить?')) {
                await api('/api/devices/' + id, {method: 'DELETE'});
                loadDevices(); loadDashboard();
            }
        }
        function showAddDeviceModal() { document.getElementById('addDeviceModal').classList.add('show'); }
        async function addDevice() {
            await api('/api/devices', {
                method: 'POST',
                body: JSON.stringify({
                    name: document.getElementById('newDeviceName').value,
                    type: document.getElementById('newDeviceType').value,
                    category: document.getElementById('newDeviceCategory').value,
                    location: document.getElementById('newDeviceLocation').value
                })
            });
            closeModal('addDeviceModal'); loadDevices(); loadDashboard();
        }
        async function loadScenarios() {
            const scenarios = await api('/api/scenarios');
            document.getElementById('scenariosList').innerHTML = scenarios.map(s => `
                <div class="scenario-card">
                    <div class="scenario-header">
                        <div class="scenario-name">${s.name}</div>
                        <span style="padding:4px 12px; background:${s.active ? '#e8f5e9' : '#ffebee'}; 
                              color:${s.active ? '#4caf50' : '#f44336'}; border-radius:12px; font-size:12px">
                            ${s.active ? '✓ Активен' : '○ Выключен'}</span>
                    </div>
                    <div style="color:#666; margin:8px 0">${s.description}</div>
                    <div class="scenario-actions">
                        <button class="btn btn-sm ${s.active ? 'btn-secondary' : 'btn-success'}" 
                                onclick="toggleScenario(${s.id})">${s.active ? 'Выключить' : 'Включить'}</button>
                        <button class="btn btn-sm btn-danger" onclick="deleteScenario(${s.id})">Удалить</button>
                    </div>
                </div>
            `).join('');
        }
        async function toggleScenario(id) {
            await api('/api/scenarios/' + id + '/toggle', {method: 'POST'});
            loadScenarios();
        }
        async function deleteScenario(id) {
            if (confirm('Удалить?')) {
                await api('/api/scenarios/' + id, {method: 'DELETE'});
                loadScenarios();
            }
        }
        function showAddScenarioModal() { document.getElementById('addScenarioModal').classList.add('show'); }
        async function addScenario() {
            await api('/api/scenarios', {
                method: 'POST',
                body: JSON.stringify({
                    name: document.getElementById('newScenarioName').value,
                    description: document.getElementById('newScenarioDesc').value,
                    trigger: document.getElementById('newScenarioTrigger').value,
                    time: document.getElementById('newScenarioTime').value
                })
            });
            closeModal('addScenarioModal'); loadScenarios();
        }
        async function loadSecurity() {
            const events = await api('/api/security/events');
            document.getElementById('securityEvents').innerHTML = events.map(e => `
                <div style="padding:12px; border-left:3px solid #1e3c72; background:#f5f7fa; margin-bottom:10px">
                    <div style="font-weight:600">${e.type}</div>
                    <div style="color:#666; font-size:14px">${e.description}</div>
                    <div style="color:#999; font-size:12px">${e.time}</div>
                </div>
            `).join('');
        }
        async function setSecurityMode(mode) {
            await api('/api/security/mode', {method: 'POST', body: JSON.stringify({mode})});
            document.querySelectorAll('.mode-btn').forEach(b => b.classList.remove('active'));
            event.target.classList.add('active');
        }
        async function loadProfile() {
            const p = await api('/api/profile');
            document.getElementById('prefTemp').value = p.preferences.temperature;
            document.getElementById('prefBrightness').value = p.preferences.brightness;
            document.getElementById('brightnessValue').textContent = p.preferences.brightness;
            document.getElementById('prefWakeTime').value = p.preferences.wake_time;
        }
        async function savePreferences() {
            await api('/api/profile/preferences', {
                method: 'POST',
                body: JSON.stringify({
                    temperature: document.getElementById('prefTemp').value,
                    brightness: document.getElementById('prefBrightness').value,
                    wake_time: document.getElementById('prefWakeTime').value
                })
            });
            alert('✅ Сохранено!');
            loadDashboard();
        }
        function closeModal(id) { document.getElementById(id).classList.remove('show'); }
        loadDashboard();
    </script>
</body>
</html>
'''

if __name__ == '__main__':
    print('🏠 Smart Home Management System')
    print('================================')
    print('🌐 Откройте браузер: http://localhost:5000')
    print('⏹  Для остановки: Ctrl+C')
    print()
    app.run(host='0.0.0.0', port=5000, debug=True)
