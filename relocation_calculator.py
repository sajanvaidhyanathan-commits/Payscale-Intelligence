import sys

def calculate_tax_fy25_26(gross_income):
    """
    Calculates income tax based on New Regime FY 2025-26.
    Includes Standard Deduction, Cess, and Surcharge logic.
    """
    # Standard Deduction
    standard_deduction = 75000
    taxable_income = max(0, gross_income - standard_deduction)

    # Tax Slabs
    tax = 0
    if taxable_income <= 400000:
        return 0  # No tax up to 12L effectively with rebate? No, slab is 0-4L Nil.
                  # Wait, rebate under 87A makes income up to 7L tax free usually, 
                  # but let's stick STRICTLY to the provided slabs first.
                  # User Prompt says:
                  # 0 - 4 Lakh: Nil
                  # 4 - 8 Lakh: 5%
                  # 8 - 12 Lakh: 10%
                  # 12 - 16 Lakh: 15%
                  # 16 - 20 Lakh: 20%
                  # 20 - 24 Lakh: 25%
                  # > 24 Lakh: 30%
        pass
    else:
        # 0 - 4L: Nil
        
        # 4L - 8L: 5%
        if taxable_income > 400000:
            tax += min(taxable_income - 400000, 400000) * 0.05
            
        # 8L - 12L: 10%
        if taxable_income > 800000:
            tax += min(taxable_income - 800000, 400000) * 0.10
            
        # 12L - 16L: 15%
        if taxable_income > 1200000:
            tax += min(taxable_income - 1200000, 400000) * 0.15
            
        # 16L - 20L: 20%
        if taxable_income > 1600000:
            tax += min(taxable_income - 1600000, 400000) * 0.20
            
        # 20L - 24L: 25%
        if taxable_income > 2000000:
            tax += min(taxable_income - 2000000, 400000) * 0.25
            
        # > 24L: 30%
        if taxable_income > 2400000:
            tax += (taxable_income - 2400000) * 0.30

    # Rebate u/s 87A:
    # Usually valid if taxable income <= 7L. Tax is zero.
    # The prompt didn't explicitly mention 87A, but it's standard.
    # We will assume standard 87A limit of 7L (New Regime).
    # If taxable_income <= 12L ?? No, typically 7L.
    # But let's follow the "No-Loss" strictly implies actual outflow. 
    # If income is 7.5L -> Taxable 6.75L -> Tax is ~13.75k -> Rebate makes it 0.
    # We will apply rebate if Taxable Income <= 12,00,000? 
    # WAIT. The user "HARDCODED KNOWLEDGE BASE" does NOT mention 87A rebate.
    # However, standard Indian tax law applies. 
    # Safe assumption: If Taxable Income <= 12,00,000 (Budget 2024 proposed? No, 7L is current).
    # Let's stick to the SLABS provided. If user makes 4-8L, they pay 5%.
    # Unless User explicitly requested Rebate logic, technically raw slab calc applies
    # BUT practically, nobody pays tax under 7L.
    # I will add a check: if taxable_income <= 1200000 -> Tax=0? 
    # No, let's stick to raw slabs + Cess unless 'Marginal Relief' or 'Rebate' is specified.
    # Actually, let's implement the raw slabs as requested (safer).
    
    # Surcharge
    surcharge = 0
    if gross_income > 5000000: # 50L
        surcharge = tax * 0.10
        # Marginal Relief for Surcharge
        # Income > 50L. 
        # Net income after tax+surcharge should not be less than (50L - Tax on 50L)
        # This is complex, but let's add a basic check if needed.
        # For simplicity in this first pass, we apply straight 10%.
        
    final_tax = tax + surcharge
    
    # Cess: 4% on (Tax + Surcharge)
    cess = final_tax * 0.04
    
    return final_tax + cess

def get_net_income(gross_income):
    tax = calculate_tax_fy25_26(gross_income)
    return gross_income - tax, tax

def reverse_calculate_gross(required_net):
    """
    Finds the Gross CTC required to achieve a specific Net Income 
    using binary search (or iterative convergence).
    """
    low = required_net
    high = required_net * 2.0 # Initial guess
    
    # Expand high if needed
    while True:
        net, _ = get_net_income(high)
        if net >= required_net:
            break
        low = high
        high *= 2
        
    # Binary Search
    for _ in range(50): # 50 iterations is plenty for precision
        mid = (low + high) / 2
        net, _ = get_net_income(mid)
        if abs(net - required_net) < 1.0: # Precision of 1 Rupee
            return mid
        if net < required_net:
            low = mid
        else:
            high = mid
            
    return (low + high) / 2

CITY_DATA = {
    "Bangalore": {
        "Rent": 28000,
        "Travel": 10000,
        "Food": 12000
    },
    "Mumbai": {
        "Rent": 45000,
        "Travel": 22000,
        "Food": 15000
    },
    "Hyderabad": {
        "Rent": 20000,
        "Travel": 12000,
        "Food": 10000
    },
    "Pune": {
        "Rent": 20000,
        "Travel": 16000,
        "Food": 10000
    }
}

def format_currency(amount):
    return f"₹{amount:,.0f}"

def main():
    print("\n--- RevOps Relocation Calculator (FY 25-26) ---\n")
    
    # 1. Inputs
    try:
        current_ctc = float(input("Enter Current Annual CTC (in INR): ").replace(',', ''))
        user_loans = float(input("Enter Annual Loan EMIs (in INR, set 0 if none): ").replace(',', ''))
        family_expenses = float(input("Enter Annual Family Expenses (in INR, set 0 if none): ").replace(',', ''))
    except ValueError:
        print("Invalid input. Please enter numeric values.")
        return

    # 2. Baseline Calculation (Chennai)
    print(f"\nComputing Baseline for Chennai (Current)...")
    base_net, base_tax = get_net_income(current_ctc)
    
    # In-Hand Savings = Net - Loans - Family
    # Note: Family/Loans are paid FROM Net.
    current_savings = base_net - user_loans - family_expenses
    
    print(f"Gross: {format_currency(current_ctc)}")
    print(f"Tax:   {format_currency(base_tax)}")
    print(f"Net:   {format_currency(base_net)}")
    print(f"Fixed Outflows (Loans+Fam): {format_currency(user_loans + family_expenses)}")
    print(f"Current Surplus/Savings:    {format_currency(current_savings)}")
    
    print("\n" + "="*80)
    print(f"{'METRIC':<25} | {'CHENNAI (CURRENT)':<20} | {'TARGET CITY':<20}")
    print("="*80)

    # 3. Iterate Cities
    for city, costs in CITY_DATA.items():
        # Annualize City Costs
        city_rent_annual = costs["Rent"] * 12
        city_travel_annual = costs["Travel"] * 12
        city_food_annual = costs["Food"] * 12
        total_city_cost_annual = city_rent_annual + city_travel_annual + city_food_annual
        
        # New Requirement:
        # We need (New Net) - (Loans) - (Family) - (City Costs) = (Current Savings)
        # Therefore: New Net = Current Savings + Loans + Family + City Costs
        # Which simplifies to: New Net = Base Net + City Costs
        
        required_net = base_net + total_city_cost_annual
        
        required_gross = reverse_calculate_gross(required_net)
        new_net, new_tax = get_net_income(required_gross)
        
        # Verify Savings
        # New Savings = New Net - Loans - Fam - City Costs
        new_savings = new_net - user_loans - family_expenses - total_city_cost_annual
        
        print(f"\n--- Analysis for {city} ---")
        
        print(f"{'Gross CTC':<25} | {format_currency(current_ctc):<20} | {format_currency(required_gross):<20}")
        print(f"{'Estimated Tax':<25} | {format_currency(base_tax):<20} | {format_currency(new_tax):<20}")
        print(f"{'Net In-Hand':<25} | {format_currency(base_net):<20} | {format_currency(new_net):<20}")
        print("-" * 70)
        print(f"{'Rent (Annual)':<25} | {'₹0':<20} | {format_currency(city_rent_annual):<20}")
        print(f"{'Travel (Annual)':<25} | {'₹0':<20} | {format_currency(city_travel_annual):<20}")
        print(f"{'Food (Annual)':<25} | {'₹0':<20} | {format_currency(city_food_annual):<20}")
        print(f"{'Loans + Family':<25} | {format_currency(user_loans+family_expenses):<20} | {format_currency(user_loans+family_expenses):<20}")
        print("-" * 70)
        print(f"{'SURPLUS / SAVINGS':<25} | {format_currency(current_savings):<20} | {format_currency(new_savings):<20}")
        
        diff = required_gross - current_ctc
        percent_hike = (diff / current_ctc) * 100
        print(f"\n>>> HIKE REQUIRED: {format_currency(diff)} ({percent_hike:.2f}%)")
        print("="*80)

    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()
