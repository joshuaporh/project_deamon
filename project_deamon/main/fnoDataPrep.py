'''
Created on Aug 9, 2025

@author: etherealmech
'''
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import norm
from scipy.optimize import minimize_scalar
import warnings
warnings.filterwarnings('ignore')
import datetime as dt



# Calculate the maximum pain for each strike price
def calculate_max_pain(df_day):
    """Calculate max pain for a given day's data"""
    # Get unique strike prices
    strikes = sorted(df_day['strkpric'].unique())
    
    max_pain_values = []
    
    for test_price in strikes:
        total_pain = 0
        
        for _, row in df_day.iterrows():
            strike = row['strkpric']
            oi = row['opnintrst']
            option_type = row['optntp']
            lot_size = row['newbrdlotqty']
            
            if option_type.lower() == 'ce':  # Call option
                if test_price > strike:
                    pain = (test_price - strike) * oi * lot_size
                else:
                    pain = 0
            else:  # Put option
                if test_price < strike:
                    pain = (strike - test_price) * oi * lot_size
                else:
                    pain = 0
            
            total_pain += pain
        
        max_pain_values.append((test_price, total_pain))
    
    # Find the price with minimum total pain
    max_pain_price = min(max_pain_values, key=lambda x: x[1])[0]
    return max_pain_price

def black_scholes_call(S, K, T, r, sigma):
    """Calculate Black-Scholes call option price"""
    if T <= 0 or sigma <= 0:
        return max(S - K, 0)
    
    d1 = (np.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    
    call_price = S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
    return call_price

def black_scholes_put(S, K, T, r, sigma):
    """Calculate Black-Scholes put option price"""
    if T <= 0 or sigma <= 0:
        return max(K - S, 0)
    
    d1 = (np.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    
    put_price = K * np.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)
    return put_price

def calculate_greeks(S, K, T, r, sigma, option_type):
    """Calculate option Greeks: delta, gamma, theta"""
    if T <= 0 or sigma <= 0:
        return {'delta': 0, 'gamma': 0, 'theta': 0}
    
    d1 = (np.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    
    # Delta
    if option_type.lower() == 'ce':  # Call
        delta = norm.cdf(d1)
    else:  # Put
        delta = norm.cdf(d1) - 1
    
    # Gamma (same for calls and puts)
    gamma = norm.pdf(d1) / (S * sigma * np.sqrt(T))
    
    # Theta
    theta_common = -(S * norm.pdf(d1) * sigma) / (2 * np.sqrt(T)) - r * K * np.exp(-r * T)
    
    if option_type.lower() == 'ce':  # Call
        theta = (theta_common * norm.cdf(d2)) / 365  # Convert to daily
    else:  # Put
        theta = (theta_common * norm.cdf(-d2)) / 365  # Convert to daily
    
    return {'delta': delta, 'gamma': gamma, 'theta': theta}

def calculate_implied_volatility(market_price, S, K, T, r, option_type, max_iter=100, tolerance=1e-6):
    """Calculate implied volatility using Newton-Raphson method"""
    if T <= 0:
        return np.nan
    
    # Initial guess
    sigma = 0.2
    
    for i in range(max_iter):
        if option_type.lower() == 'ce':
            price = black_scholes_call(S, K, T, r, sigma)
        else:
            price = black_scholes_put(S, K, T, r, sigma)
        
        diff = price - market_price
        
        if abs(diff) < tolerance:
            return sigma
        
        # Vega calculation for Newton-Raphson
        d1 = (np.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))
        vega = S * norm.pdf(d1) * np.sqrt(T)
        
        if vega < 1e-8:  # Avoid division by very small number
            break
            
        sigma = sigma - diff / vega
        
        # Keep sigma positive
        sigma = max(sigma, 0.001)
        
        if sigma > 5:  # Cap at 500% volatility
            return np.nan
    
    return sigma if sigma > 0 else np.nan


def process_options_data(df):
    """Main function to process the options data"""
    
    # Ensure proper data types
    df['traddt'] = pd.to_datetime(df['traddt'])
    
    # Risk-free rate (approximate - you may want to use actual rates)
    risk_free_rate = 0.075  # 6% annual
    
    # Calculate time to expiration (assuming monthly expiry, 30 days average)
    # You may need to adjust this based on your actual expiry data
    #converting to datetime
    df['fininstrmactlxprydt']=pd.to_datetime(df['fininstrmactlxprydt'], format='%Y-%m-%d')
    df['traddt']=pd.to_datetime(df['traddt'], format='%Y-%m-%d')
    df['days_to_expiry']=df.apply(lambda row: (row['fininstrmactlxprydt']-row['traddt']),axis=1)
    #converting to days
    df['days_to_expiry']=df['days_to_expiry'].dt.days
    #converting to year
    df['time_to_expiry'] = df['days_to_expiry'] / 365
    
    results = []
    
    # Group by trading date
    for trade_date, df_day in df.groupby('traddt'):
        print(f"Processing {trade_date.date()}...")
        
        # Calculate max pain for this day
        max_pain = calculate_max_pain(df_day)
        
        # Process each option
        for idx, row in df_day.iterrows():
            S = row['undrlygpric']  # Underlying price
            K = row['strkpric']     # Strike price
            T = row['time_to_expiry']
            r = risk_free_rate
            option_type = row['optntp']
            market_price = row['clspric']  # Using close price as market price
            
            # Calculate implied volatility
            iv = calculate_implied_volatility(market_price, S, K, T, r, option_type)
            
            # Calculate Greeks
            if not np.isnan(iv) and iv > 0:
                greeks = calculate_greeks(S, K, T, r, iv, option_type)
                delta = greeks['delta']
                gamma = greeks['gamma']
                theta = greeks['theta']
            else:
                delta = gamma = theta = np.nan
            
            otm_itm=""
            if option_type=='CE':
                if row['undrlygpric']-K<100 and K == max_pain :otm_itm="ATM"
                elif  row['undrlygpric']-K >100  :otm_itm="ITM"
                elif  K-row['undrlygpric'] >100 :otm_itm="OTM"
                else :otm_itm="NaN"
            if option_type=='PE':
                if row['undrlygpric']-K<100 and K == max_pain :otm_itm="ATM"
                elif  row['undrlygpric']-K >100 :otm_itm="OTM"
                elif  K-row['undrlygpric'] >100 :otm_itm="ITM"
                else :otm_itm="NaN"  
            # Store results
            result = {
                'traddt': trade_date,
                'strkpric': K,
                'optntp': option_type,
                'undrlygpric': S,
                'market_price': market_price,
                'opnintrst': row['opnintrst'],
                'ttltradgvol': row['ttltradgvol'],
                'max_pain': max_pain,
                'implied_volatility': iv,
                'delta': delta,
                'gamma': gamma,
                'theta': theta,
                'is_max_pain': (K == max_pain),
                'otm_itm':otm_itm,
                'fininstrmactlxprydt':row['fininstrmactlxprydt']
            }
            
            results.append(result)
    
    return pd.DataFrame(results)

#create option chain
def createOptionCh(df):
    ceDf=df[df['optntp']=='CE']
    peDf=df[df['optntp']=='PE']
    
    # optChainDf=pd.concat([ceDf,peDf])
    
    optColumnsCE = ['traddt','fininstrmactlxprydt',  'undrlygpric', 'market_price', 
           'opnintrst', 'ttltradgvol', 'max_pain', 'implied_volatility', 
           'delta', 'gamma', 'theta', 'is_max_pain', 'otm_itm', 'optntp','strkpric']
    
    optColumnsPE = ['strkpric', 'optntp',  'undrlygpric', 'market_price', 
           'opnintrst', 'ttltradgvol', 'max_pain', 'implied_volatility', 
           'delta', 'gamma', 'theta', 'is_max_pain', 'otm_itm','traddt']
    
    ceDf=ceDf[['traddt','fininstrmactlxprydt',  'undrlygpric', 'market_price', 
           'opnintrst', 'ttltradgvol', 'max_pain', 'implied_volatility', 
           'delta', 'gamma', 'theta', 'is_max_pain', 'otm_itm', 'optntp','strkpric']]
    
    peDf=peDf[['strkpric', 'optntp','fininstrmactlxprydt',  'undrlygpric', 'market_price', 
           'opnintrst', 'ttltradgvol', 'max_pain', 'implied_volatility', 
           'delta', 'gamma', 'theta', 'is_max_pain', 'otm_itm','traddt']]
    ceDf.columns =ceDf.columns+"_ce"
    peDf.columns =peDf.columns+"_pe"
    
    
    temp=ceDf.sort_values(['traddt_ce','strkpric_ce'],ascending=[True,True])
    ceDf=temp
    temp=peDf.sort_values(['traddt_pe','strkpric_pe'],ascending=[True,True])
    peDf=temp
    print(ceDf[:5])
    print(peDf[:5])
    
    temp=ceDf.reset_index(drop=True)
    ceDf=temp.rename(columns={'strkpric_ce':'strkpric','traddt_ce':'traddt'})
    
    temp=peDf.reset_index(drop=True)
    peDf=temp.rename(columns={'strkpric_pe':'strkpric','traddt_pe':'traddt'})
    print("ceDf shape")
    print(ceDf.shape)
    print("peDf shape")
    print(peDf.shape)
    optChainDf=pd.merge(ceDf,peDf,left_index=True, right_index=True, how='inner')
    # optChainDf=pd.concat([ceDf,peDf])
    print("optChainDf shape")
    print(optChainDf.shape)
    optChainDf[:5]
    temp=optChainDf.rename(columns={'traddt_x':'traddt','strkpric_x':'strkpric'})
    optChainDf=temp
    return optChainDf


# Load the data from the CSV file into a DataFrame
print("log: Start of process")
print("log: Start time %s" %(dt.datetime.now()))
folderPath='/home/etherealmech/eclipse-workspace/project_deamon/data/extracts/'
fileName='findata_20250701_20250731_draft.csv'
fullFilePath=folderPath+fileName
print(fullFilePath)
df = pd.read_csv(filepath_or_buffer=fullFilePath,delimiter='|',header=0)

# Filter the data to only include rows where the strike price is not NaN
#removes futures
df = df[~df['strkpric'].isna()]
print(df[:5])


# Process the data
df.info()
results_df = process_options_data(df)

results_df.to_csv(folderPath+'options_analysis_results_subset.csv', index=False)
print("\nResults exported to 'options_analysis_results.csv'")

tempDf=createOptionCh(results_df)

results_df=tempDf
# Display results
print("Sample results:")
print(results_df.head(10))

# Show max pain pointsQQ
# max_pain_summary = results_df.groupby('traddt')['max_pain_ce'].first().reset_index()
# print("\nMax Pain by Date:")
# print(max_pain_summary)

# Show options at max pain
# max_pain_options_ce = results_df[results_df['is_max_pain_ce'] == True]
# max_pain_options_pe = results_df[results_df['is_max_pain_ce'] == True]
# print("\nOptions at Max Pain:")
# print(max_pain_options_ce[['traddt_ce', 'strkpric', 'optntp_ce', 'max_pain_ce', 'implied_volatility_ce', 'delta_ce', 'gamma_ce', 'theta_ce']])
# print(max_pain_options_pe[['traddt_pe', 'strkpric', 'optntp_pe', 'max_pain_pe', 'implied_volatility_pe', 'delta_pe', 'gamma_pe', 'theta_pe']])
#
# # Summary statistics
# print("\nSummary Statistics:")
#
# print(f"Median of OI (Calls): {results_df[results_df['optntp_ce']=='CE']['opnintrst_ce'].median():.4f}")
# print(f"Average Delta (Calls): {results_df[results_df['optntp_ce']=='CE']['delta_ce'].mean():.4f}")
# print(f"Median IV (Calls): {results_df[results_df['optntp_ce']=='CE']['implied_volatility_ce'].median():.4f}")
#
# print(f"Median of OI (Puts): {results_df[results_df['optntp_pe']=='PE']['opnintrst_pe'].median():.4f}")
# print(f"Average Delta (Puts): {results_df[results_df['optntp_pe']=='PE']['delta_pe'].mean():.4f}")
# print(f"Median IV (Puts): {results_df[results_df['optntp_pe']=='PE']['implied_volatility_pe'].median():.4f}")



# Export results
results_df.to_csv(folderPath+'options_analysis_results.csv', index=False)
print("\nResults exported to 'options_analysis_results.csv'")

print("log: End of process")
print("log: End time %s" %(dt.datetime.now()))
      
      