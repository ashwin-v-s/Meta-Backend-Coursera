#!/usr/bin/env python
"""
Script to set up user groups for Little Lemon API.
Run this after migrations to create the required groups.

Usage:
    python setup_groups.py
"""

import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'LittleLemon.settings')
django.setup()

from django.contrib.auth.models import Group

def setup_groups():
    """Create Manager and Delivery Crew groups"""
    manager_group, created = Group.objects.get_or_create(name="Manager")
    if created:
        print("✓ Created 'Manager' group")
    else:
        print("✓ 'Manager' group already exists")
    
    delivery_group, created = Group.objects.get_or_create(name="Delivery Crew")
    if created:
        print("✓ Created 'Delivery Crew' group")
    else:
        print("✓ 'Delivery Crew' group already exists")
    
    print("\n✅ User groups setup complete!")

if __name__ == "__main__":
    setup_groups()
