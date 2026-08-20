import os
import pandas as pd
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

def main():
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
    EXCEL_DIR = os.path.join(BASE_DIR, "excel")
    os.makedirs(EXCEL_DIR, exist_ok=True)

    # Load cleaned integrated items
    items_path = os.path.join(PROCESSED_DIR, "integrated_order_items.csv")
    orders_path = os.path.join(PROCESSED_DIR, "engineered_orders.csv")

    if not os.path.exists(items_path) or not os.path.exists(orders_path):
        raise FileNotFoundError("Cleaned data files missing. Run Python pipeline first.")

    df_items = pd.read_csv(items_path)
    df_orders = pd.read_csv(orders_path)

    raw_merged = df_items.merge(df_orders[["order_id", "user_id", "order_number", "order_dow", "order_hour_of_day", "days_since_prior_order", "is_weekend"]], on="order_id", how="left")
    
    raw_sample = raw_merged.head(200).copy()

    wb = openpyxl.Workbook()
    
    font_family = "Segoe UI"
    header_fill = PatternFill(start_color="1F497D", end_color="1F497D", fill_type="solid") 
    kpi_card_fill = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid") # Muted Light Gray
    zebra_fill = PatternFill(start_color="F9FAFB", end_color="F9FAFB", fill_type="solid")
    
    header_font = Font(name=font_family, size=11, bold=True, color="FFFFFF")
    bold_font = Font(name=font_family, size=11, bold=True)
    regular_font = Font(name=font_family, size=10)
    title_font = Font(name=font_family, size=16, bold=True, color="1F497D")
    kpi_num_font = Font(name=font_family, size=20, bold=True, color="1F497D")
    kpi_label_font = Font(name=font_family, size=9, italic=True, color="595959")
    
    thin_border = Border(
        left=Side(style='thin', color='D9D9D9'),
        right=Side(style='thin', color='D9D9D9'),
        top=Side(style='thin', color='D9D9D9'),
        bottom=Side(style='thin', color='D9D9D9')
    )
    
    double_bottom_border = Border(
        top=Side(style='thin', color='000000'),
        bottom=Side(style='double', color='000000')
    )

    ws_raw = wb.active
    ws_raw.title = "Raw_Data"
    ws_raw.views.sheetView[0].showGridLines = True
    
    headers = list(raw_sample.columns)
    ws_raw.append(headers)
    for col_idx in range(1, len(headers) + 1):
        cell = ws_raw.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    
    
    for r in raw_sample.itertuples(index=False):
        ws_raw.append(list(r))
    
    for row in range(2, ws_raw.max_row + 1):
        for col in range(1, ws_raw.max_column + 1):
            cell = ws_raw.cell(row=row, column=col)
            cell.font = regular_font
            cell.border = thin_border
            if row % 2 == 0:
                cell.fill = zebra_fill

    # --- Sheet 2: Cleaned_Data ---
    ws_clean = wb.create_sheet(title="Cleaned_Data")
    ws_clean.views.sheetView[0].showGridLines = True
    ws_clean.append(["Order_ID", "User_ID", "Order_Number", "Order_DOW", "Order_Hour", "Days_Since_Prior", "Product_Name", "Department", "Reordered"])
    
    # Format Header
    for col_idx in range(1, 10):
        cell = ws_clean.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    # Days since prior order mapping using IFERROR to handle first order (nulls -> 0)
    for i in range(2, 102): # 100 sample rows
        raw_row = i
        ws_clean.cell(row=i, column=1, value=f"=Raw_Data!A{raw_row}")
        ws_clean.cell(row=i, column=2, value=f"=Raw_Data!E{raw_row}") # user_id
        ws_clean.cell(row=i, column=3, value=f"=Raw_Data!G{raw_row}") # order_number
        ws_clean.cell(row=i, column=4, value=f'=CHOOSE(Raw_Data!H{raw_row}+1, "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday")')
        ws_clean.cell(row=i, column=5, value=f"=Raw_Data!I{raw_row}") # order_hour
        ws_clean.cell(row=i, column=6, value=f"=IFERROR(Raw_Data!J{raw_row}, 0)") # days_since_prior
        ws_clean.cell(row=i, column=7, value=f"=Raw_Data!B{raw_row}") # product_name
        ws_clean.cell(row=i, column=8, value=f"=Raw_Data!C{raw_row}") # department
        ws_clean.cell(row=i, column=9, value=f"=Raw_Data!D{raw_row}") # reordered

    for row in range(2, 102):
        for col in range(1, 10):
            cell = ws_clean.cell(row=row, column=col)
            cell.font = regular_font
            cell.border = thin_border
            if row % 2 == 0:
                cell.fill = zebra_fill

    # --- Sheet 3: KPI_Summary ---
    ws_kpi = wb.create_sheet(title="KPI_Summary")
    ws_kpi.views.sheetView[0].showGridLines = True
    ws_kpi.cell(row=2, column=2, value="Executive KPI Summary").font = title_font
    
    kpis = [
        ("Total Sampled Records", "=COUNTA(Raw_Data!A2:A201)", "#,##0"),
        ("Distinct Order Count", "=SUMPRODUCT(1/COUNTIF(Cleaned_Data!A2:A101, Cleaned_Data!A2:A101))", "#,##0"),
        ("Distinct Customer Count", "=SUMPRODUCT(1/COUNTIF(Cleaned_Data!B2:B101, Cleaned_Data!B2:B101))", "#,##0"),
        ("Average Days Between Orders", "=AVERAGE(Cleaned_Data!F2:F101)", "0.00"),
        ("Overall Reorder Rate", "=AVERAGE(Cleaned_Data!I2:I101)", "0.0%")
    ]
    
    ws_kpi.cell(row=4, column=2, value="KPI Metric").font = header_font
    ws_kpi.cell(row=4, column=2).fill = header_fill
    ws_kpi.cell(row=4, column=3, value="Excel Formula Calculated Value").font = header_font
    ws_kpi.cell(row=4, column=3).fill = header_fill
    
    for idx, (label, formula, num_format) in enumerate(kpis):
        r = 5 + idx
        ws_kpi.cell(row=r, column=2, value=label).font = bold_font
        ws_kpi.cell(row=r, column=2).border = thin_border
        
        val_cell = ws_kpi.cell(row=r, column=3, value=formula)
        val_cell.font = regular_font
        val_cell.border = thin_border
        val_cell.number_format = num_format
        val_cell.alignment = Alignment(horizontal="right")

    # --- Sheet 4: Pivot_Analysis (Simulated using formulas) ---
    ws_pivot = wb.create_sheet(title="Pivot_Analysis")
    ws_pivot.views.sheetView[0].showGridLines = True
    ws_pivot.cell(row=2, column=2, value="Department Performance Analytics").font = title_font
    
    depts_list = ["produce", "dairy eggs", "beverages", "snacks", "frozen", "pantry", "bakery", "meat seafood"]
    ws_pivot.cell(row=4, column=2, value="Department").font = header_font
    ws_pivot.cell(row=4, column=2).fill = header_fill
    ws_pivot.cell(row=4, column=3, value="Total Items Sold").font = header_font
    ws_pivot.cell(row=4, column=3).fill = header_fill
    ws_pivot.cell(row=4, column=4, value="Reorder Rate").font = header_font
    ws_pivot.cell(row=4, column=4).fill = header_fill
    
    for idx, d in enumerate(depts_list):
        r = 5 + idx
        ws_pivot.cell(row=r, column=2, value=d).font = regular_font
        ws_pivot.cell(row=r, column=2).border = thin_border
        
        # COUNTIFS for volume
        vol_cell = ws_pivot.cell(row=r, column=3, value=f'=COUNTIFS(Cleaned_Data!$H$2:$H$101, "{d}")')
        vol_cell.font = regular_font
        vol_cell.border = thin_border
        vol_cell.number_format = "#,##0"
        vol_cell.alignment = Alignment(horizontal="right")
        
        # AVERAGEIFS for reorder rate
        reorder_cell = ws_pivot.cell(row=r, column=4, value=f'=AVERAGEIFS(Cleaned_Data!$I$2:$I$101, Cleaned_Data!$H$2:$H$101, "{d}")')
        reorder_cell.font = regular_font
        reorder_cell.border = thin_border
        reorder_cell.number_format = "0.0%"
        reorder_cell.alignment = Alignment(horizontal="right")
        
    # Totals Row
    tot_row = 5 + len(depts_list)
    ws_pivot.cell(row=tot_row, column=2, value="Total").font = bold_font
    ws_pivot.cell(row=tot_row, column=2).border = double_bottom_border
    
    tot_vol = ws_pivot.cell(row=tot_row, column=3, value=f"=SUM(C5:C{tot_row-1})")
    tot_vol.font = bold_font
    tot_vol.border = double_bottom_border
    tot_vol.number_format = "#,##0"
    tot_vol.alignment = Alignment(horizontal="right")
    
    tot_reorder = ws_pivot.cell(row=tot_row, column=4, value=f"=AVERAGE(D5:D{tot_row-1})")
    tot_reorder.font = bold_font
    tot_reorder.border = double_bottom_border
    tot_reorder.number_format = "0.0%"
    tot_reorder.alignment = Alignment(horizontal="right")

    # --- Sheet 5: Customer_Analysis ---
    ws_cust = wb.create_sheet(title="Customer_Analysis")
    ws_cust.views.sheetView[0].showGridLines = True
    ws_cust.cell(row=2, column=2, value="Customer Segments").font = title_font
    
    # Headers
    headers_cust = ["Customer ID (User_ID)", "Total Order Count", "Repeat Customer Flag", "Value Tier Segment"]
    for idx, h in enumerate(headers_cust):
        c = ws_cust.cell(row=4, column=2 + idx, value=h)
        c.font = header_font
        c.fill = header_fill
        c.alignment = Alignment(horizontal="center")
        
    # List unique customer IDs
    unique_users = [101, 102, 103, 104, 105]
    for idx, u in enumerate(unique_users):
        r = 5 + idx
        ws_cust.cell(row=r, column=2, value=u).font = regular_font
        ws_cust.cell(row=r, column=2).border = thin_border
        
        # Order Count via COUNTIFS over orders.csv (or Cleaned_Data count of user_id, but wait, orders.csv contains distinct orders per user)
        # In Cleaned_Data, a user has multiple item entries. We can count unique order IDs in Cleaned_Data, or use SUMPRODUCT:
        # A simpler way is to count how many orders are listed in Cleaned_Data for this user.
        # Let's count item orders in Cleaned_Data:
        items_count = ws_cust.cell(row=r, column=3, value=f"=COUNTIFS(Cleaned_Data!$B$2:$B$101, B{r})")
        items_count.font = regular_font
        items_count.border = thin_border
        items_count.alignment = Alignment(horizontal="right")
        
        # Repeat Customer Flag (if count of items > 1)
        rep_cell = ws_cust.cell(row=r, column=4, value=f"=IF(C{r}>1, 1, 0)")
        rep_cell.font = regular_font
        rep_cell.border = thin_border
        rep_cell.alignment = Alignment(horizontal="center")
        
        # Value Tier Segment
        tier_cell = ws_cust.cell(row=r, column=5, value=f'=IF(C{r}>25, "High Value", IF(C{r}>10, "Medium Value", "Low Value"))')
        tier_cell.font = regular_font
        tier_cell.border = thin_border
        tier_cell.alignment = Alignment(horizontal="center")

    # --- Sheet 6: Product_Analysis ---
    ws_prod = wb.create_sheet(title="Product_Analysis")
    ws_prod.views.sheetView[0].showGridLines = True
    ws_prod.cell(row=2, column=2, value="Top Ordered Products").font = title_font
    
    headers_prod = ["Product Name", "Total Orders", "Reorder Rate"]
    for idx, h in enumerate(headers_prod):
        c = ws_prod.cell(row=4, column=2 + idx, value=h)
        c.font = header_font
        c.fill = header_fill
        c.alignment = Alignment(horizontal="center")
        
    top_prod_names = [
        "Banana", "Bag of Organic Bananas", "Organic Strawberries", "Organic Baby Spinach",
        "Organic Hass Avocado", "Organic Avocado", "Organic Whole Milk", "Organic Raspberries"
    ]
    
    for idx, p in enumerate(top_prod_names):
        r = 5 + idx
        ws_prod.cell(row=r, column=2, value=p).font = regular_font
        ws_prod.cell(row=r, column=2).border = thin_border
        
        vol_cell = ws_prod.cell(row=r, column=3, value=f'=COUNTIFS(Cleaned_Data!$G$2:$G$101, "{p}")')
        vol_cell.font = regular_font
        vol_cell.border = thin_border
        vol_cell.number_format = "#,##0"
        vol_cell.alignment = Alignment(horizontal="right")
        
        reorder_cell = ws_prod.cell(row=r, column=4, value=f'=IFERROR(AVERAGEIFS(Cleaned_Data!$I$2:$I$101, Cleaned_Data!$G$2:$G$101, "{p}"), 0)')
        reorder_cell.font = regular_font
        reorder_cell.border = thin_border
        reorder_cell.number_format = "0.0%"
        reorder_cell.alignment = Alignment(horizontal="right")

    # --- Sheet 7: Time_Analysis ---
    ws_time = wb.create_sheet(title="Time_Analysis")
    ws_time.views.sheetView[0].showGridLines = True
    ws_time.cell(row=2, column=2, value="Order Activity by Day of Week").font = title_font
    
    ws_time.cell(row=4, column=2, value="Day of Week").font = header_font
    ws_time.cell(row=4, column=2).fill = header_fill
    ws_time.cell(row=4, column=3, value="Order Item Count").font = header_font
    ws_time.cell(row=4, column=3).fill = header_fill
    
    days = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    for idx, d in enumerate(days):
        r = 5 + idx
        ws_time.cell(row=r, column=2, value=d).font = regular_font
        ws_time.cell(row=r, column=2).border = thin_border
        
        c = ws_time.cell(row=r, column=3, value=f'=COUNTIFS(Cleaned_Data!$D$2:$D$101, "{d}")')
        c.font = regular_font
        c.border = thin_border
        c.number_format = "#,##0"
        c.alignment = Alignment(horizontal="right")

    # --- Sheet 8: Executive_Dashboard (Stunning UI Design) ---
    ws_dash = wb.create_sheet(title="Executive_Dashboard")
    ws_dash.views.sheetView[0].showGridLines = True
    
    # Title Block
    ws_dash.cell(row=2, column=2, value="E-Commerce Customer Order Analytics").font = title_font
    ws_dash.cell(row=3, column=2, value="Executive Business Intelligence Dashboard").font = Font(name=font_family, size=11, italic=True, color="595959")
    
    # KPI 1 Card (Total Orders)
    # A KPI Card occupies a merged region for wowed styling
    ws_dash.merge_cells("B5:C5")
    ws_dash.merge_cells("B6:C6")
    ws_dash.cell(row=5, column=2, value="TOTAL ORDERS").font = kpi_label_font
    ws_dash.cell(row=5, column=2).alignment = Alignment(horizontal="center", vertical="center")
    ws_dash.cell(row=6, column=2, value="=KPI_Summary!C6").font = kpi_num_font
    ws_dash.cell(row=6, column=2).alignment = Alignment(horizontal="center", vertical="center")
    ws_dash.cell(row=6, column=2).number_format = "#,##0"
    
    # KPI 2 Card (Total Customers)
    ws_dash.merge_cells("E5:F5")
    ws_dash.merge_cells("E6:F6")
    ws_dash.cell(row=5, column=5, value="TOTAL CUSTOMERS").font = kpi_label_font
    ws_dash.cell(row=5, column=5).alignment = Alignment(horizontal="center", vertical="center")
    ws_dash.cell(row=6, column=5, value="=KPI_Summary!C7").font = kpi_num_font
    ws_dash.cell(row=6, column=5).alignment = Alignment(horizontal="center", vertical="center")
    ws_dash.cell(row=6, column=5).number_format = "#,##0"

    # KPI 3 Card (Reorder Rate)
    ws_dash.merge_cells("H5:I5")
    ws_dash.merge_cells("H6:I6")
    ws_dash.cell(row=5, column=8, value="REORDER RATE").font = kpi_label_font
    ws_dash.cell(row=5, column=8).alignment = Alignment(horizontal="center", vertical="center")
    ws_dash.cell(row=6, column=8, value="=KPI_Summary!C9").font = kpi_num_font
    ws_dash.cell(row=6, column=8).alignment = Alignment(horizontal="center", vertical="center")
    ws_dash.cell(row=6, column=8).number_format = "0.0%"

    # Add borders and fills to KPI Cards
    for start_r, start_c, end_r, end_c in [(5, 2, 6, 3), (5, 5, 6, 6), (5, 8, 6, 9)]:
        for r in range(start_r, end_r + 1):
            for c in range(start_c, end_c + 1):
                cell = ws_dash.cell(row=r, column=c)
                cell.fill = kpi_card_fill
                cell.border = thin_border

    # Department Summary Table on Dashboard
    ws_dash.cell(row=9, column=2, value="Department Summary").font = bold_font
    ws_dash.cell(row=10, column=2, value="Department").font = header_font
    ws_dash.cell(row=10, column=2).fill = header_fill
    ws_dash.cell(row=10, column=3, value="Volume").font = header_font
    ws_dash.cell(row=10, column=3).fill = header_fill
    
    for idx, d in enumerate(depts_list[:5]): # Show top 5
        r = 11 + idx
        ws_dash.cell(row=r, column=2, value=d).font = regular_font
        ws_dash.cell(row=r, column=2).border = thin_border
        
        v_cell = ws_dash.cell(row=r, column=3, value=f'=COUNTIFS(Cleaned_Data!$H$2:$H$101, "{d}")')
        v_cell.font = regular_font
        v_cell.border = thin_border
        v_cell.number_format = "#,##0"
        v_cell.alignment = Alignment(horizontal="right")

    # Time Analysis Chart Reference on Dashboard
    ws_dash.cell(row=9, column=5, value="Daily Activity Summary").font = bold_font
    ws_dash.cell(row=10, column=5, value="Day of Week").font = header_font
    ws_dash.cell(row=10, column=5).fill = header_fill
    ws_dash.cell(row=10, column=6, value="Items Ordered").font = header_font
    ws_dash.cell(row=10, column=6).fill = header_fill
    
    for idx, d in enumerate(days):
        r = 11 + idx
        ws_dash.cell(row=r, column=5, value=d).font = regular_font
        ws_dash.cell(row=r, column=5).border = thin_border
        
        c = ws_dash.cell(row=r, column=6, value=f'=COUNTIFS(Cleaned_Data!$D$2:$D$101, "{d}")')
        c.font = regular_font
        c.border = thin_border
        c.number_format = "#,##0"
        c.alignment = Alignment(horizontal="right")

    # Auto-adjust column widths across all sheets
    for sheet in wb.worksheets:
        for col in sheet.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            # Find max length of cells in the column
            for cell in col:
                val = str(cell.value or '')
                # If cell is merged, ignore or approximate length
                if cell.coordinate in sheet.merged_cells:
                    continue
                if len(val) > max_len:
                    max_len = len(val)
            # Set width with padding
            sheet.column_dimensions[col_letter].width = max(max_len + 3, 12)

    # Specific tweaks for Dashboard column widths
    ws_dash.column_dimensions['A'].width = 3
    ws_dash.column_dimensions['B'].width = 18
    ws_dash.column_dimensions['C'].width = 18
    ws_dash.column_dimensions['D'].width = 4
    ws_dash.column_dimensions['E'].width = 18
    ws_dash.column_dimensions['F'].width = 18
    ws_dash.column_dimensions['G'].width = 4
    ws_dash.column_dimensions['H'].width = 18
    ws_dash.column_dimensions['I'].width = 18

    # Save
    excel_path = os.path.join(EXCEL_DIR, "ecommerce_analysis.xlsx")
    wb.save(excel_path)
    print(f"Generated wowed, formatted Excel sheet at {excel_path}")

if __name__ == "__main__":
    main()
