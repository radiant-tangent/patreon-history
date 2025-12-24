#!/usr/bin/env python3
"""
Consolidate all yearly Patreon creator summary CSVs into a single file.
Each creator gets columns for each year's total and an overall total.
"""

import csv
import os
from pathlib import Path

def consolidate_patreon_data():
    # Dictionary to store creator data across all years
    creator_data = {}
    
    # Automatically detect available years by scanning directories
    available_years = []
    for item in Path('.').iterdir():
        if item.is_dir() and item.name.isdigit():
            year = int(item.name)
            csv_path = item / f"patreon_{year}_creator_summary.csv"
            if csv_path.exists():
                available_years.append(year)
    
    available_years.sort()
    print(f"Found data for years: {available_years}")
    
    if not available_years:
        print("No year directories with CSV files found!")
        return
    
    # Process each year's CSV file
    for year in available_years:
        csv_path = Path(f"{year}/patreon_{year}_creator_summary.csv")
        if csv_path.exists():
            print(f"Processing {year}...")
            
            with open(csv_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    creator_name = row['Creator Name']
                    yearly_total = row.get('Yearly Total', '0')
                    
                    # Convert to float, handling empty strings and various formats
                    try:
                        yearly_total = float(str(yearly_total).replace('$', '').replace(',', ''))
                    except (ValueError, AttributeError):
                        yearly_total = 0.0
                    
                    # Initialize creator data if not seen before
                    if creator_name not in creator_data:
                        creator_data[creator_name] = {str(y): 0.0 for y in available_years}
                        creator_data[creator_name]['Total'] = 0.0
                    
                    # Add this year's total
                    creator_data[creator_name][str(year)] = yearly_total
        else:
            print(f"Warning: {csv_path} not found, skipping...")
    
    # Calculate overall totals for each creator
    for creator in creator_data:
        total = sum(creator_data[creator][str(year)] for year in available_years)
        creator_data[creator]['Total'] = total
    
    # Create rows for output
    rows = []
    for creator_name, year_data in creator_data.items():
        row = {'Creator Name': creator_name}
        row.update(year_data)
        rows.append(row)
    
    # Sort by total amount (descending)
    rows.sort(key=lambda x: x['Total'], reverse=True)
    
    # Save to CSV
    output_file = 'patreon_consolidated_by_year.csv'
    columns = ['Creator Name'] + [str(year) for year in available_years] + ['Total']
    
    with open(output_file, 'w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        
        for row in rows:
            # Format monetary values to 2 decimal places
            formatted_row = {'Creator Name': row['Creator Name']}
            for year in available_years:
                formatted_row[str(year)] = f"{row[str(year)]:.2f}"
            formatted_row['Total'] = f"{row['Total']:.2f}"
            writer.writerow(formatted_row)
    
    print(f"\nConsolidated data saved to {output_file}")
    
    # Print summary statistics
    total_creators = len(creator_data)
    total_amount = sum(row['Total'] for row in rows)
    
    print(f"\nSummary:")
    print(f"Total creators: {total_creators}")
    print(f"Total amount paid across all years: ${total_amount:.2f}")
    
    # Show top 10 creators
    print(f"\nTop 10 creators by total amount:")
    for i, row in enumerate(rows[:10], 1):
        print(f"{i:2d}. {row['Creator Name']:<40} ${row['Total']:>8.2f}")

if __name__ == "__main__":
    # Change to the patreon_history directory
    os.chdir('/Users/ragan/Documents/projects/python-play/patreon_history')
    consolidate_patreon_data()