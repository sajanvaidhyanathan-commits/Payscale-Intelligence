def calculate_product_quote(selected_products, discount_percent, years=1):
    """
    selected_products: list of strings (e.g. ['oms', 'ecomm'])
    discount_percent: float (0, 3, 5, 10)
    years: int
    """
    
    # 1. Define Catalog
    BASE_FEE = 100000
    
    CATALOG = {
        'oms': {'name': 'OMS', 'price': 800000},
        'ecomm': {'name': 'Ecommerce', 'price': 600000},
        'agentic': {'name': 'Agentic', 'price': 250000},
        'dropship': {'name': 'Drop Shipping', 'price': 300000},
        'premium_support': {'name': 'Premium Support', 'price': 100000},
    }
    
    # 2. Calculate Annual Gross
    product_total = 0
    line_items = []
    
    # Base Fee
    line_items.append({'name': 'Base Platform Fee', 'price': BASE_FEE})
    
    for p_key in selected_products:
        if p_key in CATALOG:
            item = CATALOG[p_key]
            product_total += item['price']
            line_items.append({'name': item['name'], 'price': item['price']})
            
    annual_gross = BASE_FEE + product_total
    
    # 3. Apply Discount
    # Discount applies to the total annual value? Assuming yes.
    discount_amount = annual_gross * (discount_percent / 100.0)
    annual_net = annual_gross - discount_amount
    
    # 4. Total Contract Value
    tcv = annual_net * years
    
    breakdown = {
        "base_fee": BASE_FEE,
        "product_total": product_total,
        "line_items": line_items,
        "annual_gross": annual_gross,
        "discount_percent": discount_percent,
        "discount_amount": discount_amount,
        "annual_net": annual_net,
        "years": years,
        "tcv": tcv
    }
    
    return tcv, breakdown
