# Patreon History Automation

This directory contains scripts to automate the collection and processing of Patreon billing history.

## Browser Console Script

To automate data collection from Patreon's web interface:

1. **Login to Patreon** and navigate to your billing history page
2. **Open browser console** (F12 → Console tab)
3. **Paste and run** the JavaScript code below
4. **Wait for completion** - it will download a JSON file automatically

## Console Script

```javascript
// Patreon Bill History Scraper
// Run this in the browser console while logged into Patreon

async function downloadPatreonHistory(year = 2025) {
    console.log(`Starting Patreon history download for ${year}...`);
    
    const baseUrl = 'https://www.patreon.com/api/bills';
    const params = new URLSearchParams({
        'timezone': 'America/Chicago',
        'include': 'post.campaign,campaign,card,invoiced_txn,reward,refund_request,refund_request.requester_user',
        'fields[campaign]': 'avatar_photo_url,currency,cover_photo_url,is_monthly,is_non_profit,is_nsfw,name,pay_per_name,pledge_url,url',
        'fields[post]': 'title,is_automated_monthly_charge,published_at,thumbnail,url,pledge_url',
        'fields[user]': 'full_name,image_url',
        'fields[bill]': 'status,amount_cents,created_at,due_date,vat_charge_amount_cents,vat_country,vat_statoid,monthly_payment_basis,patron_fee_cents,is_non_profit,bill_type,currency,cadence,taxable_amount_cents,billing_subscription_id,composite_status,is_refundable',
        'fields[patronage_purchase]': 'amount_cents,currency,created_at,due_date,vat_charge_amount_cents,vat_country,vat_statoid,status,cadence,taxable_amount_cents,pledge_amount_cents,composite_status,is_refundable',
        'fields[reward]': 'title',
        'fields[member-refund-requests]': 'expires_at,is_refund_annual,requested_at,request_reason,request_reason_note,item_name,requested_vat_amount_cents,requested_base_amount_cents,requested_total_amount_cents,refunded_vat_amount_cents,refunded_base_amount_cents,refunded_total_amount_cents,item_type,charge_date,response_reason,response_reason_note,responded_at,status',
        'fields[card]': 'number,expiration_date,card_type,merchant_name,needs_sfw_auth,needs_nsfw_auth',
        'fields[invoiced_txn]': 'id',
        'json-api-use-default-includes': 'false',
        [`filter[due_date_year]`]: year.toString(),
        'page[count]': '25',
        'json-api-version': '1.0'
    });
    
    const pages = [];
    let pageNum = 0;
    let hasMorePages = true;
    
    while (hasMorePages) {
        const offset = pageNum * 25;
        const currentParams = new URLSearchParams(params);
        currentParams.set('page[offset]', offset.toString());
        
        const url = `${baseUrl}?${currentParams.toString()}`;
        
        console.log(`Fetching page ${pageNum + 1} (offset: ${offset})...`);
        
        try {
            const response = await fetch(url);
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const data = await response.json();
            
            // Check if we have data
            if (!data.data || data.data.length === 0) {
                console.log(`No more data found at page ${pageNum + 1}`);
                hasMorePages = false;
                break;
            }
            
            pages.push(data);
            console.log(`✓ Page ${pageNum + 1}: ${data.data.length} items`);
            
            // If we got less than 25 items, this is probably the last page
            if (data.data.length < 25) {
                hasMorePages = false;
            }
            
            pageNum++;
            
            // Safety break to avoid infinite loops (adjust if you have more than 20 pages)
            if (pageNum > 20) {
                console.log('Safety break: More than 20 pages detected');
                hasMorePages = false;
            }
            
            // Small delay to be respectful to the API
            await new Promise(resolve => setTimeout(resolve, 500));
            
        } catch (error) {
            console.error(`Error fetching page ${pageNum + 1}:`, error);
            hasMorePages = false;
        }
    }
    
    if (pages.length === 0) {
        console.error('No data collected!');
        return;
    }
    
    // Combine all pages into final structure
    const combinedData = {
        pages: pages
    };
    
    // Calculate totals
    let totalBills = 0;
    let totalAmount = 0;
    
    pages.forEach(page => {
        if (page.data) {
            totalBills += page.data.length;
            page.data.forEach(item => {
                if (item.type === 'bill' || item.type === 'patronage_purchase') {
                    const amount = item.attributes?.amount_cents || 0;
                    totalAmount += amount;
                }
            });
        }
    });
    
    console.log(`\n📊 Collection Summary:`);
    console.log(`   Pages collected: ${pages.length}`);
    console.log(`   Total transactions: ${totalBills}`);
    console.log(`   Total amount: $${(totalAmount / 100).toFixed(2)}`);
    
    // Download as JSON file
    const jsonString = JSON.stringify(combinedData, null, 2);
    const blob = new Blob([jsonString], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    
    const a = document.createElement('a');
    a.href = url;
    a.download = `patreon_${year}.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    
    console.log(`\n✅ Download complete: patreon_${year}.json`);
    console.log(`   You can now use this file with the patreon_creator_summary.py script`);
    
    return combinedData;
}

// Run the scraper CHANGE THE YEAR HERE as neeeded
downloadPatreonHistory(2025);
```

## Usage Instructions

1. **Navigate to Patreon**: Login and go to your billing history
2. **Open Console**: Press F12, click "Console" tab
3. **Paste Script**: Copy the entire JavaScript code above
4. **Run**: Press Enter
5. **Wait**: The script will automatically download `patreon_2025.json`
6. **Process**: Move the file to this directory and run the Python script

## Python Processing

Once you have the JSON file:

```bash
cd /path/to/this/directory
python patreon_creator_summary.py patreon_2025.json
```

## Notes

- The script automatically detects when there are no more pages
- It includes a 500ms delay between requests to be respectful to Patreon's servers
- Change the year parameter if you want different years: `downloadPatreonHistory(2024)`
- The script will show progress in the console as it runs
- If you get a CORS error, make sure you're running this on the actual Patreon website

## Troubleshooting

- **CORS Error**: Make sure you're on patreon.com when running the script
- **Login Required**: The API requires authentication, so you must be logged in
- **Rate Limiting**: If you get rate limited, the script will stop gracefully
- **No Data**: Check that you're looking at the right year and have billing history

## Data Consolidation

To create a consolidated view of all years' data:

```bash
python3 consolidate_patreon_data.py
```

This script will:
- Automatically detect all available years by scanning year folders (e.g., 2014, 2015, 2025, etc.)
- Read yearly CSV files from each detected year folder
- Create a consolidated CSV with columns for each discovered year and total amounts
- Show creators ranked by total amount paid across all years
- Generate `patreon_consolidated_by_year.csv` with summary statistics

The consolidated file includes:
- Creator Name column
- Individual year columns (dynamically generated based on available data)
- Total column with sum across all years
- Creators sorted by highest total amount first

**Future-Proof**: When you add new year data (like 2026), simply create the year folder with the CSV file - the script will automatically detect and include it without any code changes.