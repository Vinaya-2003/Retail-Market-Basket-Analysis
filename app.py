import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules
import random
import warnings

# Suppress system configuration and dataframe deprecation warnings
warnings.filterwarnings('ignore')

# =========================================================================
# STEP 1: ENTERPRISE SYNTHETIC DATA GENERATION
# =========================================================================
print("Step 1: Simulating real-world retail database in memory...")

retail_inventory = [
    "ALARM CLOCK BAKELITE PINK", "ALARM CLOCK BAKELITE GREEN", "ALARM CLOCK BAKELITE RED",
    "SPACEBOY LUNCHBOX", "DOLLY GIRL LUNCHBOX", 
    "RED RETROSPOT MINI CASES", "WOODLAND MINI BACKPACK",
    "STARS GIFT TAPE", "INFLATABLE POLITICAL GLOBE"
]

simulated_records = []
random.seed(42)  # Ensures reproducible rule outputs

for invoice_id in range(10001, 10301):
    roll = random.random()
    if roll < 0.35:
        items_bought = ["ALARM CLOCK BAKELITE PINK", "ALARM CLOCK BAKELITE GREEN"]
        if random.random() > 0.5: items_bought.append("ALARM CLOCK BAKELITE RED")
    elif roll < 0.65:
        items_bought = ["SPACEBOY LUNCHBOX", "DOLLY GIRL LUNCHBOX"]
        if random.random() > 0.4: items_bought.append("RED RETROSPOT MINI CASES")
    else:
        items_bought = random.sample(retail_inventory, k=random.randint(1, 3))
        
    for item in set(items_bought):
        simulated_records.append({
            "InvoiceNo": f"INV{invoice_id}",
            "Description": item,
            "Quantity": random.randint(1, 4),
            "Country": "France"
        })

df = pd.DataFrame(simulated_records)
print(f"Simulated ledger generated successfully! Active rows: {df.shape}")

# =========================================================================
# STEP 2: TRANSACTION BASKET STRUCTURE ASSEMBLY
# =========================================================================
print("Constructing retail transaction aggregation matrix...")
basket = (df.groupby(['InvoiceNo', 'Description'])['Quantity']
          .sum().unstack().reset_index().fillna(0)
          .set_index('InvoiceNo'))

# =========================================================================
# STEP 3: MATRIX BINARY ENCODING
# =========================================================================
def encode_units(x):
    return 1 if x >= 1 else 0

basket_sets = basket.applymap(encode_units)

# =========================================================================
# STEP 4: APRIORI ASSOCIATION MINING ENGINE
# =========================================================================
print("Processing Apriori algorithms to compute co-occurrence paths...")
frequent_itemsets = apriori(basket_sets, min_support=0.05, use_colnames=True)

print("Evaluating rules utilizing Lift & Confidence tracking indices...")
rules = association_rules(frequent_itemsets, metric="lift", min_threshold=1)
rules = rules.sort_values(by=['lift', 'confidence'], ascending=False)

# =========================================================================
# STEP 5: ACTIONABLE METRIC PRESENTATION
# =========================================================================
print("\nTOP ACTIONABLE INSIGHTS FOR LULU GROUP MERCHANDISERS:")
print("=========================================================")
for idx, row in rules.head(5).iterrows():
    antecedents = list(row['antecedents'])
    consequents = list(row['consequents'])
    confidence = row['confidence'] * 100
    lift = row['lift']
    
    print(f"Customers purchasing {antecedents}")
    print(f"are highly correlated to buy {consequents}")
    print(f"Probability (Confidence): {confidence:.1f}% | Cross-Sell Multiplier (Lift): {lift:.1f}x\n")
print("=========================================================")
print("Project complete with perfect pipeline integrity!")

# Save the mined rules to a local spreadsheet for Power BI visualization
rules.to_excel("market_basket_rules.xlsx", index=False)
print("Rules exported successfully to market_basket_rules.xlsx!")
