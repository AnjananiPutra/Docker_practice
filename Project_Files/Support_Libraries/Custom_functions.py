import multiprocessing
# ================================================================================
#      Importing libraries for the code
# ================================================================================
import os
import sys
import glob
import json
import traceback
import threading
import numpy as np
import pandas as pd
import pyarrow as pa
import matplotlib.pyplot as plt
from datetime import datetime, date, time, timedelta
import pandas as pd
import time
import re
import numpy as np
from typing import Union, List
from Project_Files.Helper_Func.Logging import Log
import time
from py_vollib.black_scholes.greeks.numerical import delta, gamma, theta
import Project_Files.Support_Libraries.glob_var as Global
from time import sleep
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from io import StringIO
from py_vollib.black_scholes.greeks.numerical import delta, gamma, theta, vega, rho
from py_vollib.black_scholes_merton.implied_volatility import implied_volatility

import multiprocessing
import random
import threading
from datetime import datetime

# ================================================================================
#         storage location of important folders
# ================================================================================

KPI_folder = "E:/Algo_Trading_V3/Input Files/KPI/"
existing_pre_market_data = "E:/Algo_Trading_V3/Input Files/Instruments/pre_open_market_data.csv"
NSE_Stock_script = "E:/Algo_Trading_V3/Input Files/Instruments/NSEScripMaster.txt"
NIF_50_Stock_list = "E:/Algo_Trading_V3/Input Files/Instruments/NIFTY50_Stock_List.csv"


class Global_function():
    # used for data conversation
    MARKET_OPEN = 9  # 9:00 AM
    MARKET_CLOSE = 16  # 4:00 PM

    def __init__(self, stock_name1):

        return

    @staticmethod
    def read_csv(location, file_name):
        data = 0

        print(f"{file_name}")

        return data

    @staticmethod
    def read_txt(location, file_name):
        data = 0

        return data

    @staticmethod
    def update_SP_flags(SP_obj, call_buy_flag, call_sell_flag, put_buy_flag, put_sell_flag):

        call_buy_flag = call_buy_flag[0] if call_buy_flag else False
        call_sell_flag = call_sell_flag[0] if call_sell_flag else False
        put_buy_flag = put_buy_flag[0] if put_buy_flag else False
        put_sell_flag = put_sell_flag[0] if put_sell_flag else False

        SP_obj.call_buy_flag = call_buy_flag
        SP_obj.call_sell_flag = call_sell_flag
        SP_obj.put_buy_flag = put_buy_flag
        SP_obj.put_sell_flag = put_sell_flag

        txt = f"Updated Status {SP_obj.strike_price} call_buy_flag {SP_obj.call_buy_flag} || call_sell_flag {SP_obj.call_sell_flag} || put_buy_flag {SP_obj.put_buy_flag} || put_sell_flag {SP_obj.put_sell_flag}"
        # print(txt)

        return txt

    @staticmethod
    def convert_to_datetime(variable):
        """
        Converts a string to a datetime object if it's a string,
        otherwise returns the variable as is.

        Args:
          variable: The variable to convert.

        Returns:
          A datetime object if the input was a string, otherwise the original variable.
        """
        if isinstance(variable, str):
            # Assuming the string is in a common format like 'YYYY-MM-DD HH:MM:SS'
            # You might need to adjust the format string based on your actual data
            try:
                return datetime.strptime(variable, '%Y-%m-%d %H:%M:%S')
            except ValueError:
                # Handle cases where the string format is different
                print(f"Warning: Could not parse string '{variable}' into datetime. Returning original variable.")
                return variable
        elif isinstance(variable, datetime):
            return variable
        else:
            print(f"Warning: Variable is not a string or datetime object. Returning original variable.")
            return variable

    @staticmethod
    def read_excel(location, file_name, sheet_name, col_range, header_offset, skip_rows):
        '''
        header      = 1   : This tells read_excel to use the second row (index 1) as the header row for your DataFrame.
        skiprows    = 1   : This tells read_excel to skip the first row (index 0) entirely when reading the data.
        usecols     ='A:D': This argument specifies that you only want to read columns from A to D (inclusive).
                        You can use this range notation for consecutive columns.
        '''
        data = pd.read_excel(location + file_name + ".xlsx", sheet_name=sheet_name, usecols=col_range,
                             header=header_offset, skiprows=skip_rows)

        return data

    @staticmethod
    def update_dataframe(df1, df2):

        if len(df1) > 0:

            if not df1.iloc[-1, 1:].equals(df2.iloc[-1, 1:]):
                df1 = pd.concat([df1, df2], ignore_index=True)

        else:
            df1 = pd.concat([df1, df2], ignore_index=True)

        return df1

    @staticmethod
    def load_ticks_with_calc_in_df(df, tick_df, MVA_period, EMV_period, VWAP, index_weight):

        data_df = pd.concat([df, tick_df], ignore_index=True, sort=False)
        # tick['Avg_vol'].iloc[-1]           =   data_df['volume'].rolling(MVA_period, min_periods=1).mean().iloc[-1]
        # tick['volume_factor'].iloc[-1]     =   df['volume'].iloc[-1]  /   df['Avg_vol'].iloc[-1]
        # tick['MVA_n'].iloc[-1]             =   df['close'].rolling(window= MVA_period, min_periods=1).mean().iloc[-1]
        # tick['EMV_n'].iloc[-1]             =   df['close'].ewm(span= EMV_period, adjust=False).mean().iloc[-1]
        # tick['VWAP'].iloc[-1]              =   VWAP
        # tick['VWAP_height'].iloc[-1]       =   tick['close'].iloc[-1] - tick['VWAP'].iloc[-1]
        # tick['Adj_VWAP_H'].iloc[-1]        =   tick['VWAP_height'].iloc[-1] * index_weight

        df_len = len(data_df)

        if df_len > 0:

            # Calculate rolling and EWM values on the combined DataFrame
            tick_df.loc[:, 'Avg_vol'] = data_df['volume'].rolling(MVA_period, min_periods=1).mean().iloc[-1]
            tick_df.loc[:, 'MVA_n'] = data_df['close'].rolling(window=MVA_period, min_periods=1).mean().iloc[-1]
            tick_df.loc[:, 'EMV_n'] = data_df['close'].ewm(span=EMV_period, adjust=False).mean().iloc[-1]

        else:

            # Handle the case when data_df is empty
            tick_df.loc[:, 'Avg_vol'] = tick_df['volume']
            tick_df.loc[:, 'MVA_n'] = tick_df['close']
            tick_df.loc[:, 'EMV_n'] = tick_df['close']

        # Calculate dependent values
        tick_df.loc[:, 'volume_factor'] = tick_df['volume'].iloc[-1] / tick_df['Avg_vol'].iloc[-1] if \
        tick_df['Avg_vol'].iloc[-1] != 0 else np.nan
        tick_df.loc[:, 'VWAP'] = VWAP
        tick_df.loc[:, 'VWAP_height'] = tick_df['close'].iloc[-1] - tick_df['VWAP'].iloc[-1]
        tick_df.loc[:, 'Adj_VWAP_H'] = tick_df['VWAP_height'].iloc[-1] * index_weight

        return tick_df

    @staticmethod
    def find_band_levels(ohlc, band_type):

        try:
            '''
                Nomenclature
                S = Support level getting evaluated
                S_n = list of support levels identified by above code
                L = Candle Low
                O = Candle Open
                C = Candle Close
                H = Candle High
                Points which validate an strength of the support level getting evaluated:
                1) O is higher than S and C within the tolerance level of S(example +-5 points) and L below S
                2) O is Lower than S and H is Higher than S and C is within tolerance level
                of S
                3) O and C both are within the tolerance range of S(example +- 5 points)
                Steps to go ahead
                Support band
                Assign the strength to band based on above algo
                Prepare a rating matrix for the support levels/Bands
            '''

            ohlc['day_swing'] = ohlc['high'] - ohlc['low']
            max_day_delta = ohlc['day_swing'].max()

            section = '03.06.04'
            period = 7
            dt_offset = 0
            start_date = ohlc['datetime'].iloc[0]
            end_date = ohlc['datetime'].iloc[-1]
            data_days = (end_date - start_date).days
            band_level_list = []

            section = '03.06.02'
            current_market_level = ohlc['close'].iloc[-1]

            filter_market_level = (current_market_level + max_day_delta) if band_type == 'support' else (
                        current_market_level - max_day_delta)
            df_filtered = ohlc[ohlc['close'] < filter_market_level] if band_type == 'support' else ohlc[
                ohlc['close'] > filter_market_level]

            section = '03.06.05'
            for date1 in pd.date_range(start_date, end_date, freq='7D'):
                str_dt = date1
                end_dt = date1 + timedelta(days=7)

                section = '03.06.06'
                temp = df_filtered[(df_filtered['datetime'] > str_dt) & (df_filtered['datetime'] <= end_dt)]
                band_level_list.append(temp['close'].min()) if band_type == 'support' else band_level_list.append(
                    temp['close'].max())

            section = '03.06.07'
            # removes any Nan values in the list and keeps only valid entry
            band_level_list = np.array(band_level_list)[~np.isnan(band_level_list)].tolist()

            section = '03.06.08'
            # filtering values which are not in the desired range
            band_level_list = [x for x in band_level_list if
                               (current_market_level - max_day_delta) < x < (current_market_level + max_day_delta)]

            return band_level_list

        except Exception as e:

            return []

    @staticmethod
    def datetime_iso8601(dt: datetime) -> str:

        """Return dt in Breeze’s ‘YYYY‑MM‑DDTHH:MM:SS.000Z’ format."""
        fmt = "%Y-%m-%dT%H:%M:%S.000Z"
        return dt.strftime(fmt)

    @staticmethod
    def create_bands(band_level_list, period_market_ohlc, band_delta):

        df = pd.DataFrame(columns=['datetime', 'price', 'high', 'low', 'strength', 'relevance'])
        delta = 5  # as per band_delta input

        for each_price in band_level_list:
            row = len(df)
            df.loc[row, 'datetime'] = datetime.now().replace(microsecond=0)
            df.loc[row, 'price'] = each_price
            df.loc[row, 'band'] = f'{each_price - delta} - {each_price + delta}'
            df.loc[row, "high"] = each_price + delta
            df.loc[row, 'low'] = each_price - delta
            df.loc[row, 'relevance'] = 0

        return df

    @staticmethod
    def evaluate_band_relevance(market_ohlc, bands_df, band_type):

        print(f"Evaluating band relevance for {band_type} bands")

        count_of_bands = len(bands_df)

        if band_type == 'resistance':

            for each_band_index in range(0, count_of_bands, 1):

                for each_ohlc_index in range(0, len(market_ohlc), 1):
                    bands_df.loc[each_band_index, 'relevance'] += Global_function.calculate_resistance_band_relevance(
                        market_ohlc.iloc[each_ohlc_index], bands_df.iloc[each_band_index])


        elif band_type == 'support':

            for each_band_index in range(0, count_of_bands, 1):

                for each_ohlc_index in range(0, len(market_ohlc), 1):
                    bands_df.loc[each_band_index, 'relevance'] += Global_function.calculate_support_band_relevance(
                        market_ohlc.iloc[each_ohlc_index], bands_df.iloc[each_band_index])

        return bands_df

    @staticmethod
    def evaluate_band_strength(market_ohlc, bands_df, band_type):

        print(f"Evaluating band strength for {band_type} bands")

        count_of_bands = len(bands_df)
        new_strengths = [0] * count_of_bands  # Initialize a list to store new strength values

        if band_type == 'resistance':
            for each_band_index in range(0, count_of_bands, 1):
                for each_ohlc_index in range(0, len(market_ohlc), 1):
                    temp = Global_function.calculate_resistance_band_relevance(market_ohlc.iloc[each_ohlc_index],
                                                                               bands_df.iloc[each_band_index])
                    new_strengths[each_band_index] += temp

        elif band_type == 'support':
            for each_band_index in range(0, count_of_bands, 1):
                for each_ohlc_index in range(0, len(market_ohlc), 1):
                    temp = Global_function.calculate_support_band_relevance(market_ohlc.iloc[each_ohlc_index],
                                                                            bands_df.iloc[each_band_index])
                    new_strengths[each_band_index] += temp

        bands_df['strength'] = new_strengths  # Update the 'strength' column after the loops

        return bands_df

    @staticmethod
    def calculate_resistance_band_relevance(ohlc, band):

        condition_1 = ohlc["open"] < band["high"]  # ohlc candle opens anywhere below the band upper cutoff price
        condition_2 = ohlc["high"] > band["low"] or ohlc["high"] > band[
            "high"]  # ohlc candle high either cross band high or atleast cross band low
        condition_3 = ohlc["close"] < band["high"]  # ohlc candle closes below band_high

        if condition_1 == True and condition_2 == True and condition_3 == True:
            return 1
        else:
            return 0

    @staticmethod
    def calculate_support_band_relevance(ohlc, band):

        condition_1 = ohlc["high"] > band[
            "high"]  # ohlc candle high crosses above  band upper cutoff price atleast once
        condition_2 = ohlc["low"] < band["low"]  # ohlc candle low  crosses below  band low   cutoff price atleast once
        condition_3 = ohlc["close"] > band["low"]  # ohlc candle close        above  band high

        if condition_1 == True and condition_2 == True and condition_3 == True:
            return 1
        else:
            return 0

    @staticmethod
    def combine_close_bands(df, column_name, tolerance=25):
        """Combines price bands within a specified tolerance.

        Args:
            df: DataFrame containing the price bands.
            column_name: Name of the column containing the price band center.
            tolerance: The maximum difference between band centers to be considered close.

        Returns:
            DataFrame with combined price bands.
        """

        combined_bands = []
        i = 0
        while i < len(df):

            current_band = df.iloc[i].copy()  # Create a copy to avoid SettingWithCopyWarning

            j = i + 1
            while j < len(df):

                next_band = df.iloc[j].copy()  # Create a copy to avoid SettingWithCopyWarning

                if abs(current_band[column_name] - next_band[column_name]) <= tolerance:

                    # Combine bands
                    current_band[
                        'band'] = f"{min(current_band['low'], next_band['low'])}-{max(current_band['high'], next_band['high'])}"
                    current_band[column_name] = (current_band[column_name] + next_band[column_name]) / 2
                    current_band['strength'] += next_band['strength']
                    current_band['relevance'] += next_band['relevance']

                    # Update Support_low and Support_high
                    current_band['low'] = min(current_band['low'], next_band['low'])
                    current_band['high'] = max(current_band['high'], next_band['high'])

                    df.drop(index=df.index[j], inplace=True)  # Remove the merged row from df
                    df.reset_index(drop=True, inplace=True)  # Reset index after dropping

                else:

                    j += 1

            combined_bands.append(current_band)
            i += 1

        combined_df = pd.DataFrame(combined_bands)

        # Select desired columns for the final output
        combined_df = combined_df[['price', 'band', 'low', 'high', 'strength', 'relevance']]

        return combined_df

    @staticmethod
    def delete_files(folder_path, keywords):
        """
        Deletes CSV/XLSX files in a folder that strictly contain all provided keywords in their filenames.

        Args:
            folder_path (str): Path to the folder containing files.
            keywords (list | dict | list[dict]): Keywords or key-value filters for matching.
        """
        try:
            if isinstance(keywords, dict):
                keywords = [keywords]
            elif isinstance(keywords, list) and all(isinstance(k, str) for k in keywords):
                keywords = [{"_group": keywords}]
            elif not isinstance(keywords, list):
                raise ValueError("`keywords` must be a list or dictionary.")

            def matches_all_keywords(filename, keyword_group):
                filename_lower = filename.lower()
                for key, value in keyword_group.items():
                    sub_keywords = value if key == "_group" else [f"{key}", str(value)]
                    for kw in sub_keywords:
                        kw = str(kw).lower().strip()
                        pattern = rf"(?<![a-zA-Z0-9]){re.escape(kw)}(?![a-zA-Z0-9])"
                        if not re.search(pattern, filename_lower):
                            return False
                return True

            filepaths = []
            for ext in ['*.csv', '*.xlsx']:
                filepaths.extend(glob.glob(os.path.join(folder_path, ext)))

            deleted_files = []
            for filepath in filepaths:
                filename = os.path.basename(filepath)
                for keyword_group in keywords:
                    if matches_all_keywords(filename, keyword_group):
                        os.remove(filepath)
                        deleted_files.append(filename)
                        print(f"🗑️ Deleted: {filename}")
                        break

            if not deleted_files:
                print("⚠️ No matching files found to delete.")

        except Exception:
            print("❌ Error while executing delete_files")
            print(traceback.format_exc())

    @staticmethod
    def optimise_df_data_format(df: pd.DataFrame, col_type_map: dict):
        """
        Converts specified columns of a DataFrame to the given datatypes.

        Parameters:
        - df: DataFrame containing the data
        - col_type_map: Dictionary {column_name: target_dtype}
          Supported types: 'numeric', 'datetime', 'timedelta', 'bool', 'string', 'category'

        Returns:
        - A new DataFrame with converted dtypes where possible.

        converted = convert_columns_dtype(df, {
            "qty":      "numeric",
            "flag":     "bool",
            "start":    "datetime",
            "duration": "timedelta",
            "code":     "category",
            "mixed":    "numeric",
        })
        """

        # Make a copy to avoid modifying original
        df = df.copy()

        for col, target_type in col_type_map.items():
            if col not in df.columns:
                print(f"⚠️  Column '{col}' not found in DataFrame. Skipping.")
                continue

            try:
                if target_type == "numeric":
                    df[col] = pd.to_numeric(df[col], errors="coerce")
                elif target_type == "datetime":
                    df[col] = pd.to_datetime(df[col], errors="coerce")
                elif target_type == "timedelta":
                    df[col] = pd.to_timedelta(df[col], errors="coerce")
                elif target_type == "bool":
                    df[col] = df[col].astype("boolean")
                elif target_type == "string":
                    df[col] = df[col].astype("string")
                elif target_type == "category":
                    df[col] = df[col].astype("category")
                else:
                    print(f"⚠️  Unsupported type '{target_type}' for column '{col}'. Skipping.")
            except Exception as e:
                print(f"❌  Failed to convert column '{col}' to '{target_type}': {e}")

        return df

    @staticmethod
    def generate_timestamps(start_time, end_time, interval_minutes):

        """Generates timestamps with a specified interval."""

        # Convert start and end times to datetime objects
        start_time = pd.to_datetime(start_time)
        end_time = pd.to_datetime(end_time)

        # Generate timestamps using pandas.date_range
        timestamps = pd.date_range(start=start_time, end=end_time, freq=f'{interval_minutes}min')

        timestamps = pd.DataFrame(timestamps, columns=['datetime'])

        return timestamps

    @staticmethod
    def identify_plot_band(support_df, resistance_df, nifty_df_sec=None, nifty_df_min=None, nifty_df_days=None):

        # empty list for return value
        data = []

        if nifty_df_sec is None or nifty_df_days is None or nifty_df_sec.empty or nifty_df_days.empty:

            print(f"nifty_df_sec and nifty_df_days does not have sufficient data")

            return data

        else:

            # if len(nifty_df_sec) > 0 and len(nifty_df_days) > 0:

            nifty_now = nifty_df_sec['close'].iloc[-1]  # nifty_price_right now
            nif_yest_high = nifty_df_days['high'].iloc[-1]  # yesterday high price
            nif_yest_low = nifty_df_days['low'].iloc[-1]  # yesterday low price

            nif_today_low = min(nifty_df_sec['low'].min(), nifty_df_min['low'].min()) - 1000
            nif_today_high = max(nifty_df_sec['high'].max(), nifty_df_min['high'].max()) + 1000

            upper_limit = max(nif_yest_high, nif_today_high)
            lower_limit = min(nif_yest_low, nif_today_low)

            s_df = support_df[(support_df['price'] < nifty_now + 10) & (support_df['price'] > lower_limit)]
            r_df = resistance_df[(resistance_df['price'] > nifty_now - 10) & (resistance_df['price'] < upper_limit)]

            s_df = s_df.sort_values(by='price', ascending=False)
            r_df = r_df.sort_values(by='price', ascending=True)

            s_df = s_df.head(5)
            r_df = r_df.head(5)

            support_mean = support_df['strength'].mean()
            resistance_mean = resistance_df['strength'].mean()

            s_df['color'] = s_df.apply(
                lambda row: 'rgba(20, 219, 80, 0.8)' if row['strength'] > support_mean else 'rgba(20, 219, 80, 0.4)',
                axis=1)
            r_df['color'] = r_df.apply(
                lambda row: 'rgba(204, 18, 55, 0.8)' if row['strength'] > resistance_mean else 'rgba(204, 18, 55, 0.4)',
                axis=1)

            s_df = s_df[['low', 'high', 'color']]
            r_df = r_df[['low', 'high', 'color']]

            s_df_list = s_df.to_dict('records')
            r_df_list = r_df.to_dict('records')

            # padding data with dummy record so we dont miss on necessary plot
            new_record = {'low': 15000, 'high': 15001, 'color': 'blue'}

            data = s_df_list + r_df_list

            # Add the new record to the data list
            data.append(new_record)

            # Sort the data list by the 'low' value
            data.sort(key=lambda x: x['low'])

        return data

    @staticmethod
    def band_plot_creator(support_df, resistance_df, current_NIFTY_price, plot_df):
        '''
        this is an outdated function now updated with identify_plot_band function
        1)filter first support above the NIFTY Index value
        2)filter first resistance below the NIFTY value
        3)filter 2 support below NIFTY value by strength remove very weak support
        4)filter 2 resistance bands above NIFTY value by strength remove very weak resistance
        5) Create a list of dictionaries for plotting areas with 'low', 'high', and 'color'
        '''

        try:
            r_df = resistance_df.copy()
            s_df = support_df.copy()

            plot_high = plot_df['high'].max() + 50
            plot_low = plot_df['low'].min() - 50
            plot_close = plot_df['close'].iloc[-1]

            # Filter resistance bands and create dictionaries
            resistance_below = r_df[r_df['high'] < plot_close].head(1)
            resistance_above = r_df[(r_df['low'] > plot_close) & (r_df['strength'] > r_df['strength'].mean())].head(2)

            resistance_areas = resistance_below.apply(
                lambda row: {'low': row['low'], 'high': row['high'], 'color': 'rgba(204, 18, 55, 0.4)'},
                axis=1).tolist()
            resistance_areas.extend(resistance_above.apply(
                lambda row: {'low': row['low'], 'high': row['high'], 'color': 'rgba(204, 18, 55, 0.8)'},
                axis=1).tolist())

            # Filter support bands and create dictionaries
            support_above = s_df[s_df['low'] > current_NIFTY_price].head(1)
            support_below = s_df[(s_df['high'] < current_NIFTY_price) & (s_df['strength'] < s_df['strength'].mean())]

            support_areas = support_above.apply(
                lambda row: {'low': row['low'], 'high': row['high'], 'color': 'rgba(20, 219, 80, 0.4)'},
                axis=1).tolist()
            support_areas.extend(support_below.apply(
                lambda row: {'low': row['low'], 'high': row['high'], 'color': 'rgba(20, 219, 80, 0.8)'},
                axis=1).tolist())

            # Combine all areas
            plot_areas = resistance_areas + support_areas

            return plot_areas

        except Exception as e:

            txt = f'{traceback.format_exc()}'
            print(txt)

            return

    @classmethod
    def calculate_time_delta(cls, interval, start_datetime, end_datetime):
        start_datetime = pd.to_datetime(start_datetime)
        end_datetime = pd.to_datetime(end_datetime)

        # Clip start and end within market hours
        if start_datetime.hour < cls.MARKET_OPEN:
            start_datetime = start_datetime.replace(hour=cls.MARKET_OPEN, minute=0, second=0)
        elif start_datetime.hour >= cls.MARKET_CLOSE:
            # Move to next day's 9 AM
            start_datetime = (start_datetime + timedelta(days=1)).replace(hour=cls.MARKET_OPEN, minute=0, second=0)

        if end_datetime.hour >= cls.MARKET_CLOSE:
            end_datetime = end_datetime.replace(hour=cls.MARKET_CLOSE, minute=0, second=0)
        elif end_datetime.hour < cls.MARKET_OPEN:
            # If before market open, move to previous day's close
            end_datetime = (end_datetime - timedelta(days=1)).replace(hour=cls.MARKET_CLOSE, minute=0, second=0)

        # Compute difference
        time_diff = 0
        if interval == '1day':
            time_diff = (end_datetime - start_datetime).days
        elif interval == '30minute':
            time_diff = (end_datetime - start_datetime).total_seconds() / 1800
        elif interval == '5minute':
            time_diff = (end_datetime - start_datetime).total_seconds() / 300
        elif interval == '1minute':
            time_diff = (end_datetime - start_datetime).total_seconds() / 60
        elif interval == '1second':
            time_diff = (end_datetime - start_datetime).total_seconds()

        return max(time_diff, 0)

    @classmethod
    def update_new_time(cls, interval, start_datetime, time_delta):
        start_datetime = pd.to_datetime(start_datetime)
        updated_time = start_datetime

        if interval == '1day':
            updated_time = start_datetime + timedelta(days=time_delta)
        elif interval == '30minute':
            updated_time = start_datetime + timedelta(minutes=time_delta * 30)
        elif interval == '5minute':
            updated_time = start_datetime + timedelta(minutes=time_delta * 5)
        elif interval == '1minute':
            updated_time = start_datetime + timedelta(minutes=time_delta)
        elif interval == '1second':
            updated_time = start_datetime + timedelta(seconds=time_delta)

        # Ensure updated time stays within market hours
        if updated_time.hour >= cls.MARKET_CLOSE:
            # Move to next day 9 AM
            updated_time = (updated_time + timedelta(days=1)).replace(hour=cls.MARKET_OPEN, minute=0, second=0)
        elif updated_time.hour < cls.MARKET_OPEN:
            # Move to 9 AM same day
            updated_time = updated_time.replace(hour=cls.MARKET_OPEN, minute=0, second=0)

        return updated_time

    @staticmethod
    def current_time_match(timestamps, n):
        """
        Checks every second if the current time matches the first entry in the timestamps list.
        """
        try:
            pointer = n
            current_time = datetime.now().replace(microsecond=0)
            # current_datetime = datetime.combine(datetime.date.today(), current_time)
            timestamp = timestamps['datetime'].iloc[pointer]

            if current_time.time() >= timestamp.time():

                return "Success"

            else:

                return "Wait"


        except Exception as e:

            return e

    @staticmethod
    def read_NIFTY_preopen():

        url = "https://www.nseindia.com/market-data/pre-open-market-cm-and-emerge-market"

        # Setup Chrome options
        options = Options()
        options.add_argument("--headless=new")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")

        driver = webdriver.Chrome(options=options)

        df = pd.DataFrame()
        try:
            driver.get(url)
            time.sleep(5)  # Let page load and JS execute
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")

            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//table[@id='livePreTable']"))
            )

            table = driver.find_element(By.XPATH, "//table[@id='livePreTable']")
            html = table.get_attribute("outerHTML")
            df = pd.read_html(StringIO(html))[0]
            print(f"✅ Fetched {df.shape[0]} rows.")

        except Exception as e:
            print(f"⚠️ Error fetching data: {e}")

        finally:
            driver.quit()

        return df

    @staticmethod
    def fetch_NIFTY_data():

        global existing_pre_market_data
        counter = 0
        df = pd.DataFrame()

        while len(df) < 50 and counter < 2:
            print(f"Attempt {counter}: Reading the Pre-open market data of NIFTY 50 ")
            df = Global_function.read_NIFTY_preopen()
            counter += 1

        if len(df) > 50:

            df = df.rename(columns={'FFM CAP(₹ Crores)': 'FFM CAP(in Crores)'})
            df.to_csv(existing_pre_market_data, index=False)


        else:

            # read old market data

            df = pd.read_csv(existing_pre_market_data)

        return df

    @staticmethod
    def Get_pre_open_stock_list_NIFTY50():

        global NSE_Stock_script, NIF_50_Stock_list

        # reading stored data
        ICICI_database = pd.read_csv(NSE_Stock_script)

        # Cleaning headers with unnecessary comma and spaces
        ICICI_database.columns = ICICI_database.columns.str.strip().str.replace('"', '').str.replace(' ', '')

        # Filtering required columns
        ICICI_database = ICICI_database[['ShortName', 'Series', 'CompanyName', 'Symbol', 'ExchangeCode']]

        # Filtering required rows
        ICICI_database = ICICI_database[ICICI_database['Series'] == 'EQ']

        # Reading pre-open market data from website
        df_NIFTY50 = Global_function.fetch_NIFTY_data()

        # filtering required columns for website
        df_NIFTY50 = df_NIFTY50[['Symbol', 'FFM CAP(in Crores)']]

        # doing v-lookup from the master data of ICICI direct and removing unnecessary rows
        merged_df = pd.merge(ICICI_database, df_NIFTY50, left_on='ExchangeCode', right_on='Symbol', how='right')
        merged_df = merged_df.dropna(subset=['ShortName'])

        # calculating index weight from free float market capital
        merged_df['FFM CAP(in Crores)'] = (merged_df['FFM CAP(in Crores)']
                                           .astype(str)  # convert to string (in case of mixed types)
                                           .str.replace(',', '', regex=True)  # remove commas
                                           .str.strip()  # remove spaces
                                           )
        merged_df['FFM CAP(in Crores)'] = pd.to_numeric(merged_df['FFM CAP(in Crores)'],
                                                        errors='coerce')  # convert to float; invalid entries become NaN

        merged_df.loc[:, 'index_weg'] = round((merged_df['FFM CAP(in Crores)'] /
                                               merged_df['FFM CAP(in Crores)'].sum()) * 100, 2)

        # filtering required columns from merged data
        merged_df = merged_df[['ExchangeCode', 'ShortName', 'CompanyName', 'index_weg', 'FFM CAP(in Crores)']]

        # Sorting data by index weight
        merged_df = merged_df.sort_values(by='index_weg', ascending=False)

        # rename colume names
        merged_df = merged_df.rename(columns={'ShortName': 'stock_name'})

        merged_df.to_csv(NIF_50_Stock_list, index=False)

        return merged_df

    @staticmethod
    def reset_flag_conditionally(df, flag_col, time_col, threshold=3, wait_sec=7, stale_sec=10, key_col='strike_price'):

        try:

            """
            Reset flags in a DataFrame based on count threshold and staleness.

            Parameters:
            - df         : pandas DataFrame containing the data
            - flag_col   : column name for the boolean flag (e.g. 'call_buy_flag')
            - time_col   : column name for the timestamp associated with the flag (e.g. 'call_buy_flag_time')
            - threshold  : max number of active flags before full reset
            - wait_sec   : time to wait before resetting if threshold exceeded
            - stale_sec  : max duration a flag can stay active before being cleared
            - key_col    : column to uniquely identify rows (e.g. 'strike_price')
            """

            if df[flag_col].sum() > threshold:
                sleep(wait_sec)
                df[flag_col] = False

            else:
                cutoff = datetime.now() - timedelta(seconds=stale_sec)
                stale_mask = (df[flag_col] == 1) & (df[time_col] > cutoff)
                stale_keys = df.loc[stale_mask, key_col].unique()
                df.loc[df[key_col].isin(stale_keys), flag_col] = False

            return "Success"

        except Exception as e:

            return f"Error resetting flags: {e}"

    def get_SP_df_filtered(SP_df, ATM_strike_price, num_objects=9, return_fields=["Address", "strike_price"]):

        """
        Returns a centered window of strike rows from SP_df around the ATM_strike_price.

        Parameters:
            SP_df (pd.DataFrame): Must contain at least the columns in return_fields
            ATM_strike_price (float): The strike price to center the selection
            num_objects (int): Total number of rows to return (must be odd)
            return_fields (list of str): List of columns to return (e.g., ["Address"], ["Strike_price"], or both)

        Returns:
            pd.DataFrame or list of values: Subset of SP_df with selected fields
        """

        # Validate num_objects is odd
        if num_objects % 2 == 0:
            raise ValueError("num_objects must be odd to center around ATM strike.")

        # Validate return_fields is a list of strings
        if not isinstance(return_fields, list) or not all(isinstance(f, str) for f in return_fields):
            raise TypeError("return_fields must be a list of strings.")

        # Validate that all requested fields exist in SP_df
        missing = [col for col in return_fields if col not in SP_df.columns]
        if missing:
            raise ValueError(f"SP_df is missing required columns: {missing}")

        # Sort by Strike_price
        df_sorted = SP_df.sort_values(by='Strike_price').reset_index(drop=True)

        # Find index of closest strike to ATM
        atm_idx = (df_sorted['Strike_price'] - ATM_strike_price).abs().idxmin()

        # Calculate window bounds
        half_window = num_objects // 2
        start_idx = max(atm_idx - half_window, 0)
        end_idx = atm_idx + half_window + 1

        # Slice the DataFrame
        selected_df = df_sorted.iloc[start_idx:end_idx]

        # Pad if fewer than required
        while len(selected_df) < num_objects:
            if start_idx > 0:
                start_idx -= 1
            elif end_idx < len(df_sorted):
                end_idx += 1
            else:
                break
            selected_df = df_sorted.iloc[start_idx:end_idx]

        # Return only requested fields
        result = selected_df[return_fields].reset_index(drop=True)

        # Return as list if only one field requested
        if len(return_fields) == 1:
            return result[return_fields[0]].tolist()
        else:
            return result

    def calculate_weighted_average(
            values: Union[float, List[float], np.ndarray],
            weights: Union[float, List[float], np.ndarray],
            decimals: int = 2
    ) -> float:
        """
        Calculates the weighted average of values based on their corresponding weights.

        This function is optimized to handle both scalar (single) values and
        NumPy arrays/lists (multiple values) using NumPy's vectorized operations.

        Args:
            values: The price or value components (e.g., [old_price, new_price]).
            weights: The quantity or weight components (e.g., [old_qty, new_qty]).
            decimals: The number of decimal places to round the final result to.

        Returns:
            The calculated weighted average, rounded to the specified decimals.
        """

        # Convert input to NumPy arrays for consistent and fast calculation
        values_array = np.asarray(values)
        weights_array = np.asarray(weights)

        # Use the highly optimized numpy.average function
        weighted_avg = np.average(values_array, weights=weights_array)

        # Round the result
        return np.round(weighted_avg, decimals)

    @staticmethod
    def predict_close_with_decay(current_close: float,
                                 current_spot: float,
                                 strike_price: float,
                                 iv: float,
                                 expiry_date: date,
                                 option_type: str,
                                 action: str = 'buy',
                                 quantity: int = 75,
                                 increment: float = 1,
                                 spot_move_range: list = [100, 100],
                                 risk_free_rate: float = 0.06,
                                 hold_days: int = 0) -> pd.DataFrame:
        """
        Predicts option close price after holding for a few days, using delta-gamma-theta approximation.

        Parameters:
        - current_close: Current option price
        - current_spot: Current spot price
        - strike_price: Option strike price
        - iv: Implied volatility (annualized)
        - expiry_date: Expiry date as a datetime.date object
        - option_type: 'call' or 'put'
        - spot_move_range: List of [min_move, max_move] in points
        - risk_free_rate: Annualized risk-free rate (default 0.06)
        - hold_days: Number of days the option is held (default 1)

        Returns:
        - DataFrame with predicted close prices across spot moves
        """
        try:
            flag = 'c' if option_type.lower() == 'call' else 'p'
            today = date.today()

            results = []
            quantity = float(quantity)

            if isinstance(expiry_date, str):
                expiry_date = datetime.strptime(expiry_date, '%d-%b-%Y')

            days_to_expiry = (expiry_date.date() - today).days

            spot_min = current_spot - spot_move_range[0]
            spot_max = current_spot + spot_move_range[1]

            for new_spot in range(int(spot_min), int(spot_max) + 1, increment):
                move = new_spot - current_spot
                t = (days_to_expiry - hold_days) / 365
                '''=================================Computation for Expiry===================='''
                if t <= 0:
                    d = 1.0 if (flag == 'c' and new_spot > strike_price) or (
                            flag == 'p' and new_spot < strike_price) else 0.0
                    g = 0.0
                    th = 0.0

                    predicted_close = max(0, new_spot - strike_price) if flag == 'c' else max(0,
                                                                                              strike_price - new_spot)
                    results.append({
                        'strike_price': strike_price,
                        'right': option_type,
                        'action': action,
                        'target_spot': int(new_spot),
                        'spot_change': move,
                        'holding_days': 0,
                        'delta': round(d, 4),
                        'gamma': round(g, 6),
                        'theta': th,
                        'quantity': quantity,
                        'exp_close': round(predicted_close, 2),
                        'profit': (predicted_close - current_close) * quantity if action == 'buy' else (
                                                                                                                   current_close - predicted_close) * quantity,
                        'Note': 'Expired – intrinsic value only'
                    })
                    continue
                '''=================================Computation for Non-Expiry day ===================='''
                d = delta(flag, new_spot, strike_price, t, risk_free_rate, iv)
                g = gamma(flag, new_spot, strike_price, t, risk_free_rate, iv)
                th = theta(flag, new_spot, strike_price, t, risk_free_rate, iv)

                delta_price = d * move
                gamma_price = 0.5 * g * move ** 2
                theta_decay = th * hold_days

                predicted_close = current_close + delta_price + gamma_price + theta_decay

                results.append({
                    'strike_price': strike_price,
                    'right': option_type,
                    'action': action,
                    'target_spot': round(new_spot, 2),
                    'spot_change': move,
                    'holding_days': hold_days,
                    'delta': round(d, 4),
                    'gamma': round(g, 6),
                    'theta': round(th, 4),
                    'quantity': quantity,
                    'exp_close': round(predicted_close, 2),
                    'profit': (predicted_close - current_close) * quantity if action == 'buy' else (
                                                                                                               current_close - predicted_close) * quantity,
                })
            return pd.DataFrame(results)

        except Exception as e:

            txt = f'Error ::{e}\n Traceback::{traceback.format_exc()}'
            Log.error_msg("Red", txt, True)

    @staticmethod
    def get_profit_zones(profit_df: pd.DataFrame, spot_val) -> list:
        """
        Accepts a DataFrame with 'target_spot' and 'profit' columns and returns
        a list of [start, end] pairs for contiguous profitable zones, with each pair
        ordered by proximity to spot_val.

        Args:
            profit_df (pd.DataFrame): Must contain 'target_spot' and 'profit' columns.
            spot_val (int or float): The reference spot value to sort zone boundaries.

        Returns:
            list: A list of lists like [25569, 25668] representing profitable zones.
        """

        # Step 1: Sort the DataFrame by 'target_spot' to ensure logical order
        df = profit_df.sort_values('target_spot').reset_index(drop=True)

        zones = []  # Final list to store profitable zones
        start = None  # Temporary variable to track the beginning of a profitable zone

        # Step 2: Iterate through each row of the DataFrame
        for i in range(len(df)):
            spot = int(df.at[i, 'target_spot'])  # Ensure 'target_spot' is treated as native int
            profit = df.at[i, 'profit']  # Get the profit value for this spot

            if profit > 0:
                # Step 3: If profit is positive, mark the start of a profitable zone
                if start is None:
                    start = spot

                # Step 4: Check if this is the last row or the next row is not profitable
                is_last = i == len(df) - 1
                next_profit = df.at[i + 1, 'profit'] if not is_last else 0

                if is_last or next_profit <= 0:
                    # Step 5: Close the profitable zone
                    end = int(spot)

                    # Step 5a: Order the zone by proximity to spot_val
                    closer_first = [start, end] if abs(start - spot_val) < abs(end - spot_val) else [end, start]
                    zones.append(closer_first)

                    start = None
            else:
                # Step 6: Reset start if current profit is not positive
                start = None

        return zones

    @classmethod
    def _check_margin_requirement(cls, order_list_df):
        try:
            breeze = Global.breeze
            payload = []

            # Normalize action column to lowercase
            order_list_df['action'] = order_list_df['action'].str.lower()

            # Check if any sell orders exist
            has_sell = (order_list_df['action'] == 'sell').any()

            # ─────────────────────────────────────────────────────────────────────────────
            # Construct payload for margin calculator
            # ─────────────────────────────────────────────────────────────────────────────
            for _, row in order_list_df.iterrows():
                entry = {
                    "strike_price": str(row['strike_price']),
                    "quantity": str(row['quantity']),
                    "right": row['right'].lower(),
                    "product": "options",
                    "action": row['action'],
                    "price": str(row.get('close', 0)),
                    "expiry_date": "11-Nov-2025",  # e.g., "27-Feb-2025"
                    "stock_code": "NIFTY",
                    "cover_order_flow": "sell" if row['right'].lower() == "call" else "buy",
                    "fresh_order_type": "limit" if row.get('price', 0) > 0 else "market",
                    "cover_limit_rate": "0",
                    "cover_sltp_price": "0",
                    "fresh_limit_rate": "0",
                    "open_quantity": "0"
                }
                payload.append(entry)

            # ─────────────────────────────────────────────────────────────────────────────
            # Margin Calculation
            # ─────────────────────────────────────────────────────────────────────────────
            if has_sell:

                margin_result = breeze.margin_calculator(payload, exchange_code="NFO")
                return float(margin_result['Success']['span_margin_required']) if margin_result['Status'] == 200 else 0


            else:
                # Estimate cost for buy-only orders
                total_cost = 0
                for entry in payload:
                    price = float(entry['price'])
                    qty = int(round(float(entry['quantity']), 0))
                    total_cost += price * qty
                return {"estimated_cost": total_cost}

        except Exception as e:

            print(f"Error in margin check: {e} \n traceback::{traceback.format_exc()}")
            return None

    @staticmethod
    def greeks_calculator_helper_wo_lock(ticks, NIF_50):
        greeks = {'IV': 0.0, 'delta': 0.0, 'gamma': 0.0, 'rho': 0.0, 'theta': 0.0, 'vega': 0.0}

        try:
            spot_price_S = NIF_50

            # 🔍 Normalize input: convert single-row DataFrame to Series
            if isinstance(ticks, pd.DataFrame):
                if len(ticks) == 1:
                    ticks = ticks.iloc[0]  # convert to Series
                else:
                    raise TypeError("ticks must be a dict or a single-row DataFrame")

            elif not isinstance(ticks, dict) and not isinstance(ticks, pd.Series):
                raise TypeError("ticks must be a dict, Series, or single-row DataFrame")

            # ✅ Now ticks is either dict or Series
            LT_price = ticks.get('close', 0) if isinstance(ticks, dict) else ticks['close']

            if min(spot_price_S, LT_price) > 0:
                strike_price = ticks['strike_price']
                option_type = ticks['right']
                expiry_date = ticks['expiry_date']
                datetime_val = ticks['datetime']

                if isinstance(expiry_date, str):
                    expiry_date = datetime.strptime(expiry_date, '%d-%b-%Y')
                if isinstance(datetime_val, str):
                    datetime_val = datetime.strptime(datetime_val, '%Y-%m-%d')

                time_to_exp_T = (expiry_date.date() - datetime_val.date()).days / 365

                greeks = Global_function.option_greeks_iv(
                    spot_price_S,
                    strike_price,
                    time_to_exp_T,
                    LT_price,
                    option_type,
                    risk_free_rate_r=0.06
                )

                if isinstance(ticks, dict):
                    ticks.update(greeks)
                else:
                    for k, v in greeks.items():
                        ticks[k] = v

        except Exception as e:
            Log.error_msg("Red", f"Error calculating greeks:{e} \n traceback::{traceback.format_exc()}", True)
            Log.critical_msg("Red", f'tick:{ticks}  at NIFTY_50: {spot_price_S} is not good for trading', False)

            if greeks['IV'] is None and greeks['delta'] is None:
                Log.error_msg('Red', f'No Greeks are calculated', True)

        return ticks

    def option_greeks_iv(Spot_price_S, Strike_price_K, Time_to_expiry_T, LT_price,
                         option_type='call', risk_free_rate_r=0.06):
        """
        Calculate option Greeks and implied volatility using py_vollib library (Black-Scholes model).

        Parameters
        ----------
        Spot_price_S : float
            Current price of the underlying asset
        Strike_price_K : float
            Strike price of the option
        Time_to_expiry_T : float
            Time to expiry in years (fractional)
        LT_price : float
            Observed market option premium
        option_type : str
            'call' or 'put' (also accepts 'CE'/'PE')
        risk_free_rate_r : float
            Annualized risk-free interest rate (default = 6%)

        Returns
        -------
        dict
            Option Greeks: IV, delta, gamma, theta, vega, rho
            If IV cannot be computed, all values are None
        """

        # -------------------------------
        # 1. Ensure Time_to_expiry_T is positive
        # -------------------------------
        if Time_to_expiry_T <= 0:
            Time_to_expiry_T = 1e-5  # avoid zero-division

        # -------------------------------
        # 2. Identify option type flag
        # -------------------------------
        flag = 'c' if option_type.lower() in ['call', 'ce'] else 'p'

        # -------------------------------
        # 3. Safely estimate implied volatility using py_vollib
        # -------------------------------
        try:
            iv = implied_volatility(LT_price, Spot_price_S, Strike_price_K,
                                    Time_to_expiry_T, risk_free_rate_r, 0, flag)
        except Exception:
            return {"IV": None, "delta": None, "gamma": None, "theta": None, "vega": None, "rho": None}

        # -------------------------------
        # 4. Compute Greeks using py_vollib
        # -------------------------------
        try:
            delta_val = delta(flag, Spot_price_S, Strike_price_K, Time_to_expiry_T, risk_free_rate_r, iv)
            gamma_val = gamma(flag, Spot_price_S, Strike_price_K, Time_to_expiry_T, risk_free_rate_r, iv)
            theta_val = theta(flag, Spot_price_S, Strike_price_K, Time_to_expiry_T, risk_free_rate_r, iv) / 365.0
            vega_val = vega(flag, Spot_price_S, Strike_price_K, Time_to_expiry_T, risk_free_rate_r, iv) / 100.0
            rho_val = rho(flag, Spot_price_S, Strike_price_K, Time_to_expiry_T, risk_free_rate_r, iv) / 100.0

        except Exception:
            # Any runtime error during Greeks computation → return None
            return {"IV": None, "delta": None, "gamma": None, "theta": None, "vega": None, "rho": None}

        # -------------------------------
        # 5. Return rounded Greeks (same structure as original)
        # -------------------------------
        return {
            "IV": round(iv * 100, 2),  # implied volatility in %
            "delta": round(delta_val, 4),
            "gamma": round(gamma_val, 4),
            "theta": round(theta_val, 4),  # per-day Theta
            "vega": round(vega_val, 4),  # per 1% change in volatility
            "rho": round(rho_val, 4)
        }

    @staticmethod
    def _fake_tick_generator(SP_df, NIF_stocks, main_queue: multiprocessing.Queue, interval_sec=1):
        def generate_and_enqueue():
            try:
                now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

                # NIFTY50 index tick
                base = 25900.0
                low = base + random.uniform(-5, 0)
                high = base + random.uniform(0, 5)
                open_price = low
                close_price = high
                nifty_index_tick = {
                    'interval': '1second',
                    'exchange_code': 'NSE',
                    'stock_code': 'NIFTY',
                    'low': f"{low:.2f}",
                    'high': f"{high:.2f}",
                    'open': f"{open_price:.2f}",
                    'close': f"{close_price:.2f}",
                    'volume': '0',
                    'datetime': now
                }
                main_queue.put(nifty_index_tick)

                # Option ticks for each strike price
                for strike in SP_df['strike_price']:
                    op_tick = {
                        'interval': '1second',
                        'exchange_code': 'NFO',
                        'stock_code': 'NIFTY',
                        'expiry_date': '18-Nov-2025',
                        'strike_price': str(strike),
                        'right_type': 'PE',
                        'low': f"{random.uniform(10, 30):.1f}",
                        'high': f"{random.uniform(30, 50):.1f}",
                        'open': f"{random.uniform(15, 35):.1f}",
                        'close': f"{random.uniform(15, 35):.1f}",
                        'volume': str(random.randint(1000, 5000)),
                        'oi': str(random.randint(1000000, 5000000)),
                        'datetime': now
                    }
                    main_queue.put(op_tick)

                # Generic spot ticks for all NIFTY stocks
                for stock in NIF_stocks['stock_name']:
                    price = random.uniform(2000, 3000)
                    generic_tick = {
                        'interval': '1second',
                        'exchange_code': 'NSE',
                        'stock_code': stock,
                        'low': f"{price - random.uniform(10, 50):.1f}",
                        'high': f"{price + random.uniform(10, 50):.1f}",
                        'open': f"{price:.1f}",
                        'close': f"{price + random.uniform(-20, 20):.1f}",
                        'volume': str(random.randint(0, 1000)),
                        'datetime': now
                    }
                    main_queue.put(generic_tick)


            except Exception as e:
                print(f"Tick generation error: {e}")

            threading.Timer(interval_sec, generate_and_enqueue).start()

        generate_and_enqueue()

    @staticmethod
    def _find_LTH_and_UTH(spot_price, profit_rng):
        """
        Given a spot price and a list of profit ranges (tuples or lists),
        find the closest lower and upper targets.
        """

        # Handle string input (e.g., from self.profit_zone)
        if isinstance(profit_rng, str):
            Log.debug_msg("Red", f"⚠️ Invalid profit_rng format (string received): {profit_rng}", True)
            return None, None

        # Normalize single range like [100, 200] to [(100, 200)]
        if isinstance(profit_rng, (list, tuple)) and len(profit_rng) == 2 and isinstance(profit_rng[0], int):
            profit_rng = [tuple(profit_rng)]

        # Validate and normalize structure: convert all to tuples and sort each range
        if not isinstance(profit_rng, list) or not all(
                isinstance(x, (list, tuple)) and len(x) == 2 and all(isinstance(i, int) for i in x)
                for x in profit_rng
        ):
            Log.debug_msg("Red", f"⚠️ Invalid profit_rng structure: {profit_rng}", True)
            return None, None

        # Normalize to list of ordered tuples
        profit_rng = [tuple(sorted((s, e))) for s, e in profit_rng]

        # Flatten all points in range
        points = [x for s, e in profit_rng for x in range(s, e + 1)]

        below = [x for x in points if x < spot_price]
        above = [x for x in points if x > spot_price]

        closest_below = max(below) if below else None
        closest_above = min(above) if above else None

        return closest_below, closest_above

    @staticmethod
    def _summarize_profit_zones(spot_price_val, profit_range):
        try:
            comments_for_profit = []

            # Handle empty profit_range
            if not profit_range:
                comments_for_profit.append("No profitable zones available for analysis.")
                return comments_for_profit

            '''============================================================================================================'''
            # Case 1: Multiple zones (list of lists)
            '''============================================================================================================'''
            if isinstance(profit_range[0], list):
                for zone in profit_range:
                    start, end = min(zone), max(zone)
                    if spot_price_val < start:
                        comments_for_profit.append(
                            f"NIF_50 Profit-zone::{start} min(+{start - spot_price_val:.0f} pts) → {end} max({end - spot_price_val:.0f} pts)"
                        )
                    elif spot_price_val > end:
                        comments_for_profit.append(
                            f"NIF_50 Profit-zone::{end} min({end - spot_price_val:.0f} pts) → {start} max({start - spot_price_val:.0f} pts)"
                        )
                    else:
                        comments_for_profit.append(
                            f"NIF_50 within Profit-zone:: {start}({start - spot_price_val:.0f} pts) → {end}(+{end - spot_price_val:.2f} pts)"
                        )
                return comments_for_profit

            '''============================================================================================================'''
            # Case 2: Single zone (flat list)
            '''============================================================================================================'''
            if all(profit_val < spot_price_val for profit_val in profit_range):
                nearest_val = max(profit_range)
                comments_for_profit.append(
                    f"NIF_50 Profit-zone::{nearest_val} min({nearest_val - spot_price_val:.0f} pts)→ {min(profit_range)} max({min(profit_range) - spot_price_val:.0f} pts)"
                )

            elif all(profit_val > spot_price_val for profit_val in profit_range):
                nearest_val = min(profit_range)
                comments_for_profit.append(
                    f"NIF_50 Profit-zone::{nearest_val} min(+{nearest_val - spot_price_val:.0f} pts)"
                )

            else:
                comments_for_profit.append(
                    f"NIF_50 Profit-zone::{min(profit_range)} max(-{spot_price_val - min(profit_range):.0f} pts) and {max(profit_range)} max(+{max(profit_range) - spot_price_val:.0f} pts)"
                )

            return comments_for_profit

        except Exception as e:
            Log.error_msg("Red", f'profit table comments ::{e}\n Traceback::{traceback.format_exc()}', True)
            return

    @staticmethod
    def init_writer(arch_q: multiprocessing.Queue):

        try:

            Log.debug_msg("Blue", "📡 Files Writer is waiting for start signal...", True)
            Global.start_events['data_archiever'].wait()
            Log.debug_msg("Blue", "✅ Start signal received. Files Writer is active.", True)

            # Start worker process
            p1 = multiprocessing.Process(target=Global_function._assistant_writer,
                                         args=(arch_q, Global.start_events['data_archiever'],))
            p1.start()

            return p1

        except Exception as e:

            return

    @staticmethod
    def init_exiter(comb_q: multiprocessing.Queue):

        try:

            Global.start_events['graceful_exit'].set()
            # Start worker process
            Log.debug_msg("Blue", "📡 Initiating exit process helper...", True)
            p2 = multiprocessing.Process(target=Global_function._combine_file_helper, args=(comb_q,))
            p2.start()

            return p2

        except Exception as e:

            return

    @staticmethod
    def _assistant_writer(q: multiprocessing.Queue, start_events):
        """
        Continuously consumes items from a multiprocessing queue and writes DataFrames to Excel files.

        Parameters:
        q (multiprocessing.Queue): Queue containing dicts with keys 'df', 'file_name', 'address'.
        start_events (multiprocessing.Event): Event flag to control loop execution.
        """
        try:
            # Loop runs while the event flag is set
            while start_events.is_set():
                try:
                    # Retrieve next item from queue (blocking call)
                    _info = q.get()
                    df = _info.get('df')
                    file_name = _info.get('file_name')
                    address = _info.get('address')

                    # Skip if all values are None
                    if df is None and address is None and file_name is None:
                        Log.debug_msg("Blue", "Received empty task, skipping...", True)
                        continue

                    # Ensure target directory exists
                    os.makedirs(address, exist_ok=True)
                    Log.debug_msg("Blue", f"Ensured directory exists: {address}", True)

                    # Build full file path
                    filepath = os.path.join(address, file_name)
                    Log.debug_msg("Blue", f"Constructed file path: {filepath}", True)

                    # Write DataFrame to Excel
                    df.to_excel(filepath, index=False)
                    Log.debug_msg("Blue", f"✅ DataFrame written to {filepath}", True)

                except Exception as e:
                    # Log exception with traceback for debugging
                    Log.error_msg("Red", f"Error writing DataFrame: {e}", True)
                    return


        except Exception as e:
            Log.critical("Cyan", f"Fatal error in writer loop: {e}", True)
            return

    @staticmethod
    def _combine_file_helper(q: multiprocessing.Queue):

        Log.debug_msg("Blue", "📡 combine_file_helper is waiting for signal to start...", True)
        # Global.start_events['graceful_exit'].wait()
        Log.debug_msg("Blue", "📡 combine_file_helper received signal to start...", True)

        while Global.start_events['graceful_exit'].is_set():
            _info = q.get()
            search_path = _info["search_path"]
            keywords = _info["keywords"]
            output_file_name = _info["output_file_name"]
            output_folder = _info["output_folder"]

            Log.debug_msg("Blue", "📡 Initiating to combine files for {keywords}...", True)
            Global_function.combine_files(search_path, keywords, output_file_name, output_folder)
            Log.debug_msg("Blue", "📡 Task completed to combine files for {keywords}...", True)

    @staticmethod
    def combine_files(folder_path, keywords, output_folder=None, output_file=None):
        """
        Combines CSV/XLSX files in a folder that strictly contain all provided keywords in their filenames.

        Args:
            folder_path (str): Path to the folder containing files.
            keywords (list | dict | list[dict]): Keywords or key-value filters for matching.
                Examples:
                    ["nifty", "20251010"]
                    [{"strike": 22000, "right": "CALL"}, {"strike": 22100, "right": "PUT"}]
            output_file (str, optional): Path to save the combined CSV (optional).

        Returns:
            pd.DataFrame: Combined dataframe of matched files.
        """

        try:
            combined_df = pd.DataFrame()
            all_dfs = []

            # ─────────────────────────────────────────────────────────────
            # Step 1: Normalize keywords into list of keyword groups
            # ─────────────────────────────────────────────────────────────
            if isinstance(keywords, dict):
                keywords = [keywords]
            elif isinstance(keywords, list) and all(isinstance(k, str) for k in keywords):
                keywords = [{"_group": keywords}]
            elif not isinstance(keywords, list):
                raise ValueError("`keywords` must be a list or dictionary.")

            # ─────────────────────────────────────────────────────────────
            # Step 2: Helper for strict word/number matching
            # ─────────────────────────────────────────────────────────────
            def matches_all_keywords(filename, keyword_group):
                """Check if filename strictly matches all keywords in the given group."""
                filename_lower = filename.lower()
                for key, value in keyword_group.items():
                    # Skip internal keys
                    if key == "_group":
                        sub_keywords = value
                    else:
                        sub_keywords = [f"{key}", str(value)]

                    for kw in sub_keywords:
                        kw = str(kw).lower().strip()

                        # Allow separators like _, ., -, or space
                        pattern = rf"(?<![a-zA-Z0-9]){re.escape(kw)}(?![a-zA-Z0-9])"

                        if not re.search(pattern, filename_lower):
                            return False
                return True

            # ─────────────────────────────────────────────────────────────
            # Step 3: Scan folder for matching files
            # ─────────────────────────────────────────────────────────────
            filepaths = []
            for ext in ['*.csv', '*.xlsx']:
                filepaths.extend(glob.glob(os.path.join(folder_path, ext)))

            matched_files = []
            for filepath in filepaths:
                filename = os.path.basename(filepath)
                for keyword_group in keywords:
                    if matches_all_keywords(filename, keyword_group):
                        matched_files.append(filepath)
                        break  # Stop after first match group

            if not matched_files:
                print("⚠️ No matching files found for given keywords.")
                return combined_df

            # ─────────────────────────────────────────────────────────────
            # Step 4: Efficient file reading
            # ─────────────────────────────────────────────────────────────
            for filepath in matched_files:
                try:
                    if filepath.lower().endswith(".csv"):
                        df = pd.read_csv(filepath)
                    else:
                        df = pd.read_excel(filepath)
                    df["source_file"] = os.path.basename(filepath)
                    all_dfs.append(df)
                    print(f"✅ Loaded: {os.path.basename(filepath)}")
                except Exception as e:
                    print(f"⚠️ Error reading {os.path.basename(filepath)}: {e}")

            # ─────────────────────────────────────────────────────────────
            # Step 5: Combine and clean
            # ─────────────────────────────────────────────────────────────
            if not all_dfs:
                print("⚠️ No valid dataframes to combine.")
                return combined_df

            combined_df = pd.concat(all_dfs, ignore_index=True)

            # Optional: auto-convert time and numeric columns
            for col in combined_df.columns:
                if "date" in col.lower() or "time" in col.lower():
                    try:
                        combined_df[col] = pd.to_datetime(combined_df[col], errors="ignore")
                    except Exception:
                        pass
                if col.lower() in ["open", "high", "low", "close", "volume"]:
                    combined_df[col] = pd.to_numeric(combined_df[col], errors="coerce")

            if output_file:
                combined_df.to_excel(f'{output_folder}{output_file}.xlsx', index=False)
                print(f"💾 Combined file saved to: {output_file}")

            return combined_df

        except Exception:
            print("❌ Error while executing combine_files")
            print(traceback.format_exc())
            return pd.DataFrame()

    @staticmethod
    def set_event_start_flags(event_list: list[str]):
        try:
            for event_name in event_list:

                if event_name not in Global.thread_names or event_name not in Global.process_names:
                    Log.critical_msg("Cyan", f"event_name not declared in Global thread name and process name", True)
                    continue

                Global.start_events[event_name].set()
                Global.pause_events[event_name].set()

            return

        except Exception as e:

            Log.error_msg("Red", f"Error in set_event_start_flags: {e}", True)
            return

    @staticmethod
    def reset_event_start_flags(event_list: list[str]):
        try:

            for event_name in event_list:

                if event_name not in Global.thread_names or event_name not in Global.process_names:
                    Log.critical_msg("Cyan", f"event_name not declared in Global thread name and process name", True)
                    continue

                Global.start_events[event_name].clear()
                Global.pause_events[event_name].clear()

            return

        except Exception as e:

            Log.error_msg("Red", f"Error in set_event_start_flags: {e}", True)

            return