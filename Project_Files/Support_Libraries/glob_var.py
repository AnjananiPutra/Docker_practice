import threading
import multiprocessing
from datetime import datetime, date, time, timezone,timedelta

code_start_time     = time(9, 1)
mkt_start_time      = time(9, 10)
code_end_time       = time(15, 30)
lock                = threading.Lock()
breeze              = 0
exp_date_iso        = 0
exp_date            = 0
process_names       = ['consumer','lala']
thread_names        = ['ticks_manager', 'entry_scanner', 'entry_flag', 'square_off_flag', 'data_archiever',
                       'program_parameters', 'dashboard','oc_df_queue','oc_row_queue','watchlist_t1','watchlist_t2','order_mgmt','graceful_exit']
start_events        = {name: multiprocessing.Event() for name in thread_names + process_names}
pause_events        = {name: multiprocessing.Event() for name in thread_names + process_names}

'''
================================================================================
         storage location of important folders
================================================================================
'''
mkt_folder          = "E:/code_ninja/Program_Data/Market Data/"
instrument_folder   = "E:/code_ninja/Program_Data/Input Files/Instruments/"
KPI_folder          = "E:/code_ninja/Program_Data/Input Files/KPI/"
lg_folder           = "E:/code_ninja/Program_Data/Log File/"
NIFTY_hourly_folder = mkt_folder + "NIFTY_Historic_Data/Hourly_data/"
NIFTY_daily_folder  = mkt_folder + "NIFTY_Historic_Data/Daily_data/"
market_folder       = 0
log_folder          = 0
stk_data_folder     = 0
opt_data_folder     = 0
summary_folder      = 0
summary_opt_folder  = 0
summary_stk_folder  = 0
summary_log_folder  = 0
'''
---------------------------------------------------------------------------------
                Docker Table Names
---------------------------------------------------------------------------------
'''
tables = [
            {
                "name": "market_data",
                "columns": [
                            "stock TEXT NOT NULL",
                            "price DOUBLE PRECISION",
                            "volume DOUBLE PRECISION",
                            "PRIMARY KEY (datetime, stock)"
                ]
            },
            {
                "name": "order_book",
                "columns": [
                            "order_id BIGSERIAL",
                            "stock TEXT NOT NULL",
                            "side TEXT CHECK (side IN ('buy','sell'))",
                            "price DOUBLE PRECISION",
                            "quantity DOUBLE PRECISION",
                            "PRIMARY KEY (datetime, order_id)"
                ]
            },
            {
                "name": "logs",
                "columns": [
                            "level TEXT",
                            "message TEXT",
                            "context JSONB",
                            "PRIMARY KEY (datetime)"
                ]
            }
]

stock_list =    ["HDFCBANK", "RELIANCE", "ICICIBANK", "BHARTIARTL", "INFY", "LT", "SBIN", "ITC", "AXISBANK", "M&M", "TCS",
            "KOTAKBANK", "BAJFINANCE", "HINDUNILVR", "MARUTI", "ETERNAL", "SUNPHARMA", "HCLTECH", "TITAN", "NTPC", "BEL",
            "SBILIFE", "COALINDIA", "CIPLA", "MAXHEALTH", "HDFCLIFE", "TMPV", "DRREDDY", "TATACONSUM", "APOLLOHOSP",
            "WIPRO", "ADANIENT"]