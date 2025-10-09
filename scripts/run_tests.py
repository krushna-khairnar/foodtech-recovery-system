#!/usr/bin/env python3

import subprocess
import sys

def run_tests():
    """Run all tests"""
    print("=" * 60)
    print("RUNNING TESTS")
    print("=" * 60)
    
    result = subprocess.run(
        ['pytest', 'tests/', '-v', '--tb=short'],
        capture_output=False
    )
    
    return result.returncode

if __name__ == "__main__":
    exit_code = run_tests()
    sys.exit(exit_code)