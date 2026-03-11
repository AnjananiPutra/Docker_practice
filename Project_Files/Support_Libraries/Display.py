'''
================================================================================
      Importing libraries for the code
================================================================================
'''
import dash
import warnings
import traceback
import pandas as pd
import dash
import math
import queue
import urllib
import zipfile
import warnings
import threading
import traceback
import numpy as np
import pandas as pd
import multiprocessing
import plotly.graph_objects as go
from time import sleep
from Lib.Lib_Logging import Log
from datetime import datetime, date, time, timezone,timedelta
from Lib.Lib_Global_Functions_V3 import Global_function
from Lib.Indicators import Indicators
from dash import Input, Output, State


from Modules.Dashboard.Lib_Create_Dashboard_v7_Dash import Dashboard
from Modules.Order_Book.Order_Book import Order_book
from Modules.Ticks.Ticks import Ticks

from Modules.Exit_Scanners.Exit_Scanners import Exit_Scanners
from Modules.Entry_Scanners.Entry_Scanners import Entry_Scanners

warnings.filterwarnings('ignore')

class Display():

    NIFTY_Index_table   = pd.DataFrame([{"NIFTY 50 close": f"0(+0)"}])

    NIFTY_vwap_table    = pd.DataFrame ([{'n=': '10', 'N_uptrend': '0', 'N_downtrend': '0', 'H_VWAP': '0' ,'D_max' :'0' ,'D_min' :'0'},
                                        {'n=': '50', 'N_uptrend': '0', 'N_downtrend': '0', 'H_VWAP': '0' ,'D_max' :'0' ,'D_min' :'0'}])

    ticks_stats         = pd.DataFrame({"Particulars": ["Current Time", "T_Count", "Queue Length" ,'Profit/Loss'],
                                              "Value": [datetime.now().strftime("%d-%b-%Y %H:%M:%S") ,"1,222" ,"0" ,"₹ 0.00"]
    })

    P_and_L             = pd.DataFrame({"Profits": ["Weekly Profit", "Day Profit", "Current Holdings"],
                                          "Value": [0, 0, 0]
    })
    greeks_table        =  pd.DataFrame({ "strike_price": [19500, 19600, 19700, 19800, 19900],
                                            "IV": [12.5, 13.0, 13.3, 12.8, 12.2],
                                            "delta": [0.62, 0.55, 0.48, 0.40, 0.32],
                                            "oi": [19500, 19600, 19700, 19800, 19900],
                                            "gamma": [0.012, 0.015, 0.018, 0.016, 0.013],
                                            "theta": [-6.5, -6.2, -6.0, -5.8, -5.6],
                                            "vega": [45, 50, 53, 49, 44],
                                            "rho": [22, 21, 20, 19, 18],
                                            })
    holdings            = pd.DataFrame([[None, None, None]], columns=['SP', 'R(A)', 'Qty'])
    arima_prediction_df = pd.DataFrame([[None, None]], columns=['datetime', 'forecast_close'])
    chart1_counter      =   0
    chart2_counter      =   0
    arima_counter       =   0
    SP_df               = pd.DataFrame(columns=['Address', 'strike_price'])
    stock_list          = pd.DataFrame(columns=['tick_datetime', 'Address', "stock_name", "index_weg", "VWAP", "H_VWAP", 'close'])



    def __init__(self):
        return

    @staticmethod
    def run_app(app):

        app.run(debug=True, port=8050, use_reloader=False)

        return



    @classmethod
    def update_charts_n_intervals(cls, relayout_data1, relayout_data2):

        try:
            from Modules.NIFTY_Index.NIFTY_Index import NIFTY_Index
            from Modules.Option_Chain.Option_Chain import Option_Chain

            # Your logic for updating charts based on the interval
            # You can fetch new data or perform calculations here

            global queue_length

            # calculating revised NIFTY_Index_table_value

            NIFTY_Index_table = Dashboard.prepare_table_nif_value(NIFTY_Index.daily_df ,NIFTY_Index.current_val)


            # tick_Statistics
            P_or_L            = Order_book.holdings_P_and_L(Order_book.holding_df ,Option_Chain.SP_df)
            tick_stats_table  = Dashboard.prepare_table_tick_stats(queue_length ,Ticks.tick_count ,P_or_L)


            # update_NIFTY_VWAP table data
            NIFTY_vwap_table = Dashboard.publish_table(Display.NIFTY_vwap_table)

            # P and L table computation
            P_and_L_table = Dashboard.prepare_table_P_and_L(Order_book.Trx_list, Order_book.Trx_list)

            # holdings table
            # print(f'Actual Holdings ::{Order_book.holding_df}')
            holdings      = Dashboard.publish_table(Dashboard.prepare_table_holdings(Order_book.holding_df))
            # print(f'returned value:{holdings}')
            # Candlestick 1 fig computation
            bands   = Global_function.identify_plot_band(NIFTY_Index.support_band, NIFTY_Index.resistance_band,
                                                         NIFTY_Index.df_sec, NIFTY_Index.df_min, NIFTY_Index.daily_df)
            range1  = Dashboard.get_chart_axis_range(relayout_data1)

            candlestick_fig1 = Dashboard.plot_candlestick_chart(NIFTY_Index.daily_df, range1, bands, None,
                                                                None, None, False) if Display.chart1_counter < 5 else dash.no_update

            Display.chart1_counter +=   1 if Display.chart1_counter < 5 else 5

            # update candlestick chart 2 data
            range2 = Dashboard.get_chart_axis_range(relayout_data2)

            if Display.arima_counter >60:

                arima_source_data_df = NIFTY_Index.df_min[['datetime', 'close']]
                Display.arima_prediction_df = Indicators.arima_forecast_ohlc(arima_source_data_df, steps_ahead=5)
                Display.arima_counter = 0

            else:

                Display.arima_counter += 1

            candlestick_fig2 = Dashboard.plot_nifty_50_live_chart(NIFTY_Index.df_sec, NIFTY_Index.df_min,
                                                                  Display.arima_prediction_df, range2,
                                                                  bands)
            # candlestick_fig2 = dash.no_update
            # update call_display chart
            focus_call_df_list = Option_Chain.get_focus_list_df("call")
            call_fig = Dashboard.plot_price_volume_chart(focus_call_df_list, "datetime", "close", "volume")
            temp = Dashboard.prepare_table_option_greeks(focus_call_df_list)
            call_table = Dashboard.publish_table(temp)

            # call_fig            =dash.no_update
            # update put_display chart
            focus_put_df_list = Option_Chain.get_focus_list_df("put")
            put_fig = Dashboard.plot_price_volume_chart(focus_put_df_list, "datetime", "close", "volume")
            temp = Dashboard.prepare_table_option_greeks(focus_put_df_list)
            put_table = Dashboard.publish_table(temp)
            # put_fig        = dash.no_update

            # get option greeks of call focus pricelist

            # get option greeks of put focus pricelist

            # get active orders list from order book
            active_orders_table = dash.no_update

            # update NIFTY Option Chain tree table

            # op_chain_tree_table     = Dashboard.prepare_table_option_tree(call_df_list,put_df_list)
            op_chain_tree_table = dash.no_update

            # update NIFTY Stocks list table
            # stock_list = Dashboard.publish_table(NIFTY_Stocks.stock_list)
            stock_list = dash.no_update

            sp_options = [{"label": sp, "value": sp} for sp in Option_Chain.SP_df["strike_price"]]

            alpha = [dash.no_update] * 25
            alpha[0] = NIFTY_Index_table  # 1 tested successful
            alpha[1] = tick_stats_table  # 2 done
            alpha[2] = NIFTY_vwap_table  # 3 done
            alpha[3] = holdings  # 4 testing
            alpha[4] = candlestick_fig1  # 5 done
            alpha[5] = candlestick_fig2  # 6 done
            alpha[6] = call_fig  # 7
            alpha[7] = put_fig  # 8
            alpha[8] = call_table
            alpha[9] = put_table
            alpha[23] = sp_options  # 24 testing

            return alpha

        except Exception as e:

            txt = f'{traceback.format_exc()}'
            Log.error_msg("Red", txt, True)

            print("Update failed:", e)
            # Return no_update for all 13 outputs to avoid error
            return [dash.no_update] * 25

    @staticmethod
    def built_dashboard():

        # Initialize Dash app
        app = dash.Dash(__name__)

        '''
        NIFTY_Index_table = Dashboard.prepare_table_nif_value(NIFTY_Index.daily_df, NIFTY_Index.current_val)

        temp_df = pd.DataFrame(columns=['Address', 'strike_price', 'focus_SP', ])
        # Layout of the app
        tick_stats  =   Dashboard.update_t_count_stats(datetime.now(),Ticks.tick_count,queue_length)
        '''
        nif_index_value_df = Display.NIFTY_Index_table
        Entry_dropdown_option_df = Dashboard.create_dropdown_list("Entry Logic", 4)
        Exit_dropdown_option_df = Dashboard.create_dropdown_list("Exit Logic", 4)
        tick_stats = Display.ticks_stats
        nif_vwap_df = Display.NIFTY_vwap_table
        p_and_l_df = Display.P_and_L
        holdings = Display.holdings
        # Create DataFrame with label and value columns
        SP_list = ['17000', '17100', '225', '300', '375', '450', '525', '600']
        SP_df = pd.DataFrame({
            'label': SP_list,
            'value': SP_list
        })
        order_book = Order_book.Trx_list

        opt_chain_disp_tree_df = Display.SP_df
        nif_stocks_disp_tree_df = Display.stock_list
        focus_call_df = Display.greeks_table
        focus_put_df = Display.greeks_table

        app.layout = Dashboard.get_app_layout(nif_index_value_df,  # 1
                                              Entry_dropdown_option_df,  # 2
                                              Exit_dropdown_option_df,  # 3
                                              tick_stats,  # 4
                                              nif_vwap_df,
                                              holdings,  # 7      #tick count and other details
                                              SP_df,
                                              focus_call_df,
                                              focus_put_df,
                                              order_book,
                                              # 9      #calculate profit and loss for active investment and all day order                      #10     #Option Chain list
                                              opt_chain_disp_tree_df,  # 11     #NIFTY Index stock list details
                                              nif_stocks_disp_tree_df)  # 12

        def update_charts(En_fun_sel,  # 1
                          Ex_fun_sel,  # 2
                          En_blk_btn,  # 3
                          Sq_off_blk_btn,  # 4
                          Liq_all_btn,  # 5
                          shut_dn_btn,  # 6
                          sel_strike_price,  # 7
                          sel_right_list,  # 8
                          sel_qty_list,  # 9
                          manual_order,  # 10
                          n_intervals,  # 11
                          relayout_data1,  # 12
                          relayout_data2):  # 13

            # This object provides information about which input triggered the callback
            ctx = dash.callback_context

            # If no input triggered the callback (e.g., during initial rendering), it returns dash.no_update for all outputs,
            # preventing any unnecessary updates.
            if not ctx.triggered:
                return [dash.no_update] * 25

            # If the callback was triggered, this line extracts the ID of the component that triggered it.
            trigger_id = ctx.triggered[0]['prop_id'].split('.')[0]

            if trigger_id == 'interval-component':
                # print(f'printing based on regular interval component')
                return Display.update_charts_n_intervals(relayout_data1, relayout_data2)

                return [dash.no_update] * 25

            elif trigger_id in ['Entry_Block-btn']:
                '''
                    1)This function will update status if the Entry block is on or off
                    2)change background colour of button
                    3)toggle the state of flag
                '''
                txt = f'change the Entry flag to disabled mode'

                if Entry_Scanners.entry_flag == True:

                    Entry_Scanners.entry_flag = False
                    Log.debug_msg("Blue", f"New option buying blocked", True)

                elif Entry_Scanners.entry_flag == False:

                    Entry_Scanners.entry_flag = True
                    Log.debug_msg("Blue", f"New option buying enabled", True)

                txt = f'change the Exit flag to disabled mode'

            elif trigger_id in ['Sq_off_Block-btn']:

                '''
                    1)This function will update status if the Square off block is on or off
                    2)change background colour of button
                    3)toggle the state of flag
                '''

                txt = f'change the Sq_off flag to disabled mode'

            elif trigger_id in ['Liquidate_All-btn']:

                '''
                    1)This function will call for liquidating all assets in active order portfolio
                    2)It also engages entry block to on if it is not engaged
                '''
                status = Exit_Scanners.square_off_all_holdings()

                Log.info_msg("Green", f'Status of Square_off_all_holdings{status}', True)



            elif trigger_id in ['Shutdown-btn']:

                '''
                1)It will first engage entry block
                2)It will engage liquidate all function
                3)It will start sequential shutdown of each and every threads
                4)Update final status as shutdown completed

                '''
                txt = f'start the shutdown process'

            elif trigger_id in ['Entry_Logic', 'Exit_Logic']:

                print(f'printing based on dropdown selection')
                return_value3 = Display.update_active_logic(En_fun_sel, Ex_fun_sel)

                return [dash.no_update] * 25

            elif trigger_id in ['strike_price_list', 'right_list']:

                txt = "Run estimate of qty that shall be kept"

                return [dash.no_update] * 25

            elif trigger_id in ['manual_order']:

                txt = 'Run execute order code'
                sel_strike_price
                sel_right_list
                sel_qty_list
                Order_book.place_NFO_buy_order(sel_strike_price, sel_right_list, sel_qty_list, 'buy')
                return [dash.no_update] * 25

            elif trigger_id in ['right_list', 'strike_price_list']:

                txt = 'get estimate of qty we can order and limit required'

                return [dash.no_update] * 25

            elif trigger_id in ['qty_list']:

                txt = 'get the limit required for order and change colour of place order to Red if limit is exhausted'
                return [dash.no_update] * 25

            else:

                print(f'some other trigger has been activated')

                return [dash.no_update] * 25

            return

        app.callback(
            [
                Output('table_nif_value', 'data'),  # 1
                Output('table_tick_stats', 'data'),  # 2
                Output('table_NIFTY_vwap', 'data'),  # 3
                Output('table_holdings', 'data'),  # 4

                Output('candlestick-chart1', 'figure'),  # 5
                Output('candlestick-chart2', 'figure'),  # 6
                Output('call_display', 'figure'),  # 7
                Output('put_display', 'figure'),  # 8

                Output('call_focus_table', 'data'),  # 9
                Output('put_focus_table', 'data'),  # 10
                Output('Active_order_list', 'data'),  # 11
                Output('Option_Chain_Tree', 'data'),  # 12
                Output('NIFTY_Stocks_List', 'data'),  # 13

                # Button Call Back update
                Output('Entry_Block-btn', 'children'),  # 14
                Output('Entry_Block-btn', 'style'),  # 15

                Output('Sq_off_Block-btn', 'children'),  # 16
                Output('Sq_off_Block-btn', 'style'),  # 17

                Output('Liquidate_All-btn', 'children'),  # 18
                Output('Liquidate_All-btn', 'style'),  # 19

                Output('Shutdown-btn', 'children'),  # 20
                Output('Shutdown-btn', 'style'),  # 21

                Output('manual_order', 'children'),  # 22
                Output('manual_order', 'style'),  # 23

                # Dropdown call back update
                Output('strike_price_list', 'options'),  # 24
                Output('strike_price_list', 'value'),  # 25

            ],
            [
                Input('Entry_Logic', 'value'),  # 1
                Input('Exit_Logic', 'value'),  # 2
                Input('Entry_Block-btn', 'n_clicks'),  # 3
                Input('Sq_off_Block-btn', 'n_clicks'),  # 4
                Input('Liquidate_All-btn', 'n_clicks'),  # 5
                Input('Shutdown-btn', 'n_clicks'),  # 6
                Input('strike_price_list', 'value'),  # 7
                Input('right_list', 'value'),  # 8
                Input('qty_list', 'value'),  # 9
                Input('manual_order', 'n_clicks'),  # 10
                Input('interval-component', 'n_intervals'),  # 11

            ],

            [
                State('candlestick-chart1', 'relayoutData'),  # 1
                State('candlestick-chart2', 'relayoutData')  # 2
            ],

            [
                # *checkbox_inputs
            ]
        )(update_charts)  # Apply the callback to this function

        return app



