#!/usr/bin/env python3
"""
Complete Mining Detection System - Master Pipeline
=================================================

This script runs the complete enhanced mining detection system including:
- NTRO dataset processing
- Advanced mining detection
- Real-time monitoring setup
- Advanced analytics
- AI-powered insights
- Comprehensive reporting
"""

import os
import sys
import subprocess
from datetime import datetime

def run_command(command, description):
    """Run a command and return success status."""
    print(f"\n{'='*60}")
    print(f"EXECUTING: {description}")
    print(f"Command: {command}")
    print('='*60)
    
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ SUCCESS")
            if result.stdout:
                print("Output:")
                print(result.stdout)
            return True
        else:
            print("❌ FAILED")
            if result.stderr:
                print("Error:")
                print(result.stderr)
            return False
            
    except Exception as e:
        print(f"❌ EXCEPTION: {e}")
        return False

def main():
    """Run the complete mining detection system."""
    
    print("\n" + "="*80)
    print("🚀 COMPLETE MINING DETECTION SYSTEM - MASTER PIPELINE")
    print("Advanced AI-Powered Mining Monitoring & Compliance System")
    print("="*80)
    print(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Define the complete pipeline
    pipeline_steps = [
        {
            'command': 'python scripts/process_ntro_data.py',
            'description': 'NTRO Dataset Processing & Analysis',
            'critical': True
        },
        {
            'command': 'python run_enhanced_pipeline.py',
            'description': 'Enhanced Mining Detection Pipeline',
            'critical': True
        },
        {
            'command': 'python scripts/create_realtime_monitor.py',
            'description': 'Real-time Monitoring Dashboard Creation',
            'critical': False
        },
        {
            'command': 'python scripts/advanced_analytics.py',
            'description': 'Advanced Analytics & Pattern Recognition',
            'critical': False
        },
        {
            'command': 'python scripts/ai_insights_generator.py',
            'description': 'AI-Powered Insights Generation',
            'critical': False
        }
    ]
    
    # Execute pipeline
    completed_steps = 0
    failed_steps = 0
    critical_failures = 0
    
    for i, step in enumerate(pipeline_steps, 1):
        print(f"\n🔄 STEP {i}/{len(pipeline_steps)}: {step['description']}")
        
        success = run_command(step['command'], step['description'])
        
        if success:
            completed_steps += 1
            print(f"✅ Step {i} completed successfully")
        else:
            failed_steps += 1
            if step['critical']:
                critical_failures += 1
                print(f"❌ CRITICAL FAILURE in Step {i}")
            else:
                print(f"⚠️ Non-critical failure in Step {i} - continuing...")
    
    # Generate final summary
    print("\n" + "="*80)
    print("📊 PIPELINE EXECUTION SUMMARY")
    print("="*80)
    
    print(f"Total Steps: {len(pipeline_steps)}")
    print(f"Completed Successfully: {completed_steps}")
    print(f"Failed Steps: {failed_steps}")
    print(f"Critical Failures: {critical_failures}")
    print(f"Success Rate: {(completed_steps/len(pipeline_steps)*100):.1f}%")
    
    # Determine overall status
    if critical_failures == 0:
        if completed_steps == len(pipeline_steps):
            status = "🎉 COMPLETE SUCCESS"
            status_desc = "All systems operational and fully functional"
        else:
            status = "✅ SUCCESS WITH WARNINGS"
            status_desc = "Core systems operational, some advanced features may be limited"
    else:
        status = "❌ CRITICAL FAILURES"
        status_desc = "Core system failures detected - manual intervention required"
    
    print(f"\nOverall Status: {status}")
    print(f"Description: {status_desc}")
    
    # List generated outputs
    print(f"\n📁 GENERATED OUTPUTS:")
    output_dir = "outputs"
    if os.path.exists(output_dir):
        output_files = [f for f in os.listdir(output_dir) if f.endswith(('.html', '.pdf', '.txt', '.json', '.csv'))]
        output_files.sort()
        
        categories = {
            'Reports': [f for f in output_files if f.endswith(('.txt', '.pdf'))],
            'Dashboards': [f for f in output_files if f.endswith('.html')],
            'Data': [f for f in output_files if f.endswith(('.json', '.csv'))]
        }
        
        for category, files in categories.items():
            if files:
                print(f"\n{category}:")
                for file in files[:10]:  # Show first 10 files
                    print(f"   • {file}")
                if len(files) > 10:
                    print(f"   ... and {len(files) - 10} more files")
    
    # Provide next steps
    print(f"\n🎯 NEXT STEPS:")
    
    if critical_failures == 0:
        print("1. 🌐 Start web dashboard: python serve_dashboard.py")
        print("2. 📊 Access dashboards at: http://localhost:8080")
        print("3. 📖 Review comprehensive reports in outputs/ directory")
        print("4. 🤖 Check AI insights for strategic recommendations")
        print("5. 📈 Monitor real-time dashboard for ongoing surveillance")
        
        print(f"\n🌐 AVAILABLE DASHBOARDS:")
        dashboards = [
            "enhanced_mining_dashboard.html - Complete system overview",
            "realtime_monitoring_dashboard.html - Live monitoring & alerts",
            "mining_3d_interactive.html - 3D terrain visualization",
            "mining_dashboard.html - Standard mining analysis"
        ]
        
        for dashboard in dashboards:
            print(f"   • {dashboard}")
    else:
        print("1. ❗ Review error messages above")
        print("2. 🔧 Fix critical system components")
        print("3. 🔄 Re-run failed pipeline steps")
        print("4. 📞 Contact system administrator if issues persist")
    
    print(f"\n📞 SYSTEM STATUS:")
    print(f"   • NTRO Processing: {'✅ Operational' if completed_steps >= 1 else '❌ Failed'}")
    print(f"   • Mining Detection: {'✅ Operational' if completed_steps >= 2 else '❌ Failed'}")
    print(f"   • Advanced Analytics: {'✅ Operational' if completed_steps >= 4 else '⚠️ Limited'}")
    print(f"   • AI Insights: {'✅ Operational' if completed_steps >= 5 else '⚠️ Limited'}")
    
    print(f"\n" + "="*80)
    print(f"End Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("🚀 COMPLETE MINING DETECTION SYSTEM EXECUTION FINISHED")
    print("="*80)
    
    # Return success status
    return critical_failures == 0

if __name__ == "__main__":
    try:
        success = main()
        if success:
            print("\n🎉 System ready for production use!")
            sys.exit(0)
        else:
            print("\n❌ System requires attention before deployment")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n⚠️ Pipeline interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)