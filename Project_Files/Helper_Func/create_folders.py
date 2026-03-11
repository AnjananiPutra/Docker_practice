import os
from datetime import datetime
from pathlib import Path
import traceback
import Project_Files.Support_Libraries.glob_var as var


# ---------------------------------------------------
# Folder Creation Utility
# ---------------------------------------------------

def create_folder(base_folder_loc: str, new_folder_name: str) -> str:
    """
    Safely creates a folder and returns absolute path.
    Raises explicit exceptions on failure.
    """

    if not base_folder_loc or not isinstance(base_folder_loc, str):
        raise ValueError(f"Invalid base folder location: {base_folder_loc}")

    if not new_folder_name or not isinstance(new_folder_name, str):
        raise ValueError(f"Invalid new folder name: {new_folder_name}")

    try:
        destination_folder = Path(base_folder_loc) / new_folder_name
        destination_folder.mkdir(parents=True, exist_ok=True)

        return str(destination_folder.resolve())

    except PermissionError as e:
        raise PermissionError(
            f"Permission denied while creating folder: {destination_folder}"
        ) from e

    except OSError as e:
        raise OSError(
            f"OS error while creating folder '{destination_folder}': {e}"
        ) from e

    except Exception as e:
        raise RuntimeError(
            f"Unexpected error while creating folder '{destination_folder}'"
        ) from e


# ---------------------------------------------------
# Master Folder Setup
# ---------------------------------------------------

def create_folders() -> None:
    """
    Creates required folder structure for market data system.
    """

    try:
        # Validate required global variables
        required_vars = ["mkt_folder", "lg_folder"]

        for attr in required_vars:
            if not hasattr(var, attr):
                raise AttributeError(f"Missing required configuration: var.{attr}")

            value = getattr(var, attr)
            if not value or not isinstance(value, str):
                raise ValueError(f"Invalid value for var.{attr}: {value}")

        today_str = datetime.now().strftime("%B_%d_%Y")

        # Base folders
        var.market_folder = create_folder(var.mkt_folder, today_str)
        var.log_folder = create_folder(var.lg_folder, today_str)

        # Market subfolders
        var.stk_data_folder = create_folder(var.market_folder, "Stock_Data")
        var.opt_data_folder = create_folder(var.market_folder, "Option_Data")

        # Summary folders
        var.summary_folder = create_folder(var.market_folder, "Summary")
        var.summary_opt_folder = create_folder(var.summary_folder, "Option_Summary")
        var.summary_stk_folder = create_folder(var.summary_folder, "Stock_Summary")

        # Log summary folder
        var.summary_log_folder = create_folder(var.log_folder, "Log_Summary")

    except Exception:
        # Full traceback visibility for production debugging
        traceback.print_exc()
        raise
