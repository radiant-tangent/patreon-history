#!/usr/bin/env python3
"""
Convert Patreon JSON data to Creator Summary CSV format
"""

import json
import csv
from datetime import datetime
from collections import defaultdict
import os
import argparse

def parse_patreon_json_to_creator_csv(json_file_path, output_csv_path=None):
    """
    Parse Patreon JSON data and convert to Creator Summary CSV
    
    Args:
        json_file_path (str): Path to the input JSON file
        output_csv_path (str): Path to the output CSV file (optional)
    """
    
    # If no output path is specified, create one based on input file
    if output_csv_path is None:
        base_name = os.path.splitext(json_file_path)[0]
        output_csv_path = f"{base_name}_creator_summary.csv"
    
    # Load JSON data
    with open(json_file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Extract campaigns from included data to build a lookup table
    campaign_lookup = {}
    if 'pages' in data:
        for page in data['pages']:
            if 'included' in page:
                for item in page['included']:
                    if item.get('type') == 'campaign':
                        campaign_id = item.get('id')
                        campaign_name = item.get('attributes', {}).get('name', 'Unknown')
                        campaign_lookup[campaign_id] = campaign_name
    
    # Extract bills from all pages
    bills = []
    if 'pages' in data:
        for page in data['pages']:
            if 'data' in page:
                for item in page['data']:
                    if item.get('type') in ['bill', 'patronage_purchase']:
                        bills.append(item)
    
    if not bills:
        print("No bills found in the JSON data")
        return
    
    print(f"Found {len(bills)} bills and {len(campaign_lookup)} campaigns")
    
    # Create creator summary data structure
    creator_data = defaultdict(lambda: {
        'name': 'Unknown',
        'transaction_type': 'Unknown',
        'bill_type': 'Unknown',
        'monthly_totals': defaultdict(float),
        'yearly_total': 0.0
    })
    
    # Process bills and group by creator
    for bill in bills:
        attributes = bill.get('attributes', {})
        relationships = bill.get('relationships', {})
        
        campaign_id = relationships.get('campaign', {}).get('data', {}).get('id') if relationships.get('campaign', {}).get('data') else None
        
        if not campaign_id:
            continue
            
        creator_name = campaign_lookup.get(campaign_id, f'Campaign {campaign_id}')
        amount_cents = attributes.get('amount_cents', 0)
        amount_dollars = round(amount_cents / 100, 2) if amount_cents else 0
        transaction_type = bill.get('type', 'Unknown')
        bill_type = attributes.get('bill_type', 'Unknown')
        created_at = attributes.get('created_at')
        
        # Extract year and month from created_at
        if created_at:
            try:
                date_obj = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                year_month = f"{date_obj.year}-{date_obj.month:02d}"
            except:
                year_month = "Unknown"
        else:
            year_month = "Unknown"
        
        # Update creator data
        creator_data[campaign_id]['name'] = creator_name
        creator_data[campaign_id]['transaction_type'] = transaction_type
        creator_data[campaign_id]['bill_type'] = bill_type
        creator_data[campaign_id]['monthly_totals'][year_month] += amount_dollars
        creator_data[campaign_id]['yearly_total'] += amount_dollars
    
    # Get all unique months across all creators for column headers
    all_months = set()
    for creator_info in creator_data.values():
        all_months.update(creator_info['monthly_totals'].keys())
    
    # Sort months chronologically
    sorted_months = sorted([m for m in all_months if m != "Unknown"])
    if "Unknown" in all_months:
        sorted_months.append("Unknown")
    
    # Create CSV columns
    csv_columns = ['Creator Name', 'Transaction Type', 'Bill Type'] + sorted_months + ['Yearly Total']
    
    # Build CSV data
    csv_data = []
    for campaign_id, info in creator_data.items():
        row = {
            'Creator Name': info['name'],
            'Transaction Type': info['transaction_type'],
            'Bill Type': info['bill_type'],
            'Yearly Total': f"${info['yearly_total']:.2f}"
        }
        
        # Add monthly totals
        for month in sorted_months:
            amount = info['monthly_totals'].get(month, 0)
            row[month] = f"${amount:.2f}" if amount > 0 else ""
        
        csv_data.append(row)
    
    # Sort by yearly total (highest first)
    csv_data.sort(key=lambda x: float(x['Yearly Total'].replace('$', '')), reverse=True)
    
    # Write to CSV
    with open(output_csv_path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=csv_columns)
        writer.writeheader()
        writer.writerows(csv_data)
    
    print(f"Successfully created creator summary CSV with {len(csv_data)} creators")
    print(f"Output saved to: {output_csv_path}")
    
    # Print summary statistics
    total_yearly = sum(float(row['Yearly Total'].replace('$', '')) for row in csv_data)
    
    print(f"\nSummary:")
    print(f"Total creators: {len(csv_data)}")
    print(f"Total amount across all creators: ${total_yearly:.2f}")
    print(f"Months covered: {', '.join(sorted_months)}")
    
    # Show top 5 creators
    print(f"\nTop 5 creators by yearly total:")
    for i, row in enumerate(csv_data[:5]):
        print(f"  {i+1}. {row['Creator Name']}: {row['Yearly Total']} ({row['Transaction Type']}: {row['Bill Type']})")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert Patreon JSON data to Creator Summary CSV")
    parser.add_argument("json_file", nargs="?", default="patreon_2025.json", 
                        help="Path to the Patreon JSON file (default: patreon_2025.json)")
    parser.add_argument("-o", "--output", help="Output CSV file path (optional)")
    
    args = parser.parse_args()
    
    if os.path.exists(args.json_file):
        parse_patreon_json_to_creator_csv(args.json_file, args.output)
    else:
        print(f"Error: File not found: {args.json_file}")
        print("Please provide a valid path to your Patreon JSON file")
        print(f"Usage: {os.path.basename(__file__)} [json_file] [-o output.csv]")