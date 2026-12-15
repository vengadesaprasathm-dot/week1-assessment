"""Creates tickets_raw.csv: 46 rows, with duplicates, missing values and inconsistent casing."""
import random, pandas as pd, numpy as np
random.seed(7)
B = ["I was charged twice for my monthly subscription, please refund the extra payment",
"My invoice shows the wrong amount for last month",
"Can I get a copy of my invoice for March for tax filing",
"The discount code was not applied to my bill",
"Why was my credit card charged after I cancelled the plan",
"I need to update the payment method on my billing profile",
"Please explain the extra tax charge on my latest invoice",
"Refund has not reached my bank account after ten days",
"How do I change from monthly billing to annual billing",
"My payment failed but the money was deducted from my card",
"I want a GST invoice with our company tax number",
"The price on my invoice is higher than the quoted price",
"Auto renewal charged me without any reminder email"]
T = ["The app crashes every time I open the reports page",
"I get a 500 error when I upload a file larger than 10 MB",
"The dashboard is loading very slowly since this morning",
"Export to Excel button does nothing when I click it",
"The mobile app freezes on the splash screen after the update",
"API requests return timeout errors from our server",
"Notifications are not showing on my Android phone",
"Search feature returns no results even for existing items",
"The page shows a blank white screen in Chrome browser",
"Sync between the desktop app and the web version is broken",
"I see an error message saying connection refused when saving",
"Video call keeps lagging and audio cuts out",
"The software installer fails at ninety percent"]
A = ["I forgot my password and the reset email never arrives",
"Please change the email address linked to my account",
"I want to delete my account and all my personal data",
"My account is locked after too many login attempts",
"How do I add a new team member to my account",
"I cannot change my username in profile settings",
"Please upgrade my account to the admin role",
"Two factor authentication code is not accepted on login",
"I need to merge two accounts created with different emails",
"Update the company name on my account profile",
"Someone else logged in to my account, how do I secure it",
"Transfer ownership of the workspace to my colleague"]
rows = [(t,"Billing") for t in B]+[(t,"Technical") for t in T]+[(t,"Account") for t in A]   # 38 unique, valid
def mess(t):                      # inconsistent casing in text
    r = random.random()
    return t.upper() if r<.12 else t.lower() if r<.35 else t
def messc(c):                     # inconsistent casing in category
    r = random.random()
    return c.upper() if r<.15 else c.lower() if r<.4 else c
rows = [(mess(t), messc(c)) for t,c in rows]
extra = [  # 3 pure duplicates (different casing / spacing)
 ("I WAS CHARGED TWICE FOR MY MONTHLY SUBSCRIPTION, PLEASE REFUND THE EXTRA PAYMENT","billing"),
 ("the app crashes every time i open the reports page  ","TECHNICAL"),
 ("please change the email address linked to my account","account"),
 # 2 duplicates that ALSO have a missing category
 ("The dashboard is loading very slowly since this morning", np.nan),
 ("My account is locked after too many login attempts", np.nan),
 # 3 rows with missing values only
 (np.nan,"Billing"), (np.nan,"Technical"), ("Need help with my receipt", np.nan)]
rows += extra
random.shuffle(rows)
df = pd.DataFrame(rows, columns=["text","category"])
df.insert(0,"ticket_id",range(1,len(df)+1))
df.to_csv("tickets_raw.csv", index=False)
print(df.shape)
