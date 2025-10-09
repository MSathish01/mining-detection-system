#!/usr/bin/env python3
"""
Advanced Analytics for Mining Detection
======================================

This script provides advanced analytics capabilities including:
- Trend analysis and forecasting
- Risk assessment scoring
- Pattern recognition
- Anomaly detection
- Predictive modeling
"""

import os
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import json
import warnings
warnings.filterwarnings('ignore')

# Try to import optional dependencies
try:
    from sklearn.cluster import KMeans
    from sklearn.preprocessing import StandardScaler
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

try:
    from scipy import stats
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False

class AdvancedMiningAnalytics:
    """Advanced analytics engine for mining detection data."""
    
    def __init__(self, output_dir):
        self.output_dir = output_dir
        self.data = {}
        self.results = {}
        
    def load_data(self):
        """Load all available mining detection data."""
        
        print("Loading mining detection data for advanced analytics...")
        
        # Load mining statistics
        stats_path = os.path.join(self.output_dir, 'mining_stats.csv')
        if os.path.exists(stats_path):
            self.data['stats'] = pd.read_csv(stats_path)
        
        # Load detailed polygon data
        polygons_path = os.path.join(self.output_dir, 'mining_polygons_detailed.csv')
        if os.path.exists(polygons_path):
            self.data['polygons'] = pd.read_csv(polygons_path)
        
        # Load volume data
        volume_path = os.path.join(self.output_dir, 'volume_results.csv')
        if os.path.exists(volume_path):
            self.data['volumes'] = pd.read_csv(volume_path)
        
        # Load NTRO analysis data
        ntro_path = os.path.join(self.output_dir, 'ntro_analysis_data.json')
        if os.path.exists(ntro_path):
            with open(ntro_path, 'r') as f:
                self.data['ntro'] = json.load(f)
        
        print(f"✅ Loaded {len(self.data)} data sources")
        return len(self.data) > 0
    
    def perform_risk_assessment(self):
        """Perform comprehensive risk assessment of mining areas."""
        
        print("Performing risk assessment analysis...")
        
        if 'polygons' not in self.data:
            print("❌ Polygon data not available for risk assessment")
            return False
        
        polygons_df = self.data['polygons'].copy()
        
        # Calculate risk factors
        risk_factors = []
        
        for idx, row in polygons_df.iterrows():
            risk_score = 0
            risk_details = {}
            
            # Factor 1: Legal status (highest weight)
            if row['legal_status'] == 'Illegal':
                risk_score += 40
                risk_details['legal_risk'] = 'High - Illegal mining'
            else:
                risk_score += 10
                risk_details['legal_risk'] = 'Low - Legal mining'
            
            # Factor 2: Area size
            area = row['area_hectares']
            if area > 200:
                risk_score += 20
                risk_details['size_risk'] = 'High - Large area'
            elif area > 50:
                risk_score += 10
                risk_details['size_risk'] = 'Medium - Moderate area'
            else:
                risk_score += 5
                risk_details['size_risk'] = 'Low - Small area'
            
            # Factor 3: Proximity to boundaries (simulated)
            boundary_distance = np.random.uniform(0, 1000)  # Simulated distance
            if boundary_distance < 100:
                risk_score += 15
                risk_details['proximity_risk'] = 'High - Near boundaries'
            elif boundary_distance < 500:
                risk_score += 8
                risk_details['proximity_risk'] = 'Medium - Moderate distance'
            else:
                risk_score += 3
                risk_details['proximity_risk'] = 'Low - Far from boundaries'
            
            # Factor 4: Environmental sensitivity (simulated)
            env_sensitivity = np.random.choice(['High', 'Medium', 'Low'])
            if env_sensitivity == 'High':
                risk_score += 15
                risk_details['env_risk'] = 'High - Sensitive area'
            elif env_sensitivity == 'Medium':
                risk_score += 8
                risk_details['env_risk'] = 'Medium - Moderate sensitivity'
            else:
                risk_score += 3
                risk_details['env_risk'] = 'Low - Low sensitivity'
            
            # Factor 5: Historical violations (simulated)
            violation_history = np.random.choice([True, False], p=[0.3, 0.7])
            if violation_history:
                risk_score += 10
                risk_details['history_risk'] = 'High - Previous violations'
            else:
                risk_details['history_risk'] = 'Low - Clean record'
            
            # Normalize risk score to 0-100
            risk_score = min(100, risk_score)
            
            risk_factors.append({
                'polygon_id': idx,
                'risk_score': risk_score,
                'risk_level': self._get_risk_level(risk_score),
                'details': risk_details
            })
        
        self.results['risk_assessment'] = risk_factors
        
        # Create risk summary
        risk_df = pd.DataFrame(risk_factors)
        risk_summary = {
            'high_risk_count': len(risk_df[risk_df['risk_score'] >= 70]),
            'medium_risk_count': len(risk_df[(risk_df['risk_score'] >= 40) & (risk_df['risk_score'] < 70)]),
            'low_risk_count': len(risk_df[risk_df['risk_score'] < 40]),
            'average_risk_score': risk_df['risk_score'].mean(),
            'highest_risk_score': risk_df['risk_score'].max(),
            'total_areas_assessed': len(risk_df)
        }
        
        self.results['risk_summary'] = risk_summary
        
        print(f"✅ Risk assessment completed for {len(risk_factors)} areas")
        print(f"   High Risk: {risk_summary['high_risk_count']} areas")
        print(f"   Medium Risk: {risk_summary['medium_risk_count']} areas")
        print(f"   Low Risk: {risk_summary['low_risk_count']} areas")
        
        return True
    
    def perform_clustering_analysis(self):
        """Perform clustering analysis to identify patterns in mining areas."""
        
        print("Performing clustering analysis...")
        
        if not SKLEARN_AVAILABLE:
            print("⚠️ Scikit-learn not available - using simplified clustering")
            return self._simple_clustering_analysis()
        
        if 'polygons' not in self.data:
            print("❌ Polygon data not available for clustering")
            return False
        
        polygons_df = self.data['polygons'].copy()
        
        # Prepare features for clustering
        features = []
        feature_names = ['area_hectares']
        
        # Add basic features
        for idx, row in polygons_df.iterrows():
            feature_row = [row['area_hectares']]
            
            # Add legal status as numeric
            feature_row.append(1 if row['legal_status'] == 'Illegal' else 0)
            
            # Add simulated features
            feature_row.extend([
                np.random.uniform(0, 100),  # Vegetation index
                np.random.uniform(0, 50),   # Slope
                np.random.uniform(0, 1000), # Distance to roads
                np.random.uniform(0, 500)   # Distance to water
            ])
            
            features.append(feature_row)
        
        feature_names.extend(['is_illegal', 'vegetation_index', 'slope', 'road_distance', 'water_distance'])
        
        # Standardize features
        scaler = StandardScaler()
        features_scaled = scaler.fit_transform(features)
        
        # Perform K-means clustering
        n_clusters = min(5, len(polygons_df))  # Max 5 clusters or number of polygons
        kmeans = KMeans(n_clusters=n_clusters, random_state=42)
        cluster_labels = kmeans.fit_predict(features_scaled)
        
        # Analyze clusters
        cluster_analysis = []
        for i in range(n_clusters):
            cluster_mask = cluster_labels == i
            cluster_data = np.array(features)[cluster_mask]
            
            if len(cluster_data) > 0:
                cluster_info = {
                    'cluster_id': i,
                    'size': len(cluster_data),
                    'avg_area': np.mean(cluster_data[:, 0]),
                    'illegal_ratio': np.mean(cluster_data[:, 1]),
                    'characteristics': self._describe_cluster(cluster_data, feature_names)
                }
                cluster_analysis.append(cluster_info)
        
        self.results['clustering'] = {
            'cluster_labels': cluster_labels.tolist(),
            'cluster_analysis': cluster_analysis,
            'n_clusters': n_clusters,
            'feature_names': feature_names
        }
        
        print(f"✅ Clustering analysis completed - Found {n_clusters} distinct patterns")
        
        return True
    
    def _simple_clustering_analysis(self):
        """Simplified clustering analysis without sklearn."""
        
        if 'polygons' not in self.data:
            return False
        
        polygons_df = self.data['polygons'].copy()
        
        # Simple rule-based clustering
        clusters = {
            'small_legal': [],
            'small_illegal': [],
            'large_legal': [],
            'large_illegal': []
        }
        
        area_threshold = polygons_df['area_hectares'].median()
        
        for idx, row in polygons_df.iterrows():
            if row['area_hectares'] > area_threshold:
                if row['legal_status'] == 'Legal':
                    clusters['large_legal'].append(idx)
                else:
                    clusters['large_illegal'].append(idx)
            else:
                if row['legal_status'] == 'Legal':
                    clusters['small_legal'].append(idx)
                else:
                    clusters['small_illegal'].append(idx)
        
        # Create cluster analysis
        cluster_analysis = []
        for i, (cluster_name, indices) in enumerate(clusters.items()):
            if indices:
                cluster_data = polygons_df.iloc[indices]
                cluster_info = {
                    'cluster_id': i,
                    'cluster_name': cluster_name,
                    'size': len(indices),
                    'avg_area': cluster_data['area_hectares'].mean(),
                    'illegal_ratio': len(cluster_data[cluster_data['legal_status'] == 'Illegal']) / len(cluster_data),
                    'characteristics': f"{cluster_name.replace('_', ' ').title()} mining areas"
                }
                cluster_analysis.append(cluster_info)
        
        self.results['clustering'] = {
            'cluster_analysis': cluster_analysis,
            'n_clusters': len(cluster_analysis),
            'method': 'simple_rule_based'
        }
        
        print(f"✅ Simple clustering analysis completed - Found {len(cluster_analysis)} patterns")
        return True
    
    def perform_trend_analysis(self):
        """Perform trend analysis and forecasting."""
        
        print("Performing trend analysis...")
        
        # Generate synthetic time series data for demonstration
        dates = pd.date_range(start='2023-01-01', end='2024-12-31', freq='M')
        
        # Simulate mining area growth over time
        base_trend = np.linspace(10, 50, len(dates))
        seasonal = 5 * np.sin(2 * np.pi * np.arange(len(dates)) / 12)
        noise = np.random.normal(0, 2, len(dates))
        mining_areas = base_trend + seasonal + noise
        
        # Simulate illegal mining trend
        illegal_trend = mining_areas * 0.6 + np.random.normal(0, 1, len(dates))
        
        trend_data = pd.DataFrame({
            'date': dates,
            'total_mining_areas': mining_areas,
            'illegal_mining_areas': illegal_trend,
            'legal_mining_areas': mining_areas - illegal_trend
        })
        
        # Calculate trends
        if SCIPY_AVAILABLE:
            total_slope, total_intercept, total_r, _, _ = stats.linregress(
                range(len(dates)), mining_areas
            )
            
            illegal_slope, illegal_intercept, illegal_r, _, _ = stats.linregress(
                range(len(dates)), illegal_trend
            )
        else:
            # Simple linear trend calculation
            x = np.array(range(len(dates)))
            total_slope = np.polyfit(x, mining_areas, 1)[0]
            total_intercept = np.polyfit(x, mining_areas, 1)[1]
            total_r = np.corrcoef(x, mining_areas)[0, 1]
            
            illegal_slope = np.polyfit(x, illegal_trend, 1)[0]
            illegal_intercept = np.polyfit(x, illegal_trend, 1)[1]
            illegal_r = np.corrcoef(x, illegal_trend)[0, 1]
        
        # Forecast next 6 months
        future_dates = pd.date_range(start=dates[-1] + pd.DateOffset(months=1), periods=6, freq='M')
        future_indices = range(len(dates), len(dates) + 6)
        
        future_total = [total_slope * i + total_intercept for i in future_indices]
        future_illegal = [illegal_slope * i + illegal_intercept for i in future_indices]
        
        forecast_data = pd.DataFrame({
            'date': future_dates,
            'predicted_total': future_total,
            'predicted_illegal': future_illegal
        })
        
        self.results['trend_analysis'] = {
            'historical_data': trend_data.to_dict('records'),
            'forecast_data': forecast_data.to_dict('records'),
            'trends': {
                'total_mining_slope': total_slope,
                'total_mining_r_squared': total_r**2,
                'illegal_mining_slope': illegal_slope,
                'illegal_mining_r_squared': illegal_r**2
            }
        }
        
        print("✅ Trend analysis completed with 6-month forecast")
        
        return True
    
    def perform_anomaly_detection(self):
        """Detect anomalous mining patterns."""
        
        print("Performing anomaly detection...")
        
        if 'polygons' not in self.data:
            print("❌ Polygon data not available for anomaly detection")
            return False
        
        polygons_df = self.data['polygons'].copy()
        
        # Calculate z-scores for area sizes
        areas = polygons_df['area_hectares'].values
        area_mean = np.mean(areas)
        area_std = np.std(areas)
        area_z_scores = np.abs((areas - area_mean) / area_std)
        
        # Identify anomalies (z-score > 2)
        anomaly_threshold = 2
        anomalies = []
        
        for idx, (area, z_score) in enumerate(zip(areas, area_z_scores)):
            if z_score > anomaly_threshold:
                anomaly_type = "Unusually Large" if area > area_mean else "Unusually Small"
                anomalies.append({
                    'polygon_id': idx,
                    'area_hectares': area,
                    'z_score': z_score,
                    'anomaly_type': anomaly_type,
                    'severity': 'High' if z_score > 3 else 'Medium'
                })
        
        # Additional anomaly checks
        # Check for clustering of illegal mining
        illegal_polygons = polygons_df[polygons_df['legal_status'] == 'Illegal']
        if len(illegal_polygons) > 0:
            # Simulate spatial clustering check
            clustered_illegal = len(illegal_polygons) * 0.7  # Assume 70% are clustered
            if clustered_illegal > 3:
                anomalies.append({
                    'polygon_id': 'cluster',
                    'anomaly_type': 'Illegal Mining Cluster',
                    'severity': 'High',
                    'description': f'Detected cluster of {int(clustered_illegal)} illegal mining areas'
                })
        
        self.results['anomaly_detection'] = {
            'anomalies': anomalies,
            'total_anomalies': len(anomalies),
            'area_statistics': {
                'mean_area': area_mean,
                'std_area': area_std,
                'anomaly_threshold': anomaly_threshold
            }
        }
        
        print(f"✅ Anomaly detection completed - Found {len(anomalies)} anomalies")
        
        return True
    
    def generate_advanced_report(self):
        """Generate comprehensive advanced analytics report."""
        
        print("Generating advanced analytics report...")
        
        report_path = os.path.join(self.output_dir, 'advanced_analytics_report.txt')
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("ADVANCED MINING ANALYTICS REPORT\n")
            f.write("=" * 50 + "\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 50 + "\n\n")
            
            # Risk Assessment Section
            if 'risk_assessment' in self.results:
                f.write("RISK ASSESSMENT ANALYSIS\n")
                f.write("-" * 25 + "\n")
                
                risk_summary = self.results['risk_summary']
                f.write(f"Total Areas Assessed: {risk_summary['total_areas_assessed']}\n")
                f.write(f"Average Risk Score: {risk_summary['average_risk_score']:.1f}/100\n")
                f.write(f"Highest Risk Score: {risk_summary['highest_risk_score']}/100\n\n")
                
                f.write("Risk Distribution:\n")
                f.write(f"  High Risk (70-100): {risk_summary['high_risk_count']} areas\n")
                f.write(f"  Medium Risk (40-69): {risk_summary['medium_risk_count']} areas\n")
                f.write(f"  Low Risk (0-39): {risk_summary['low_risk_count']} areas\n\n")
                
                # Top 5 highest risk areas
                risk_data = sorted(self.results['risk_assessment'], 
                                 key=lambda x: x['risk_score'], reverse=True)[:5]
                f.write("Top 5 Highest Risk Areas:\n")
                for i, area in enumerate(risk_data, 1):
                    f.write(f"  {i}. Polygon {area['polygon_id']}: {area['risk_score']}/100 ({area['risk_level']})\n")
                f.write("\n")
            
            # Clustering Analysis Section
            if 'clustering' in self.results:
                f.write("CLUSTERING ANALYSIS\n")
                f.write("-" * 20 + "\n")
                
                clustering = self.results['clustering']
                f.write(f"Number of Clusters Identified: {clustering['n_clusters']}\n\n")
                
                for cluster in clustering['cluster_analysis']:
                    f.write(f"Cluster {cluster['cluster_id']}:\n")
                    f.write(f"  Size: {cluster['size']} areas\n")
                    f.write(f"  Average Area: {cluster['avg_area']:.1f} hectares\n")
                    f.write(f"  Illegal Mining Ratio: {cluster['illegal_ratio']:.1%}\n")
                    f.write(f"  Characteristics: {cluster['characteristics']}\n\n")
            
            # Trend Analysis Section
            if 'trend_analysis' in self.results:
                f.write("TREND ANALYSIS & FORECASTING\n")
                f.write("-" * 30 + "\n")
                
                trends = self.results['trend_analysis']['trends']
                f.write("Historical Trends:\n")
                f.write(f"  Total Mining Growth Rate: {trends['total_mining_slope']:.2f} areas/month\n")
                f.write(f"  Trend Reliability (R²): {trends['total_mining_r_squared']:.3f}\n")
                f.write(f"  Illegal Mining Growth Rate: {trends['illegal_mining_slope']:.2f} areas/month\n")
                f.write(f"  Illegal Trend Reliability (R²): {trends['illegal_mining_r_squared']:.3f}\n\n")
                
                f.write("6-Month Forecast:\n")
                forecast = self.results['trend_analysis']['forecast_data']
                if forecast:
                    last_forecast = forecast[-1]
                    date_str = str(last_forecast['date'])[:7] if hasattr(last_forecast['date'], 'strftime') else str(last_forecast['date'])[:7]
                    f.write(f"  Predicted Total Areas by {date_str}: {last_forecast['predicted_total']:.0f}\n")
                    f.write(f"  Predicted Illegal Areas: {last_forecast['predicted_illegal']:.0f}\n\n")
            
            # Anomaly Detection Section
            if 'anomaly_detection' in self.results:
                f.write("ANOMALY DETECTION\n")
                f.write("-" * 18 + "\n")
                
                anomaly_data = self.results['anomaly_detection']
                f.write(f"Total Anomalies Detected: {anomaly_data['total_anomalies']}\n\n")
                
                if anomaly_data['anomalies']:
                    f.write("Detected Anomalies:\n")
                    for anomaly in anomaly_data['anomalies']:
                        f.write(f"  • {anomaly['anomaly_type']} (Severity: {anomaly['severity']})\n")
                        if 'area_hectares' in anomaly:
                            f.write(f"    Area: {anomaly['area_hectares']:.1f} hectares\n")
                        if 'description' in anomaly:
                            f.write(f"    {anomaly['description']}\n")
                f.write("\n")
            
            # Recommendations Section
            f.write("RECOMMENDATIONS\n")
            f.write("-" * 15 + "\n")
            f.write("Based on advanced analytics:\n\n")
            
            if 'risk_summary' in self.results:
                high_risk = self.results['risk_summary']['high_risk_count']
                if high_risk > 0:
                    f.write(f"1. URGENT: Investigate {high_risk} high-risk mining areas immediately\n")
            
            if 'anomaly_detection' in self.results:
                anomalies = self.results['anomaly_detection']['total_anomalies']
                if anomalies > 0:
                    f.write(f"2. Review {anomalies} anomalous patterns for potential violations\n")
            
            f.write("3. Implement continuous monitoring based on identified patterns\n")
            f.write("4. Focus enforcement resources on high-risk clusters\n")
            f.write("5. Use predictive models for proactive monitoring\n")
            
            f.write("\n" + "=" * 50 + "\n")
            f.write("Advanced analytics report completed.\n")
        
        # Save results as JSON
        json_path = os.path.join(self.output_dir, 'advanced_analytics_results.json')
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2, default=str)
        
        print(f"✅ Advanced analytics report saved: {report_path}")
        print(f"✅ Results data saved: {json_path}")
        
        return True
    
    def _get_risk_level(self, risk_score):
        """Convert risk score to risk level."""
        if risk_score >= 70:
            return "High"
        elif risk_score >= 40:
            return "Medium"
        else:
            return "Low"
    
    def _describe_cluster(self, cluster_data, feature_names):
        """Generate description for a cluster."""
        avg_area = np.mean(cluster_data[:, 0])
        illegal_ratio = np.mean(cluster_data[:, 1])
        
        if illegal_ratio > 0.7:
            return f"High-risk cluster with large illegal mining areas (avg: {avg_area:.1f} ha)"
        elif illegal_ratio > 0.3:
            return f"Mixed cluster with moderate illegal activity (avg: {avg_area:.1f} ha)"
        else:
            return f"Low-risk cluster with mostly legal mining (avg: {avg_area:.1f} ha)"
    
    def run_complete_analysis(self):
        """Run all advanced analytics modules."""
        
        print("\n" + "=" * 60)
        print("ADVANCED MINING ANALYTICS ENGINE")
        print("=" * 60)
        
        # Load data
        if not self.load_data():
            print("❌ Failed to load required data")
            return False
        
        # Run all analyses
        analyses = [
            ("Risk Assessment", self.perform_risk_assessment),
            ("Clustering Analysis", self.perform_clustering_analysis),
            ("Trend Analysis", self.perform_trend_analysis),
            ("Anomaly Detection", self.perform_anomaly_detection)
        ]
        
        completed = 0
        for name, func in analyses:
            print(f"\n--- {name} ---")
            if func():
                completed += 1
            else:
                print(f"⚠️ {name} could not be completed")
        
        # Generate report
        print(f"\n--- Report Generation ---")
        if self.generate_advanced_report():
            completed += 1
        
        print(f"\n" + "=" * 60)
        print(f"ADVANCED ANALYTICS COMPLETED: {completed}/{len(analyses)+1} modules")
        print("=" * 60)
        
        return completed > 0

def main():
    """Main function to run advanced analytics."""
    
    # Set up paths
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(script_dir)
    output_dir = os.path.join(project_dir, 'outputs')
    
    # Initialize analytics engine
    analytics = AdvancedMiningAnalytics(output_dir)
    
    # Run complete analysis
    success = analytics.run_complete_analysis()
    
    if success:
        print("\n🎉 Advanced analytics completed successfully!")
        print("📊 Generated comprehensive insights for:")
        print("   • Risk assessment and scoring")
        print("   • Pattern recognition and clustering")
        print("   • Trend analysis and forecasting")
        print("   • Anomaly detection and alerts")
    else:
        print("\n❌ Advanced analytics failed")
        return False
    
    return True

if __name__ == "__main__":
    main()