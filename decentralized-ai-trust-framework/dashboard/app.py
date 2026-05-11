"""
Flask Dashboard
Web UI for Decentralized AI Trust Framework
"""

from flask import Blueprint, render_template, jsonify, request, current_app
import json
from datetime import datetime


def _get_server():
    """Get trust server reference from Flask app or blueprint"""
    if current_app and hasattr(current_app, 'trust_server'):
        return current_app.trust_server
    return None


def create_dashboard_app(trust_server=None):
    """Create a Flask blueprint for the dashboard."""
    # Use paths relative to this module's directory; the blueprint's
    # root_path is automatically set from __name__, so we only need
    # the subfolder names.
    # serve static assets under a dashboard-specific prefix to avoid
    # colliding with the main app's static route (the app also registers
    # '/static').
    bp = Blueprint('dashboard', __name__,
                   template_folder='templates',
                   static_folder='static',
                   static_url_path='/static/dashboard')
    
    # store reference on blueprint for later use
    # stash trust_server reference on both blueprint and app
    bp.trust_server = trust_server
    
    @bp.route('/')
    def index():
        """Dashboard home page"""
        return render_template('dashboard.html')
    

    
    @bp.route('/api/dashboard/stats')
    def get_dashboard_stats():
        """Get statistics for dashboard"""
        server = _get_server()
        if not server:
            return jsonify({'error': 'Trust server not initialized'}), 500
        
        stats = server.monitor.get_system_stats()
        device_stats = server.monitor.get_device_stats()
        
        # Prepare data for charts
        devices = list(device_stats.keys())
        accepted_counts = [device_stats[d]['accepted'] for d in devices]
        rejected_counts = [device_stats[d]['rejected'] for d in devices]
        malicious_flags = [1 if device_stats[d]['is_malicious'] else 0 for d in devices]
        
        return jsonify({
            'system_stats': stats,
            'device_stats': device_stats,
            'chart_data': {
                'devices': devices,
                'accepted': accepted_counts,
                'rejected': rejected_counts,
                'malicious': malicious_flags
            }
        })
    
    @bp.route('/api/dashboard/ledger')
    def get_dashboard_ledger():
        """Get ledger entries for dashboard"""
        server = _get_server()
        if not server:
            return jsonify({'error': 'Trust server not initialized'}), 500
        
        entries = server.ledger.get_all_entries()
        recent = entries[-50:]
        
        return jsonify({
            'entries': recent,
            'total_count': len(entries)
        })
    
    @bp.route('/api/dashboard/devices')
    def get_dashboard_devices():
        """Get connected device details for dashboard"""
        server = _get_server()
        if not server:
            return jsonify({'error': 'Trust server not initialized'}), 500
        
        device_stats = server.monitor.get_device_stats()
        devices = []
        for device_id, stats in device_stats.items():
            last_seen = None
            for entry in reversed(server.monitor.activity_log):
                if entry['device_id'] == device_id:
                    last_seen = entry['timestamp']
                    break
            devices.append({
                'device_id': device_id,
                'submissions': stats['submissions'],
                'accepted': stats['accepted'],
                'rejected': stats['rejected'],
                'is_malicious': stats['is_malicious'],
                'last_seen': last_seen
            })
        
        return jsonify({
            'devices': devices,
            'count': len(devices)
        })
    
    @bp.route('/api/dashboard/activity')
    def get_dashboard_activity():
        """Get recent activity"""
        server = _get_server()
        if not server:
            return jsonify({'error': 'Trust server not initialized'}), 500
        
        activity = server.monitor.get_recent_activity(limit=20)
        
        return jsonify({
            'activities': activity
        })
    
    @bp.route('/api/dashboard/malicious')
    def get_malicious_devices():
        """Get malicious devices"""
        server = _get_server()
        if not server:
            return jsonify({'error': 'Trust server not initialized'}), 500
        
        malicious = server.monitor.get_malicious_devices()
        device_stats = server.monitor.get_device_stats()
        
        malicious_details = []
        for device_id in malicious:
            stats = device_stats[device_id]
            malicious_details.append({
                'device_id': device_id,
                'submissions': stats['submissions'],
                'accepted': stats['accepted'],
                'rejected': stats['rejected']
            })
        
        return jsonify({
            'malicious_devices': malicious_details,
            'count': len(malicious)
        })
    
    @bp.route('/api/dashboard/health')
    def get_health():
        """Get system health"""
        server = _get_server()
        if not server:
            return jsonify({'status': 'error', 'message': 'Server not initialized'}), 500
        
        ledger_ok, ledger_msg = server.ledger.verify_ledger_integrity()
        
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'ledger_integrity': ledger_ok,
            'ledger_message': ledger_msg
        })
    
    return bp
