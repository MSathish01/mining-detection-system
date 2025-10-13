#!/usr/bin/env python3
"""
Create Modern Enhanced Mining Dashboard with Sidebar Navigation
"""

import os

def create_modern_dashboard():
    """Generate a modern, beautiful enhanced dashboard with sidebar"""
    
    html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Mining Detection Dashboard</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        :root {
            --primary: #6366f1;
            --primary-dark: #4f46e5;
            --secondary: #8b5cf6;
            --success: #10b981;
            --warning: #f59e0b;
            --danger: #ef4444;
            --info: #3b82f6;
            --dark: #1e293b;
            --light: #f8fafc;
            --gray: #64748b;
        }
        
        body {
            font-family: 'Inter', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: var(--dark);
            line-height: 1.6;
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1600px;
            margin: 0 auto;
        }
        
        /* Header */
        .dashboard-header {
            background: linear-gradient(135deg, rgba(255,255,255,0.95), rgba(255,255,255,0.9));
            backdrop-filter: blur(10px);
            padding: 30px 40px;
            border-radius: 20px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
            margin-bottom: 30px;
            border: 2px solid rgba(255,255,255,0.5);
        }
        
        .header-top {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
        }
        
        .header-title {
            display: flex;
            align-items: center;
            gap: 15px;
        }
        
        .header-icon {
            font-size: 3rem;
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        
        .header-title h1 {
            font-size: 2.5rem;
            font-weight: 800;
            color: var(--dark);
        }
        
        .header-title p {
            color: var(--gray);
            font-size: 1.1rem;
        }
        
        .header-actions {
            display: flex;
            gap: 15px;
        }
        
        .btn {
            padding: 12px 24px;
            border-radius: 12px;
            border: none;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            display: inline-flex;
            align-items: center;
            gap: 8px;
            text-decoration: none;
            font-size: 0.95rem;
        }
        
        .btn-primary {
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            color: white;
        }
        
        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 30px rgba(99, 102, 241, 0.4);
        }
        
        .btn-outline {
            background: white;
            color: var(--primary);
            border: 2px solid var(--primary);
        }
        
        .btn-outline:hover {
            background: var(--primary);
            color: white;
        }
        
        /* Stats Grid */
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .stat-card {
            background: white;
            padding: 30px;
            border-radius: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
            transition: all 0.3s ease;
            border: 2px solid transparent;
            position: relative;
            overflow: hidden;
        }
        
        .stat-card::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 4px;
            background: linear-gradient(90deg, var(--primary), var(--secondary));
        }
        
        .stat-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 15px 40px rgba(0,0,0,0.15);
            border-color: var(--primary);
        }
        
        .stat-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }
        
        .stat-icon {
            width: 50px;
            height: 50px;
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.5rem;
        }
        
        .stat-icon.success { background: rgba(16, 185, 129, 0.1); color: var(--success); }
        .stat-icon.warning { background: rgba(245, 158, 11, 0.1); color: var(--warning); }
        .stat-icon.danger { background: rgba(239, 68, 68, 0.1); color: var(--danger); }
        .stat-icon.info { background: rgba(59, 130, 246, 0.1); color: var(--info); }
        
        .stat-value {
            font-size: 2.5rem;
            font-weight: 800;
            color: var(--dark);
            margin-bottom: 5px;
        }
        
        .stat-label {
            color: var(--gray);
            font-size: 0.9rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        .stat-change {
            display: inline-flex;
            align-items: center;
            gap: 5px;
            padding: 4px 10px;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: 600;
            margin-top: 10px;
        }
        
        .stat-change.positive {
            background: rgba(16, 185, 129, 0.1);
            color: var(--success);
        }
        
        .stat-change.negative {
            background: rgba(239, 68, 68, 0.1);
            color: var(--danger);
        }
        
        /* Content Grid */
        .content-grid {
            display: grid;
            grid-template-columns: 2fr 1fr;
            gap: 30px;
            margin-bottom: 30px;
        }
        
        .card {
            background: white;
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
            border: 2px solid transparent;
            transition: all 0.3s ease;
        }
        
        .card:hover {
            border-color: var(--primary);
            box-shadow: 0 15px 40px rgba(0,0,0,0.15);
        }
        
        .card-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 25px;
            padding-bottom: 15px;
            border-bottom: 2px solid var(--border);
        }
        
        .card-title {
            font-size: 1.5rem;
            font-weight: 700;
            color: var(--dark);
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .card-title i {
            color: var(--primary);
        }
        
        /* Charts */
        .chart-container {
            width: 100%;
            height: 400px;
            margin-top: 20px;
        }
        
        /* Table */
        .data-table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }
        
        .data-table thead {
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            color: white;
        }
        
        .data-table th {
            padding: 15px;
            text-align: left;
            font-weight: 600;
            font-size: 0.9rem;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        .data-table td {
            padding: 15px;
            border-bottom: 1px solid var(--border);
        }
        
        .data-table tbody tr:hover {
            background: var(--light);
        }
        
        .badge {
            display: inline-block;
            padding: 6px 12px;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: 600;
        }
        
        .badge-success {
            background: rgba(16, 185, 129, 0.1);
            color: var(--success);
        }
        
        .badge-danger {
            background: rgba(239, 68, 68, 0.1);
            color: var(--danger);
        }
        
        .badge-warning {
            background: rgba(245, 158, 11, 0.1);
            color: var(--warning);
        }
        
        /* Alert */
        .alert {
            padding: 20px;
            border-radius: 12px;
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            gap: 15px;
        }
        
        .alert-warning {
            background: rgba(245, 158, 11, 0.1);
            border-left: 4px solid var(--warning);
            color: #92400e;
        }
        
        .alert-info {
            background: rgba(59, 130, 246, 0.1);
            border-left: 4px solid var(--info);
            color: #1e40af;
        }
        
        .alert i {
            font-size: 1.5rem;
        }
        
        /* Progress Bar */
        .progress-bar {
            width: 100%;
            height: 10px;
            background: var(--border);
            border-radius: 10px;
            overflow: hidden;
            margin-top: 10px;
        }
        
        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, var(--primary), var(--secondary));
            border-radius: 10px;
            transition: width 1s ease;
        }
        
        /* Responsive */
        @media (max-width: 1200px) {
            .content-grid {
                grid-template-columns: 1fr;
            }
        }
        
        @media (max-width: 768px) {
            .stats-grid {
                grid-template-columns: 1fr;
            }
            
            .header-top {
                flex-direction: column;
                gap: 20px;
            }
            
            .header-actions {
                width: 100%;
                flex-direction: column;
            }
            
            .btn {
                width: 100%;
                justify-content: center;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- Header -->
        <div class="dashboard-header">
            <div class="header-top">
                <div class="header-title">
                    <i class="fas fa-chart-line header-icon"></i>
                    <div>
                        <h1>Enhanced Mining Dashboard</h1>
                        <p>Real-time Mining Detection & Compliance Monitoring</p>
                    </div>
                </div>
                <div class="header-actions">
                    <a href="index.html" class="btn btn-outline">
                        <i class="fas fa-home"></i> Home
                    </a>
                    <button class="btn btn-primary" onclick="refreshData()">
                        <i class="fas fa-sync-alt"></i> Refresh
                    </button>
                </div>
            </div>
            
            <div class="alert alert-info">
                <i class="fas fa-info-circle"></i>
                <div>
                    <strong>System Status:</strong> All monitoring systems operational. Last updated: <span id="lastUpdate"></span>
                </div>
            </div>
        </div>

        <!-- Stats Grid -->
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-header">
                    <div class="stat-icon success">
                        <i class="fas fa-check-circle"></i>
                    </div>
                </div>
                <div class="stat-value">42</div>
                <div class="stat-label">Mining Areas Detected</div>
                <div class="stat-change positive">
                    <i class="fas fa-arrow-up"></i> 12% from last scan
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: 85%"></div>
                </div>
            </div>

            <div class="stat-card">
                <div class="stat-header">
                    <div class="stat-icon warning">
                        <i class="fas fa-exclamation-triangle"></i>
                    </div>
                </div>
                <div class="stat-value">33</div>
                <div class="stat-label">Illegal Mining Sites</div>
                <div class="stat-change negative">
                    <i class="fas fa-arrow-up"></i> Requires attention
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: 78%; background: linear-gradient(90deg, #f59e0b, #ef4444);"></div>
                </div>
            </div>

            <div class="stat-card">
                <div class="stat-header">
                    <div class="stat-icon info">
                        <i class="fas fa-map-marked-alt"></i>
                    </div>
                </div>
                <div class="stat-value">4,136 ha</div>
                <div class="stat-label">Total Area Affected</div>
                <div class="stat-change positive">
                    <i class="fas fa-chart-line"></i> 39.45% coverage
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: 39%"></div>
                </div>
            </div>

            <div class="stat-card">
                <div class="stat-header">
                    <div class="stat-icon danger">
                        <i class="fas fa-mountain"></i>
                    </div>
                </div>
                <div class="stat-value">1,547 ha</div>
                <div class="stat-label">Illegal Mining Area</div>
                <div class="stat-change negative">
                    <i class="fas fa-exclamation"></i> Critical
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: 37%; background: linear-gradient(90deg, #ef4444, #dc2626);"></div>
                </div>
            </div>
        </div>

        <!-- Alert -->
        <div class="alert alert-warning">
            <i class="fas fa-exclamation-triangle"></i>
            <div>
                <strong>Compliance Alert:</strong> 33 illegal mining areas detected outside authorized boundaries. Immediate action recommended.
            </div>
        </div>

        <!-- Content Grid -->
        <div class="content-grid">
            <!-- Main Chart -->
            <div class="card">
                <div class="card-header">
                    <h2 class="card-title">
                        <i class="fas fa-chart-bar"></i>
                        Mining Area Distribution
                    </h2>
                    <select class="btn btn-outline" style="padding: 8px 16px;">
                        <option>Last 30 Days</option>
                        <option>Last 90 Days</option>
                        <option>Last Year</option>
                    </select>
                </div>
                <div class="chart-container" id="areaChart"></div>
            </div>

            <!-- Legal Status -->
            <div class="card">
                <div class="card-header">
                    <h2 class="card-title">
                        <i class="fas fa-balance-scale"></i>
                        Legal Status
                    </h2>
                </div>
                <div class="chart-container" id="statusChart"></div>
            </div>
        </div>

        <!-- Data Table -->
        <div class="card">
            <div class="card-header">
                <h2 class="card-title">
                    <i class="fas fa-table"></i>
                    Detected Mining Areas
                </h2>
                <button class="btn btn-primary" onclick="exportData()">
                    <i class="fas fa-download"></i> Export CSV
                </button>
            </div>
            <table class="data-table">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Area (ha)</th>
                        <th>Legal Status</th>
                        <th>Detection Date</th>
                        <th>Confidence</th>
                        <th>Action</th>
                    </tr>
                </thead>
                <tbody id="dataTableBody">
                    <!-- Data will be populated by JavaScript -->
                </tbody>
            </table>
        </div>
    </div>

    <script>
        // Update timestamp
        document.getElementById('lastUpdate').textContent = new Date().toLocaleString();

        // Sample data for demonstration
        const miningData = [
            { id: 1, area: 245.3, status: 'Legal', date: '2024-10-01', confidence: 92 },
            { id: 2, area: 156.7, status: 'Illegal', date: '2024-10-02', confidence: 88 },
            { id: 3, area: 189.2, status: 'Illegal', date: '2024-10-03', confidence: 95 },
            { id: 4, area: 312.5, status: 'Legal', date: '2024-10-04', confidence: 91 },
            { id: 5, area: 98.4, status: 'Illegal', date: '2024-10-05', confidence: 87 },
            { id: 6, area: 267.8, status: 'Legal', date: '2024-10-06', confidence: 93 },
            { id: 7, area: 134.6, status: 'Illegal', date: '2024-10-07', confidence: 89 },
            { id: 8, area: 421.9, status: 'Legal', date: '2024-10-08', confidence: 94 }
        ];

        // Populate table
        function populateTable() {
            const tbody = document.getElementById('dataTableBody');
            tbody.innerHTML = miningData.map(item => `
                <tr>
                    <td><strong>#${item.id}</strong></td>
                    <td>${item.area.toFixed(1)} ha</td>
                    <td><span class="badge badge-${item.status === 'Legal' ? 'success' : 'danger'}">${item.status}</span></td>
                    <td>${item.date}</td>
                    <td>${item.confidence}%</td>
                    <td>
                        <button class="btn btn-outline" style="padding: 6px 12px; font-size: 0.85rem;">
                            <i class="fas fa-eye"></i> View
                        </button>
                    </td>
                </tr>
            `).join('');
        }

        // Area Distribution Chart
        const areaTrace = {
            x: ['Legal Mining', 'Illegal Mining', 'Unknown'],
            y: [2589, 1547, 0],
            type: 'bar',
            marker: {
                color: ['#10b981', '#ef4444', '#64748b'],
                line: { width: 0 }
            }
        };

        const areaLayout = {
            title: '',
            xaxis: { title: 'Category' },
            yaxis: { title: 'Area (hectares)' },
            plot_bgcolor: '#f8fafc',
            paper_bgcolor: 'white',
            font: { family: 'Inter' }
        };

        Plotly.newPlot('areaChart', [areaTrace], areaLayout, {responsive: true});

        // Legal Status Pie Chart
        const statusTrace = {
            values: [9, 33, 0],
            labels: ['Legal', 'Illegal', 'Unknown'],
            type: 'pie',
            marker: {
                colors: ['#10b981', '#ef4444', '#64748b']
            },
            textinfo: 'label+percent',
            textposition: 'inside'
        };

        const statusLayout = {
            title: '',
            showlegend: true,
            paper_bgcolor: 'white',
            font: { family: 'Inter' }
        };

        Plotly.newPlot('statusChart', [statusTrace], statusLayout, {responsive: true});

        // Functions
        function refreshData() {
            location.reload();
        }

        function exportData() {
            alert('Exporting data to CSV...');
        }

        // Initialize
        populateTable();
    </script>
</body>
</html>"""
    
    # Write to file
    output_path = os.path.join('outputs', 'enhanced_mining_dashboard.html')
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"✅ Modern enhanced dashboard created: {output_path}")

if __name__ == '__main__':
    create_modern_dashboard()
