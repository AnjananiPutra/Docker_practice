from dockers import TimescaleDBManager
import pandas as pd
import Project_Files.Support_Libraries.glob_var as var

# Initialize manager (starts DB + creates tables + indexes)
db_manager = TimescaleDBManager(var.tables, reset_table=True)

# Step 1: Generate sample ticks
start = pd.Timestamp.utcnow().floor("s") - pd.Timedelta(days=365)
duration = 1000

resp = db_manager.create_sample_ticks(stocks=var.stock_list,
                                      duration=duration
                                     )

# Step 2: Check response and extract DataFrame
if resp["status"] == "success":
    df = resp["data"]  # <-- this is the DataFrame
    print(resp["message"])
else:
    raise RuntimeError(f"Error generating ticks: {resp['message']}")


resp  = db_manager.store_ticks(df,table_name="market_data")

end   = pd.Timestamp.utcnow().floor("s")+ pd.Timedelta(seconds=duration)

if resp["status"] == "success":
    print('Success:',resp["message"])
'''
resp = db_manager.erase_market_data(table_name  =   "market_data",
                                    stocks      =   var.stock_list,
                                    start_time  =   start,
                                    end_time    =   end,
                                    batch_size  =   5000
)
'''
resp =db_manager.archive_market_ticks(table_name="market_data",
                                      time_column="datetime",
                                      start_time=start,
                                      end_time=end,
                                      file_path="E:/",
                                      file_name="alpha.csv",
                                      )

print(resp["message"])
print(resp["data"])

# Stop TimescaleDB and clear multiple tables
resp = db_manager.exit_timescaledb(container_name="timescaledb",
                                   tables_to_clear=["market_data", "order_book", "logs"]
)

print(resp["message"])
print(resp["data"])
