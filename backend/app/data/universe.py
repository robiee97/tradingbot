"""NSE stock universe — F&O stocks, major ETFs, and indices."""

# NSE F&O stocks (most liquid, regularly updated list)
# These are the stocks available for Futures & Options trading on NSE
NSE_FNO_STOCKS = [
    # NIFTY 50 heavyweights
    "RELIANCE", "TCS", "HDFCBANK", "INFY", "ICICIBANK",
    "HINDUNILVR", "ITC", "SBIN", "BHARTIARTL", "KOTAKBANK",
    "LT", "AXISBANK", "ASIANPAINT", "MARUTI", "TITAN",
    "SUNPHARMA", "BAJFINANCE", "BAJAJFINSV", "WIPRO", "HCLTECH",
    "NTPC", "POWERGRID", "ONGC", "TATAMOTORS", "M&M",
    "ULTRACEMCO", "NESTLEIND", "JSWSTEEL", "TATASTEEL", "ADANIENT",
    "ADANIPORTS", "COALINDIA", "GRASIM", "DIVISLAB", "BPCL",
    "CIPLA", "DRREDDY", "EICHERMOT", "HEROMOTOCO", "INDUSINDBK",
    "BRITANNIA", "TECHM", "APOLLOHOSP", "LTIM", "TATACONSUM",
    "HINDALCO", "SBILIFE", "BAJAJ-AUTO", "HDFCLIFE", "SHRIRAMFIN",

    # NIFTY Next 50 / F&O popular
    "BANKBARODA", "PNB", "CANBK", "IDFCFIRSTB", "FEDERALBNK",
    "BANDHANBNK", "INDHOTEL", "TRENT", "ZOMATO", "PAYTM",
    "DMART", "NAUKRI", "PIDILITIND", "HAVELLS", "VOLTAS",
    "GODREJCP", "DABUR", "MARICO", "COLPAL", "BERGEPAINT",
    "AMBUJACEM", "ACC", "SHREECEM", "RAMCOCEM", "DALBHARAT",
    "AUROPHARMA", "LUPIN", "TORNTPHARM", "BIOCON", "ALKEM",
    "TATAPOWER", "ADANIGREEN", "NHPC", "IREDA", "PFC",
    "RECLTD", "SAIL", "VEDL", "NMDC", "NATIONALUM",
    "JINDALSTEL", "TVSMOTOR", "ASHOKLEY", "MRF", "BALKRISIND",
    "DEEPAKNTR", "ATUL", "PIIND", "SRF", "UPL",
    "HAL", "BEL", "BHEL", "IRCTC", "INDIANHOTEL",
    "LICI", "SBICARD", "MUTHOOTFIN", "MANAPPURAM", "CHOLAFIN",
    "MOTHERSON", "BOSCHLTD", "SIEMENS", "ABB", "CUMMINSIND",
    "DLF", "GODREJPROP", "OBEROIRLTY", "PRESTIGE", "PHOENIXLTD",
    "PERSISTENT", "COFORGE", "MPHASIS", "LTTS", "HAPPSTMNDS",
    "ZYDUSLIFE", "IPCALAB", "LAURUSLABS", "GRANULES", "NATCOPHARM",
    "POLYCAB", "KEI", "DIXON", "KAYNES", "CLEAN",
    "MAXHEALTH", "FORTIS", "MEDANTA", "RAINBOW", "METROPOLIS",
    "PAGEIND", "ABFRL", "RAYMOND", "ARVIND", "RELAXO",
]

# Major NSE ETFs
NSE_ETFS = [
    "NIFTYBEES",   # Nippon NIFTY 50 ETF
    "BANKBEES",    # Nippon Bank NIFTY ETF
    "ITBEES",      # Nippon IT ETF
    "GOLDBEES",    # Nippon Gold ETF
    "JUNIORBEES",  # Nippon NIFTY Next 50 ETF
    "SILVERBEES",  # Nippon Silver ETF
    "CPSEETF",     # CPSE ETF
    "LIQUIDBEES",  # Nippon Liquid ETF
    "PHARMABEES",  # Nippon Pharma ETF
    "SETFNIF50",   # SBI NIFTY 50 ETF
    "SETFNIFBK",   # SBI Bank NIFTY ETF
    "MAFANG",      # Mirae Asset FANG+ ETF
    "MON100",      # Motilal NASDAQ 100 ETF
    "MOM50",       # Motilal Momentum 50 ETF
    "MOM30",       # Motilal Momentum 30 ETF
]

# Benchmark indices (yfinance symbols)
INDICES = {
    "NIFTY50": "^NSEI",
    "BANKNIFTY": "^NSEBANK",
    "NIFTYIT": "^CNXIT",
    "NIFTYPHARMA": "^CNXPHARMA",
    "NIFTYMETAL": "^CNXMETAL",
    "NIFTYAUTO": "^CNXAUTO",
    "NIFTYFMCG": "^CNXFMCG",
    "NIFTYREALTY": "^CNXREALTY",
    "NIFTYPSE": "^CNXPSE",
    "INDIAVIX": "^INDIAVIX",
}

# Sector mapping for F&O stocks
SECTOR_MAP = {
    # Banking & Finance
    "HDFCBANK": "Banking", "ICICIBANK": "Banking", "SBIN": "Banking",
    "KOTAKBANK": "Banking", "AXISBANK": "Banking", "INDUSINDBK": "Banking",
    "BANKBARODA": "Banking", "PNB": "Banking", "CANBK": "Banking",
    "IDFCFIRSTB": "Banking", "FEDERALBNK": "Banking", "BANDHANBNK": "Banking",
    "BAJFINANCE": "NBFC", "BAJAJFINSV": "NBFC", "CHOLAFIN": "NBFC",
    "MUTHOOTFIN": "NBFC", "MANAPPURAM": "NBFC", "SHRIRAMFIN": "NBFC",
    "SBILIFE": "Insurance", "HDFCLIFE": "Insurance", "LICI": "Insurance",
    "SBICARD": "Finance",

    # IT & Technology
    "TCS": "IT", "INFY": "IT", "WIPRO": "IT", "HCLTECH": "IT",
    "TECHM": "IT", "LTIM": "IT", "PERSISTENT": "IT", "COFORGE": "IT",
    "MPHASIS": "IT", "LTTS": "IT", "HAPPSTMNDS": "IT",

    # Pharma & Healthcare
    "SUNPHARMA": "Pharma", "DIVISLAB": "Pharma", "CIPLA": "Pharma",
    "DRREDDY": "Pharma", "AUROPHARMA": "Pharma", "LUPIN": "Pharma",
    "TORNTPHARM": "Pharma", "BIOCON": "Pharma", "ALKEM": "Pharma",
    "ZYDUSLIFE": "Pharma", "IPCALAB": "Pharma", "LAURUSLABS": "Pharma",
    "GRANULES": "Pharma", "NATCOPHARM": "Pharma",
    "APOLLOHOSP": "Healthcare", "MAXHEALTH": "Healthcare",
    "FORTIS": "Healthcare", "MEDANTA": "Healthcare", "METROPOLIS": "Healthcare",

    # Auto
    "TATAMOTORS": "Auto", "M&M": "Auto", "MARUTI": "Auto",
    "BAJAJ-AUTO": "Auto", "EICHERMOT": "Auto", "HEROMOTOCO": "Auto",
    "TVSMOTOR": "Auto", "ASHOKLEY": "Auto", "MRF": "Auto",
    "BALKRISIND": "Auto", "MOTHERSON": "Auto",

    # FMCG
    "HINDUNILVR": "FMCG", "ITC": "FMCG", "NESTLEIND": "FMCG",
    "BRITANNIA": "FMCG", "TATACONSUM": "FMCG", "GODREJCP": "FMCG",
    "DABUR": "FMCG", "MARICO": "FMCG", "COLPAL": "FMCG",

    # Metals & Mining
    "TATASTEEL": "Metals", "JSWSTEEL": "Metals", "HINDALCO": "Metals",
    "VEDL": "Metals", "NMDC": "Metals", "NATIONALUM": "Metals",
    "SAIL": "Metals", "JINDALSTEL": "Metals", "COALINDIA": "Metals",

    # Energy & Power
    "RELIANCE": "Energy", "ONGC": "Energy", "BPCL": "Energy",
    "NTPC": "Power", "POWERGRID": "Power", "TATAPOWER": "Power",
    "ADANIGREEN": "Power", "NHPC": "Power", "IREDA": "Power",
    "PFC": "Power", "RECLTD": "Power",

    # Infrastructure & Capital Goods
    "LT": "Infrastructure", "ADANIENT": "Infrastructure",
    "ADANIPORTS": "Infrastructure", "SIEMENS": "Capital Goods",
    "ABB": "Capital Goods", "CUMMINSIND": "Capital Goods",
    "BOSCHLTD": "Capital Goods", "HAL": "Defence", "BEL": "Defence",
    "BHEL": "Capital Goods",

    # Cement & Construction
    "ULTRACEMCO": "Cement", "GRASIM": "Cement",
    "AMBUJACEM": "Cement", "ACC": "Cement", "SHREECEM": "Cement",
    "RAMCOCEM": "Cement", "DALBHARAT": "Cement",
    "DLF": "Realty", "GODREJPROP": "Realty", "OBEROIRLTY": "Realty",
    "PRESTIGE": "Realty", "PHOENIXLTD": "Realty",

    # Chemicals
    "DEEPAKNTR": "Chemicals", "ATUL": "Chemicals", "PIIND": "Chemicals",
    "SRF": "Chemicals", "UPL": "Chemicals",

    # Consumer & Retail
    "TITAN": "Consumer", "ASIANPAINT": "Consumer", "BERGEPAINT": "Consumer",
    "PIDILITIND": "Consumer", "HAVELLS": "Consumer", "VOLTAS": "Consumer",
    "PAGEIND": "Consumer", "ABFRL": "Consumer", "DMART": "Retail",
    "TRENT": "Retail", "ZOMATO": "Consumer Tech", "PAYTM": "Consumer Tech",

    # Others
    "BHARTIARTL": "Telecom", "IRCTC": "Travel",
    "INDHOTEL": "Hospitality", "INDIANHOTEL": "Hospitality",
    "NAUKRI": "Consumer Tech",
    "POLYCAB": "Electricals", "KEI": "Electricals",
    "DIXON": "Electronics", "KAYNES": "Electronics",
    "CLEAN": "Chemicals", "RAINBOW": "Healthcare",
    "RAYMOND": "Textiles", "ARVIND": "Textiles", "RELAXO": "Consumer",
}

# All tradeable symbols (for scanning)
ALL_SYMBOLS = NSE_FNO_STOCKS + NSE_ETFS


def get_yfinance_symbol(nse_symbol: str) -> str:
    """Convert NSE symbol to yfinance format."""
    if nse_symbol in INDICES:
        return INDICES[nse_symbol]
    return f"{nse_symbol}.NS"


def get_sector(symbol: str) -> str:
    """Get sector for a given symbol."""
    return SECTOR_MAP.get(symbol, "Other")


def get_fno_stocks() -> list[str]:
    """Get list of F&O eligible stocks."""
    return NSE_FNO_STOCKS.copy()


def get_etfs() -> list[str]:
    """Get list of tradeable ETFs."""
    return NSE_ETFS.copy()
