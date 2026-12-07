# For this step you will want to create a saved case to test a small portion of the data

# List of parameters to download: their search strings that match EXACTLY ONE variable
search_strings = [':t:1000:', ':2d:', ':tcc:', ':tprate:', ':ptype:', ':r:1000:', ':u:1000:',':v:1000:']
datasets = []
for ss in search_strings:
    ds = FH.xarray(ss) # download dataset for one parameter, all forecast hours
    if isinstance(ds, list):
        ds_combined_var = xr.combine_by_coords(ds_list)
        datasets.append(ds_combined_var)
    else:
        datasets.append(ds)# append to master dataset list

# Start by testing with [0, 6, 12]; expand to range(0, 241, 6).
LEADS = range(0, 241, 6) # CHANGE to range(0, 241, 6) after testing
FEURO = FastHerbie([RUN], model=MODEL, product=PRODUCT,
                fxx=LEADS, save_dir=CACHE_DIR)

one_field = FEURO.xarray(SEARCH_E, remove_grib=False)
print(one_field)
print("-----")
# for reference below
variables = (r":t:1000:", r":2d:", r":tcc:", r":prate:", r":ptype:", r":r:1000:", r":u:1000:", r":u:925:", r":v:1000:", r":v:925:")

# Merge into single dataset
combined = xr.merge(datasets, compat='override')
display(combined)

# IMPORTANT: crop to domain (CONUS example)
#combined = combined.sel(latitude=slice(60, 20), longitude=slice(235, 295))
# longitudes are 0-360 for GFS, no negatives allowed
#combined

# this ensures that the NetCDF file is not owned and locked by one person
!rm -f /courses/meteo473/fa26/473_fa26_group1/data/primary_event.nc

#EURO

if combined.longitude.max() > 180:
    #0 to 360 degree bounds (CONUS: 235°E to 295°E)
    lon_min, lon_max = 235, 295
else:
    #negative degree bounds (CONUS: -125°W to -65°W)
    lon_min, lon_max = -125, -65

# boolean to keep 2d from erroring out
conus_mask = (
    (combined.latitude >= 20) & (combined.latitude <= 50) &
    (combined.longitude >= lon_min) & (combined.longitude <= lon_max)
)

# get rid of everything that won't be within bounds
combined = combined.where(conus_mask, drop=True)

# Save to NetCDF
combined.to_netcdf(FINAL_FILE)

# this works without re-downloading
import xarray as xr
ds = xr.open_dataset(FINAL_FILE)
ds

# Open saved NetCDF file
assert FINAL_FILE.is_file(), "First save your complete case to NetCDF"
ds = xr.open_dataset(FINAL_FILE)
print("Dimensions:", ds.sizes)
print("Data variables:", list(ds.data_vars))
print("Coordinates:", list(ds.coords))
display(ds)
# Verify ALL forecast hours, values/units and your four intended fields.