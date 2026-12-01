#!/usr/bin/env python
"""
Script to load sample data for Little Lemon API.
Run this after migrations and group setup to populate the database with sample data.

Usage:
    python load_sample_data.py
"""

import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'LittleLemon.settings')
django.setup()

from LittleLemonAPI.models import Category, MenuItem
from decimal import Decimal

def load_sample_data():
    """Load sample categories and menu items"""
    
    # Create categories
    print("Creating categories...")
    starters, _ = Category.objects.get_or_create(
        slug="starters",
        defaults={"title": "Starters"}
    )
    mains, _ = Category.objects.get_or_create(
        slug="mains",
        defaults={"title": "Mains"}
    )
    desserts, _ = Category.objects.get_or_create(
        slug="desserts",
        defaults={"title": "Desserts"}
    )
    drinks, _ = Category.objects.get_or_create(
        slug="drinks",
        defaults={"title": "Drinks"}
    )
    print("✓ Categories created")
    
    # Create menu items
    print("\nCreating menu items...")
    
    menu_items = [
        # Starters
        {"title": "Greek Salad", "price": "12.00", "category": starters, "featured": False},
        {"title": "Bruschetta", "price": "8.50", "category": starters, "featured": False},
        {"title": "Garlic Bread", "price": "5.00", "category": starters, "featured": False},
        
        # Mains
        {"title": "Pasta Carbonara", "price": "15.00", "category": mains, "featured": True},
        {"title": "Grilled Fish", "price": "22.00", "category": mains, "featured": False},
        {"title": "Margherita Pizza", "price": "13.50", "category": mains, "featured": False},
        {"title": "Chicken Parmesan", "price": "18.00", "category": mains, "featured": False},
        
        # Desserts
        {"title": "Lemon Dessert", "price": "6.50", "category": desserts, "featured": False},
        {"title": "Ice Cream", "price": "5.00", "category": desserts, "featured": False},
        {"title": "Tiramisu", "price": "7.50", "category": desserts, "featured": True},
        
        # Drinks
        {"title": "Lemonade", "price": "3.50", "category": drinks, "featured": False},
        {"title": "Coffee", "price": "2.50", "category": drinks, "featured": False},
        {"title": "Italian Soda", "price": "4.00", "category": drinks, "featured": False},
    ]
    
    for item_data in menu_items:
        item, created = MenuItem.objects.get_or_create(
            title=item_data["title"],
            defaults={
                "price": Decimal(item_data["price"]),
                "category": item_data["category"],
                "featured": item_data["featured"]
            }
        )
        if created:
            print(f"  ✓ Created: {item.title} - ${item.price}")
        else:
            print(f"  - Already exists: {item.title}")
    
    print("\n✅ Sample data loaded successfully!")
    print(f"\nTotal items in database:")
    print(f"  - Categories: {Category.objects.count()}")
    print(f"  - Menu Items: {MenuItem.objects.count()}")

if __name__ == "__main__":
    load_sample_data()
