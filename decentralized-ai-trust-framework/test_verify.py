"""
Quick test of verification module
"""
from server.verification import VerificationModule

vm = VerificationModule()

# Test the method
details_valid, details_dict = vm.run_full_verification(
    device_id="DeviceTest",
    update_hash="abcdef1234567890",
    signature="test_sig_1234",
    public_key_pem="-----BEGIN PUBLIC KEY-----\ntest",  # Invalid but just testing
    update_packet={'device_id': 'DeviceTest', 'timestamp': '2025-01-01'},
    device_history=[]
)

print("Is Valid:", details_valid)
print("Failure Reasons:", details_dict.get('failure_reasons'))
print("Verification Steps:")
for step in details_dict.get('verification_steps', []):
    print(f"  - {step['step']}: passed={step['passed']}")
