from pathlib import Path
import xarray as xr
from herbie import Herbie, FastHerbie

DATA_DIR = Path("data")
CACHE_DIR = DATA_DIR / "grib_cache"
DATA_DIR.mkdir(exist_ok=True)

# EXAMPLES ONLY: choose the actual model/product/run for your event.
RUN = "2026-01-24 00:00"       # Initialization time in UTC
MODEL = "ifs"                  # Replace with your selected model
PRODUCT = "oper"             # Replace with appropriate product
FINAL_FILE = DATA_DIR / "primary_event.nc"

# Verify that there is an inventory for the chosen model, time, and product.
EURO = H = Herbie("2026-01-24 00:00", model="ifs", product="oper", fxx=6,
           save_dir=CACHE_DIR, overwrite=False)

# If inventory comes back as "Found," check the parameters to align the different variables with the variable names for the model chosen
# Get one parameter
inventory = EURO.inventory()
print(inventory.columns)
display(inventory.head(25))

SEARCH_E = r":t:1000:"  # EXAMPLE ONLY: replace using YOUR inventory
matches_E = EURO.inventory(SEARCH_E)
display(matches_E)

# Inspect one of the variables
# Temperature
SEARCH_E = r":t:1000:"
grib_path = EURO.download(SEARCH_E)  # Selected messages for F006 only
print("Local GRIB subset:", grib_path)
sample = EURO.xarray(SEARCH_E, remove_grib=False)
print(sample)  # Inspect variable names, units, and coordinates