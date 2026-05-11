"""
Monitoring and Analytics Module
Tracks system activity and generates statistics
"""

import json
from datetime import datetime
from collections import defaultdict


class SystemMonitor:
    """Monitors system activity and generates analytics"""
    
    def __init__(self):
        self.activity_log = []
        self.device_stats = defaultdict(lambda: {
            'submissions': 0,
            'accepted': 0,
            'rejected': 0,
            'is_malicious': False
        })
        self.system_stats = {
            'total_submissions': 0,
            'accepted_updates': 0,
            'rejected_updates': 0,
            'malicious_devices_detected': 0,
            'verification_failures': 0
        }
    
    def log_activity(self, activity_type, device_id, details=None):
        """Log system activity"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'type': activity_type,
            'device_id': device_id,
            'details': details or {}
        }
        
        self.activity_log.append(log_entry)
        
        # Update statistics based on activity
        if activity_type == 'submission':
            self.system_stats['total_submissions'] += 1
            self.device_stats[device_id]['submissions'] += 1
        
        elif activity_type == 'accepted':
            self.system_stats['accepted_updates'] += 1
            self.device_stats[device_id]['accepted'] += 1
        
        elif activity_type == 'rejected':
            self.system_stats['rejected_updates'] += 1
            self.device_stats[device_id]['rejected'] += 1
            
            if details and details.get('reason') == 'malicious':
                # Only increment if not already marked malicious to avoid double counting
                if not self.device_stats[device_id].get('is_malicious'):
                    self.system_stats['malicious_devices_detected'] += 1
                    self.device_stats[device_id]['is_malicious'] = True
        
        elif activity_type == 'malicious_device':
            if not self.device_stats[device_id].get('is_malicious'):
                self.system_stats['malicious_devices_detected'] += 1
                self.device_stats[device_id]['is_malicious'] = True
        
        elif activity_type == 'verification_failure':
            self.system_stats['verification_failures'] += 1
    
    def mark_device_malicious(self, device_id):
        """Mark device as malicious"""
        self.device_stats[device_id]['is_malicious'] = True
        if not any(item['device_id'] == device_id and 
                  item['details'].get('marked_malicious') for item in self.activity_log):
            self.log_activity('malicious_device', device_id, {'marked_malicious': True})
    
    def get_device_stats(self):
        """Get statistics for all devices"""
        return dict(self.device_stats)
    
    def get_system_stats(self):
        """Get overall system statistics"""
        return {
            'timestamp': datetime.now().isoformat(),
            **self.system_stats,
            'total_devices': len(self.device_stats),
            'acceptance_rate': (
                self.system_stats['accepted_updates'] / max(self.system_stats['total_submissions'], 1)
            ) * 100
        }
    
    def get_device_history(self, device_id):
        """Get activity history for a device"""
        history = []
        for log in self.activity_log:
            if log['device_id'] == device_id:
                history.append(log)
        return history
    
    def get_recent_activity(self, limit=20):
        """Get recent activity logs"""
        return sorted(self.activity_log, key=lambda x: x['timestamp'], reverse=True)[:limit]
    
    def get_malicious_devices(self):
        """Get list of detected malicious devices"""
        return [
            device_id for device_id, stats in self.device_stats.items()
            if stats['is_malicious']
        ]
    
    def get_rejection_reasons(self):
        """Get breakdown of rejection reasons"""
        reasons = defaultdict(int)
        
        for log in self.activity_log:
            if log['type'] == 'rejected':
                reason = log['details'].get('reason', 'unknown')
                reasons[reason] += 1
        
        return dict(reasons)
    
    def print_summary(self):
        """Print system summary to console"""
        stats = self.get_system_stats()
        device_stats = self.get_device_stats()
        
        print("\n" + "="*70)
        print("SYSTEM STATISTICS".center(70))
        print("="*70)
        print(f"Total Devices:                  {stats['total_devices']}")
        print(f"Total Submissions:              {stats['total_submissions']}")
        print(f"Accepted Updates:               {stats['accepted_updates']}")
        print(f"Rejected Updates:               {stats['rejected_updates']}")
        print(f"Acceptance Rate:                {stats['acceptance_rate']:.2f}%")
        print(f"Malicious Devices Detected:     {self.system_stats['malicious_devices_detected']}")
        print(f"Verification Failures:          {stats['verification_failures']}")
        
        print("\n" + "-"*70)
        print("DEVICE STATISTICS")
        print("-"*70)
        
        for device_id in sorted(device_stats.keys()):
            stats = device_stats[device_id]
            status = "[MALICIOUS]" if stats['is_malicious'] else "[NORMAL]"
            print(f"{device_id:15} {status:15} Submissions: {stats['submissions']:3} "
                  f"Accepted: {stats['accepted']:3} Rejected: {stats['rejected']:3}")
        
        print("="*70 + "\n")
    
    def export_statistics_json(self):
        """Export statistics as JSON"""
        return {
            'system_stats': self.get_system_stats(),
            'device_stats': self.get_device_stats(),
            'malicious_devices': self.get_malicious_devices(),
            'rejection_reasons': self.get_rejection_reasons(),
            'recent_activity': self.get_recent_activity(limit=50)
        }
