import subprocess
import time
import os
import csv
import signal
import pandas as pd
import numpy as np
from datetime import datetime
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.exc import SQLAlchemyError, OperationalError
import traceback
import subprocess
import re


class TimescaleDBManager:
    def __init__(self, tables, container_name="timescaledb", password="admin",
                 user="postgres", db="postgres", port=5432,
                 image="timescale/timescaledb:latest-pg18", reset_table=False):
        """
        Initialize TimescaleDB Manager:
        - Starts TimescaleDB Docker container
        - Creates SQLAlchemy engine
        - Initializes tables with optimized indexes
        """
        resp_start = self.start_timescaledb(container_name, password, user, db, port, image)
        if resp_start["status"] == "success":
            self.engine = resp_start["data"]["engine"]
            resp_tables = self.create_timescaledb_tables(self.engine, tables, reset_table=reset_table)
            print(resp_tables["message"])
        else:
            raise RuntimeError(f"Error starting TimescaleDB: {resp_start['message']}")

    @staticmethod
    def make_response(status, message, data=None):
        return {"status": status, "message": message, "data": data}

    def start_timescaledb(self, container_name, password, user, db, port, image):
        """Start TimescaleDB Docker container and return SQLAlchemy engine."""
        try:
            try:
                subprocess.run(["docker", "inspect", container_name], check=True, capture_output=True)
                subprocess.run(["docker", "start", container_name], check=True)
                container_msg = f"Container '{container_name}' started."
            except subprocess.CalledProcessError:
                subprocess.run([
                    "docker", "run", "-d",
                    "--name", container_name,
                    "-e", f"POSTGRES_PASSWORD={password}",
                    "-e", f"POSTGRES_USER={user}",
                    "-e", f"POSTGRES_DB={db}",
                    "-p", f"{port}:5432",
                    image
                ], check=True)
                container_msg = f"Container '{container_name}' created and started."

            time.sleep(5)
            conn_str = f"postgresql+psycopg2://{user}:{password}@localhost:{port}/{db}"
            engine = create_engine(conn_str)
            return self.make_response("success", container_msg, {"engine": engine})

        except Exception as e:
            return self.make_response("failed", f"Error starting TimescaleDB: {e}", None)

    def create_timescaledb_tables(self, engine, tables, time_col="datetime", reset_table=False):
        """Create hypertables with one optimized index per table."""
        try:
            initialized_tables = []
            with engine.connect() as conn:
                inspector = inspect(engine)

                for tbl in tables:
                    name = tbl["name"]
                    col_defs = [f"{time_col} TIMESTAMPTZ NOT NULL"] + tbl["columns"]

                    table_exists = inspector.has_table(name)
                    recreate = reset_table

                    if table_exists and not reset_table:
                        existing_cols = inspector.get_columns(name)
                        existing_col_names = [col['name'] for col in existing_cols]
                        requested_col_names = [c.split()[0] for c in col_defs if not c.startswith("PRIMARY KEY")]
                        if set(requested_col_names) != set(existing_col_names):
                            recreate = True

                    if recreate:
                        conn.execute(text(f"DROP TABLE IF EXISTS {name};"))

                    if recreate or not table_exists:
                        schema = f"CREATE TABLE {name} ({', '.join(col_defs)});"
                        conn.execute(text(schema))
                        conn.execute(text(f"SELECT create_hypertable('{name}', '{time_col}', if_not_exists => TRUE);"))
                        conn.commit()

                        # Apply one optimized index per table
                        if name == "market_data":
                            conn.execute(text("CREATE INDEX IF NOT EXISTS market_data_stock_time_idx ON market_data (stock, datetime);"))
                        elif name == "order_book":
                            conn.execute(text("CREATE INDEX IF NOT EXISTS order_book_stock_time_idx ON order_book (stock, datetime);"))
                        elif name == "logs":
                            conn.execute(text("CREATE INDEX IF NOT EXISTS logs_level_time_idx ON logs (level, datetime);"))
                        conn.commit()

                    initialized_tables.append({"name": name, "time_col": time_col, "columns": col_defs})

            return self.make_response("success", f"Initialized tables with single optimized index: {[t['name'] for t in initialized_tables]}", initialized_tables)

        except Exception as e:
            return self.make_response("failed", f"Error creating tables: {e}", None)

    # ---------------- Helper Methods ----------------

    def store_ticks(self, df, table_name="market_data"):
        """Insert tick data into TimescaleDB."""
        try:
            if not isinstance(df, pd.DataFrame):
                return self.make_response("failed", "Input must be a pandas DataFrame.", None)

            inspector = inspect(self.engine)
            if not inspector.has_table(table_name):
                return self.make_response("failed", f"Table '{table_name}' does not exist.", None)

            table_cols = [col["name"] for col in inspector.get_columns(table_name)]
            df_cols = list(df.columns)

            missing_cols = [c for c in df_cols if c not in table_cols]
            extra_cols = [c for c in table_cols if c not in df_cols]
            if missing_cols or extra_cols:
                return self.make_response("failed", f"Column mismatch. Missing in DB: {missing_cols}, Missing in DataFrame: {extra_cols}", None)

            with self.engine.connect() as conn:
                for _, row in df.iterrows():
                    conn.execute(
                        text(f"INSERT INTO {table_name} ({', '.join(df_cols)}) VALUES ({', '.join([f':{c}' for c in df_cols])})"),
                        {col: row[col] for col in df_cols}
                    )
                conn.commit()

            return self.make_response("success", f"Inserted {len(df)} ticks into {table_name}.", df)

        except Exception as e:
            return self.make_response("failed", str(e), None)

    def retrieve_ticks(self, table_name="market_data", stock=None, start_time=None, end_time=None):
        """Retrieve tick data into a DataFrame."""
        query = f"SELECT * FROM {table_name} WHERE 1=1"
        params = {}

        if stock:
            query += " AND stock = :stock"
            params["stock"] = stock
        if start_time:
            query += " AND datetime >= :start_time"
            params["start_time"] = pd.Timestamp(start_time)
        if end_time:
            query += " AND datetime <= :end_time"
            params["end_time"] = pd.Timestamp(end_time)

        try:
            with self.engine.connect() as conn:
                rows = conn.execute(text(query), params).fetchall()
                inspector = inspect(self.engine)
                col_names = [col["name"] for col in inspector.get_columns(table_name)]

            df = pd.DataFrame(rows, columns=col_names)
            return self.make_response("success", f"Retrieved {len(df)} ticks from {table_name}.", df)

        except Exception as e:
            return self.make_response("failed", str(e), pd.DataFrame())

    def create_sample_ticks(self, stocks, duration=10):
        """Generate synthetic tick data for testing."""
        try:
            start_time = pd.Timestamp.utcnow().floor("s")
            timestamps = pd.date_range(start=start_time, periods=duration, freq="1s")

            index = pd.MultiIndex.from_product([timestamps, stocks], names=["datetime", "stock"])
            df = pd.DataFrame(index=index).reset_index()

            n = len(df)
            df["price"] = np.round(2000 + np.random.uniform(-10, 10, n), 2)
            df["volume"] = np.round(np.random.uniform(100, 1000, n), 2)

            return self.make_response("success", f"Generated {n} ticks for {len(stocks)} stocks over {duration} seconds.", df)

        except Exception as e:
            return self.make_response("failed", str(e), pd.DataFrame())

    def erase_market_data(
            self,
            table_name: str,
            stocks: list,
            start_time: datetime,
            end_time: datetime,
            batch_size: int = None,
            lock_timeout_ms: int = 5000
    ):
        """
        Deletes records for selected stocks within a given time range from a specified table.

        Features:
        - KeyboardInterrupt safe
        - Transaction rollback on failure
        - Optional batch deletion
        - Lock timeout protection
        - Proper cleanup

        Returns:
            dict: {status, message, data} where data = total rows deleted
        """

        if not table_name:
            return self.make_response("failed", "table_name cannot be empty", 0)

        inspector = inspect(self.engine)
        if not inspector.has_table(table_name):
            return self.make_response("failed", f"Table '{table_name}' does not exist.", 0)

        if not stocks:
            return self.make_response("failed", "stocks list cannot be empty", 0)

        if start_time >= end_time:
            return self.make_response("failed", "start_time must be earlier than end_time", 0)

        total_deleted = 0
        interrupted = False

        # Graceful interrupt handler
        def signal_handler(sig, frame):
            nonlocal interrupted
            print("\nInterrupt received. Finishing current batch safely...")
            interrupted = True

        original_handler = signal.signal(signal.SIGINT, signal_handler)

        try:
            with self.engine.connect() as conn:
                trans = conn.begin()

                # Set lock timeout (avoids hanging)
                conn.execute(text(f"SET lock_timeout = {lock_timeout_ms};"))

                try:
                    if batch_size:
                        while True:
                            if interrupted:
                                break

                            result = conn.execute(
                                text(f"""
                                    DELETE FROM {table_name}
                                    WHERE ctid IN (
                                        SELECT ctid
                                        FROM {table_name}
                                        WHERE stock = ANY(:stocks)
                                          AND datetime >= :start_time
                                          AND datetime <= :end_time
                                        LIMIT :batch_size
                                    )
                                    RETURNING 1;
                                """),
                                {
                                    "stocks": stocks,
                                    "start_time": start_time,
                                    "end_time": end_time,
                                    "batch_size": batch_size
                                }
                            )

                            deleted = result.rowcount
                            total_deleted += deleted
                            print(f"Deleted batch: {deleted}")

                            if deleted < batch_size:
                                break
                    else:
                        if not interrupted:
                            result = conn.execute(
                                text(f"""
                                    DELETE FROM {table_name}
                                    WHERE stock = ANY(:stocks)
                                      AND datetime >= :start_time
                                      AND datetime <= :end_time;
                                """),
                                {
                                    "stocks": stocks,
                                    "start_time": start_time,
                                    "end_time": end_time
                                }
                            )
                            total_deleted = result.rowcount

                    if interrupted:
                        print("Rolling back due to interrupt...")
                        trans.rollback()
                        return self.make_response("failed", "Interrupted before commit. Transaction rolled back.",
                                                  total_deleted)
                    else:
                        trans.commit()
                        return self.make_response("success",
                                                  f"Delete committed successfully. Rows deleted: {total_deleted}",
                                                  total_deleted)

                except Exception as e:
                    print("Error occurred. Rolling back transaction...")
                    trans.rollback()
                    return self.make_response("failed", f"Error during deletion: {str(e)}", total_deleted)

        except KeyboardInterrupt:
            return self.make_response("failed", "Force exit detected. Nothing committed.", total_deleted)
        except OperationalError as oe:
            return self.make_response("failed", f"Database operational error: {oe}", total_deleted)
        except SQLAlchemyError as se:
            return self.make_response("failed", f"SQLAlchemy error: {se}", total_deleted)
        finally:
            # Restore original signal handler
            signal.signal(signal.SIGINT, original_handler)

    def exit_timescaledb(self, container_name="timescaledb", tables_to_clear=None):
        """
        Safely stop TimescaleDB container and exit.
        Ensures all data in specified tables is deleted before shutdown.

        Parameters:
            container_name : name of the Docker container (default 'timescaledb')
            tables_to_clear: list of tables to clear before shutdown (default ['market_data'])

        Returns:
            dict: {status, message, data} where data = dict of {table_name: rows_deleted}
        """
        if tables_to_clear is None:
            tables_to_clear = ["market_data"]

        deleted_summary = {}

        try:
            inspector = inspect(self.engine)

            # Step 1: Delete all data from specified tables
            with self.engine.connect() as conn:
                trans = conn.begin()
                try:
                    for table in tables_to_clear:
                        if inspector.has_table(table):
                            result = conn.execute(text(f"DELETE FROM {table};"))
                            deleted_summary[table] = result.rowcount
                        else:
                            deleted_summary[table] = "Table does not exist"
                    trans.commit()
                except Exception as e:
                    trans.rollback()
                    return self.make_response("failed", f"Error deleting data: {str(e)}", deleted_summary)

            # Step 2: Dispose SQLAlchemy engine (closes connections)
            self.engine.dispose()
            print("Database connections closed and committed.")

            # Step 3: Stop Docker container gracefully
            subprocess.run(["docker", "stop", container_name], check=True)
            return self.make_response(
                "success",
                f"Container '{container_name}' stopped safely. Tables cleared: {deleted_summary}",
                deleted_summary
            )

        except OperationalError as oe:
            return self.make_response("failed", f"Database operational error: {oe}", deleted_summary)
        except SQLAlchemyError as se:
            return self.make_response("failed", f"SQLAlchemy error: {se}", deleted_summary)
        except subprocess.CalledProcessError as e:
            return self.make_response("failed", f"Error stopping container: {e}", deleted_summary)
        except Exception as e:
            return self.make_response("failed", f"Unexpected error: {e}", deleted_summary)

    def archive_market_ticks(self,
                             table_name,
                             time_column,
                             start_time,
                             end_time,
                             file_path,
                             file_name):

        interrupted = False
        total_processed = 0

        def signal_handler(sig, frame):
            nonlocal interrupted
            interrupted = True
            print("\nInterrupt detected. Finishing safely...")

        original_handler = signal.signal(signal.SIGINT, signal_handler)

        try:

            # Validate table name
            if not re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', table_name):
                return self.make_response(
                    "failed",
                    f"Invalid table name: {table_name}",
                    total_processed
                )

            os.makedirs(file_path, exist_ok=True)
            full_file_path = os.path.join(file_path, file_name)

            with self.engine.connect() as conn:

                trans = conn.begin()

                try:

                    with open(full_file_path, "w", newline="") as f:

                        writer = csv.writer(f)
                        writer.writerow(["stock", "datetime", "price", "volume"])

                        result = conn.execute(
                            text(f"""
                                SELECT stock, {time_column}, price, volume
                                FROM {table_name}
                                WHERE {time_column} >= :start_time
                                AND {time_column} <= :end_time
                            """),
                            {
                                "start_time": start_time,
                                "end_time": end_time
                            }
                        )

                        rows = result.fetchall()

                        for row in rows:
                            writer.writerow([
                                row[0],   # stock
                                row[1],   # datetime
                                row[2],   # price
                                row[3]    # volume
                            ])

                        total_processed = len(rows)

                        print(f"Rows archived: {total_processed}")

                    # Drop old chunks
                    conn.execute(
                        text(f"""
                            SELECT drop_chunks(
                                older_than => :end_time,
                                relation => '{table_name}'
                            );
                        """),
                        {"end_time": end_time}
                    )

                    if interrupted:

                        print("Rolling back due to interrupt...")
                        trans.rollback()

                        return self.make_response(
                            "failed",
                            "Interrupted before commit. Transaction rolled back.",
                            total_processed
                        )

                    else:

                        trans.commit()

                        return self.make_response(
                            "success",
                            f"Archive completed and chunks dropped successfully. Rows archived: {total_processed}",
                            total_processed
                        )

                except Exception as e:

                    trans.rollback()

                    return self.make_response(
                        "failed",
                        f"Error during archive: {e}\n{traceback.format_exc()}",
                        total_processed
                    )

        except KeyboardInterrupt as ki:
            return self.make_response(
                "failed",
                f"Force exit detected: {ki}\n{traceback.format_exc()}",
                total_processed
            )

        except OperationalError as oe:
            return self.make_response(
                "failed",
                f"Database operational error: {oe}\n{traceback.format_exc()}",
                total_processed
            )

        except SQLAlchemyError as se:
            return self.make_response(
                "failed",
                f"SQLAlchemy error: {se}\n{traceback.format_exc()}",
                total_processed
            )

        except PermissionError as pe:
            return self.make_response(
                "failed",
                f"Permission denied while accessing file: {pe}\n{traceback.format_exc()}",
                total_processed
            )

        except Exception as e:
            return self.make_response(
                "failed",
                f"Unexpected error: {e}\n{traceback.format_exc()}",
                total_processed
            )

        finally:
            signal.signal(signal.SIGINT, original_handler)